# Learning Notes & Preferences

`/grill-me` でのカリキュラム検討を通じて確定した、学習者の前提知識・教材設計方針・運用ルールを記録する。`/teach` 実行時は本書と `MISSION.md`・`CURRICULUM.md` を参照すること。

## 学習者の前提（Zone of Proximal Development の起点）
- **FX デリバティブ業務・商品知識**: 銀行フロントオフィスの実務知識あり（Spot / Forward / NDF / FX Swap / Vanilla Option / Barrier・Digital 等の商品性や、約定・変更・解約・権利行使などの業務用語は基礎解説を省く）。
- **XML / FpML 知識**: XML の基本構文は理解しているが、FpML 5.12 Confirmation View のスキーマ構成（`fpml-fx`、`fpml-business-events`、`fpml-confirmation-processes` 等の関係、メッセージヘッダとイベント構造の使い分け）は体系的に初めて学ぶ。

## レッスン設計方針
- **全体構成**: `CURRICULUM.md` の 5 モジュール・全 15 レッスン（1 回 15〜25 分）に沿って進める。
- **実務ギャップの扱い**: 社内 Booking 固有の概念（Trading Book / Desk / Trader / Sales、Sales Margin、内部取引・B2B、Correction vs Amendment vs Cancel & Rebook、XSD 検証 vs Schematron・ISDA 業務ルールの境界など）は、各レッスンの関連箇所に実務マッピングメモとして織り込み、L15（Module 5）で設計パターンとして総括する。
- **汎用ポストトレードサンプルの扱い**: ワークスペースの `business-processes/` で FX 専用サンプルが存在しないイベント（Amendment、Partial / Full Termination、Novation、Allocation、Reset 等）については、公式の CDS / IRS / Equity サンプルと XSD 定義を一次根拠として明示したうえで、FX 商品に適用した XSD 検証済み XML 例を教材内に併記する。

## インタラクティブ演習と品質管理
- **ブラウザ完結型**: 学習者がローカルで XML 編集やコマンド実行を行わず、HTML レッスン内の対話演習だけで完結する設計にする。
- **演習バリエーション（毎回 3〜5 問）**:
  1. 業務シナリオ・イベントから適切な FpML メッセージ／イベント要素を選定するマッピング判断問題
  2. XML スニペットの誤り（XSD 構造違反・要素順違反・ISDA 業務ルール違反）を見抜くレビュー問題
  3. 必須要素や属性値を組み立てる穴埋め・構成問題
- **復習の組み込み（Spaced Retrieval）**: L02 以降の各レッスンに、過去のレッスン内容から 1 問の振り返り問題を混ぜる。
- **教材 XML の事前検証**: レッスンおよびリファレンスに掲載する「正しい XML 例」は、生成時に `.venv/Scripts/python.exe scripts/verify_lessons.py` を実行して `confirmation-5-12_xml/confirmation/fpml-main-5-12.xsd` 準拠・リンク整合・規約遵守を一括検証する。
- **クイズ設計規約**: `teach` スキルに従い、各選択肢の語数・文字数を極力揃え、正解の位置を偏らせない。

## リファレンス整備計画（`./reference/*.html`）
レッスンの進行に合わせて、以下の 3 つのリファレンスを順次作成・更新する。
1. `reference/glossary.html` — FX / ISDA 業務語 ↔ FpML 要素・型・XSD 行番号の用語・識別子グロッサリ
2. `reference/lifecycle-matrix.html` — FX ライフサイクルイベント × FpML ルートメッセージ・イベント型・代表サンプル XML・訂正取消パターンの対応マトリクス
3. `reference/fx-xml-patterns.html` — 主要 FX プロダクトおよび主要ライフサイクルイベントの最小有効 XML テンプレート集（XSD 検証済み）

## 表記・一次ソース・コミュニティ案内
- **言語・表記**: 本文は日本語で記述し、FpML の要素名・型名・属性名および ISDA 標準用語は英語原語を併記する。また、XSD 上の `minOccurs="0"`（Optional）を指す場合は、ワイルドカード型（`xsd:any`）や一般語の「どれを選んでもよい（Any）」と混同しないよう「任意」ではなく「**省略可能（`minOccurs="0"`）**」または「**省略可**」と表記する。さらに、旧バージョン（FpML 4.x 等）との比較や過去からの改訂経緯は書かず、ストレートに FpML 5.12 の現行仕様を解説する。
- **図表・列挙の記号と配色**: 要素や属性を並べて列挙する際（`xsd:sequence` の並びを含む）は、方向性・データ遷移を主張する場面でない限り矢印（`→` / `&rarr;`）を使わず、読点（`、`）・カンマ・スラッシュ（`/`）や縦並びで記述する。また、1 つの図の中で無関係な概念に同じ配色・枠表現を使い回さない。
- **一次ソース**: 各レッスンの推奨一次ソースは、ワークスペース内の公式 XSD（ファイル名＋行番号）と公式サンプル XML を優先し、必要に応じて FpML 5.12 公式仕様（fpml.org）や ISDA 定義を補足する。
- **コミュニティ案内**: 毎回のレッスンで外部コミュニティ参加を促す必要はない。仕様解釈や実務慣行の参照先が必要な箇所（Module 5 や `RESOURCES.md` 等）でのみ FpML Working Group 等の公式窓口を簡潔に紹介する。
- **リポジトリ規約の遵守**: すべての HTML 生成物では `.agents/rules/` の規約（免責事項フッター、数式の HTML / ネイティブ MathML 記法、誇張表現の禁止）を遵守する。また、共通 CSS・クイズ用 JS 等の再利用コンポーネントは `./assets/` に集約して使い回す。
- **ヘッダナビゲーション構成**: 各レッスンページ（`lessons/00xx-*.html`）の `<nav class="site-nav">` 内では、他レッスンへのリンクはひとつ前とひとつ後のみを掲載する（`レッスン一覧`・現在レッスン・リファレンス 3 資料へのリンクは維持。新規レッスン追加時はひとつ前のレッスンのヘッダへ次レッスンリンクを追記する）。また `lessons/index.html` は本文内に全ページへのリンクがあるため、ヘッダ部分の他ページリンクは置かない。
