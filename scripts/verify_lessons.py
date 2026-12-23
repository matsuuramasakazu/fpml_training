"""Verify lessons/*.html and reference/*.html against workspace XSD and repository rules.

Checks:
  1. Complete XML code blocks marked `code-status-ok` validate against fpml-main-5-12.xsd.
  2. All internal relative <a href="..."> links and #anchor targets exist.
  3. Required disclaimer text is present inside <footer class="lesson-footer">.
  4. No raw LaTeX / external math libraries (MathJax/KaTeX) or prohibited exaggerated wording
     in visible prose or quiz explanations (HTML tags and SVG attributes excluded).
  5. Quiz cards (choice / builder) are structurally valid.

Usage:
  .venv/Scripts/python.exe scripts/verify_lessons.py
  .venv/Scripts/python.exe scripts/verify_lessons.py lessons/0003-references-dates-and-settlement.html
"""

from __future__ import annotations

import glob
import html
import os
import re
import sys
from pathlib import Path
from lxml import etree

REPO_ROOT = Path(__file__).resolve().parent.parent
XSD_PATH = REPO_ROOT / "confirmation-5-12_xml" / "confirmation" / "fpml-main-5-12.xsd"

DISCLAIMER_NEEDLE = (
    "本ドキュメントは個人の学習・研究目的でAIエージェント（Google Gemini）を用いて生成された"
    "私的な資料であり、「現状有姿（AS IS）」で提供されます。作成者は記載内容の正確性・完全性・"
    "最新性を保証せず、金融取引・法務・投資等の専門的助言を提供するものではありません。"
    "本情報の利用により生じたいかなる損害についても、作成者は一切の責任を負いません。"
)

PROHIBITED_WORDING = [
    "完全習得",
    "完全解明",
    "徹底解剖",
    "最重要",
    "決定版",
    "劇的に",
    "100%",
    "完全に同一",
    "完全に独立",
    "完全に食い違う",
    "絶対に",
    "ファースト",
    "ドリブン",
    "！",
]

PROHIBITED_MATH_TOKENS = [
    "MathJax",
    "KaTeX",
    "\\frac",
    "\\text",
    "\\times",
]


def extract_prose_text(raw_html: str) -> str:
    """Extract visible prose text plus quiz explanation text, excluding tags, scripts, styles, and SVG attributes."""
    # Capture data-explanation* attribute values before stripping tags
    explanations = re.findall(r'data-explanation(?:-(?:correct|incorrect))?="([^"]*)"', raw_html)
    expl_text = " ".join(html.unescape(e) for e in explanations)

    cleaned = re.sub(r"<script\b.*?</script>", " ", raw_html, flags=re.S | re.I)
    cleaned = re.sub(r"<style\b.*?</style>", " ", cleaned, flags=re.S | re.I)
    cleaned = re.sub(r"<pre\b.*?</pre>", " ", cleaned, flags=re.S | re.I)
    # Strip all HTML/SVG tags (keeps inner text of SVG <text> and prose, drops attributes like width="100%")
    visible = html.unescape(re.sub(r"<[^>]+>", " ", cleaned))
    return visible + "\n" + re.sub(r"<[^>]+>", " ", expl_text)


