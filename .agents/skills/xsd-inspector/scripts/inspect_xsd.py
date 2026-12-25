"""Deterministic XSD structure, line-number, container, and sample XML inspector.

Designed to reduce LLM token usage and shell-quoting retries when analyzing
large multi-file XML Schema repositories (such as FpML 5.12 Confirmation View).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict, deque
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from lxml import etree

XS_NS = "http://www.w3.org/2001/XMLSchema"
XS = f"{{{XS_NS}}}"
FPML_ANN_NS = "http://www.fpml.org/annotation"


def local_name(tag: str) -> str:
    if "}" in tag:
        return tag.split("}", 1)[1]
    return tag


def strip_prefix(qname: str | None) -> str | None:
    if not qname:
        return None
    return qname.split(":", 1)[1] if ":" in qname else qname


def get_doc(elem: etree._Element) -> str | None:
    docs: list[str] = []
    for ann in elem.findall(f"{XS}annotation"):
        for doc in ann.findall(f"{XS}documentation"):
            txt = " ".join("".join(doc.itertext()).split())
            if txt:
                docs.append(txt)
    if not docs:
        return None
    joined = " ".join(docs)
    return joined if len(joined) <= 280 else joined[:277] + "..."


def get_deprecation(elem: etree._Element) -> dict[str, str] | None:
    dep = elem.get(f"{{{FPML_ANN_NS}}}deprecated")
    reason = elem.get(f"{{{FPML_ANN_NS}}}deprecatedReason")
    if dep and dep.lower() == "true":
        return {"deprecated": "true", "reason": reason or ""}
    return None


def fmt_occurs(elem: etree._Element) -> str:
    mn = elem.get("minOccurs", "1")
    mx = elem.get("maxOccurs", "1")
    if mn == "1" and mx == "1":
        return "1"
    mx_disp = "*" if mx == "unbounded" else mx
    return f"{mn}..{mx_disp}"


@dataclass
class SchemaSymbol:
    kind: str  # complexType | simpleType | group | element | attributeGroup
    name: str
    file: str
    line: int
    elem: etree._Element
    base: str | None = None
    elem_type: str | None = None
    abstract: bool = False
    substitution_group: str | None = None
    doc: str | None = None
    deprecated: dict[str, str] | None = None


class XsdRepository:
    def __init__(self, xsd_dir: Path) -> None:
        self.xsd_dir = xsd_dir
        self.symbols: dict[str, list[SchemaSymbol]] = defaultdict(list)
        self.by_kind: dict[tuple[str, str], SchemaSymbol] = {}
        self.global_elements: dict[str, SchemaSymbol] = {}
        self.substitution_members: dict[str, list[str]] = defaultdict(list)
        self.reverse_refs: dict[str, set[tuple[str, str]]] = defaultdict(set)
        self._load()

    def _load(self) -> None:
        parser = etree.XMLParser(remove_comments=True, huge_tree=True)
        xsd_files = sorted(self.xsd_dir.glob("*.xsd"))
        if not xsd_files:
            raise FileNotFoundError(f"No .xsd files found in {self.xsd_dir}")

        for xsd_path in xsd_files:
            tree = etree.parse(str(xsd_path), parser)
            root = tree.getroot()
            fname = xsd_path.name
            for child in root:
                if not isinstance(child.tag, str):
                    continue
                kind = local_name(child.tag)
                if kind not in {"complexType", "simpleType", "group", "element", "attributeGroup"}:
                    continue
                name = child.get("name")
                if not name:
                    continue

                base = None
                for node in child.iter():
                    if not isinstance(node.tag, str):
                        continue
                    ln = local_name(node.tag)
                    if ln in {"extension", "restriction"} and node.get("base"):
                        base = strip_prefix(node.get("base"))
                        break

                sym = SchemaSymbol(
                    kind=kind,
                    name=name,
                    file=fname,
                    line=child.sourceline or 0,
                    elem=child,
                    base=base,
                    elem_type=strip_prefix(child.get("type")),
                    abstract=(child.get("abstract", "false").lower() == "true"),
                    substitution_group=strip_prefix(child.get("substitutionGroup")),
                    doc=get_doc(child),
                    deprecated=get_deprecation(child),
                )
                self.symbols[name].append(sym)
                self.by_kind[(kind, name)] = sym
                if kind == "element":
                    self.global_elements[name] = sym
                    if sym.substitution_group:
                        self.substitution_members[sym.substitution_group].append(name)

                self._index_refs(sym)

    def _index_refs(self, sym: SchemaSymbol) -> None:
        owner = (sym.kind, sym.name)
        if sym.base:
            self.reverse_refs[sym.base].add(owner)
        if sym.elem_type:
            self.reverse_refs[sym.elem_type].add(owner)
        if sym.substitution_group:
            self.reverse_refs[sym.substitution_group].add(owner)

        for node in sym.elem.iter():
            if node is sym.elem or not isinstance(node.tag, str):
                continue
            ln = local_name(node.tag)
            if ln == "element":
                ref = strip_prefix(node.get("ref"))
                ename = node.get("name")
                etype = strip_prefix(node.get("type"))
                if ref:
                    self.reverse_refs[ref].add(owner)
                if ename:
                    self.reverse_refs[ename].add(owner)
                if etype:
                    self.reverse_refs[etype].add(owner)
            elif ln in {"group", "attributeGroup"}:
                ref = strip_prefix(node.get("ref"))
                if ref:
                    self.reverse_refs[ref].add(owner)
            elif ln in {"extension", "restriction"}:
                b = strip_prefix(node.get("base"))
                if b:
                    self.reverse_refs[b].add(owner)

    def _extract_particles(
        self,
        container: etree._Element,
        expand_groups: bool,
        seen_groups: set[str],
    ) -> list[dict[str, Any]]:
        items: list[dict[str, Any]] = []
        for child in container:
            if not isinstance(child.tag, str):
                continue
            ln = local_name(child.tag)
            if ln in {"sequence", "choice", "all"}:
                sub = self._extract_particles(child, expand_groups, seen_groups)
                items.append(
                    {
                        "compositor": ln,
                        "occurs": fmt_occurs(child),
                        "items": sub,
                    }
                )
            elif ln == "element":
                ref = strip_prefix(child.get("ref"))
                name = child.get("name") or ref or "(anonymous)"
                etype = strip_prefix(child.get("type"))
                if not etype and ref and ref in self.global_elements:
                    etype = self.global_elements[ref].elem_type
                entry: dict[str, Any] = {
                    "element": name,
                    "type": etype or "(inline)",
                    "occurs": fmt_occurs(child),
                    "line": child.sourceline or 0,
                }
                if ref:
                    entry["isRef"] = True
                    if ref in self.substitution_members:
                        entry["substitutions"] = sorted(self.substitution_members[ref])[:12]
                dep = get_deprecation(child)
                if dep:
                    entry["deprecated"] = dep
                items.append(entry)
            elif ln == "group":
                ref = strip_prefix(child.get("ref"))
                entry = {
                    "groupRef": ref,
                    "occurs": fmt_occurs(child),
                    "line": child.sourceline or 0,
                }
                dep = get_deprecation(child)
                if dep:
                    entry["deprecated"] = dep
                if expand_groups and ref and ref not in seen_groups:
                    grp = self.by_kind.get(("group", ref))
                    if grp is not None:
                        entry["definedAt"] = f"{grp.file}:{grp.line}"
                        entry["expanded"] = self._extract_particles(
                            grp.elem, expand_groups, seen_groups | {ref}
                        )
                items.append(entry)
        return items

    def _extract_attributes(self, elem: etree._Element) -> list[dict[str, Any]]:
        attrs: list[dict[str, Any]] = []
        for node in elem.iter():
            if not isinstance(node.tag, str):
                continue
            ln = local_name(node.tag)
            if ln == "attribute":
                aname = node.get("name") or strip_prefix(node.get("ref"))
                if aname:
                    attrs.append(
                        {
                            "name": aname,
                            "type": strip_prefix(node.get("type")) or "string",
                            "use": node.get("use", "optional"),
                            "default": node.get("default"),
                        }
                    )
        return attrs

    def _inheritance_chain(self, type_name: str) -> list[SchemaSymbol]:
        chain: list[SchemaSymbol] = []
        visited: set[str] = set()
        curr: str | None = type_name
        while curr and curr not in visited:
            visited.add(curr)
            sym = self.by_kind.get(("complexType", curr)) or self.by_kind.get(("simpleType", curr))
            if not sym:
                break
            chain.append(sym)
            curr = sym.base
        chain.reverse()
        return chain

    def inspect_symbol(self, name: str, expand_groups: bool = True) -> list[dict[str, Any]]:
        matches = self.symbols.get(name, [])
        if not matches:
            # Case-insensitive fallback
            lower = name.lower()
            for k, vals in self.symbols.items():
                if k.lower() == lower:
                    matches = vals
                    break
        if not matches:
            return []

        results: list[dict[str, Any]] = []
        for sym in matches:
            info: dict[str, Any] = {
                "kind": sym.kind,
                "name": sym.name,
                "location": f"{sym.file}:{sym.line}",
            }
            if sym.abstract:
                info["abstract"] = True
            if sym.elem_type:
                info["type"] = sym.elem_type
            if sym.base:
                info["base"] = sym.base
            if sym.substitution_group:
                info["substitutionGroup"] = sym.substitution_group
            if sym.deprecated:
                info["deprecated"] = sym.deprecated
            if sym.doc:
                info["documentation"] = sym.doc

            if sym.kind == "element" and sym.elem_type:
                target_type = self.by_kind.get(("complexType", sym.elem_type)) or self.by_kind.get(
                    ("simpleType", sym.elem_type)
                )
                if target_type:
                    info["typeLocation"] = f"{target_type.file}:{target_type.line}"

            if sym.kind == "complexType":
                chain = self._inheritance_chain(sym.name)
                if len(chain) > 1:
                    info["inheritanceChain"] = [f"{s.name} ({s.file}:{s.line})" for s in chain]
                inherited_sections: list[dict[str, Any]] = []
                all_attrs: list[dict[str, Any]] = []
                for ancestor in chain:
                    # Find content holder (complexContent/extension, simpleContent/extension, or direct)
                    content_holder = ancestor.elem
                    for sub in ancestor.elem.iter():
                        if isinstance(sub.tag, str) and local_name(sub.tag) in {"extension", "restriction"}:
                            content_holder = sub
                            break
                    particles = self._extract_particles(content_holder, expand_groups, set())
                    attrs = self._extract_attributes(content_holder)
                    if particles:
                        inherited_sections.append(
                            {
                                "from": f"{ancestor.name} ({ancestor.file}:{ancestor.line})",
                                "particles": particles,
                            }
                        )
                    all_attrs.extend(attrs)
                info["content"] = inherited_sections
                if all_attrs:
                    info["attributes"] = all_attrs

            elif sym.kind == "group":
                info["particles"] = self._extract_particles(sym.elem, expand_groups, {sym.name})

            elif sym.kind == "simpleType":
                enums = [
                    e.get("value")
                    for e in sym.elem.iter(f"{XS}enumeration")
                    if e.get("value") is not None
                ]
                if enums:
                    info["enumerations"] = enums
                else:
                    facets = {}
                    for ftag in ("pattern", "minInclusive", "maxInclusive", "minLength", "maxLength"):
                        node = sym.elem.find(f".//{XS}{ftag}")
                        if node is not None and node.get("value") is not None:
                            facets[ftag] = node.get("value")
                    if facets:
                        info["facets"] = facets

            results.append(info)
        return results

    def find_containers(self, name: str, roots_only: bool = False) -> dict[str, Any]:
        direct = sorted(self.reverse_refs.get(name, set()))
        visited: set[tuple[str, str]] = set()
        queue: deque[tuple[str, str]] = deque(direct)
        reachable_roots: set[tuple[str, str]] = set()

        while queue:
            cur_kind, cur_name = queue.popleft()
            if (cur_kind, cur_name) in visited:
                continue
            visited.add((cur_kind, cur_name))
            if cur_kind == "element" and cur_name in self.global_elements:
                sym = self.global_elements[cur_name]
                if not sym.abstract:
                    reachable_roots.add((cur_name, f"{sym.file}:{sym.line}"))
            for parent in self.reverse_refs.get(cur_name, set()):
                if parent not in visited:
                    queue.append(parent)

        # Common Confirmation View messaging roots prioritized first
        priority_roots = {
            "requestConfirmation",
            "requestConfirmationRetracted",
            "confirmationAgreed",
            "confirmationDisputed",
            "executionNotification",
            "executionRetracted",
            "executionAdvice",
            "executionAdviceRetracted",
            "requestAllocation",
            "allocationApproved",
            "requestConsent",
            "requestTradeReferenceInformationUpdate",
            "requestExecution",
            "optionExpirationNotification",
            "maturityNotification",
            "clearingConfirmed",
        }
        sorted_roots = sorted(
            reachable_roots,
            key=lambda x: (0 if x[0] in priority_roots else 1, x[0]),
        )
        res: dict[str, Any] = {
            "target": name,
            "reachableGlobalElements": [f"{r[0]} ({r[1]})" for r in sorted_roots],
        }
        if not roots_only:
            res["directParents"] = [
                f"{k} {n} ({self.by_kind[(k, n)].file}:{self.by_kind[(k, n)].line})"
                if (k, n) in self.by_kind
                else f"{k} {n}"
                for k, n in direct
            ]
        return res


def render_particles_md(particles: list[dict[str, Any]], indent: int = 0) -> list[str]:
    lines: list[str] = []
    pad = "  " * indent
    for item in particles:
        if "compositor" in item:
            occ = f" [{item['occurs']}]" if item["occurs"] != "1" else ""
            lines.append(f"{pad}- `{item['compositor']}`{occ}")
            lines.extend(render_particles_md(item["items"], indent + 1))
        elif "groupRef" in item:
            dep = " **[DEPRECATED]**" if item.get("deprecated") else ""
            def_at = f" ({item['definedAt']})" if item.get("definedAt") else ""
            occ = f" [{item['occurs']}]"
            lines.append(f"{pad}- `group:{item['groupRef']}`{occ}{def_at}{dep}")
            if item.get("deprecated") and item["deprecated"].get("reason"):
                lines.append(f"{pad}  - *reason*: {item['deprecated']['reason']}")
            if item.get("expanded"):
                lines.extend(render_particles_md(item["expanded"], indent + 1))
        elif "element" in item:
            dep = " **[DEPRECATED]**" if item.get("deprecated") else ""
            ref_tag = " (ref)" if item.get("isRef") else ""
            subs = ""
            if item.get("substitutions"):
                subs = f" -> substitutions: {', '.join(item['substitutions'])}"
            lines.append(
                f"{pad}- `{item['element']}`{ref_tag}: `{item['type']}` [{item['occurs']}] (:{item['line']}){dep}{subs}"
            )
    return lines


def render_inspect_md(all_results: dict[str, list[dict[str, Any]]]) -> str:
    out: list[str] = []
    for query, items in all_results.items():
        if not items:
            out.append(f"## `{query}` — NOT FOUND\n")
            continue
        for info in items:
            flags = []
            if info.get("abstract"):
                flags.append("abstract")
            if info.get("deprecated"):
                flags.append("DEPRECATED")
            flag_str = f" [{', '.join(flags)}]" if flags else ""
            out.append(f"## {info['kind']} `{info['name']}` (`{info['location']}`){flag_str}")
            if info.get("type"):
                tloc = f" (`{info['typeLocation']}`)" if info.get("typeLocation") else ""
                out.append(f"- **Type**: `{info['type']}`{tloc}")
            if info.get("substitutionGroup"):
                out.append(f"- **substitutionGroup**: `{info['substitutionGroup']}`")
            if info.get("inheritanceChain"):
                out.append(f"- **Inheritance**: {' -> '.join(info['inheritanceChain'])}")
            elif info.get("base"):
                out.append(f"- **Base**: `{info['base']}`")
            if info.get("deprecated") and info["deprecated"].get("reason"):
                out.append(f"- **Deprecated reason**: {info['deprecated']['reason']}")
            if info.get("documentation"):
                out.append(f"- **Doc**: {info['documentation']}")
            if info.get("attributes"):
                attr_strs = []
                for a in info["attributes"]:
                    req = ", required" if a["use"] == "required" else ""
                    dflt = f", default={a['default']}" if a.get("default") else ""
                    attr_strs.append(f"`@{a['name']}` ({a['type']}{req}{dflt})")
                out.append(f"- **Attributes**: {', '.join(attr_strs)}")
            if info.get("content"):
                out.append("- **Content (inheritance order)**:")
                for sec in info["content"]:
                    out.append(f"  - From `{sec['from']}`:")
                    out.extend(render_particles_md(sec["particles"], indent=2))
            if info.get("particles"):
                out.append("- **Particles**:")
                out.extend(render_particles_md(info["particles"], indent=1))
            if info.get("enumerations"):
                vals = info["enumerations"]
                preview = ", ".join(f"`{v}`" for v in vals[:30])
                extra = f" ... (+{len(vals) - 30} more)" if len(vals) > 30 else ""
                out.append(f"- **Enumerations ({len(vals)})**: {preview}{extra}")
            if info.get("facets"):
                out.append(f"- **Facets**: {info['facets']}")
            out.append("")
    return "\n".join(out).rstrip() + "\n"


def discover_samples(
    samples_dir: Path,
    keywords: list[str],
    element_only: bool,
    include_invalid: bool,
    limit: int,
) -> dict[str, list[dict[str, Any]]]:
    xml_files = sorted(samples_dir.rglob("*.xml"))
    if not include_invalid:
        xml_files = [p for p in xml_files if "invalid-testcases" not in p.parts]

    results: dict[str, list[dict[str, Any]]] = {}
    for kw in keywords:
        matches: list[dict[str, Any]] = []
        tag_pat = re.compile(rf"<{re.escape(kw)}(?:[\s/>])")
        for xml_path in xml_files:
            rel = xml_path.relative_to(samples_dir).as_posix()
            text = xml_path.read_text(encoding="utf-8", errors="ignore")
            tag_hits = len(tag_pat.findall(text))
            name_hit = kw.lower() in xml_path.name.lower()
            if element_only:
                if tag_hits == 0:
                    continue
            else:
                if tag_hits == 0 and not name_hit and kw not in text:
                    continue
            root_m = re.search(r"<([A-Za-z_][\w.-]*)[\s>]", re.sub(r"<\?.*?\?>|<!--.*?-->", "", text, flags=re.S))
            root_elem = root_m.group(1) if root_m else "?"
            matches.append(
                {
                    "path": rel,
                    "rootElement": root_elem,
                    "tagHits": tag_hits,
                    "filenameMatch": name_hit,
                }
            )
        matches.sort(key=lambda m: (-int(m["tagHits"] > 0), -m["tagHits"], -int(m["filenameMatch"]), m["path"]))
        results[kw] = matches[:limit]
    return results


def default_xsd_dir() -> Path:
    candidate = Path.cwd() / "confirmation-5-12_xml" / "confirmation"
    if candidate.is_dir():
        return candidate
    for p in Path.cwd().rglob("*.xsd"):
        return p.parent
    return Path.cwd()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Inspect XSD schemas, containers, and sample XMLs.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_ins = sub.add_parser("inspect", help="Inspect XSD types, groups, and elements.")
    p_ins.add_argument("names", nargs="+", help="One or more XSD symbol names.")
    p_ins.add_argument("--xsd-dir", type=Path, default=None)
    p_ins.add_argument("--no-expand-groups", action="store_true")
    p_ins.add_argument("--format", choices=["md", "json"], default="md")

    p_con = sub.add_parser("containers", help="Find direct parents and reachable global elements.")
    p_con.add_argument("names", nargs="+", help="One or more XSD symbol names.")
    p_con.add_argument("--xsd-dir", type=Path, default=None)
    p_con.add_argument("--roots-only", action="store_true")
    p_con.add_argument("--format", choices=["md", "json"], default="md")

    p_smp = sub.add_parser("samples", help="Find official sample XML files matching keywords.")
    p_smp.add_argument("keywords", nargs="+", help="Element names or keywords.")
    p_smp.add_argument("--samples-dir", type=Path, default=None)
    p_smp.add_argument("--element", action="store_true", help="Match only XML element tags.")
    p_smp.add_argument("--include-invalid", action="store_true")
    p_smp.add_argument("--limit", type=int, default=20)
    p_smp.add_argument("--format", choices=["md", "json"], default="md")

    args = parser.parse_args(argv)

    if args.cmd in {"inspect", "containers"}:
        xsd_dir = (args.xsd_dir or default_xsd_dir()).resolve()
        repo = XsdRepository(xsd_dir)

        if args.cmd == "inspect":
            res = {n: repo.inspect_symbol(n, expand_groups=not args.no_expand_groups) for n in args.names}
            if args.format == "json":
                print(json.dumps(res, ensure_ascii=False, indent=2))
            else:
                print(render_inspect_md(res))
            return 0 if any(res.values()) else 1

        res_c = [repo.find_containers(n, roots_only=args.roots_only) for n in args.names]
        if args.format == "json":
            print(json.dumps(res_c, ensure_ascii=False, indent=2))
        else:
            for entry in res_c:
                print(f"## Containers for `{entry['target']}`")
                if "directParents" in entry:
                    print(f"- **Direct parents ({len(entry['directParents'])})**: " + (", ".join(f"`{p}`" for p in entry["directParents"][:20]) or "(none)"))
                roots = entry["reachableGlobalElements"]
                print(f"- **Reachable global elements ({len(roots)})**: " + (", ".join(f"`{r}`" for r in roots[:30]) or "(none)"))
                if len(roots) > 30:
                    print(f"  *(+{len(roots) - 30} more)*")
                print()
        return 0

    if args.cmd == "samples":
        samples_dir = (args.samples_dir or default_xsd_dir()).resolve()
        res_s = discover_samples(
            samples_dir,
            args.keywords,
            element_only=args.element,
            include_invalid=args.include_invalid,
            limit=args.limit,
        )
        if args.format == "json":
            print(json.dumps(res_s, ensure_ascii=False, indent=2))
        else:
            for kw, hits in res_s.items():
                print(f"## Sample XMLs for `{kw}` ({len(hits)} shown)")
                if not hits:
                    print("- (no matches)")
                for h in hits:
                    print(f"- `{h['path']}` (root: `{h['rootElement']}`, tagHits: {h['tagHits']})")
                print()
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
