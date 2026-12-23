# Curriculum: 為替デリバティブ Booking ライフサイクル × FpML 5.12 Confirmation View

銀行フロントオフィスにおける為替デリバティブ（FX）の Booking 業務・ライフサイクル管理を、FpML 5.12 Confirmation View の XSD 構造およびメッセージ設計として体系的に習得するためのカリキュラム設計書。

- **全体ボリューム**: コア 5 モジュール・全 15 レッスン（1 回 15〜25 分）
- **演習形式**: HTML レッスン内のブラウザ完結型（毎回 3〜5 問、L02 以降は復習 1 問を含む）
- **参照スキーマ**: `confirmation-5-12_xml/confirmation/fpml-main-5-12.xsd` 配下の公式 FpML 5.12 Confirmation View XSD
- **将来拡張**: コア完了後に Module 6（FX ストラクチャード：TARF / Accrual）および Module 7（CCP Clearing / CSA / Collateral）を末尾に接続できる構成とする。

---

## Module 1: FpML 5.12 Confirmation View の土台と Booking 構造（L01〜L03）

| 回 | レッスン名 | 到達目標（この回で獲得するスキル） | 主な対象要素・型 / XSD 参照 | 参照公式サンプル XML | フロント Booking 実務論点 | 並行更新リファレンス |
|---|---|---|---|---|---|---|
| **L01** | Confirmation View の位置づけとメッセージ基本構造 | Confirmation View の役割を理解し、`requestConfirmation`・`executionNotification`・`executionAdvice` の使い分けとメッセージヘッダ構造を読み解ける | `MessageHeader` (`fpml-msg-5-12.xsd:164`), `RequestMessageHeader` (`:336`), `NotificationMessageHeader` (`:214`), `CorrectableRequestMessage` (`:30`), `requestConfirmation` (`fpml-confirmation-processes-5-12.xsd:826`), `executionNotification` (`:794`), `executionAdvice` (`:799`) | `products/fx-derivatives/fx-ex01-fx-spot.xml`, `business-processes/execution-advice/msg-ex51-execution-advice-trade-initiation-C01-00.xml` | 対外部 Confirmation と社内 Booking イベント通知のメッセージ種別選定、`correlationId` / `sequenceNumber` の追跡設計 | `glossary.html`（新規）, `lifecycle-matrix.html`（枠組み作成） |
| **L02** | 取引主体・口座・識別子と Booking 構造 | `party`・`account`・`tradeHeader`・`partyTradeIdentifier`・`partyTradeInformation` の構造を設計でき、Booking システムの主体・識別子項目をマッピングできる | `Trade` (`fpml-doc-5-12.xsd:1446`), `TradeHeader` (`:1578`), `PartyTradeIdentifier` (`:783`), `PartyTradeInformation` (`:839`), `Party` (`fpml-shared-5-12.xsd:2780`), `Account` (`:150`) | `business-processes/confirmation/msg-ex17-two-sided-swap-roles-accounts.xml`, `products/fx-derivatives/fx-ex29-fx-swap-with-multiple-identifiers.xml` | Trading Book / Desk / Trader / Sales / Sales Margin を標準要素（`account`, `trader`, `relatedPerson`, `relatedParty`）でどう扱うか、USI/UTI と社内 Trade ID の共存 | `glossary.html`（更新） |
| **L03** | 参照構造・日付慣行・決済情報 | `id`/`href` による参照設計、営業日調整（Business Day Convention / Calendar）、`settlementInformation`（SSI）を読み書き・設計できる | `SettlementInformation` (`fpml-shared-5-12.xsd:3780`), `BusinessDayAdjustments` (`:764`) | `products/fx-derivatives/fx-ex04-fx-fwd-w-settlement.xml`, `products/fx-derivatives/fx-ex05-fx-fwd-w-ssi.xml` | 内部取引（Inter-desk）や Back-to-Back（B2B）取引における `party` / `account`・決済指図の表現と設計上の割り切り | `glossary.html`（更新）, `fx-xml-patterns.html`（共通ヘッダ骨格を新規作成） |

