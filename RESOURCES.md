# FpML 5.12 Confirmation View × FX Booking Resources

本ワークスペースにおける一次ソースおよび公式リファレンスの一覧。すべてのレッスンとリファレンスは、ここに挙げた一次ソースに基づいて構成する。

## Knowledge

- **Workspace XSD Schemas**: `confirmation-5-12_xml/confirmation/fpml-main-5-12.xsd` 配下の公式 FpML 5.12 Confirmation View XSD 群
  型定義・要素順（`xsd:sequence`）・多重度・必須属性・継承関係（`fpml-msg-5-12.xsd`, `fpml-confirmation-processes-5-12.xsd`, `fpml-business-events-5-12.xsd`, `fpml-doc-5-12.xsd`, `fpml-shared-5-12.xsd`, `fpml-fx-5-12.xsd` 等）の一次根拠。XSD 構造検証の唯一の正解ソースとして使用する。
- **Workspace Official Sample XMLs**: `confirmation-5-12_xml/confirmation/products/` および `confirmation-5-12_xml/confirmation/business-processes/`
  FpML 5.12 Recommendation に同梱された公式サンプルメッセージ群。FX プロダクト（`products/fx-derivatives/`）およびライフサイクルプロセス（`business-processes/confirmation/`, `execution-notification/`, `execution-advice/`, `option-events/`, `option-exercise-expiry/` 等）の正当なメッセージ構造の確認に使用する。
- **Workspace Invalid Test Cases**: `confirmation-5-12_xml/confirmation/validation/invalid-testcases/`
  公式の違反テストケース集。正当なパターンの引用には使わず、検証ルール違反・業務ルール違反の学習材料としてのみ参照する。
- **FpML 5.12 Confirmation View Official Specification (ISDA)**: https://www.fpml.org/spec/fpml-5-12-4-rec-1/html/confirmation/
  FpML 5.12 Build 4 Recommendation（Confirmation View）の公式仕様書。アーキテクチャ解説（Message Framework、Business Processes、Confirmation Process）や Schematron 業務ルール（`fx-*`, `msg-*`, `shared-*`）の背景確認に使用する。
- **FpML Coding Schemes**: https://www.fpml.org/coding-scheme/
  `businessProcessScheme`, `eventStatusScheme`, `originatingEventScheme`, `partyRoleScheme` などの公式コード体系一覧。XSD 上は `Scheme`（文字列型）として定義されている標準値セットの確認に使用する。
- **ISDA 1998 FX and Currency Option Definitions / EMTA Template Terms**: https://www.isda.org/
  FX デリバティブの法務・決済慣行（Business Day Convention、Fixing Rate Source、Disruption Fallback、カットオフ時刻等）の一次枠組み。FpML 5.12 XSD の定義と実務慣行の差分を区別して確認する際に参照する。

## Wisdom (Communities)

- **ISDA FpML Working Groups & Forums**: https://www.fpml.org/working-groups/
  FX Working Group や Architecture Working Group による公式議論・実装ガイドラインの一次窓口。
  *運用メモ*: 学習者の方針（`NOTES.md`）に基づき、毎回のレッスンではコミュニティ案内を繰り返さず、仕様解釈や拡張方針の判断が必要な箇所（Module 5 等）でのみ参照先として案内する。

## Gaps

- **Schematron ルールファイル（`.sch`）は本ワークスペース未同梱**: XSD 検証（構文・型・要素順・多重度）は `.venv/Scripts/python.exe`（`lxml`）で自動検証できるが、Schematron によるクロスフィールド業務ルール（例：`isCorrection` と `correlationId` の運用整合性、通貨金額とレートの整合性）は公式仕様書の記述および ISDA 実務知識に基づいて個別に切り分けて解説する必要がある。
- **FX 専用の汎用ポストトレード公式サンプル**: `business-processes/` 配下の Amendment / Partial Termination / Novation / Allocation / Reset の公式サンプルは CDS / IRS / Equity 中心であるため、該当レッスンでは公式サンプル＋XSD を一次根拠としつつ FX 商品へ適用した XSD 検証済み XML を教材側で補完する。
