---
name: xsd-inspector
description: >-
  Inspect XML Schema (XSD) complexTypes, simpleTypes, model groups, and elements with exact file names, line numbers, flattened inheritance sequences, deprecation metadata, container root-message lookup, and sample XML discovery. Use whenever analyzing XSD definitions, checking element ordering or cardinality, verifying which root messages allow an event/element, or locating official sample XMLs instead of reading large XSD files manually.
---

# XSD Inspector

Deterministically extracts XSD structure, exact source line numbers, inheritance chains, root-message containers, and matching sample XMLs in a single command to minimize manual file reads and token usage.

## Script

- [inspect_xsd.py](./scripts/inspect_xsd.py)

Run with the workspace Python environment (`.venv/Scripts/python.exe` on Windows, or `python3` with `lxml` installed).

## Commands

### 1. Inspect XSD Types, Groups, and Elements

Extract exact `filename:line`, `documentation`, `deprecated` reason, flattened inheritance hierarchy (`extension`/`restriction`), child element order (`sequence`/`choice`), cardinality, attributes, and enum values:

```powershell
.venv/Scripts/python.exe .agents/skills/xsd-inspector/scripts/inspect_xsd.py inspect TradeAmendmentContent TradeNotionalChange TradeLegSizeChange PostTradeEventsBase.model
```

Options:
- `--xsd-dir <dir>`: Directory containing `.xsd` files (defaults to `confirmation-5-12_xml/confirmation` if present, else searches workspace).
- `--no-expand-groups`: Show `xsd:group ref` without expanding its children inline.
- `--format md|json`: Output format (default: `md`).

### 2. Find Root Messages / Containers That Reference a Symbol

Check which top-level root messages (e.g., `requestConfirmation`, `executionNotification`, `executionAdvice`) or parent types directly or transitively contain an element, type, or group:

```powershell
.venv/Scripts/python.exe .agents/skills/xsd-inspector/scripts/inspect_xsd.py containers amendment termination withdrawal optionEvent
```

Options:
- `--roots-only`: Only list top-level global elements (default shows both direct parents and reachable root elements).
- `--format md|json`: Output format (default: `md`).

### 3. Discover Matching Official Sample XMLs

Find official sample XML files containing specific element names, attributes, or filename keywords (excludes `invalid-testcases/` unless `--include-invalid` is passed):

```powershell
.venv/Scripts/python.exe .agents/skills/xsd-inspector/scripts/inspect_xsd.py samples novation --limit 15
```

Options:
- `--samples-dir <dir>`: Base directory to scan (default: `confirmation-5-12_xml/confirmation`).
- `--element`: Match only XML element local names (`<keyword ...>`), not filenames or arbitrary text.
- `--include-invalid`: Include `validation/invalid-testcases/`.
- `--limit <N>`: Max results per query (default: `20`).

## Recommended Workflow

1. Run `inspect` with all target types/groups/elements for the task in a **single batched command**.
2. Run `containers` whenever you need to verify which root messages can carry an event or element.
3. Run `samples` to locate primary-source XML examples before reading only the top 1–3 relevant files.
4. Cite the exact `filename:line` returned by the tool in lessons, references, and explanations.