---

## Module 2: コア FX プロダクトの新規約定（Initiation）表現（L04〜L07）

| 回 | レッスン名 | 到達目標（この回で獲得するスキル） | 主な対象要素・型 / XSD 参照 | 参照公式サンプル XML | フロント Booking 実務論点 | 並行更新リファレンス |
|---|---|---|---|---|---|---|
| **L04** | FX Spot / Forward と Split・Flexible Forward | `fxSingleLeg` の 2 通貨交換構造・レート表現（`quotedCurrencyPair` / `quoteBasis`）・Spot/Forward 判定、Split・Flexible Forward を設計できる | `fxSingleLeg` (`fpml-fx-5-12.xsd:1470`), `FxSingleLeg` (`:1037`), `fxFlexibleForward` (`:1455`), `FxFlexibleForward` (`:587`) | `fx-ex01-fx-spot.xml`, `fx-ex02-spot-cross-w-side-rates.xml`, `fx-ex03-fx-fwd.xml`, `fx-ex06-fx-fwd-w-splits.xml`, `fx-ex27-flexible-term-forward.xml` | Cross 通貨の Side Rate（対ドル経由レート）管理、Split Value Date や Window Forward（Flexible Forward）の Booking 単位 | `glossary.html`, `fx-xml-patterns.html` |
| **L05** | NDF（Non-Deliverable Forward）と Disruption Fallback | `nonDeliverableSettlement` を含む NDF の約定表現（Fixing Date、Settlement Currency、Rate Source）と Market Disruption 時の Fallback 構造を設計できる | `FxSingleLeg` (`fpml-fx-5-12.xsd:1037`), `FxCashSettlement` (`fpml-shared-5-12.xsd:1763`), `FxDisruption` (`fpml-fx-5-12.xsd:428`) | `fx-ex07-non-deliverable-forward.xml`, `fx-ex28-non-deliverable-w-disruption.xml` | EMTA / ISDA 定型 Fixing ソースのコード化、Valuation Date と Settlement Date の営業日カレンダー分離 | `glossary.html`, `fx-xml-patterns.html` |
| **L06** | FX Swap と複数識別子管理 | `fxSwap` の `nearLeg` / `farLeg` 構造と、レグ単位の識別子・決済管理を設計できる | `fxSwap` (`fpml-fx-5-12.xsd:1475`), `FxSwap` (`:1149`) | `fx-ex08-fx-swap.xml`, `fx-ex26-fxswap-multiple-USIs.xml`, `fx-ex29-fx-swap-with-multiple-identifiers.xml` | 1 取引（`fxSwap`）としてブックするか 2 本の `fxSingleLeg` として紐付けるかの設計トレードオフと、規制報告用 USI/UTI のレグ別管理 | `glossary.html`, `fx-xml-patterns.html` |
| **L07** | FX Option（Vanilla / Barrier / Digital・Touch）と Strategy / Package / Delta Hedge | `fxOption`・`fxDigitalOption`・`features`（Barrier / Touch）および複数取引の束ね方（`strategy`, `strategyComponentIdentifier`, `tradePackage`）を設計できる | `fxOption` (`fpml-fx-5-12.xsd:1465`), `FxOption` (`:761`), `FxOptionFeatures` (`:851`), `fxDigitalOption` (`:1450`), `FxDigitalOption` (`:361`), `Strategy` (`fpml-doc-5-12.xsd:1389`), `StrategyComponentIdentification` (`:1411`), `TradePackage` (`fpml-business-events-5-12.xsd:1163`) | `fx-ex09-euro-opt.xml`, `fx-ex10-amer-opt.xml`, `fx-ex11-non-deliverable-option.xml`, `fx-ex12-fx-barrier-option.xml`, `fx-ex13-fx-dbl-barrier-option.xml`, `fx-ex14-euro-digital-option.xml`, `fx-ex16-one-touch-option.xml`, `fx-ex23-straddle.xml`, `fx-ex24-delta-hedge.xml`, `fx-ex25-option-strategyComponentIdentifier.xml`, `business-processes/packages/pkg-ex01-pkge-execution-notification.xml` | Put/Call 2 通貨金額表記（`putCurrencyAmount` / `callCurrencyAmount`）の方向性管理、Delta Hedge や Straddle 等の複合注文を 1 `strategy` にするか `tradePackage` にするかの判断 | `glossary.html`, `fx-xml-patterns.html`, `lifecycle-matrix.html` |

