"""Lifecycle operations for HTML course lessons: status, init (scaffold), and publish (cross-link).

Works with repositories containing CURRICULUM.md, lessons/00xx-*.html,
lessons/index.html, and reference/*.html.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

DISCLAIMER_TEXT = (
    "本ドキュメントは個人の学習・研究目的でAIエージェント（Google Gemini）を用いて生成された"
    "私的な資料であり、「現状有姿（AS IS）」で提供されます。作成者は記載内容の正確性・完全性・"
    "最新性を保証せず、金融取引・法務・投資等の専門的助言を提供するものではありません。"
    "本情報の利用により生じたいかなる損害についても、作成者は一切の責任を負いません。"
)


@dataclass
class CurriculumLesson:
    id: str  # e.g. "L10"
    num: int  # e.g. 10
    module: str
    title: str
    goal: str
    targets: str
    samples: str
    practice: str
    references: str
    file: str | None = None  # relative filename in lessons/, e.g. "0009-....html"


def normalize_lesson_id(raw: str) -> tuple[str, int]:
    m = re.match(r"^[Ll]?(\d+)$", raw.strip())
    if not m:
        raise ValueError(f"Invalid lesson ID: {raw!r} (expected e.g. L10 or 10)")
    num = int(m.group(1))
    return f"L{num:02d}", num


def parse_curriculum(curriculum_path: Path, lessons_dir: Path) -> list[CurriculumLesson]:
    text = curriculum_path.read_text(encoding="utf-8")
    current_module = ""
    lessons: list[CurriculumLesson] = []

    existing_by_num: dict[int, str] = {}
    if lessons_dir.is_dir():
        for p in sorted(lessons_dir.glob("*.html")):
            m = re.match(r"^(\d{4})-.+\.html$", p.name)
            if m:
                existing_by_num[int(m.group(1))] = p.name

    for line in text.splitlines():
        mod_m = re.match(r"^##\s+(Module\s+\d+:.+)$", line.strip())
        if mod_m:
            current_module = mod_m.group(1).strip()
            continue

        row_m = re.match(r"^\|\s*\*\*L(\d+)\*\*\s*\|(.+)\|\s*$", line.strip())
        if not row_m:
            continue
        num = int(row_m.group(1))
        cols = [c.strip() for c in row_m.group(2).split("|")]
        while len(cols) < 6:
            cols.append("")
        lessons.append(
            CurriculumLesson(
                id=f"L{num:02d}",
                num=num,
                module=current_module,
                title=cols[0],
                goal=cols[1],
                targets=cols[2],
                samples=cols[3],
                practice=cols[4],
                references=cols[5],
                file=existing_by_num.get(num),
            )
        )

    lessons.sort(key=lambda x: x.num)
    return lessons


def find_lesson(lessons: list[CurriculumLesson], lesson_id: str) -> CurriculumLesson:
    norm_id, _ = normalize_lesson_id(lesson_id)
    for item in lessons:
        if item.id == norm_id:
            return item
    raise KeyError(f"Lesson {norm_id} not found in CURRICULUM.md")


def cmd_status(lessons: list[CurriculumLesson], focus_id: str | None, fmt: str) -> int:
    published = [l for l in lessons if l.file]
    planned = [l for l in lessons if not l.file]
    target = find_lesson(lessons, focus_id) if focus_id else (planned[0] if planned else lessons[-1])
    prev_lesson = next((l for l in lessons if l.num == target.num - 1), None)

    if fmt == "json":
        payload = {
            "publishedCount": len(published),
            "totalCount": len(lessons),
            "focusLesson": asdict(target),
            "previousLesson": asdict(prev_lesson) if prev_lesson else None,
            "lessons": [asdict(l) for l in lessons],
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print(f"# Curriculum Status ({len(published)} / {len(lessons)} published)\n")
    for l in lessons:
        mark = f"[PUBLISHED] `{l.file}`" if l.file else "[PLANNED]"
        print(f"- **{l.id}** {mark} — {l.title}")

    print(f"\n## Target Lesson Brief: {target.id} — {target.title}")
    print(f"- **Module**: {target.module}")
    print(f"- **File**: `{target.file or f'{target.num:04d}-<slug>.html (not created yet)'}`")
    if prev_lesson:
        print(f"- **Previous**: {prev_lesson.id} (`{prev_lesson.file or 'not created'}` — {prev_lesson.title})")
    print(f"- **Goal**: {target.goal}")
    print(f"- **Target Elements / XSD**: {target.targets}")
    print(f"- **Official Sample XMLs**: {target.samples}")
    print(f"- **Front Booking Practice**: {target.practice}")
    print(f"- **References to Update**: {target.references}")
    return 0


def build_skeleton_html(
    lesson: CurriculumLesson,
    prev_lesson: CurriculumLesson | None,
    next_lesson: CurriculumLesson | None,
    filename: str,
    short_title: str,
    time_estimate: str,
) -> str:
    prev_nav = (
        f'        <a href="{prev_lesson.file}">{prev_lesson.id}</a>\n'
        if prev_lesson and prev_lesson.file
        else ""
    )
    prev_pager = (
        f'        <a href="{prev_lesson.file}">&larr; 前へ: {prev_lesson.id} {html.escape(prev_lesson.title)}</a>'
        if prev_lesson and prev_lesson.file
        else '        <a href="index.html">&larr; レッスン一覧へ戻る</a>'
    )
    next_pager = (
        f'        <span>次へ: {next_lesson.id} {html.escape(next_lesson.title)}（準備予定）</span>'
        if next_lesson
        else '        <a href="index.html">レッスン一覧へ戻る &rarr;</a>'
    )
    next_followup = (
        f"準備ができたら {next_lesson.id}（{html.escape(next_lesson.title)}）へ進みます。"
        if next_lesson
        else "全コアレッスンの振り返りや追加トピックについて質問してください。"
    )
    review_note = (
        f"（全 5 問：うち Q1 は {prev_lesson.id} 復習）" if prev_lesson else "（全 4 問）"
    )
    module_badge = re.sub(r"（L\d+(?:〜L\d+)?）\s*$", "", lesson.module).strip()
    quiz_prefix = lesson.id.lower()

    return f"""<!DOCTYPE html>
