# ADR-005: 超過入庫の拒否と納品完了判定

## 1. ADR ID・タイトル

- ID: ADR-005
- タイトル: 超過入庫の拒否と納品完了判定

## 2. ステータス

Accepted

2026-12-29の責任者承認・意思決定日を維持する。2026-12-30 STEP 9 A で現行関連文書との照合・参照改訂を行った。実装・実試験は未実施。

## 3. 作成日

2026-12-29

## 4. 意思決定日

2026-12-29

## 5. 関連タスク・Issue

- タスク: BD-017。後続は BD-018、BD-019、BD-021、BD-022
- Issue: BD-017（[#34](https://github.com/YuyaK0409/Inventory-Management--System/issues/34)）。変更管理 BD-CHANGE-006（[#71](https://github.com/YuyaK0409/Inventory-Management--System/issues/71)）
- Pull Request: BD-017 設計書（[#70](https://github.com/YuyaK0409/Inventory-Management--System/pull/70)）。本 ADR の Pull Request は未作成
- 関連要件: FR-004、FR-005、FR-010、EX-03、NFR-REL-001、NFR-REL-002、NFR-REL-003、SCOPE-TBD-007
- 変更管理（当初記録）: スコープ 0.4、機能要件 0.5 など関連文書への本文反映は #71 で扱い、本 ADR 承認時点では未完了である

## 6. 背景・課題

スコープ 0.4 の SCOPE-TBD-007 は、「発注数を超える入庫を拒否するか」を基本設計へ送っていた。FR-005 は実納品数を入庫数として記録できることを求める一方、超過時の扱いは未決だった。DB 設計 1.0、在庫設計 0.2、API 設計 0.1、画面設計 0.2、発注の境界定義 1.0 は、いずれも採否を BD-017 に残していた。

納品完了の判定も、機能要件の「累計入庫数が発注数に達したとき」と、設計側の「全明細で各明細の発注数量に一致したとき」を揃える必要があった。超過を拒否すれば、ある明細について「達した」と「一致した」は同じ結果になる。

## 7. 意思決定の評価基準

- 承認済みの BD-017-D01〜D09 を維持する
- MVP スコープを拡大しない
- 累計入庫数量が発注数量を超えない
- 途中失敗で在庫、入庫、状態の一部だけを残さない
- 既存の DB 設計 1.0、認証・認可 1.0、API 設計 0.1 Draft と矛盾させない

## 8. 検討した選択肢

資料で確認できる選択肢は次のとおりである。

1. 超過入庫を拒否する。許容誤差は 0%
2. 超過入庫を許可し、超過分も在庫へ入れる
3. 正常範囲の数量だけを自動登録し、超過分は捨てる
4. 許容誤差を設け、一定割合までは受け入れる

納品完了については、全明細一致で判定する案と、発注全体の単純合計で判定する案がある。

## 9. 採用した方針

- SCOPE-TBD-007 は「拒否する」を採用する
- 許容誤差は 0% とする
- 累計入庫数量 + 今回入庫数量が発注数量を超える場合、要求全体を拒否する
- 正常範囲の数量だけを自動登録しない
- 拒否時は在庫、入庫履歴、発注状態を変えない
- 納品済みは、全発注明細の累計入庫数量が各明細の発注数量に一致した場合だけとする
- 1 明細でも未達なら納品前を維持する。一部納品という独立ステータスは追加しない
- 納品済みの発注への新規入庫は拒否する
- 超過分は通常在庫から隔離し、販売可能在庫へ入れない。専用テーブルは追加しない
- 超過入庫承認、許容誤差、不足納品完了、超過商品のシステム内管理は将来拡張とする

詳細な処理、ロック、冪等性、エラー、テスト観点は `delivery-receipt-design.md` 1.0 を正とする。

## 10. 採用理由

- BD-017-D01〜D04 が、拒否、全明細一致、納品済みへの追加入庫拒否、超過分の分離を承認済み意思決定としている
- 超過を拒否すれば、累計が発注数量を超えないというデータ整合性を保てる
- 正常範囲だけを自動登録すると、利用者が送った数量と記録数量が食い違う
- 単純合計では、1 明細の超過と別明細の不足が打ち消し合う
- 専用テーブルや承認機能を足すと MVP 範囲が広がる

## 11. 不採用案とその理由

| 案 | 理由 |
|---|---|
| 超過入庫を許可する | 累計が発注数量を超え、SCOPE-TBD-007 の拒否方針と矛盾する |
| 正常範囲だけを自動登録する | BD-017-D01 が要求全体の拒否を決めている |
| 許容誤差を設ける | BD-017-D01 が 0% としている。許容誤差は D08 の将来拡張である |
| 発注全体の単純合計で納品完了を判定する | BD-017-D02 が明細単位の一致を決めている |
| 一部納品ステータスを追加する | EX-03 は Release 1.0 である |

## 12. メリット

- 入庫数量と発注数量の関係が単純になる
- 同時入庫でも、ロック後の再集計で上限を守れる
- 既存 Draft の暫定拒否（409 `OVER_RECEIPT`）と同じ方向である
- 履歴は成功した入庫だけを残すため、ADR-001 の記録単位を変えない

## 13. デメリット・トレードオフ

- 現場で超過納品が起きても、システムは超過数量を記録しない
- 隔離、証跡、仕入先調整は手動運用に残る
- 関連する承認済み文書の本文は、変更管理が終わるまで未決表記のままである

## 14. リスクと対策

| リスク | 対策 |
|---|---|
| 超過分を通常棚へ入れ、販売可能在庫と現場数量がずれる | R-005 と関連付ける。隔離、販売禁止、証跡、差異報告は設計書第16節 |
| 関連文書の未決表記が残る | BD-CHANGE-006（#71）で反映する。反映完了までは R-014 が残る |
| 結果不明時の二重入庫 | 冪等性キーと、未確認時の新規キー再登録禁止。詳細は設計書第12節 |

リスク登録簿 0.4 の評価値は、本 ADR では変えない。

## 15. 関連設計書

| 文書 | STEP 9 現行版・状態 |
|---|---|
| [delivery-receipt-design.md](../02_basic_design/delivery-receipt-design.md) | 1.1 Approved |
| [database-design.md](../02_basic_design/database-design.md) | 1.2 Approved |
| [authentication-authorization-design.md](../02_basic_design/authentication-authorization-design.md) | 1.4 Approved |
| [purchase-order-boundary.md](../02_basic_design/purchase-order-boundary.md) | 1.1 Approved |
| [inventory-design.md](../02_basic_design/inventory-design.md) | 1.0 Approved |
| [api-design.md](../02_basic_design/api-design.md) | 1.3 Approved |
| [openapi.yaml](../02_basic_design/openapi.yaml) | 1.2.0 Approved |
| [scope.md](../01_requirements/scope.md) | 0.5 Approved |
| [functional-requirements.md](../01_requirements/functional-requirements.md) | 0.7 Approved |
| [ADR-001](ADR-001-inventory-movement-history.md) | Accepted |
| [ADR-002](ADR-002-api-idempotency.md) | Accepted |

### 過去の参照版・関連性（当初の記録、最新の状態ではない）

| 文書 | Version | Status | 本 ADR との関係 |
|---|---|---|---|
| [delivery-receipt-design.md](../02_basic_design/delivery-receipt-design.md) | 1.0 | Approved（2026-12-29） | 本判断の正本 |
| [database-design.md](../02_basic_design/database-design.md) | 1.0 | 承認済み | 累計は `receipts` から集計する。超過の注記更新は #71 |
| [authentication-authorization-design.md](../02_basic_design/authentication-authorization-design.md) | 1.0 | Approved | 入庫時の `users` 行ロック |
| [purchase-order-boundary.md](../02_basic_design/purchase-order-boundary.md) | 1.0 | Approved | 超過入庫の採否を BD-017 に残していた。本文更新は #71 |
| [inventory-design.md](../02_basic_design/inventory-design.md) | 0.2 | Draft | 超過時の暫定記述。更新は #71 |
| [api-design.md](../02_basic_design/api-design.md) | 0.1 | Draft | 暫定拒否。更新は #71 |
| [openapi.yaml](../02_basic_design/openapi.yaml) | 0.1.0 | Draft | `createReceipt` の暫定記述。更新は #71 |
| [scope.md](../01_requirements/scope.md) | 0.4 | 承認済み | SCOPE-TBD-007 の本文は未更新。更新は #71 |
| [functional-requirements.md](../01_requirements/functional-requirements.md) | 0.5 | 承認済み | FR-005 の本文は未更新。更新は #71 |
| [ADR-001](ADR-001-inventory-movement-history.md) | — | Proposed | 超過拒否なら履歴数量の前提は変わらない |
| [ADR-002](ADR-002-api-idempotency.md) | — | Proposed | 入庫の冪等性 |


## 16. 後続タスクへの影響

| タスク | 影響 |
|---|---|
| BD-CHANGE-006 / #71 | 関連文書へ採用結果を反映する。本 ADR 承認時点では未完了 |
| BD-018 | 復元後の結果不明入庫を再送しない |
| BD-019 | 期限切れキー削除後は旧キーを判別できない |
| BD-021 | 超過拒否、同時入庫、冪等性、無効化競合のテスト観点 |
| BD-022 | 関連文書の反映状況と未決の担当・時期を突合する |

## 17. 将来の見直し条件

次のいずれかが起きたら、本 ADR を見直し、必要なら新しい ADR で置き換える。

- 超過入庫の承認、許容誤差、不足納品完了を後続リリースで扱う
- 超過商品をシステム内で管理する
- 一部納品ステータスを追加する
- 関連文書の反映後に、本方針と矛盾する承認済み仕様が見つかる

## 18. 変更履歴

| 日付 | 内容 |
|---|---|
| 2026-12-29 | 初版。BD-017 最終レビュー完了に伴い Accepted とした。関連設計書は delivery-receipt-design.md 1.0 Approved。関連文書への本文反映は #71 で未完了 |

## BD-022 STEP 9（2026-12-30）

既承認2026-12-29の判断・日付を維持。超過入庫全体拒否、納品済み新規入庫拒否、履歴不変・MVP境界を確認。#71。 現行の仕様と版は[レビュー記録](../02_basic_design/basic-design-review.md)・[RTM](../02_basic_design/requirements-traceability-matrix.md)を参照。既存の比較・旧版/Proposed/起票前の記録は履歴。担当・期限は設計指摘登録簿と各承認済み設計のTBDを維持する。実装、実試験、全体正式承認は未実施。