---

## Module 3: 汎用ポストトレード・ライフサイクルとメッセージ制御（L08〜L11）

> **注記（サンプルの扱い）**: ワークスペースの公式サンプルでは、本モジュールのイベント群は主に CDS / IRS / Equity で収録されている。各レッスンでは公式サンプルと XSD 定義を一次根拠として示したうえで、FX 商品に適用した XSD 検証済み XML を併記する。

| 回 | レッスン名 | 到達目標（この回で獲得するスキル） | 主な対象要素・型 / XSD 参照 | 参照公式サンプル XML（一次根拠） | フロント Booking 実務論点 | 並行更新リファレンス |
|---|---|---|---|---|---|---|
| **L08** | 訂正・取消・バージョン管理の設計 | `isCorrection`・`*Retracted`・`withdrawal`・`tradeId` のバージョン管理を区別し、業務上の誤記訂正・取消・条件変更に適切なメッセージを選べる | `CorrectableRequestMessage` (`fpml-msg-5-12.xsd:30`), `executionRetracted` (`fpml-confirmation-processes-5-12.xsd:795`), `executionAdviceRetracted` (`:800`), `requestConfirmationRetracted` (`:831`), `Withdrawal` (`fpml-business-events-5-12.xsd:1298`) | `execution-advice/msg-ex53-execution-advice-trade-partial-novation-correction-C02-10.xml`, `msg-ex55-execution-advice-trade-partial-termination-cancellation-C11-10.xml`, `msg-ex64-execution-advice-trade-initiation-correction.xml` | フロント実務の **Correction（誤記訂正）** vs **Amendment（経済条件変更）** vs **Cancel & Rebook（取消再約定）** の使い分けと、下流（ミドル・バック）への状態整合 | `lifecycle-matrix.html`, `fx-xml-patterns.html` |
| **L09** | 条件変更（Amendment）と増額・部分／全額解約 | `amendment`、`increase`、`termination`、`terminatingEvent`、`sizeChange`（および非推奨の `TradeNotionalChange.model`）と `payment`（解約フィー）を正しく設計できる | `PostTradeEventsBase.model` (`fpml-business-events-5-12.xsd:1491`), `TradeAmendmentContent` (`:982`), `TradeNotionalChange` (`:1096`), `TradeLegSizeChange` (`:1075`), `TradeNotionalChange.model` (`:1890`, deprecated) | `confirmation/msg-ex12-cd-request-increase-confirmation.xml`, `msg-ex13-cd-request-full-termination-confirmation.xml`, `msg-ex14-cd-request-partial-termination-confirmation.xml`, `msg-ex15-cd-request-amendment-confirmation.xml`, `execution-advice/msg-ex59-execution-advice-trade-amendment-F02-00.xml`, `msg-ex65-execution-advice-trade-partial-termination.xml` | FX 取引の 2 通貨想定元本（例：USD / JPY 両側）を部分解約・増額する際の `sizeChange` 表現、早期解約（Unwind）時の決済フィー（`payment`）の扱い、Amendment のスナップショット送信原則 | `lifecycle-matrix.html`, `fx-xml-patterns.html` |
| **L10** | ノベーション（Novation）の表現 | 3-way / 4-way・Partial Novation を `novation`（`oldTrade` / `newTrade` / `feeTrade`、`NovationRoles.model`）で設計できる | `TradeNovationContent` (`fpml-business-events-5-12.xsd:1112`), `NovationRoles.model` (`:1659`), `NovationAmounts.model` (`:1591`) | `confirmation/msg-ex26-cds-alleged-novation.xml`, `consent/msg-ex27-request-consent-novation.xml`, `execution-advice/msg-ex52-execution-advice-trade-partial-novation-C02-00.xml` | Prime Brokerage の Give-up や顧客間移管（Novation）における旧取引の終了／残存と新取引の採番、Transferor / Transferee / Remaining Party のロール対応 | `lifecycle-matrix.html`, `fx-xml-patterns.html` |
| **L11** | ブロック約定・アロケーションと参照情報更新 | ブロック約定のファンド配分（`requestAllocation` / `allocationApproved` / `originatingEvent`）と、経済条件を変えない管理属性更新（`requestTradeReferenceInformationUpdate`）を設計できる | `requestAllocation` (`fpml-confirmation-processes-5-12.xsd:870`), `allocationApproved` (`:875`), `Allocations` (`fpml-doc-5-12.xsd:141`), `TradingEventsBase.model` (`fpml-business-events-5-12.xsd:1536`), `requestTradeReferenceInformationUpdate` (`fpml-confirmation-processes-5-12.xsd:808`), `TradeReferenceInformation` (`fpml-business-events-5-12.xsd:1181`) | `allocation/msg-ex20-cds-request-allocation.xml`, `msg-ex26-cds-request-allocation-(multiple-allocationTradeIds).xml`, `execution-notification/msg-ex19-cds-execution-allocations.xml`, `trade-info-update/trade-info-ex01-request-info-update.xml` | ブロック約定（親取引）から配分先（子取引）への分割管理、`amendment` を使わずに社内 Book や管理 ID だけを更新する非経済イベントの切り分け | `lifecycle-matrix.html`, `fx-xml-patterns.html` |