<html lang="ja">

<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Lesson {lesson.num:02d}: {html.escape(lesson.title)} | FpML 5.12 × FX Booking</title>
  <link rel="stylesheet" href="../assets/lesson.css">
</head>

<body>
  <nav class="site-nav" aria-label="サイトナビゲーション">
    <div class="site-nav-inner">
      <div class="site-brand">FpML 5.12 × FX Booking 学習ワークスペース</div>
      <div class="site-nav-links">
        <a href="index.html">レッスン一覧</a>
{prev_nav}        <a href="{filename}" class="active">{lesson.id} {html.escape(short_title)}</a>
        <a href="../reference/glossary.html">用語・XSD グロッサリ</a>
        <a href="../reference/lifecycle-matrix.html">ライフサイクル対応マトリクス</a>
        <a href="../reference/fx-xml-patterns.html">FX XML テンプレート集</a>
      </div>
    </div>
  </nav>

  <main class="page-container">
    <header class="lesson-header">
      <div class="lesson-meta">
        <span class="badge badge-module">{html.escape(module_badge)}</span>
        <span class="badge badge-time">目安時間: {html.escape(time_estimate)}</span>
      </div>
      <h1>Lesson {lesson.num:02d}: {html.escape(lesson.title)}</h1>
      <p class="lesson-subtitle">
        <!-- TODO: 1〜2 文で本レッスンの対象要素・実務設計ゴールを要約 -->
        {html.escape(lesson.goal)}
      </p>
    </header>

    <section class="objectives-box" aria-label="到達目標">
      <h2>このレッスンの到達目標</h2>
      <ul>
        <li><!-- TODO: 到達目標 1（XSD 構造・型定義） -->{html.escape(lesson.goal)}</li>
        <li><!-- TODO: 到達目標 2（XML 設計・必須要素と制約） --></li>
        <li><!-- TODO: 到達目標 3（フロント Booking 実務論点・検証境界） --></li>
      </ul>
    </section>

    <!--
      CURRICULUM.md メタ情報（執筆時参照・完成後に削除可）:
      - 対象要素 / XSD: {lesson.targets}
      - 公式サンプル XML: {lesson.samples}
      - 実務論点: {lesson.practice}
      - 並行更新リファレンス: {lesson.references}
    -->

    <section>
      <h2>1. 全体像と XSD 構造</h2>
      <p><!-- TODO: 解説本文および SVG 図解・比較表 --></p>
    </section>

    <section>
      <h2>2. 主要要素の詳細と完全 XML 例</h2>
      <p><!-- TODO: xml_to_codeblock.py で生成した XSD 検証済み XML コードブロックを配置 --></p>
    </section>

    <section>
      <h2>3. フロント Booking 実務論点と検証境界</h2>
      <p><!-- TODO: 実務マッピングメモおよび XSD vs 業務ルールの検証境界表 --></p>
    </section>

    <section aria-label="インタラクティブ演習">
      <h2>4. インタラクティブ演習{review_note}</h2>
      <div class="quiz-toolbar">
        <span id="quiz-score-text" class="quiz-score">進捗: 0 / 5 問回答済み（正解: 0 / 5）</span>
        <button type="button" id="quiz-reset-all" class="btn btn-secondary">全問リセット</button>
      </div>

      <!-- TODO: Q1 (復習 choice), Q2 (マッピング choice), Q3 (XML レビュー choice), Q4 (設計判断 choice), Q5 (builder) -->
      <article class="quiz-card" data-quiz-id="{quiz_prefix}-q1" data-quiz-type="choice">
        <div class="quiz-card-header">
          <span class="quiz-qnum">Q1</span>
          <span class="quiz-type-tag">復習問題</span>
        </div>
        <p class="quiz-prompt"><!-- TODO: 問題文 --></p>
        <div class="quiz-options">
          <button type="button" class="quiz-option" data-correct="true" data-explanation="TODO">
            <span class="quiz-option-label">A</span>
            <span><!-- TODO: 選択肢 A --></span>
          </button>
          <button type="button" class="quiz-option" data-correct="false" data-explanation="TODO">
            <span class="quiz-option-label">B</span>
            <span><!-- TODO: 選択肢 B --></span>
          </button>
        </div>
        <div class="quiz-feedback" aria-live="polite"></div>
      </article>
    </section>

    <section class="source-box" aria-label="推奨一次ソース">
      <h2>推奨一次ソース（確認先）</h2>
      <ul>
        <li><strong>ワークスペース XSD（一次根拠）</strong>: <!-- TODO: inspect_xsd.py の行番号を反映 --> {html.escape(lesson.targets)}</li>
        <li><strong>ワークスペース公式サンプル XML</strong>: {html.escape(lesson.samples)}</li>
        <li><strong>関連リファレンス</strong>:
          <a href="../reference/lifecycle-matrix.html">ライフサイクル対応マトリクス</a> /
          <a href="../reference/fx-xml-patterns.html">FX 最小有効 XML テンプレート集</a> /
          <a href="../reference/glossary.html">用語・XSD グロッサリ</a>
        </li>
      </ul>
    </section>

    <section class="followup-box" aria-label="質問の案内">
      <h2>疑問点があればエージェントに質問してください</h2>
      <p>
        <!-- TODO: 実務の深掘り質問例を 2〜3 件記載 -->
        疑問点があればそのままチャットで質問してください。{next_followup}
      </p>
    </section>

    <footer class="lesson-footer">
      <div class="lesson-pager">
{prev_pager}
{next_pager}
      </div>
      <div class="site-disclaimer">
        <p><strong>免責事項 (Disclaimer)</strong>: {DISCLAIMER_TEXT}</p>
      </div>
    </footer>
  </main>

  <script src="../assets/quiz.js"></script>
