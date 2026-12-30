# 在庫管理・在庫変更履歴基本設計書

- 文書ID: BD-DOC-011
- 文書名: 在庫管理・在庫変更履歴基本設計書
- Version: 1.0
- Status: Approved（2026-12-30、BD-022 STEP 8-D 責任者A・設計静的再検証。実装・実試験・全体承認は別）
- タスクID: BD-011
- 関連Issue: BD-011（[#28](https://github.com/YuyaK0409/Inventory-Management--System/issues/28)）
- 根拠: [プロジェクト計画書](../00_project/project-plan.md) 1.1、[WBS](../00_project/wbs.md) 0.5、[スコープ](../01_requirements/scope.md) 0.4、[機能要件](../01_requirements/functional-requirements.md) 0.5、[非機能要件](../01_requirements/non-functional-requirements.md) 0.5、[To-Be](../01_requirements/to-be.md) 0.4 Draft、[システム構成設計書](system-architecture.md) 0.3 承認済み、[データベース基本設計書](database-design.md) 1.0 承認済み
- 作成日: 2026-12-24

本書は BD-011 の在庫管理と在庫変更履歴の基本設計である。WBS と Issue #28 の完了条件は、履歴の記録単位について責任者が採用または保留を記録することである。今回追加で扱う範囲は、在庫数量、状態遷移、引当・取消・入庫・出庫、履歴保護、整合性検証、業務フロー、テスト観点である。追加範囲と本来の完了条件は区別する。アプリケーションコード、DDL、Alembic 実装、AWSリソースの作成、DB への変更は対象外である。API と冪等性は BD-012、認証は BD-013、認可は BD-014、画面は BD-015、超過入庫は BD-017、バックアップは BD-018、在庫履歴以外の監査ログは BD-019、テストケースと RTM は BD-021 で扱う。

文中の区分は次のとおりとする。

- 決定済み: 責任者が BD-011 の意思決定 9 項目として示した事項、レビュー対応で承認した方針、または承認済み要件・設計
- 提案: 後続タスクで採否を見直す案
- 未決: 後続タスクまたは責任者が決める事項
- 公式制約: 公式資料で確認した PostgreSQL 等の動作。本書の承認事項とは分けて書く

現行DB設計1.1と履歴定義を統一。旧版履歴・変更管理の経緯は維持する。

## 1. 文書管理情報・改訂履歴

| 項目 | 内容 |
|---|---|
| 目的 | 在庫数量の更新規則と、在庫変更履歴の持ち方を残し、SCOPE-TBD-008 の決定案を読めるようにする |
| 対象範囲 | 一次開発の学習用。単一企業、単一倉庫。入庫、引当、出庫、未出庫取消、履歴 |
| 対象外 | 実装、API 詳細、認証方式、超過入庫の採否、返品、棚卸し、在庫訂正 |
| 後続 | BD-012 API、BD-013 認証、BD-014 認可、BD-015 画面、BD-017 超過入庫、BD-018 バックアップ、BD-019 監視・ログ、BD-021 テスト |
| 承認 | STEP 8-DでVersion 1.0 Approved（実装・実試験は後続） |

| Version | 日付 | 変更内容 |
|---|---|---|
| 0.1 | 2026-12-24 | BD-011 の初版 Draft。意思決定 9 項目、履歴テーブル案、業務フロー、テスト観点、未決事項を記録した |
| 0.2 | 2026-12-24 | レビュー指摘 Major-001〜Major-004、Minor-001〜Minor-003 を反映した。ER 図のカーディナリティ、受注 12 パターン、フローの終了、入庫確認、引当数量と履歴の整合、販売可能在庫の突合、テスト分類、要件 ID、変更差分、Issue 案、ADR 案、インデックス候補を更新した。11テーブル構成と MVP 範囲は変えていない |
| 1.0 | 2026-12-30 | STEP 8-D 在庫個別承認、DB1.1・API1.0整合 |

## 2. 目的・対象範囲・対象外

在庫の正本は `inventories` である。取引の経緯は受注、発注、入庫、出庫、履歴に分ける。履歴は、数量が変わった成功操作だけを残す。

対象範囲:

- 実在庫、引当在庫、販売可能在庫の不変条件
- 受注と発注の状態遷移
- 引当、取消、入庫、出庫の処理方針
- 履歴の記録単位、Operation ID、外部キー、保護
- 整合性検証とテスト観点

対象外:

- 部分引当、部分出庫
- 返品、棚卸し、在庫訂正
- 発注キャンセル、一部納品状態、システム内発注承認
- マルチテナント、複数倉庫、AI 機能
- API の URL、HTTP ステータス
- 履歴の更新・削除機能

WBS の本来の完了条件は、SCOPE-TBD-008 の採否記録である。第7章以降の業務フローとテスト観点は、今回追加した設計範囲である。

## 3. 参照資料・関連要件

| 資料 | Version / Status | 本書での使い方 |
|---|---|---|
| 機能要件 | 0.5 承認済み | FR-004〜FR-010、FR-015〜FR-017、EX-01 |
| 非機能要件 | 0.5 承認済み | NFR-REL-001〜003、NFR-SEC-010 |
| スコープ | 0.4 承認済み | 第4.5節の履歴項目、SCOPE-TBD-007 / 008 |
| To-Be | 0.4 Draft | 参考。範囲の正本にはしない |
| システム構成設計書 | 0.3 承認済み | 履歴は在庫・入出庫管理が登録する |
| データベース基本設計書 | 1.1 Approved | 17テーブル、数量、ロック、状態の保存値 |
| WBS | 0.5 承認済み | BD-011 の完了条件 |

関連する要件 ID:

- 数量: FR-005、FR-007、FR-008、FR-009、FR-016、EX-01
- 履歴: FR-010、スコープ第4.5節、NFR-SEC-010
- 状態: FR-004、FR-017
- 品質: NFR-REL-001、NFR-REL-002、NFR-REL-003
- 決定済み：SCOPE-TBD-007/008、NFR-TBD-016の採用範囲と同一条件。残詳細：BD-004-TBD-006/007および関連設計TBD

数量の三区分は模擬ヒアリング後のAI提案を責任者が承認した機能要件0.7に従う。実顧客確定とは区別する。NFR-SEC-005 は AWS IAM の最小権限であり、DB ロールの履歴保護とは分けて扱う。

## 4. 承認済み意思決定事項

### 4.1 BD-011 の意思決定 9 項目

| No | 決定 |
|---|---|
| 01 | 変更された数量区分ごとに1レコード登録する。対象は `on_hand`、`allocated`、`available`。数量が変わらない場合は登録しない |
| 02 | `operation_id` を UUID で追加する。1回の論理的な業務操作につき1つの ID を使う。冪等性キーとは目的を区別する |
| 03 | 履歴の外部キーは `product_id`、`changed_by`、`order_id`、`receipt_id` とする。`purchase_order_id` は保存しない |
| 04 | 承認済みのカラム構成、CHECK、数量区分と変更理由の物理値を採用する |
| 05 | 履歴は Append-only とする。アプリ用ロールは SELECT と INSERT に限る |
| 06 | 初期の整合性検証は自動テストで突合する。自動修復は行わない |
| 07 | 業務フローは Markdown と Mermaid で書く。API 詳細は BD-012 |
| 08 | リスクベースドテストを採用する。実装と合格条件は BD-021 |
| 09 | 要件 ID、設計 ID、テスト観点を関連付ける。正式な RTM は BD-021 |

### 4.2 維持する BD-010 の方針

- 当初11テーブル。現在の統合設計は認証・冪等性を含む17テーブル（DB設計第8節）
- 単一企業・単一倉庫
- 1レコードにつき1 SKU
- 実在庫と引当在庫を保存し、販売可能在庫は算出する
- 全明細一括引当、全明細一括出庫
- 入庫は発注明細単位
- 認証系ロック・冪等性キーの後に、受注系と発注系はヘッダをロックする
- 在庫は `product_id` の昇順でロックする
- ロック取得後に最新状態を確認する
- READ COMMITTED
- 業務操作と履歴は同一トランザクション
- 失敗時は全体 ROLLBACK
- 二重キャンセルで在庫を変更しない

### 4.3 レビュー対応で承認した方針

| ID | 方針 |
|---|---|
| BD-011-POL-001 | 入庫は `receipts` 1行を1業務操作とし、1つの `operation_id` を使う。複数明細の一括入庫 API は BD-012 で検討する |
| BD-011-POL-002 | `operation_id` はアプリケーションが UUID を生成し、同一トランザクションの履歴行へ同じ値を入れる |
| BD-011-POL-003 | 今回更新するのは本書だけとする。`database-design.md` の更新、変更管理Issueの起票、ADR 作成は別承認とする |

## 5. 在庫数量と不変条件

決定済み。詳細は [データベース基本設計書](database-design.md) 第12節を正とする。

販売可能在庫 = 実在庫 − 引当在庫

維持する整合性:

- 実在庫 >= 0
- 引当在庫 >= 0
- 引当在庫 <= 実在庫
- 販売可能在庫 >= 0
- 処理数量は正の整数
- 受注明細の引当数量は 0 以上、受注数量以下
- 現在庫の引当数量と、状態が `allocated` の受注明細の引当合計が一致する
- 出庫時は、対象受注の全明細で `allocated_quantity = quantity` である

販売可能在庫は `inventories` に保存しない。履歴では、同時点の実在庫と引当から算出した前後値を残す。

商品登録時の初期在庫は 0 である。初期値 0 からの増減を、後の突合に使う。販売可能在庫の初期値も 0 とする。

在庫更新前の数量は、在庫ロック後に取得する。更新前後の数量から `change_qty = after_qty - before_qty` を算出する。

## 6. 業務ルール

| 操作 | 実在庫 | 引当在庫 | 販売可能在庫 | 履歴 | 根拠 |
|---|---|---|---|---|---|
| 発注登録 | 変わらない | 変わらない | 変わらない | 登録しない | FR-004 |
| 入庫 | 実納品数だけ増える | 変わらない | 増える | `on_hand` と `available` | FR-005 |
| 受注登録 | 変わらない | 変わらない | 変わらない | 登録しない | FR-015 |
| 在庫引当 | 変わらない | 増える | 減る | `allocated` と `available` | FR-007 |
| 出庫 | 減る | 減る | 変わらない | `on_hand` と `allocated` | FR-008 |
| 引当前の取消 | 変わらない | 変わらない | 変わらない | 登録しない | EX-01 |
| 引当済・未出庫の取消 | 変わらない | 減る | 増える | `allocated` と `available` | EX-01 |
| 在庫不足の引当 | 変わらない | 変わらない | 変わらない | 登録しない | FR-009 |
| 失敗・ROLLBACK | 変わらない | 変わらない | 変わらない | 登録しない | NFR-REL-001 |
| キャンセルの再実行 | 変わらない | 変わらない | 変わらない | 登録しない | EX-01 |

引当と出庫は、受注の全明細を一括で処理する。1明細でも販売可能在庫が足りなければ、引当全体を成立させない。出庫では販売可能在庫が変わらないため、`available` の履歴行は作らない。引当解除で戻す数量は、対象明細の現在の `allocated_quantity` とする。

各操作で、対になる履歴の増減数量の絶対値を一致させる。

| 操作 | 一致させる組 |
|---|---|
| 入庫 | `|on_hand.change_qty| = |available.change_qty|` |
| 引当 | `|allocated.change_qty| = |available.change_qty|` |
| 出庫 | `|on_hand.change_qty| = |allocated.change_qty|` |
| 引当解除 | `|allocated.change_qty| = |available.change_qty|` |

入庫済み数量は、対象発注明細の `receipts.quantity` 合計とする。未入庫は 0 とする。SCOPE-TBD-007/BD-017により、明細単位で累計＋今回数量が発注数量を超える要求は全体拒否、許容誤差0%。納品済みの新規入庫は禁止し、成功済み同一キー再送は既決冪等性規則に従う。

履歴は在庫・入出庫管理が登録する。受注管理と発注管理は、同じ操作の履歴を重ねて登録しない。BD-004。

## 7. 受注・発注の状態遷移

保存値は [データベース基本設計書](database-design.md) 第13節と同じである。画面表示名は BD-015 とする。

### 7.1 受注

| 保存値 | 要件上の区別 |
|---|---|
| `unallocated` | 引当前 |
| `allocated` | 引当済 |
| `shipped` | 出庫済 |
| `cancelled` | キャンセル済 |

```mermaid
stateDiagram-v2
  [*] --> unallocated: 受注登録
  unallocated --> allocated: 全明細の一括引当
  unallocated --> cancelled: 未出庫取消。履歴なし
  allocated --> shipped: 一括出庫
  allocated --> cancelled: 未出庫取消。引当解除
  shipped --> [*]
  cancelled --> cancelled: 再実行。数量と履歴は変えない
```

受注 4 状態と、引当・出庫・取消の 12 パターン:

| 現在状態 | 引当 | 出庫 | 取消 |
|---|---|---|---|
| `unallocated` | 可。成功時 `allocated`。履歴 `allocation` | 拒否。数量・状態・履歴は変えない | 可。`cancelled`。履歴なし |
| `allocated` | 拒否。数量・状態・履歴は変えない | 可。成功時 `shipped`。履歴 `shipment` | 可。引当解除して `cancelled`。履歴 `cancellation` |
| `shipped` | 拒否 | 拒否 | 拒否。出庫済み取消は MVP 対象外 |
| `cancelled` | 拒否 | 拒否 | 再実行。数量・履歴は変えない |

拒否は ROLLBACK する。再キャンセルは HTTP 200、在庫・業務データ・履歴を変更せず、新規の有効な冪等性キーでは成功結果のみ COMMIT する。同一キーは成功結果を再現し、異内容は拒否する（BD-022-D03）。

### 7.2 発注

| 保存値 | 要件上の区別 |
|---|---|
| `before_delivery` | 納品前 |
| `delivered` | 納品済み |

```mermaid
stateDiagram-v2
  [*] --> before_delivery: 発注登録
  before_delivery --> before_delivery: 一部入庫。いずれかの明細で累計が未達
  before_delivery --> delivered: 全明細の入庫済み数量が発注数量に達する
  delivered --> [*]
```

| 現在 | 操作 | 次状態 | 履歴 |
|---|---|---|---|
| なし | 発注登録 | `before_delivery` | なし |
| `before_delivery` | 入庫。累計未達 | `before_delivery` | `receipt` |
| `before_delivery` | 入庫。全明細が達する | `delivered` | `receipt` |
| `before_delivery` | 入庫。累計が発注数量を超える | 要求全体を拒否する（BD-017 決定済み） | なし |
| `delivered` | 追加入庫 | 要求全体を拒否する（BD-017 決定済み） | なし |

一部納品という独立状態、システム内承認、発注キャンセルは持たない。

## 8. 在庫引当処理

開始条件: 対象受注が `unallocated` であること。

正常系:

1. トランザクションを開始し、操作者 users 行 FOR UPDATE、認証・認可再確認、冪等性キー確保・既存成功結果確認を行う（失敗は ROLLBACK、正当な再送は業務処理せず終了）。
2. 新規キーの場合に受注ヘッダをロックする
3. 最新状態が `unallocated` であることを確認する
4. 対象在庫を `product_id` の昇順でロックする
5. ロック後の最新数量で、全明細の販売可能在庫が受注数量以上かを確認する
6. 引当在庫、明細の引当数量、受注状態を更新する
7. ロック後数量から増減を算出し、商品ごとに `allocated` と `available` の履歴を登録する
8. 増減数量の絶対値が一致することを確認する
9. COMMIT する

業務エラー:

- 状態が `unallocated` 以外、または在庫不足なら、数量・状態・履歴を変えずに ROLLBACK する

途中失敗:

- 全体を ROLLBACK する。履歴行も残さない

成功時の数量:

- 実在庫は変わらない
- 引当在庫は受注数量だけ増える
- 販売可能在庫は受注数量だけ減る
- 明細の `allocated_quantity` は受注数量と同じになる
- 受注状態は `allocated` になる

同一受注への二重引当は、ロック後の状態確認で拒否する。

## 9. キャンセル・引当解除処理

開始条件: 対象受注が存在すること。

正常系:

1. トランザクションを開始し、操作者 users 行 FOR UPDATE、認証・認可再確認、冪等性キー確保・既存成功結果確認を行う（失敗は ROLLBACK、正当な再送は業務処理せず終了）。
2. 新規キーの場合に受注ヘッダをロックする
3. 最新状態を確認する
4. `unallocated` なら状態だけ `cancelled` にし、履歴は登録しない
5. `allocated` なら在庫を `product_id` の昇順でロックする
6. ロック後の明細 `allocated_quantity` を戻す数量とする
7. 引当在庫を減らし、販売可能在庫の算出結果が増える
8. 明細の `allocated_quantity` を 0 にし、状態を `cancelled` にする
9. 商品ごとに `allocated` と `available` の履歴を登録する
10. COMMIT する

再キャンセル:

- 状態が `cancelled` なら、在庫・業務データ・履歴を変えず HTTP 200。新規の有効な冪等性キーの成功結果のみ COMMIT する

業務エラー:

- `shipped`、または引当・出庫との競合で状態が変わっていた場合は拒否し、ROLLBACK する

途中失敗:

- 全体を ROLLBACK する

引当済取消の数量:

- 実在庫は変わらない
- 引当在庫は戻した数量だけ減る
- 販売可能在庫は戻した数量だけ増える

再実行で数量を変えないことは EX-01 であり、NFR-REL-003 の同一入出庫には含めない。

## 10. 入庫処理

開始条件: 対象発注と対象明細が存在すること。

正常系:

1. トランザクションを開始し、操作者 users 行 FOR UPDATE、認証・認可再確認、冪等性キー確保・既存成功結果確認を行う（失敗は ROLLBACK、正当な再送は業務処理せず終了）。
2. 新規キーの場合に発注ヘッダをロックする
3. 最新の発注状態が `before_delivery` であることを確認する
4. 対象明細をロックし、対象発注に属することを確認する
5. 入庫数量が正の整数であることを確認する
6. 対象明細の `receipts` を集計し、最新の入庫済み数量を確認する。未入庫は 0 とする
7. 累計 + 今回数量が発注数量を超える場合は要求全体を拒否する（BD-017 決定済み）
8. 対象在庫をロックし、ロック後の最新数量を取得する
9. `receipts` 行を追加し、実在庫を増やす
10. 全明細の累計が発注数量に達したときだけ、発注状態を `delivered` にする
11. `on_hand` と `available` の履歴を登録する。`receipt_id` を設定する
12. 増減数量の絶対値が一致することを確認する
13. COMMIT する

業務エラー:

- 発注なし、明細不一致、数量不正、状態不正、超過となる入庫は、更新せず ROLLBACK する

途中失敗:

- 全体を ROLLBACK する

入庫では引当在庫を変えない。`purchase_order_items` に入庫済み数量は保存しない。`receipts` 1行を1業務操作とする。BD-011-POL-001。

## 11. 出庫処理

開始条件: 対象受注が `allocated` であること。

正常系:

1. トランザクションを開始し、操作者 users 行 FOR UPDATE、認証・認可再確認、冪等性キー確保・既存成功結果確認を行う（失敗は ROLLBACK、正当な再送は業務処理せず終了）。
2. 新規キーの場合に受注ヘッダをロックする
3. 最新状態が `allocated` であることを確認する
4. 全明細で `allocated_quantity = quantity` であることを確認する
5. 対象在庫を `product_id` の昇順でロックする
6. ロック後の最新数量で、実在庫と引当在庫が足りることを確認する
7. 実在庫と引当在庫を減らし、明細の引当数量を 0 にする
8. `shipments` を1件登録する
9. 受注状態を `shipped` にする
10. 商品ごとに `on_hand` と `allocated` の履歴を登録する
11. 増減数量の絶対値が一致することを確認する
12. COMMIT する

業務エラー:

- 状態が `allocated` 以外、引当数量の不一致、数量不足なら、更新せず ROLLBACK する

途中失敗:

- 全体を ROLLBACK する

出庫では販売可能在庫は変わらない。`available` の履歴行は作らない。MVP では部分出庫を行わない。二重出庫は、ロック後の状態確認と `shipments.order_id` の UNIQUE で防ぐ方針とする。実装後の確認は BD-021 とする。

## 12. トランザクション・排他制御

BD-010 の方針を維持する。詳細なロック順序は [データベース基本設計書](database-design.md) 第15節、第16節を正とする。

- READ COMMITTED
- 操作者 users 行を FOR UPDATE し、認証・認可を再確認し終了まで保持する。その後、冪等性キー、受注ヘッダをロックする
- 入庫は認証系ロック・冪等性キーの後、発注ヘッダと対象明細をロックする
- 在庫は `product_id` の昇順でロックする
- ロック後に最新状態と数量を確認する
- 在庫更新、状態更新、入出庫記録、履歴、冪等性成功結果を同一トランザクションに含める
- 失敗時は全体を ROLLBACK する
- 業務エラー、再キャンセル、途中失敗でも、BEGIN 後はトランザクションを終了する
- デッドロックの発生可能性を下げる。完全防止は実装前に保証しない

履歴登録は、数量更新の後、COMMIT の前に行う。途中で失敗した場合、履歴行も残さない。

リトライ回数、待機、エラー応答は BD-012 と BD-021 で決める。

## 13. 在庫変更履歴設計

SCOPE-TBD-008 は、変更された数量区分ごとに1レコード登録すると決定済み（Decision 01）。Operation IDで同じ操作の履歴を関連付ける。

スコープ第4.5節の必須項目は、対象 SKU、変更日時、変更者、変更理由、変更数量、変更前数量、変更後数量である。本書の定義はこれらを削除しない。

第4.5節の入庫行は、実在庫の前後と増えた数量を必須とし、引当在庫は変わらないと書いている。今回の決定は、それに加えて販売可能在庫の履歴行を残すことである。販売可能在庫は保存列ではないが、履歴上の前後値として追跡する。スコープ本文は更新しない。

### 13.1 業務操作ごとの履歴

| 操作 | 登録する `quantity_type` | `reason` |
|---|---|---|
| 入庫 | `on_hand`、`available` | `receipt` |
| 引当 | `allocated`、`available` | `allocation` |
| 出庫 | `on_hand`、`allocated` | `shipment` |
| 引当済取消 | `allocated`、`available` | `cancellation` |
| 未引当取消 | 登録しない | なし |
| 失敗・ROLLBACK | 登録しない | なし |
| キャンセル再実行 | 登録しない | なし |

複数 SKU の受注では、同じ `operation_id` のまま、商品ごとに必要な数量区分の行を登録する。

### 13.2 確定カラム定義

DB設計1.1第10.5節と同じ確定定義。

| 論理名 | 物理名 | データ型 | PK/FK | NULL | UNIQUE | CHECK | 役割 |
|---|---|---|---|---|---|---|---|
| 履歴ID | `id` | BIGINT IDENTITY | PK | 不可 | PK | なし | 内部識別子 |
| 操作ID | `operation_id` | UUID | なし | 不可 | `(operation_id, product_id, quantity_type)` | なし | 1業務操作のグループ |
| 商品ID | `product_id` | BIGINT | FK | 不可 | 同上 | なし | 対象 SKU |
| 受注ID | `order_id` | BIGINT | FK | 可 | なし | 理由により制御 | 受注系 |
| 入庫ID | `receipt_id` | BIGINT | FK | 可 | なし | 理由により制御 | 入庫 |
| 数量区分 | `quantity_type` | VARCHAR | なし | 不可 | 同上 | `on_hand` / `allocated` / `available` | 変わった数量 |
| 変更理由 | `reason` | VARCHAR | なし | 不可 | なし | `receipt` / `allocation` / `shipment` / `cancellation` | FR-010 |
| 変更前数量 | `before_qty` | INTEGER | なし | 不可 | なし | `>= 0` | 変更前 |
| 変更数量 | `change_qty` | INTEGER | なし | 不可 | なし | `<> 0` | 増減 |
| 変更後数量 | `after_qty` | INTEGER | なし | 不可 | なし | `>= 0` | 変更後 |
| 変更者 | `changed_by` | BIGINT | FK | 不可 | なし | なし | `users.id` |
| 変更日時 | `changed_at` | TIMESTAMPTZ | なし | 不可 | なし | なし | UTC |

追加の CHECK:

- `after_qty = before_qty + change_qty`
- `receipt` では `receipt_id` 必須、`order_id` は NULL
- `allocation` / `shipment` / `cancellation` では `order_id` 必須、`receipt_id` は NULL
- `order_id` と `receipt_id` の両方 NULL、または両方設定は禁止

理由・数量区分は許可値CHECK。一般入力の255文字はSTEP 8-Dで決定済み。

公式制約:

- PostgreSQL の UUID は 16バイトの識別子を格納する型である
- TIMESTAMPTZ は時点を保存し、元のタイムゾーン名は保持しない

### 13.3 理由・数量区分・増減・外部キーの整合

| reason | quantity_type | change_qty | order_id | receipt_id |
|---|---|---|---|---|
| `receipt` | `on_hand` | 正 | NULL | 必須 |
| `receipt` | `available` | 正 | NULL | 必須 |
| `allocation` | `allocated` | 正 | 必須 | NULL |
| `allocation` | `available` | 負 | 必須 | NULL |
| `shipment` | `on_hand` | 負 | 必須 | NULL |
| `shipment` | `allocated` | 負 | 必須 | NULL |
| `cancellation` | `allocated` | 負 | 必須 | NULL |
| `cancellation` | `available` | 正 | 必須 | NULL |

単一行 CHECK で守るもの:

- 数量の非負、増減の非ゼロ、前後差の一致
- 数量区分と理由の許可値
- 理由と数量区分の組み合わせ
- 理由と増減方向
- 理由と `order_id` / `receipt_id` の NULL 制御

トランザクションと業務ロジックで守るもの:

- 履歴の `product_id` と、受注明細または入庫先明細の商品が一致すること
- 1操作で必要な数量区分が揃っていること
- 対になる履歴の増減数量の絶対値が一致すること
- `available` の前後値が、同時点の実在庫と引当から算出した値と一致すること
- 同一 `operation_id` 内で、理由、操作者、関連取引が一致すること
- 同一 `operation_id` 内の対象商品が、その取引に含まれること
- 発注 ID を `receipts` と `purchase_order_items` 経由で取得できること
- 失敗時に履歴が残らないこと

`purchase_order_id` は履歴行に保存せず、receiptから取得する。BD-010-TBD-010決定済み。

### 13.4 履歴関連の関係

```mermaid
erDiagram
  products ||..o{ inventory_movements : recorded
  users ||..o{ inventory_movements : changes
  orders |o..o{ inventory_movements : allocated_or_shipped
  receipts |o..o{ inventory_movements : received
```

| 関係 | 読み方 |
|---|---|
| `products` と履歴 | 履歴は商品を必須とする。商品は履歴 0 件でもよい |
| `users` と履歴 | 履歴は変更者を必須とする。利用者は履歴 0 件でもよい |
| `orders` と履歴 | 履歴 1 行は受注を 0 または 1 件持つ。受注は履歴 0 件以上 |
| `receipts` と履歴 | 履歴 1 行は入庫を 0 または 1 件持つ。入庫は履歴 0 件以上 |

関係はいずれも非識別である。履歴行は独立した `id` を持つ。全体 ER 図の更新は、`database-design.md` の変更管理で行う。

### 13.5 インデックス候補

必要最小限の B-tree を基本とする。実装後の測定で見直す。

| 候補 | 理由 |
|---|---|
| PK `id` | 行の特定 |
| UNIQUE `(operation_id, product_id, quantity_type)` | 重複防止。先頭列 `operation_id` の検索にも使える |
| `ix_inventory_movements_product_id_changed_at` | 履歴一覧。BD-010 の候補を維持 |
| `ix_inventory_movements_order_id` | 受注からの履歴参照 |
| `ix_inventory_movements_receipt_id` | 入庫からの履歴参照 |

PK と UNIQUE が作るインデックスと重複する単一列インデックスは作らない。

## 14. Operation IDと関連付け

決定済み:

- `operation_id` は UUID、NOT NULL
- 1回の論理的な業務操作につき1つの ID を使う
- 同じ操作の関連履歴を同じ ID でグループ化する
- UNIQUE は `(operation_id, product_id, quantity_type)`
- 同一操作内の同一商品・同一数量区分は1行にまとめる
- アプリケーションが UUID を生成する。BD-011-POL-002
- 入庫は `receipts` 1行を1業務操作とする。BD-011-POL-001

同一 `operation_id` 内の履歴は、理由、操作者、関連取引が一致し、対象商品がその取引に含まれること。この整合は業務ロジックで保証する。

Operation ID と冪等性キーは目的が異なる。

| 項目 | Operation ID | 冪等性キー |
|---|---|---|
| 目的 | 同一操作の履歴をまとめる | API の二重実行を防ぐ |
| 保持場所 | `inventory_movements.operation_id` | BD-012 で決める |
| 本書での扱い | 履歴設計として採用 | 詳細は引き継ぐ |

同じ `operation_id` の再送を許すかどうかは、BD-012 の冪等性設計に含める。複数明細の一括入庫 API も BD-012 で検討する。

## 15. 履歴保護・DB権限

決定済み。Decision 05。

- Append-only を採用する
- 通常のアプリ用 DB ロールには、履歴テーブルの SELECT と INSERT を許可する
- UPDATE、DELETE、TRUNCATE は許可しない
- DDL を実行できる所有者・管理権限は、アプリ用ロールに付与しない
- 管理・マイグレーション用ロールを分離する
- 履歴の更新・削除 API を提供しない
- Admin と Staff の業務権限と、DB ロールは区別する

特権管理者による改ざんまで完全に防止できる、とは書かない。バックアップからの改ざん検知や、DB 所有者の操作制限は、BD-018 と運用設計の範囲とする。

在庫訂正、棚卸し、返品は今回追加しない。それらが将来必要になった場合も、既存履歴の書き換えではなく、新しい履歴行の追加として検討する。

この方針は NFR-SEC-005 の AWS IAM 最小権限とは別である。追跡は Decision 05 とする。

## 16. データ整合性の検証

初期は自動テストによって突合する。同じ時点の整合したデータを比較する。不整合を検出しても、自動修復は行わない。定期バッチと異常通知は将来の候補とする。

検証対象:

| ID | 内容 |
|---|---|
| BD-011-CHK-001 | 現在の実在庫 = 初期値 + `on_hand` の履歴増減合計 |
| BD-011-CHK-002 | 現在の引当在庫 = 初期値 + `allocated` の履歴増減合計 |
| BD-011-CHK-003 | 商品単位の、状態が `allocated` の受注明細の引当数量合計 = 現在の引当在庫 |
| BD-011-CHK-004 | 販売可能在庫 = 実在庫 − 引当在庫 |
| BD-011-CHK-005 | 現在の販売可能在庫 = 初期値 + `available` の履歴増減合計 |
| BD-011-CHK-006 | 履歴の `available` 前後値が、同時点の実在庫と引当から算出した値と一致する |
| BD-011-CHK-007 | 1業務操作で必要な履歴行が揃っている |
| BD-011-CHK-008 | 同一 `operation_id`、同一商品、同一数量区分の履歴が重複していない |
| BD-011-CHK-009 | 対になる履歴の増減数量の絶対値が一致する |

初期値は、商品登録時の 0 とする。突合の実装と実行タイミングは BD-021 とする。本書の段階では未実施であり、成功扱いにしない。

## 17. 異常系・エラー処理方針

| 事象 | 数量 | 状態 | 履歴 | 扱い |
|---|---|---|---|---|
| 在庫不足の引当 | 変えない | `unallocated` のまま | 登録しない | 想定済み業務エラー。ROLLBACK。詳細応答は BD-012 |
| 不正な状態での引当・出庫 | 変えない | 変えない | 登録しない | 想定済み業務エラー。ROLLBACK |
| 出庫済み受注の取消 | 変えない | 変えない | 登録しない | MVP 対象外として拒否。ROLLBACK |
| キャンセル再実行 | 変えない | `cancelled` のまま | 登録しない | 想定済み。HTTP 200。新規の有効な冪等性キーの成功結果のみ COMMIT（BD-022-D03） |
| 途中失敗 | 処理前へ戻す | 処理前へ戻す | 残さない | ROLLBACK。NFR-REL-001 |
| 同時引当で後勝ちできない側 | 変えない | 変えない | 登録しない | 想定済み。NFR-REL-002 |
| 複数回入庫 | 実納品数だけ増える | 累計に応じて更新 | `receipt` | 想定済みの正常または準正常 |
| 同一入出庫の再実行 | 変えない | 変えない | 増やさない方針 | 同一条件は BD-021。NFR-REL-003 |
| 超過入庫 | 成立させない | 変えない | 登録しない | 採否は BD-017 |
| 権限不足や制約違反による失敗 | 処理前へ戻す | 処理前へ戻す | 残さない | システム障害または異常系。ROLLBACK |

エラーコード、HTTP ステータス、利用者向け文言は BD-012 と BD-015 とする。

## 18. Mermaidによる業務フロー

API の URL と HTTP ステータスは書かない。ロックと更新の共通部分は、履歴登録フローに寄せる。共通前処理は操作者 users 行 FOR UPDATE・認証認可再確認・冪等性キー確保である。失敗は ROLLBACK、正当な既存キー再送は業務処理を行わずトランザクション終了後に保存結果を返す。各図は新規キーの場合の業務処理を示す。BEGIN 後の拒否・途中失敗は ROLLBACK。再キャンセルは業務更新なしで冪等性結果のみ COMMIT（新規有効キー）する。

### 18.1 在庫引当フロー

```mermaid
flowchart TD
  start[引当開始] --> beginTx[BEGIN]
  beginTx --> pre[users 行ロック・再確認・冪等性キー確保]
  pre --> lockOrder[受注ヘッダをロック]
  lockOrder --> checkStatus{状態は unallocated か}
  checkStatus -->|いいえ| reject[更新しない]
  reject --> rollback1[ROLLBACK]
  checkStatus -->|はい| lockInv[在庫を product_id 昇順でロック]
  lockInv --> readQty[ロック後の最新数量を取得]
  readQty --> checkQty{全明細の販売可能在庫が足りるか}
  checkQty -->|いいえ| rollback2[ROLLBACK。履歴なし]
  checkQty -->|はい| update[引当数量と状態を更新]
  update --> hist[allocated と available の履歴を登録]
  hist --> fail{途中失敗か}
  fail -->|はい| rollback3[ROLLBACK]
  fail -->|いいえ| commit[COMMIT]
```

### 18.2 キャンセル・引当解除フロー

```mermaid
flowchart TD
  start[取消開始] --> beginTx[BEGIN]
  beginTx --> pre[users 行ロック・再確認・冪等性キー確保]
  pre --> lockOrder[受注ヘッダをロック]
  lockOrder --> checkStatus{最新状態}
  checkStatus -->|cancelled| noop[数量と履歴は変えない]
  noop --> commitNoop[新規有効キーの冪等性結果のみ COMMIT / HTTP 200]
  checkStatus -->|shipped| reject[拒否]
  reject --> rollbackReject[ROLLBACK]
  checkStatus -->|unallocated| cancelOnly[状態だけ cancelled。履歴なし]
  cancelOnly --> commit1[COMMIT]
  checkStatus -->|allocated| lockInv[在庫を product_id 昇順でロック]
  lockInv --> readQty[明細の allocated_quantity と在庫数量を取得]
  readQty --> release[引当解除と状態更新]
  release --> hist[allocated と available の履歴を登録]
  hist --> fail{途中失敗か}
  fail -->|はい| rollbackFail[ROLLBACK]
  fail -->|いいえ| commit2[COMMIT]
```

### 18.3 入庫処理フロー

```mermaid
flowchart TD
  start[入庫開始] --> beginTx[BEGIN]
  beginTx --> pre[users 行ロック・再確認・冪等性キー確保]
  pre --> lockPo[発注ヘッダをロック]
  lockPo --> checkPo{状態は before_delivery か}
  checkPo -->|いいえ| reject1[更新しない]
  reject1 --> rollback1[ROLLBACK]
  checkPo -->|はい| checkItem{明細は対象発注に属するか}
  checkItem -->|いいえ| rollback2[ROLLBACK]
  checkItem -->|はい| checkQty{入庫数量は正の整数か}
  checkQty -->|いいえ| rollback3[ROLLBACK]
  checkQty -->|はい| sumReceipts[最新累計を集計。未入庫は 0]
  sumReceipts --> checkOver{累計 + 今回数量が発注数量を超えるか}
  checkOver -->|はい| hold[要求全体を拒否する（BD-017 決定済み）]
  hold --> rollback4[ROLLBACK]
  checkOver -->|いいえ| lockInv[在庫をロックし最新数量を取得]
  lockInv --> insertReceipt[receipts を追加し実在庫を増やす]
  insertReceipt --> checkDone{全明細の累計が発注数量に達したか}
  checkDone -->|はい| delivered[状態を delivered にする]
  checkDone -->|いいえ| keep[before_delivery のまま]
  delivered --> hist[on_hand と available の履歴を登録]
  keep --> hist
  hist --> fail{途中失敗か}
  fail -->|はい| rollback5[ROLLBACK]
  fail -->|いいえ| commit[COMMIT]
```

### 18.4 出庫処理フロー

```mermaid
flowchart TD
  start[出庫開始] --> beginTx[BEGIN]
  beginTx --> pre[users 行ロック・再確認・冪等性キー確保]
  pre --> lockOrder[受注ヘッダをロック]
  lockOrder --> checkStatus{状態は allocated か}
  checkStatus -->|いいえ| reject[更新しない]
  reject --> rollback1[ROLLBACK]
  checkStatus -->|はい| checkAlloc{全明細で allocated_quantity = quantity か}
  checkAlloc -->|いいえ| rollback2[ROLLBACK]
  checkAlloc -->|はい| lockInv[在庫を product_id 昇順でロック]
  lockInv --> readQty[ロック後の最新数量を取得]
  readQty --> checkInv{実在庫と引当が足りるか}
  checkInv -->|いいえ| rollback3[ROLLBACK]
  checkInv -->|はい| update[実在庫と引当を減らし shipments を登録]
  update --> hist[on_hand と allocated の履歴を登録]
  hist --> fail{途中失敗か}
  fail -->|はい| rollback4[ROLLBACK]
  fail -->|いいえ| commit[COMMIT]
```

### 18.5 在庫変更履歴登録フロー

```mermaid
flowchart TD
  start[数量更新の成功後] --> changed{変わった数量区分があるか}
  changed -->|いいえ| skip[履歴を登録しない]
  changed -->|はい| readQty[ロック後数量から before と after を確定]
  readQty --> calc[change_qty = after_qty - before_qty]
  calc --> abs{対になる増減の絶対値が一致するか}
  abs -->|いいえ| rollback[ROLLBACK]
  abs -->|はい| opid[同じ operation_id を使う]
  opid --> rows[商品ごと、数量区分ごとに1行]
  rows --> check[CHECK と UNIQUE を満たす]
  check --> insert[INSERT]
  insert --> done[COMMIT へ進む]
  skip --> done
```

INSERT 失敗時は全体を ROLLBACK する。

### 18.6 主要業務のシーケンス図

```mermaid
sequenceDiagram
  actor User
  participant App as アプリ
  participant DB as PostgreSQL
  User->>App: 引当を依頼
  App->>DB: BEGIN / users 行 FOR UPDATE
  App->>App: 認証認可再確認
  App->>DB: 冪等性キー確保
  App->>DB: 受注ヘッダをロックし状態確認
  App->>DB: 在庫を product_id 昇順でロック
  App->>DB: ロック後の最新数量を確認
  App->>DB: 数量と状態を更新
  App->>DB: 履歴を INSERT
  App->>DB: 冪等性成功結果保存 / COMMIT
  App-->>User: 引当結果
```

出庫と取消も、受注ヘッダを先にロックする。入庫は認証系ロック・冪等性キーの後、発注ヘッダと対象明細をロックする。業務エラーと途中失敗では ROLLBACK する。

### 18.7 同時引当・競合時のシーケンス図

```mermaid
sequenceDiagram
  participant A as 操作A
  participant B as 操作B
  participant DB as PostgreSQL
  A->>DB: BEGIN / users A 行ロック・再確認・キー確保・受注Aロック
  B->>DB: BEGIN / users B 行ロック・再確認・キー確保・受注Bロック
  A->>DB: 在庫を product_id 昇順でロック
  B->>DB: 同じ在庫のロック待ち
  A->>DB: ロック後の数量で引当
  A->>DB: 履歴を登録して COMMIT
  B->>DB: ロック取得後に最新数量を確認
  alt 残数量が足りる
    B->>DB: 引当と履歴を登録して COMMIT
  else 残数量が足りない
    B->>DB: ROLLBACK。数量と履歴は変えない
  end
```

同一操作者の場合は users 行ロックで直列化する。別操作者の同一受注への同時操作は認証系ロック・キー確保後に受注ヘッダで直列化する。READ COMMITTED では、ロックしていない行の再読込で値が変わり得る。判定はロック後の最新値で行う。同時実行の合格条件は BD-021 とする。同時引当そのものはシステム障害ではない。

## 19. テスト観点・要件との対応

リスクベースドテストを採用する。重点は、数量整合、原子性、同時実行、二重反映、履歴の完全性、履歴保護である。具体的なテスト実装、CI 設定、合格条件は BD-021 とする。PostgreSQL の排他制御は、モックだけでなく実 DB を使った結合テストを検討する。未実装・未実施のテストは成功扱いにしない。

### 19.1 正常系・準正常系・異常系

| 区分 | 観点 |
|---|---|
| 正常系 | 入庫、引当、出庫、引当済取消が、数量・状態・履歴を同時に更新する |
| 準正常系・想定済み業務エラー | 一部入庫、複数回入庫、在庫不足、不正状態、再キャンセル、同時引当で片方が不成立、境界値 |
| 異常系・システム障害 | 途中失敗、ROLLBACK、制約違反、権限不足による更新失敗 |

同時引当と複数回入庫は、想定済みの業務・品質条件として扱う。システム障害にはしない。

### 19.2 重点観点

| テスト観点ID | 観点 | 区分 |
|---|---|---|
| BD-011-TV-001 | 在庫数量の整合性 | 正常系 |
| BD-011-TV-002 | トランザクションの原子性 | 異常系・システム障害 |
| BD-011-TV-003 | ロールバック後に履歴が残らない | 異常系・システム障害 |
| BD-011-TV-004 | 同時引当で販売可能在庫を負にしない | 準正常系・想定済み業務エラー |
| BD-011-TV-005 | 二重入庫・二重出庫を二度反映しない | 準正常系・想定済み業務エラー |
| BD-011-TV-006 | 状態遷移が許可された 12 パターンどおりである | 正常系、準正常系 |
| BD-011-TV-007 | 数量 0、不足直前、ちょうどの境界値 | 準正常系・想定済み業務エラー |
| BD-011-TV-008 | 業務エラーで数量と履歴が変わらない | 準正常系・想定済み業務エラー |
| BD-011-TV-009 | 1操作の履歴が数量区分ごとに揃い、増減の絶対値が一致する | 正常系 |
| BD-011-TV-010 | アプリ用ロールが履歴を更新・削除できない | 異常系・システム障害 |
| BD-011-TV-011 | 販売可能在庫が初期値 + `available` 履歴合計と一致する | 正常系 |

### 19.3 要件との対応

| 要件ID | 設計ID | テスト観点ID |
|---|---|---|
| FR-005 | BD-011-DES-010 入庫 | BD-011-TV-001、BD-011-TV-005、BD-011-TV-009 |
| FR-007 | BD-011-DES-008 引当 | BD-011-TV-001、BD-011-TV-004、BD-011-TV-006 |
| FR-008 | BD-011-DES-011 出庫 | BD-011-TV-001、BD-011-TV-005、BD-011-TV-006 |
| FR-009 | BD-011-DES-008 在庫不足 | BD-011-TV-004、BD-011-TV-007、BD-011-TV-008 |
| FR-010 | BD-011-DES-013 履歴 | BD-011-TV-009、BD-011-CHK-007 |
| FR-004 | BD-011-DES-007 発注状態 | BD-011-TV-006 |
| FR-017 | BD-011-DES-007 受注状態 | BD-011-TV-006 |
| EX-01 | BD-011-DES-009 取消 | BD-011-TV-006、BD-011-TV-008 |
| NFR-REL-001 | BD-011-DES-012 原子性 | BD-011-TV-002、BD-011-TV-003 |
| NFR-REL-002 | BD-011-DES-012 同時実行 | BD-011-TV-004 |
| NFR-REL-003 | BD-011-DES-012 二重反映 | BD-011-TV-005 |
| NFR-SEC-010 | BD-011-DES-013 在庫履歴 | BD-011-TV-009 |
| スコープ第4.5節 | BD-011-DES-013 記録項目 | BD-011-TV-009 |
| SCOPE-TBD-008 | BD-011-DES-013 記録単位 | BD-011-TV-009 |
| Decision 05 | BD-011-DES-015 履歴保護 | BD-011-TV-010 |

正式な RTM と詳細テストケースは BD-021 で整備する。上表は主要対応である。NFR-SEC-005 は AWS IAM の要件であり、本表には含めない。

## 20. 未決事項・後続タスクへの引継ぎ

| ID | 内容 | 担当 | 影響範囲 | 確定時期 |
|---|---|---|---|---|
| 複数明細入庫 API | 発注明細1件単位、複数一括はMVP対象外 | プロジェクト責任者 | API | 決定済みBD-012 |
| BD-010-TBD-001 | VARCHAR(255)一般入力、理由/数量区分は許可値 | プロジェクト責任者 | DB/API | STEP 8-D決定済み |
| 冪等性キー | 六操作必須、24時間・最大3回再試行 | プロジェクト責任者 | API/DB | STEP 8-D決定済み |
| エラー応答 | 業務エラーの返し方 | プロジェクト責任者 | API、画面 | BD-012、BD-015 |
| NFR-TBD-010 | PostgreSQLセッション | プロジェクト責任者 | changed_by | BD-014決定済み |
| 認可詳細 | 固定RBAC、最新認可再確認 | プロジェクト責任者 | 業務操作 | BD-014決定済み |
| 表示名 | 理由と数量区分の画面表示 | プロジェクト責任者 | 履歴一覧 | BD-015 |
| SCOPE-TBD-007 | 超過入庫 | プロジェクト責任者 | 全体拒否、許容誤差0%、履歴不変 | 決定済みBD-017 |
| 履歴の保全 | バックアップと復旧後の突合 | プロジェクト責任者 | 履歴テーブル | BD-018 |
| NFR-TBD-009 | 在庫履歴以外の監査ログ | プロジェクト責任者 | 運用ログ | BD-019 |
| NFR-TBD-016 | 同一入出庫の条件 | プロジェクト責任者 | 同一利用者・操作・Idempotency Key | 決定済みBD-021-D01 |
| BD-004-TBD-006 | リトライ回数、エラー応答 | プロジェクト責任者 | API、テスト | BD-012、BD-021 |
| 定期突合 | バッチと異常通知 | プロジェクト責任者 | 運用 | 将来候補 |
| BD-CHANGE-002 | 関連設計書への反映 | プロジェクト責任者 | BD-010 1.0 ほか | 変更管理の承認後 |
| ADR | 履歴方針の記録 | プロジェクト責任者 | `docs/adr/` | 別承認後 |
| Issue #28 | Closed、文書1.0個別Approved | プロジェクト責任者 | 進捗管理 | STEP 8-D反映済み |

### 20.1 database-design.md 1.0 との変更差分

| 対象 | 1.0 の記載 | 本書の決定案 |
|---|---|---|
| SCOPE-TBD-008 | 記録単位は未決 | 数量区分ごとに1レコード |
| BD-010-TBD-010 | 受注・発注 FK は検討中 | `order_id` と `receipt_id` を採用。`purchase_order_id` は持たない |
| BD-010-TBD-011 の履歴理由 | 物理値は未決 | `receipt` / `allocation` / `shipment` / `cancellation` |
| `operation_id` | なし | UUID、NOT NULL |
| `receipt_id` | なし | FK、理由により NULL 制御 |
| `quantity_type` | 記録単位による。案 | NOT NULL。`on_hand` / `allocated` / `available` |
| `reason` | 案。物理値は BD-011 | NOT NULL。上記 4 値 |
| CHECK | 一部が案 | 前後差、理由と数量区分、増減方向、FK の NULL 制御 |
| UNIQUE | なし | `(operation_id, product_id, quantity_type)` |
| 全体 ER 図 | 履歴から受注・入庫への線なし | `orders |o..o{`、`receipts |o..o{` を追加する案 |

### 20.2 変更管理Issue案

既存の変更管理 Issue は #54 BD-CHANGE-001 だけである。対象は S3 Gateway Endpoint であり、BD-CHANGE-002 と重複しない。今回は起票しない。

候補名: BD-CHANGE-002：BD-011決定に伴う関連設計書の更新

- 対象候補: `database-design.md`。必要ならスコープ第4.5節、機能要件の SCOPE-TBD-008 記述、構成設計の履歴記述
- 完了条件: BD-011 の決定と関連文書の記述が一致していること
- 関連: #27、#28
- `database-design.md` の Version 更新案: 変更管理承認後に 1.0 から 1.1

### 20.3 ADR案

`docs/adr/` は未作成である。今回はファイルを作らない。

| 案 | 判断 | 代替案 |
|---|---|---|
| ADR-001 | 履歴は数量区分ごとに1行 | 1操作1行 |
| ADR-002 | `operation_id` は UUID。冪等性キーと分ける | 履歴 ID だけで追跡する |
| ADR-003 | 発注 FK は持たず `receipt_id` を使う | `purchase_order_id` を持つ |
| ADR-004 | 履歴は Append-only。アプリ用ロールは SELECT / INSERT | アプリから訂正更新を許す |

## 21. BD-011の完了条件との対応

WBS と Issue #28 の完了条件は、責任者が採用または保留を記録することである。成果物は SCOPE-TBD-008 の決定案である。

| 完了条件 | 本書での対応 |
|---|---|
| 1件にまとめるか数量ごとに分けるかを決める | Decision 01。数量区分ごとに1レコード |
| 責任者が採用または保留を記録する | 責任者STEP 8-D A、Version 1.0 Approved |
| 成果物が SCOPE-TBD-008 の決定案である | 第4章、第13章（確定済み） |

追加で検討した設計範囲:

| 追加範囲 | 本書での対応 |
|---|---|
| 在庫数量と業務ルール | 第5章、第6章 |
| 状態遷移と各処理 | 第7章〜第11章 |
| 履歴定義と保護 | 第13章〜第15章 |
| フローとテスト観点 | 第18章、第19章 |

## 22. レビュー指摘事項の対応結果

| ID | 指摘 | 0.2 での対応 |
|---|---|---|
| Major-001 | ER 図のカーディナリティ | `orders` と `receipts` を `|o..o{` にし、NULL 制御と CHECK に揃えた |
| Major-002 | 状態遷移・業務フロー | 受注 12 パターン、正常系・業務エラー・途中失敗、ROLLBACK、入庫確認、ヘッダ先行ロックを記載した |
| Major-003 | 引当数量・履歴の整合性 | 出庫時の数量一致、解除時の明細数量、ロック後数量、増減の絶対値、同一 Operation ID の整合を記載した |
| Major-004 | 変更管理と未決事項 | BD-010 差分、スコープ第4.5節との関係、Issue 案、ADR 案を記載した |
| Minor-001 | 整合性検証 | 販売可能在庫を初期値 + `available` 履歴合計でも突合する |
| Minor-002 | テスト分類 | 正常系、準正常系・想定済み業務エラー、異常系・システム障害を分けた |
| Minor-003 | 要件トレーサビリティ | NFR-SEC-005 を外し、履歴保護は Decision 05、在庫履歴は FR-010 と NFR-SEC-010 で追跡する |

旧版0.2時点の記録。現在は1.0 Approved、Issue #28 は既存Closedのまま。実装・テスト未実施。

## 参考

- 機能要件の数量規則は、承認済み要件として維持する
- 構成設計 0.3 の「履歴を1回だけ登録する」は、1業務操作で履歴登録を重複させないこととして読む。数量区分ごとの複数行とは矛盾させない
- 構成設計 0.3 の「販売可能在庫を更新する」は、算出結果の変化として読む
- `database-design.md` 1.0 の「履歴一式」は、本書では数量区分ごとの行の集合として具体化する
- 計画書、WBS、要件、BD-004、BD-010 の本文は更新しない

## BD-022 関連変更の記録（2026-12-30）

BD-011 の履歴記録単位は決定済み。業務更新は users の認証・認可再確認、冪等性情報、対象受注/発注ヘッダー、在庫（product_id 昇順）の順で取得する。詳細の統合は #66 と #83 で確認。再キャンセルを NFR-REL-003 と混同せず EX-01 として検証する。

関連 Issue: #83、#66。この変更は既決定事項の本文反映であり、新しい業務要件の承認、実装・実環境の検証、Issue の完了を意味しない。以前の版の履歴・参考試算は当時の記録として維持する。


## BD-022 STEP 7 再レビュー差分（2026-12-30）

BD-014-P18 / BD-017 の認証系ロック先行・有効キー再送・成功結果保存を本文と図へ反映。各処理の COMMIT 前に API 設計第7節の成功結果保存を行う。図の完全なレンダリングと実DBテスト、正式承認は未実施。

## BD-022 STEP 8-B 参照整合（0.5）

機能要件0.7・非機能要件1.0・スコープ0.5の個別承認に合わせ、決定済み事項の未決表記を統合した。履歴・ロック・API契約の確認は#66/#71/#83。仕様の新規変更・設計の個別承認は行わない。

現行参照版は[基本設計レビュー記録の文書一覧](basic-design-review.md)を正とする。旧版の参照・承認履歴は当時の記録。本文の追加差分は個別承認待ち（Draft）。

## BD-022 STEP 8-D 個別承認（2026-12-30）
1.0 Approved。17テーブルと履歴8組合せCHECKをDB1.1と統一。六操作は認証/認可再確認（操作者users行FOR UPDATE、必要なsession）→キー→親ヘッダ→明細（入庫対象）→在庫product_id昇順→更新・履歴・成功応答COMMIT。同じ有効キーは保存済み結果を返す（認可再確認必須）、異内容/期限切れ409。再取消は200、新規キーは冪等性情報のみCOMMIT、業務/在庫/履歴不変、operation_id=null。初回未引当取消も履歴なし、operation_id=null。超過入庫全体拒否、納品済み新規入庫拒否。販売可能在庫はSQL都度算出。現在の操作者表示名はusers参照で返し履歴行は不変。実装・DB制約/同時実行試験は後続。
