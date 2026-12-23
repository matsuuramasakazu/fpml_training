# Mission: 銀行フロントオフィスにおける為替デリバティブ Booking ライフサイクルの FpML 5.12 Confirmation View 表現

## Why
銀行フロントオフィスの Booking システム設計・要件定義・仕様レビューの現場で、為替デリバティブの約定から期中イベント・満期までの一連のライフサイクルを、FpML 5.12 Confirmation View の標準スキーマに的確にマッピングできるようになる。単なるタグの読解にとどまらず、社内 Booking 要件と FpML 標準との境界を見極めた上で、XSD 準拠のメッセージ設計および仕様レビューを自力で行える状態を目指す。

## Success looks like
- コア FX 商品（Spot / Forward、NDF、FX Swap、Vanilla Option、Barrier / Digital・Touch Option、Strategy / Package）の新規約定を、FpML 5.12 Confirmation View の構造として読み解き・マッピング設計できる。
- フロント Booking で発生する主要ライフサイクルイベント（訂正・取消、Amendment、Increase、Partial / Full Termination、Novation、Allocation、参照情報更新、NDF Fixing / Disruption、Barrier / Touch イベント、Option Exercise / Expiry、Maturity）ごとに、適切なメッセージ要素とイベント型を選定できる。
- 提示された FpML XML について、XSD 構造違反・要素順違反と、Schematron や ISDA 慣行レベルの業務ルール上の論点を切り分けて指摘できる。
- Trading Book / Desk / Trader / Sales、内部取引（B2B）、Correction vs Amendment vs Cancel & Rebook など、社内 Booking 固有の概念と FpML 5.12 Confirmation View とのギャップに対する設計方針を説明できる。

## Constraints
- 1 レッスン 15〜25 分程度の短い単位で進め、全 15 レッスン（5 モジュール）でコア範囲を一巡する。
- 演習は HTML レッスン内のブラウザ完結型とし、学習者側でのローカル XML 編集やコマンド実行は必須にしない（教材内の正しい XML 例は生成時に裏側で公式 XSD 検証を通す）。
- 一次ソースは本ワークスペースの FpML 5.12 Confirmation View XSD（`confirmation-5-12_xml/confirmation/`）および公式サンプル XML を基準とする。

## Out of scope
- FX ストラクチャード商品（TARF / Accrual Forward・Option / Variance・Volatility Swap 等）— コア 15 レッスン完了後に Module 6 として拡張予定。
- CCP 清算（Clearing / Compression）、CSA 契約、担保管理（Collateral）— コア 15 レッスン完了後に Module 7 として拡張予定。
- 規制報告専用ビュー（Reporting View / Transparency View）および詳細な照合ネゴシエーション（Dispute ワークフロー全般）。
- 金融工学的なプライシング理論や FX 商品の基礎解説（実務知識を前提とする）。