</body>

</html>
"""


def cmd_init(
    lessons: list[CurriculumLesson],
    lessons_dir: Path,
    lesson_id: str,
    slug: str,
    short_title: str | None,
    time_estimate: str,
    dry_run: bool,
    force: bool,
) -> int:
    lesson = find_lesson(lessons, lesson_id)
    if not re.match(r"^[a-z0-9]+(?:-[a-z0-9]+)*$", slug):
        print(f"ERROR: --slug must be lowercase dash-case (got {slug!r})", file=sys.stderr)
        return 2

    filename = f"{lesson.num:04d}-{slug}.html"
    target_path = lessons_dir / filename
    if target_path.exists() and not force:
        print(f"ERROR: {target_path} already exists (pass --force to overwrite).", file=sys.stderr)
        return 1

    prev_lesson = next((l for l in lessons if l.num == lesson.num - 1), None)
    next_lesson = next((l for l in lessons if l.num == lesson.num + 1), None)
    content = build_skeleton_html(
        lesson,
        prev_lesson,
        next_lesson,
        filename=filename,
        short_title=short_title or lesson.title,
        time_estimate=time_estimate,
    )

    if dry_run:
        print(f"[DRY-RUN] Would create {target_path.as_posix()} ({len(content)} chars)")
        return 0

    lessons_dir.mkdir(parents=True, exist_ok=True)
    target_path.write_text(content, encoding="utf-8")
    print(f"[CREATED] {target_path.as_posix()}")
    return 0


def update_file_text(path: Path, new_text: str, dry_run: bool, label: str) -> bool:
    old_text = path.read_text(encoding="utf-8")
    if new_text == old_text:
        print(f"[UNCHANGED] {path.as_posix()} ({label})")
        return False
    if dry_run:
        print(f"[DRY-RUN] Would update {path.as_posix()} ({label})")
        return True
    path.write_text(new_text, encoding="utf-8")
    print(f"[UPDATED] {path.as_posix()} ({label})")
    return True


def cmd_publish(
    lessons: list[CurriculumLesson],
    lessons_dir: Path,
    ref_dir: Path,
    lesson_id: str,
    short_title: str | None,
    update_badge: bool,
    dry_run: bool,
) -> int:
    lesson = find_lesson(lessons, lesson_id)
    if not lesson.file:
        print(f"ERROR: No HTML file found for {lesson.id} in {lessons_dir}", file=sys.stderr)
        return 1

    disp_short = short_title or lesson.title
    prev_lesson = next((l for l in lessons if l.num == lesson.num - 1), None)

    # 1. Update previous lesson's nav + footer pager
    if prev_lesson and prev_lesson.file:
        prev_path = lessons_dir / prev_lesson.file
        txt = prev_path.read_text(encoding="utf-8")

        # 1a. Insert or update next-lesson link right after active link in <nav class="site-nav">
        next_nav_tag = f'<a href="{lesson.file}">{lesson.id}</a>'
        existing_next_re = re.compile(rf'<a href="[^"]+">{re.escape(lesson.id)}</a>')
        if existing_next_re.search(txt):
            txt = existing_next_re.sub(next_nav_tag, txt, count=1)
        else:
            active_re = re.compile(
                rf'([ \t]*<a href="{re.escape(prev_lesson.file)}" class="active">.*?</a>\r?\n)'
            )
            m_act = active_re.search(txt)
            if m_act:
                indent_m = re.match(r"^([ \t]*)", m_act.group(1))
                indent = indent_m.group(1) if indent_m else "        "
                txt = (
                    txt[: m_act.end()]
                    + f"{indent}{next_nav_tag}\n"
                    + txt[m_act.end() :]
                )

        # 1b. Update footer pager "次へ: Lxx ..."
        next_pager_tag = (
            f'<a href="{lesson.file}">次へ: {lesson.id} {html.escape(lesson.title)} &rarr;</a>'
        )
        pager_re = re.compile(
            rf'(?:<span>次へ:\s*{re.escape(lesson.id)}[^<]*</span>|<a href="[^"]+">次へ:\s*{re.escape(lesson.id)}[^<]*</a>)'
        )
        txt = pager_re.sub(next_pager_tag, txt, count=1)
        update_file_text(prev_path, txt, dry_run, f"link to {lesson.id}")

    # 2. Update lessons/index.html
    index_path = lessons_dir / "index.html"
    if index_path.is_file():
        txt = index_path.read_text(encoding="utf-8")
        row_re = re.compile(
            rf'(<td><strong>{re.escape(lesson.id)}</strong></td>\s*)'
            rf'(<td class="(?:lesson-muted|lesson-list-title)">.*?</td>\s*)'
            rf'(<td>.*?</td>\s*)'
            rf'(<td><span class="tag-(?:planned|yes)">.*?</span></td>)',
            flags=re.S,
        )

        def repl_row(m: re.Match[str]) -> str:
            title_cell = (
                f'<td class="lesson-list-title"><a href="{lesson.file}">'
                f"{html.escape(lesson.title)}</a></td>"
            )
            ws_after_title = re.search(r"(\s*)$", m.group(2))
            ws = ws_after_title.group(1) if ws_after_title else "\n              "
            return (
                m.group(1)
                + title_cell
                + ws
                + m.group(3)
                + '<td><span class="tag-yes">公開済み</span></td>'
            )

        new_txt, count = row_re.subn(repl_row, txt, count=1)
        if count == 0:
            print(f"[WARN] Could not locate row for {lesson.id} in {index_path}", file=sys.stderr)
        else:
            update_file_text(index_path, new_txt, dry_run, f"publish {lesson.id}")

    # 3. Update reference/*.html header ("最新: Lxx"), footer return link, and optional badge
    if ref_dir.is_dir():
        for ref_path in sorted(ref_dir.glob("*.html")):
            txt = ref_path.read_text(encoding="utf-8")
            # Header latest link
            txt = re.sub(
                r'<a href="\.\./lessons/[^"]+">最新:\s*L\d+</a>',
                f'<a href="../lessons/{lesson.file}">最新: {lesson.id}</a>',
                txt,
                count=1,
            )
            # Footer return link
            txt = re.sub(
                r'<a href="\.\./lessons/[^"]+">&larr;\s*L\d+[^<]*へ戻る</a>',
                f'<a href="../lessons/{lesson.file}">&larr; {lesson.id} {html.escape(disp_short)} へ戻る</a>',
                txt,
                count=1,
            )
            # Optional badge update ("最終更新: Lxx 時点...")
            if update_badge:
                txt = re.sub(
                    r'(<span class="badge badge-time">最終更新:\s*)L\d+(\s*時点)',
                    rf"\g<1>{lesson.id}\g<2>",
                    txt,
                    count=1,
                )
            update_file_text(ref_path, txt, dry_run, f"latest={lesson.id}")

    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="HTML course lesson scaffold & publish helper.")
    parser.add_argument("--curriculum", type=Path, default=Path("CURRICULUM.md"))
    parser.add_argument("--lessons-dir", type=Path, default=Path("lessons"))
    parser.add_argument("--ref-dir", type=Path, default=Path("reference"))

    sub = parser.add_subparsers(dest="cmd", required=True)

    p_st = sub.add_parser("status", help="Show curriculum progress and next-lesson brief.")
    p_st.add_argument("--lesson", default=None, help="Specific lesson ID (e.g. L10).")
    p_st.add_argument("--format", choices=["md", "json"], default="md")

    p_init = sub.add_parser("init", help="Scaffold a new lesson HTML from CURRICULUM.md.")
    p_init.add_argument("lesson_id", help="Lesson ID (e.g. L10).")
    p_init.add_argument("--slug", required=True, help="Lowercase dash-case filename slug.")
    p_init.add_argument("--short-title", default=None, help="Short nav label.")
    p_init.add_argument("--time", default="20〜25分", help="Estimated study time badge.")
    p_init.add_argument("--dry-run", action="store_true")
    p_init.add_argument("--force", action="store_true")

    p_pub = sub.add_parser("publish", help="Update prev lesson, index.html, and reference/*.html links.")
    p_pub.add_argument("lesson_id", help="Lesson ID (e.g. L10).")
    p_pub.add_argument("--short-title", default=None, help="Short label for reference return links.")
    p_pub.add_argument("--update-badge", action="store_true", help="Also bump '最終更新: Lxx 時点' badge.")
    p_pub.add_argument("--dry-run", action="store_true")

    args = parser.parse_args(argv)
    lessons = parse_curriculum(args.curriculum.resolve(), args.lessons_dir.resolve())

    if args.cmd == "status":
        return cmd_status(lessons, args.lesson, args.format)
    if args.cmd == "init":
        return cmd_init(
            lessons,
            args.lessons_dir.resolve(),
            args.lesson_id,
            args.slug,
            args.short_title,
            args.time,
            args.dry_run,
            args.force,
        )
    if args.cmd == "publish":
        return cmd_publish(
            lessons,
            args.lessons_dir.resolve(),
            args.ref_dir.resolve(),
            args.lesson_id,
            args.short_title,
            args.update_badge,
            args.dry_run,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
