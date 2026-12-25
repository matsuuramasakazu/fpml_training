"""Validate raw XML against an XSD and render syntax-highlighted HTML code blocks.

Produces <div class="code-block"> markup matching assets/lesson.css classes:
  - xml-tag
  - xml-attr
  - xml-val
  - xml-comment
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path
from typing import Any

from lxml import etree

TOKEN_RE = re.compile(
    r"(?P<comment><!--.*?-->)"
    r"|(?P<pi><\?.*?\?>)"
    r"|(?P<cdata><!\[CDATA\[.*?\]\]>)"
    r"|(?P<close></[A-Za-z_][\w:.-]*\s*>)"
    r"|(?P<open><[A-Za-z_][\w:.-]*(?:\s+[^<>]*?)?/?>)",
    flags=re.S,
)

ATTR_RE = re.compile(
    r'(?P<ws>\s+)(?P<name>[A-Za-z_][\w:.-]*)(?P<eq>\s*=\s*)(?P<val>"[^"]*"|\'[^\']*\')',
    flags=re.S,
)


def default_xsd_path() -> Path | None:
    candidate = Path.cwd() / "confirmation-5-12_xml" / "confirmation" / "fpml-main-5-12.xsd"
    if candidate.is_file():
        return candidate
    return None


def highlight_open_tag(tag_text: str) -> str:
    self_closing = tag_text.endswith("/>")
    close_delim = "/>" if self_closing else ">"
    inner = tag_text[1 : -2 if self_closing else -1]

    m_name = re.match(r"([A-Za-z_][\w:.-]*)(.*)", inner, flags=re.S)
    if not m_name:
        return f'<span class="xml-tag">{html.escape(tag_text)}</span>'

    tag_name, rest = m_name.group(1), m_name.group(2)
    if not rest.strip():
        return f'<span class="xml-tag">&lt;{html.escape(tag_name)}{html.escape(rest)}{html.escape(close_delim)}</span>'

    parts: list[str] = [f'<span class="xml-tag">&lt;{html.escape(tag_name)}</span>']
    pos = 0
    for am in ATTR_RE.finditer(rest):
        if am.start() > pos:
            parts.append(html.escape(rest[pos : am.start()]))
        ws = am.group("ws")
        aname = html.escape(am.group("name"))
        eq = html.escape(am.group("eq"))
        aval = html.escape(am.group("val"), quote=False)
        parts.append(
            f'{ws}<span class="xml-attr">{aname}</span>{eq}<span class="xml-val">{aval}</span>'
        )
        pos = am.end()

    trailing = rest[pos:]
    if self_closing:
        if trailing:
            parts.append(html.escape(trailing))
        parts.append('<span class="xml-tag">/&gt;</span>')
    else:
        parts.append(f'<span class="xml-tag">{html.escape(trailing)}&gt;</span>')
    return "".join(parts)


def highlight_xml(raw_xml: str) -> str:
    text = raw_xml.strip("\r\n")
    out: list[str] = []
    pos = 0
    for m in TOKEN_RE.finditer(text):
        if m.start() > pos:
            out.append(html.escape(text[pos : m.start()], quote=False))
        kind = m.lastgroup
        tok = m.group(0)
        if kind == "comment":
            out.append(f'<span class="xml-comment">{html.escape(tok, quote=False)}</span>')
        elif kind in {"pi", "cdata"}:
            out.append(html.escape(tok, quote=False))
        elif kind == "close":
            out.append(f'<span class="xml-tag">{html.escape(tok, quote=False)}</span>')
        elif kind == "open":
            out.append(highlight_open_tag(tok))
        pos = m.end()
    if pos < len(text):
        out.append(html.escape(text[pos:], quote=False))
    return "".join(out)


def validate_xml(raw_xml: str, schema: etree.XMLSchema) -> tuple[bool, str | None]:
    try:
        doc = etree.fromstring(raw_xml.encode("utf-8"))
    except etree.XMLSyntaxError as exc:
        return False, f"XMLSyntaxError: {exc}"

    if schema.validate(doc):
        return True, None

    first_err = next(iter(schema.error_log), None)
    if first_err is not None:
        return False, f"XSD Error (line {first_err.line}): {first_err.message}"
    return False, "XSD Error: unknown validation failure"


def render_codeblock(
    highlighted: str,
    title: str,
    status_class: str,
    badge_text: str,
    bare: bool = False,
) -> str:
    code_html = f"<pre><code>{highlighted}</code></pre>"
    if bare:
        return code_html
    return (
        '<div class="code-block">\n'
        '  <div class="code-header">\n'
        f"    <span>{html.escape(title)}</span>\n"
        f'    <span class="{html.escape(status_class)}">{html.escape(badge_text)}</span>\n'
        "  </div>\n"
        f"  {code_html}\n"
        "</div>"
    )


def process_one(
    raw_xml: str,
    *,
    title: str,
    expect: str,
    do_validate: bool,
    schema: etree.XMLSchema | None,
    xsd_name: str,
    badge_override: str | None,
    bare: bool,
) -> tuple[bool, str, str]:
    status_class = "code-status-ok" if expect == "valid" else "code-status-err"
    default_badge = f"XSD Valid ({xsd_name})" if expect == "valid" else "XSD Invalid"
    if not do_validate:
        default_badge = "XML Excerpt"
        status_class = "code-status-ok" if expect == "valid" else "code-status-err"

    msg = "Skipped validation"
    if do_validate:
        if schema is None:
            return False, "", "XSD schema not found. Pass --xsd <path> or --no-validate."
        is_valid, err = validate_xml(raw_xml, schema)
        if expect == "valid" and not is_valid:
            return False, "", f"Expected VALID XML for [{title}], but failed: {err}"
        if expect == "invalid" and is_valid:
            return False, "", f"Expected INVALID XML for [{title}], but it PASSED XSD validation."
        msg = "XSD validation PASSED" if is_valid else f"Confirmed INVALID as expected -> {err}"

    highlighted = highlight_xml(raw_xml)
    html_block = render_codeblock(
        highlighted,
        title=title,
        status_class=status_class,
        badge_text=badge_override or default_badge,
        bare=bare,
    )
    return True, html_block, msg


def load_schema(xsd_path: Path | None) -> tuple[etree.XMLSchema | None, str]:
    if xsd_path is None:
        return None, ""
    if not xsd_path.is_file():
        raise FileNotFoundError(f"XSD file not found: {xsd_path}")
    return etree.XMLSchema(etree.parse(str(xsd_path))), xsd_path.name


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate raw XML against XSD and emit highlighted HTML <div class='code-block'>."
    )
    parser.add_argument("input_file", nargs="?", type=Path, help="Input XML file path.")
    parser.add_argument("--stdin", action="store_true", help="Read raw XML from standard input.")
    parser.add_argument("--batch", type=Path, default=None, help="JSON manifest for batch conversion.")
    parser.add_argument("--xsd", type=Path, default=None, help="Path to root XSD file.")
    parser.add_argument("--expect", choices=["valid", "invalid"], default="valid")
    parser.add_argument("--no-validate", action="store_true", help="Skip XSD validation.")
    parser.add_argument("--title", default="XML Example", help="Header title for code-block.")
    parser.add_argument("--badge", default=None, help="Custom badge text.")
    parser.add_argument("--bare", action="store_true", help="Output only <pre><code>...</code></pre>.")
    parser.add_argument("-o", "--output", type=Path, default=None, help="Write HTML to file.")

    args = parser.parse_args(argv)

    xsd_path = args.xsd.resolve() if args.xsd else default_xsd_path()
    schema: etree.XMLSchema | None = None
    xsd_name = xsd_path.name if xsd_path else ""

    if args.batch:
        manifest = json.loads(args.batch.read_text(encoding="utf-8"))
        needs_schema = any(item.get("validate", True) for item in manifest)
        if needs_schema and not args.no_validate:
            schema, xsd_name = load_schema(xsd_path)
        rendered_blocks: list[str] = []
        had_err = False
        for idx, item in enumerate(manifest, 1):
            raw = (
                Path(item["path"]).read_text(encoding="utf-8")
                if "path" in item
                else item["xml"]
            )
            ok, block, note = process_one(
                raw,
                title=item.get("title", f"Snippet {idx}"),
                expect=item.get("expect", "valid"),
                do_validate=(not args.no_validate) and item.get("validate", True),
                schema=schema,
                xsd_name=xsd_name,
                badge_override=item.get("badge"),
                bare=item.get("bare", args.bare),
            )
            print(f"[{'OK' if ok else 'ERR'}] {item.get('title', f'Snippet {idx}')}: {note}", file=sys.stderr)
            if not ok:
                had_err = True
                continue
            if item.get("output"):
                out_p = Path(item["output"])
                out_p.parent.mkdir(parents=True, exist_ok=True)
                out_p.write_text(block + "\n", encoding="utf-8")
            else:
                rendered_blocks.append(block)
        if rendered_blocks:
            joined = "\n\n".join(rendered_blocks) + "\n"
            if args.output:
                args.output.write_text(joined, encoding="utf-8")
            else:
                sys.stdout.write(joined)
        return 1 if had_err else 0

    if not args.stdin and not args.input_file:
        parser.error("Provide an input_file, --stdin, or --batch.")

    raw_xml = sys.stdin.read() if args.stdin else args.input_file.read_text(encoding="utf-8")
    if not args.no_validate:
        schema, xsd_name = load_schema(xsd_path)

    ok, html_block, note = process_one(
        raw_xml,
        title=args.title,
        expect=args.expect,
        do_validate=not args.no_validate,
        schema=schema,
        xsd_name=xsd_name,
        badge_override=args.badge,
        bare=args.bare,
    )
    print(f"[{'OK' if ok else 'ERR'}] {note}", file=sys.stderr)
    if not ok:
        return 1

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(html_block + "\n", encoding="utf-8")
    else:
        sys.stdout.write(html_block + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
