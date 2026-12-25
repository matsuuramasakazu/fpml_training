---
name: course-lesson-ops
description: >-
  Manage HTML course lesson lifecycle operations: inspect curriculum progress and next-lesson metadata, scaffold a new lesson HTML file with compliant navigation/footer/disclaimer boilerplate, and idempotently publish links across the previous lesson, lessons/index.html, and reference/*.html. Use at the start of a new lesson session to bootstrap context and scaffold the HTML, and at the end of a lesson session to update all cross-page links consistently.
---

# Course Lesson Operations

Automates repetitive cross-file scaffolding and publishing tasks for HTML course workspaces structured with `CURRICULUM.md`, `lessons/00xx-*.html`, `lessons/index.html`, and `reference/*.html`.

## Script

- [lesson_ops.py](./scripts/lesson_ops.py)

Run with the workspace Python environment (`.venv/Scripts/python.exe` on Windows, or `python3`).

## Commands

### 1. Check Progress and Next-Lesson Brief (`status`)

Run at the start of a new conversation to see all published/planned lessons plus the full `CURRICULUM.md` brief (module, title, goals, target XSDs, official samples, practical topics, references) for the next unpublished lesson without reading multiple files:

```powershell
.venv/Scripts/python.exe .agents/skills/course-lesson-ops/scripts/lesson_ops.py status
```

Options:
- `--lesson L10`: Show the detailed brief for a specific lesson ID instead of auto-detecting the next unpublished lesson.
- `--format md|json`: Output format (default: `md`).

### 2. Scaffold a New Lesson HTML (`init`)

Generate a compliant starter `lessons/00XX-<slug>.html` pre-filled with `<nav class="site-nav">` (previous lesson + current lesson + 3 references), module/time badges, objectives placeholder, quiz toolbar, `source-box`, `followup-box`, `<footer class="lesson-footer">` with the exact required disclaimer, and `../assets/quiz.js`:

```powershell
.venv/Scripts/python.exe .agents/skills/course-lesson-ops/scripts/lesson_ops.py init L10 --slug novation-expression --short-title "ノベーションの表現" --dry-run
```

Remove `--dry-run` to write the file. Existing files are never overwritten unless `--force` is passed.

### 3. Publish Cross-Page Navigation & Index Links (`publish`)

Idempotently update all mechanical links when a lesson is ready:
1. Previous lesson (`lessons/00(N-1)-*.html`): adds/updates the next-lesson link in `<nav class="site-nav">` (strictly adjacent prev/next only) and updates the footer pager `次へ:` link.
2. `lessons/index.html`: switches the lesson row from `lesson-muted` / `tag-planned` to a published link (`lesson-list-title` / `tag-yes`).
3. `reference/*.html` (`glossary.html`, `lifecycle-matrix.html`, `fx-xml-patterns.html`): updates header `最新: Lxx` and footer return links to the newly published lesson (and optionally `最終更新: Lxx` badges with `--update-badge`).

```powershell
.venv/Scripts/python.exe .agents/skills/course-lesson-ops/scripts/lesson_ops.py publish L10 --short-title "ノベーションの表現" --dry-run
```

Remove `--dry-run` to apply edits.

## Recommended Session Workflow

1. **Start**: Run `lesson_ops.py status` to get the full brief for the next lesson in one turn.
2. **Scaffold**: Run `lesson_ops.py init Lxx --slug <dash-case-slug> --short-title "<short>"`.
3. **Author**: Fill in the lesson content, diagrams, verified XML code blocks (via `xml-to-html-codeblock`), quizzes, and reference content sections.
4. **Publish**: Run `lesson_ops.py publish Lxx --short-title "<short>" --update-badge`.
5. **Verify**: Run `.venv/Scripts/python.exe scripts/verify_lessons.py` to confirm all XMLs, links, anchors, quizzes, and repository rules pass.