---

## Module 4: FX 特有の期中・満期イベント（L12〜L14）

| 回 | レッスン名 | 到達目標（この回で獲得するスキル） | 主な対象要素・型 / XSD 参照 | 参照公式サンプル XML | フロント Booking 実務論点 | 並行更新リファレンス |
|---|---|---|---|---|---|---|
| **L12** | NDF の Fixing・Observation / Reset と Disruption 対応 | `observation`・`reset` イベントを用いて NDF のレート確定（Fixing）と決済額確定を表現でき、Disruption 発生時の延長・代替レート適用を整理できる | `ObservationEvent` (`fpml-business-events-5-12.xsd:610`), `ResetEvent` (`:939`), `PostTradeEventsBase.model` (`:1491`), `FxDisruption` (`fpml-fx-5-12.xsd:428`) | `business-processes/observation/obs_ex01_commc.xml`, `business-processes/reset/reset_ex01.xml`, `reset_ex02_reset_with_observations.xml`（＋FX NDF 適用例を併記） | Fixing 確定による「未確定 NDF → 確定済みキャッシュフロー」への Booking 状態遷移、Rate Source 障害時の Valuation Postponement 運用 | `lifecycle-matrix.html`, `fx-xml-patterns.html` |
| **L13** | オプションのバリア・タッチイベント | `optionEvent`（`knockIn`、`knockOut`、`touch`、`noTouch`）の観測条件・トリガー判定項目を設計し、`executionNotification` でのイベント通知を構成できる | `OptionsEventsBase.model` (`fpml-business-events-5-12.xsd:1469`), `OptionEvent` (`:712`) | `business-processes/option-events/opt-ex1-knock-in.xml`, `opt-ex2-knock-out.xml`, `opt-ex3-noTouch.xml`, `opt-ex4-touch.xml` | Knock-In によるバニラ化・Knock-Out による消滅およびリベート（Rebate）支払発生の Booking 状態管理、観測時刻・タイムゾーン・マーケットソース（`informationSource`）の証跡要件 | `lifecycle-matrix.html`, `fx-xml-patterns.html` |
| **L14** | オプション権利行使・失効と取引満期 | FX オプションの Full / Partial 行使（2 通貨 `specifiedExercise`）・不行使（Do Not Exercise）・失効（`optionExpiry` / `optionExpirationNotification`）および取引満期（`maturityNotification`）を設計できる | `OptionExercise` (`fpml-business-events-5-12.xsd:754`), `OptionExpiry` (`:847`), `optionExpirationNotification` (`fpml-confirmation-processes-5-12.xsd:882`), `maturityNotification` (`:804`) | `option-exercise-expiry/msg-ex10-request-execution-fx-option.xml`, `msg-exX-exercise-notification-fx-option.xml`, `msg-ex01-option-expiry-notification.xml`, `msg-ex02-request-execution-2-do-not-exercise.xml`, `msg-ex06-maturity-notification-option-expired.xml`, `msg-ex07-maturity-notification-trade-matured.xml` | 物理決済 FX オプション行使時に派生する Spot 取引（`trade` 生成）と親オプションの終了紐付け、NDO の現金決済確定、東京カット／NY カット等のカットオフ時刻管理 | `lifecycle-matrix.html`, `fx-xml-patterns.html` |

