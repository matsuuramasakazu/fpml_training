# 為替デリバティブ Booking ライフサイクルの FpML 5.12 Confirmation View 表現の学習ワークスペース
銀行フロントオフィスの Booking システム設計・要件定義・仕様レビューの現場で、為替デリバティブの約定から期中イベント・満期までの一連のライフサイクルを、FpML 5.12 Confirmation View の標準スキーマに的確にマッピングできるようになる。単なるタグの読解にとどまらず、社内 Booking 要件と FpML 標準との境界を見極めた上で、XSD 準拠のメッセージ設計および仕様レビューを自力で行える状態を目指す。


## 1. ワークスペースの目的と学習範囲

銀行フロントオフィスにおける為替デリバティブ（FX）の Booking 業務・ライフサイクル管理を、FpML 5.12 Confirmation View の XSD 構造およびメッセージ設計として体系的に習得する。

- Module 1: FpML 5.12 Confirmation View の土台と Booking 構造（L01〜L03）
- Module 2: コア FX プロダクトの新規約定（Initiation）表現（L04〜L07）
- Module 3: 汎用ポストトレード・ライフサイクルとメッセージ制御（L08〜L11）
- Module 4: FX 特有の期中・満期イベント（L12〜L14）
- Module 5: フロント Booking 実務統合と E2E 設計総括（L15）
- Module 6（拡張候補）: FX ストラクチャード商品のライフサイクル表現


## 2. ライセンスおよび免責事項 / License & Disclaimer

### ライセンス（著作権の不主張） / License (CC0 1.0 Universal)

本リポジトリ内のドキュメント・HTML教材・解説は AI エージェント（Google Gemini）を用いて生成されたものであるため、作成者はこれらに対する著作権を主張しません。法令上認められる最大限の範囲において、[**CC0 1.0 全世界（CC0 1.0 Universal / Public Domain Dedication）**](https://creativecommons.org/publicdomain/zero/1.0/deed.ja) のもとで公開します（詳細は [LICENSE](./LICENSE) を参照）。どなたでも複製、改変、再配布、商用・非商用を問わない利用を、許可やクレジット表示なしに自由に行うことができます。

> ※ただし、教材内で引用・参照している FINOS Common Domain Model (CDM) の一次ソース（`.rosetta` 定義および検証済み JSON データ等）ならびに商標・規格名称に関する権利は、FINOS（Fintech Open Source Foundation）および各権利者に帰属します。

### 免責事項 / Disclaimer

本リポジトリおよび公開されているすべてのドキュメント・HTML教材・コード例は、個人の学習・研究目的でAIエージェント（Google Gemini）を用いて生成・作成された私的な資料であり、CC0 1.0 の規定に従い「現状有姿（AS IS）」で提供されます。

1. **無保証（No Warranty）**: 記載内容にはAI生成に伴う誤りや解釈違い、古い仕様が含まれる可能性があります。作成者は記載内容の正確性、完全性、最新性、妥当性、特定の目的への適合性について、明示または黙示を問わずいかなる保証も行いません。実務等で FINOS Common Domain Model (CDM) を利用される際は、必ず公式リポジトリ（[finos/common-domain-model](https://github.com/finos/common-domain-model)）の一次ソースおよび公式仕様をご確認ください。
2. **専門的助言の否定（Not Professional Advice）**: 本リポジトリの内容は、金融取引、投資、法務、会計、税務、システム設計その他の専門的な助言を提供するものではなく、また特定の企業・団体の公式見解を表すものでもありません。
3. **責任の制限（Limitation of Liability）**: 本リポジトリの情報を参照・利用したこと、または利用できなかったことによって直接的または間接的に生じたいかなるトラブル・損失・損害等についても、作成者は一切の責任を負いません。

---

*The original contents of this repository (including all HTML documents, markdown files, and code examples generated using Google Gemini) are dedicated to the public domain under [**CC0 1.0 Universal (CC0 1.0) Public Domain Dedication**](https://creativecommons.org/publicdomain/zero/1.0/). The author claims no copyright over these AI-generated materials. (Note: Quoted excerpts and schemas from the FINOS Common Domain Model remain subject to their respective licenses by FINOS and its contributors.)*

*All materials are provided "AS IS", without warranty of any kind, express or implied. The author makes no guarantees regarding the accuracy, completeness, or reliability of the information. Nothing in this repository constitutes financial, legal, investment, or other professional advice. In no event shall the author be liable for any claim, damages, or other liability arising from or in connection with the use of this repository.*
