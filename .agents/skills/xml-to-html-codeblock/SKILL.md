---
name: xml-to-html-codeblock
description: >-
  Validate raw XML against an XSD schema (both expected-valid examples and expected-invalid review snippets) and convert it into syntax-highlighted HTML <div class="code-block"> markup using xml-tag, xml-attr, xml-val, and xml-comment spans. Use when embedding XML examples into HTML lessons or reference pages to avoid hand-escaping tags and to guarantee XSD validity upfront.
---

# XML to HTML Codeblock Converter

Converts raw XML into escaped, syntax-highlighted HTML `<div class="code-block">` snippets while verifying XSD validity (or intentional invalidity for review quizzes) in one deterministic step.

## Script

- [xml_to_codeblock.py](./scripts/xml_to_codeblock.py)

Run with the workspace Python environment (`.venv/Scripts/python.exe` on Windows, or `python3` with `lxml` installed).

## Commands

### 1. Convert a Raw XML File (Validate + Highlight)

```powershell
.venv/Scripts/python.exe .agents/skills/xml-to-html-codeblock/scripts/xml_to_codeblock.py path/to/sample.xml --title "完全 XML 例 1: FX Novation"
```

### 2. Convert from Standard Input (PowerShell Here-String)

```powershell
@'
<?xml version="1.0" encoding="utf-8"?>
<executionAdvice xmlns="http://www.fpml.org/FpML-5/confirmation" fpmlVersion="5-12">
  ...
</executionAdvice>
'@ | .venv/Scripts/python.exe .agents/skills/xml-to-html-codeblock/scripts/xml_to_codeblock.py --stdin --title "完全 XML 例 1" -o snippet.html
```

### 3. Verify an Intentionally Invalid Quiz Snippet (`--expect invalid`)

Ensures the snippet actually fails XSD validation, prints the exact XSD error to stderr so the quiz explanation matches reality, and emits a `code-status-err` header badge:

```powershell
.venv/Scripts/python.exe .agents/skills/xml-to-html-codeblock/scripts/xml_to_codeblock.py invalid_snippet.xml --expect invalid --title "レビュー対象スニペット"
```

### 4. Batch Convert Multiple Snippets

Pass a JSON list of objects (`{"path" | "xml", "title", "expect"?, "validate"?, "badge"?, "output"?}`):

```powershell
.venv/Scripts/python.exe .agents/skills/xml-to-html-codeblock/scripts/xml_to_codeblock.py --batch snippets.json
```

## Key Options

- `--xsd <path>`: XSD file path (defaults to `confirmation-5-12_xml/confirmation/fpml-main-5-12.xsd` if present).
- `--expect valid|invalid`: Validation expectation (default: `valid`).
- `--no-validate`: Skip XSD validation (for partial excerpts without root/header).
- `--title <text>`: Header title inside `<div class="code-header">`.
- `--badge <text>`: Custom status badge text (defaults to `XSD Valid (<xsd_filename>)` or `XSD Invalid`).
- `--bare`: Output only `<pre><code>...</code></pre>` without `<div class="code-block">` wrapper.
- `-o, --output <path>`: Write HTML output to a file instead of stdout.

## Recommended Workflow

1. Author clean, readable raw XML (never hand-write `<span class="xml-tag">` markup).
2. Run `xml_to_codeblock.py` to validate against the XSD and generate the highlighted HTML snippet.
3. For "find the XSD error" review quizzes, run with `--expect invalid` to confirm the exact XSD error matches the intended distractor/explanation.
4. Embed the generated HTML block directly into the lesson or reference file.