def verify_file(file_path: Path, schema: etree.XMLSchema) -> list[str]:
    errors: list[str] = []
    rel = file_path.relative_to(REPO_ROOT).as_posix()
    raw_html = file_path.read_text(encoding="utf-8")

    # 1. XSD validation of complete XML code blocks marked code-status-ok
    code_blocks = re.findall(
        r'<div class="code-block">.*?<div class="code-header">\s*<span>(.*?)</span>\s*'
        r'<span class="([^"]+)">.*?</span>\s*</div>\s*<pre><code>(.*?)</code></pre>',
        raw_html,
        flags=re.S,
    )
    valid_xml_count = 0
    skipped_abbrev = 0
    for title, status_cls, code_inner in code_blocks:
        raw_xml = html.unescape(re.sub(r"<[^>]+>", "", code_inner)).strip()
        if status_cls == "code-status-ok" and raw_xml.startswith("<?xml"):
            if re.search(r"(<!--[^>]*(?:省略|詳細は)[^>]*-->|\.\.\.)", raw_xml):
                skipped_abbrev += 1
                continue
            valid_xml_count += 1
            try:
                doc = etree.fromstring(raw_xml.encode("utf-8"))
                if not schema.validate(doc):
                    first_err = next(iter(schema.error_log), None)
                    msg = f"line {first_err.line}: {first_err.message}" if first_err else "unknown XSD error"
                    errors.append(f"{rel}: XSD validation failed for [{title}] -> {msg}")
            except etree.XMLSyntaxError as exc:
                errors.append(f"{rel}: XML syntax error in [{title}] -> {exc}")

    # 2. Internal relative links & anchor targets
    base_dir = file_path.parent
    for href in re.findall(r'<a\s[^>]*href="([^"]+)"', raw_html):
        if href.startswith(("http://", "https://", "mailto:")):
            continue
        if href.startswith("#"):
            target_path = file_path
            anchor = href[1:]
        else:
            parts = href.split("#", 1)
            target_path = (base_dir / parts[0]).resolve()
            anchor = parts[1] if len(parts) > 1 else None
        if not target_path.exists():
            errors.append(f"{rel}: Broken link href=\"{href}\" -> {target_path}")
        elif anchor:
            target_txt = target_path.read_text(encoding="utf-8")
            if f'id="{anchor}"' not in target_txt:
                errors.append(f"{rel}: Missing anchor #{anchor} in {target_path.name}")

    # 3. Disclaimer inside <footer class="lesson-footer">
    footer_match = re.search(r'<footer class="lesson-footer">.*?</footer>', raw_html, flags=re.S)
    if not footer_match or DISCLAIMER_NEEDLE not in footer_match.group(0):
        errors.append(f"{rel}: Missing exact disclaimer inside <footer class=\"lesson-footer\">")

    # 4. Math notation & exaggerated wording checks
    for token in PROHIBITED_MATH_TOKENS:
        if token in raw_html:
            errors.append(f"{rel}: Prohibited math/LaTeX token found: {token!r}")

    prose = extract_prose_text(raw_html)
    if re.search(r"\$[^$\n]{1,40}\$", prose):
        errors.append(f"{rel}: Possible raw LaTeX $...$ found in prose")

    for word in PROHIBITED_WORDING:
        if word in prose:
            errors.append(f"{rel}: Prohibited exaggerated wording found in prose: {word!r}")

    # 5. Quiz card integrity
    cards = re.findall(r'<article class="quiz-card".*?</article>', raw_html, flags=re.S)
    for idx, card in enumerate(cards, 1):
        type_m = re.search(r'data-quiz-type="([^"]+)"', card)
        qtype = type_m.group(1) if type_m else "choice"
        if qtype == "choice":
            corrects = re.findall(r'data-correct="true"', card)
            if len(corrects) != 1:
                errors.append(f"{rel}: Quiz Q{idx} (choice) has {len(corrects)} correct options (expected 1)")
        elif qtype == "builder":
            selects = re.findall(r'<select[^>]*data-answer="([^"]+)"[^>]*>(.*?)</select>', card, flags=re.S)
            if not selects:
                errors.append(f"{rel}: Quiz Q{idx} (builder) has no <select data-answer=...> slots")
            for ans, opts_html in selects:
                vals = re.findall(r'value="([^"]*)"', opts_html)
                if ans not in vals:
                    errors.append(f"{rel}: Quiz Q{idx} (builder) data-answer={ans!r} not in options {vals}")

    status = "PASS" if not errors else "FAIL"
    extra = f", Abbreviated skipped: {skipped_abbrev}" if skipped_abbrev else ""
    print(f"[{status}] {rel} (XSD-checked XMLs: {valid_xml_count}{extra}, Quizzes: {len(cards)})")
    return errors


def main(argv: list[str]) -> int:
    if not XSD_PATH.exists():
        print(f"ERROR: XSD not found at {XSD_PATH}", file=sys.stderr)
        return 2

    schema = etree.XMLSchema(etree.parse(str(XSD_PATH)))

    if argv:
        targets = [Path(p).resolve() for p in argv]
    else:
        targets = sorted(
            [Path(p).resolve() for p in glob.glob(str(REPO_ROOT / "lessons" / "*.html"))]
            + [Path(p).resolve() for p in glob.glob(str(REPO_ROOT / "reference" / "*.html"))]
        )

    all_errors: list[str] = []
    for path in targets:
        all_errors.extend(verify_file(path, schema))

    if all_errors:
        print("\nVerification errors:")
        for err in all_errors:
            print(f"  - {err}")
        return 1

    print(f"\nAll {len(targets)} HTML files passed verification.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