---

## Module 5: フロント Booking 実務統合と E2E 設計総括（L15）

| 回 | レッスン名 | 到達目標（この回で獲得するスキル） | 主な対象要素・型 / XSD 参照 | 参照公式サンプル XML | フロント Booking 実務論点 | 並行更新リファレンス |
|---|---|---|---|---|---|---|
| **L15** | フロント Booking 設計パターン総括と E2E ライフサイクル設計演習 | 複数イベントをまたぐ FX 取引の E2E シナリオを FpML 5.12 メッセージ列として設計でき、XSD 検証で担保できる範囲と Schematron / ISDA 業務ルール・社内拡張が必要な境界を整理してレビューできる | Module 1〜4 の全主要 XSD（`fpml-main-5-12.xsd` 配下） | Module 1〜4 の主要サンプル群および `validation/invalid-testcases/`（違反パターン理解用） | 社内 Booking 要件と FpML 5.12 のギャップ設計チェックリスト（Book/Desk、B2B、イベント連鎖、XSD vs Schematron 境界）、代表ケースの E2E メッセージ設計レビュー | 全 3 リファレンス最終整備（`glossary.html`, `lifecycle-matrix.html`, `fx-xml-patterns.html`） |

---

## 将来の拡張枠（コア 15 レッスン完了後に追加予定）

コア範囲の学習完了後、必要に応じて以下のモジュールを L16 以降として追加する。

- **Module 6（拡張候補）: FX ストラクチャード商品のライフサイクル表現**
  - TARF（`fxTargetKnockoutForward`, `fpml-fx-targets-5-12.xsd:428` / `fx-ex33`〜`43`）：スケジュール型 Fixing、ターゲット蓄積（Accumulation）、Target Knockout イベント
  - Accrual Forward / Option / Range Accrual（`fxAccrualForward`, `fpml-fx-accruals-5-12.xsd:130` / `fx-ex44`〜`59`）：観測期間ごとの発生条件と部分確定
- **Module 7（拡張候補）: CCP 清算・CSA 契約・担保管理**
  - Clearing（`fpml-clearing-processes-5-12.xsd` / `business-processes/clearing/`）：`requestClearing`、`clearingConfirmed`、Netting / Compression、Declear
  - Collateral & CSA（`business-processes/collateral/`、`fpml-reg-reporting-shared-5-12.xsd`）：`requestCollateralAllocation`、担保配分と CSA 条件の参照
