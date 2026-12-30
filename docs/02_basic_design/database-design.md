# データベース基本設計書

- 文書ID: BD-DOC-010
- 文書名: データベース基本設計書
- Version: 1.2
- Status: Approved（2026-12-30、BD-022 STEP 8-E 責任者A・設計静的再検証。実装・実試験・全体承認は別）
- タスクID: BD-010
- 関連Issue: BD-010（[#27](https://github.com/YuyaK0409/Inventory-Management--System/issues/27)）
- 根拠: [プロジェクト計画書](../00_project/project-plan.md) 1.1、[WBS](../00_project/wbs.md) 0.5、[スコープ](../01_requirements/scope.md) 0.4、[機能要件](../01_requirements/functional-requirements.md) 0.5、[非機能要件](../01_requirements/non-functional-requirements.md) 0.5、[To-Be](../01_requirements/to-be.md) 0.4 Draft、[システム構成設計書](system-architecture.md) 0.3 承認済み、[AWSサービス選定書](aws-service-selection.md) 0.3 承認済み、[コンピューティング・ストレージ設計書](compute-storage-design.md) 0.3 Draft、[環境設計書](environment-design.md) 0.1 Draft
- 作成日: 2026-12-23

本書は BD-010 のデータベース基本設計である。WBS の完了条件は、Must の数量三区分が読めることである。アプリケーションコード、DDL、Alembic 実装、AWSリソースの作成、DB への変更は対象外である。履歴の記録単位は BD-011、API と冪等性は BD-012、認証は BD-013、認可は BD-014、超過入庫は BD-017 で全体拒否、バックアップ手順は BD-018、同時実行テストは BD-021 で扱う。

文中の区分は次のとおりとする。

- 決定済み: 責任者が BD-010 の設計方針として示した事項、または承認済み要件・選定・構成
- 提案: 後続タスクで採否を見直す案。本書の承認済み決定とは分けて書く
- 未決: 後続タスクまたは責任者が決める事項
- 公式制約: 公式資料で確認した PostgreSQL 等の動作。本書の承認事項とは分けて書く

現行の正本は本書1.1、関連文書の現行版は基本設計レビュー記録の一覧を参照。旧版の承認履歴は維持する。

## 1. 文書管理情報・改訂履歴

| 項目 | 内容 |
|---|---|
| 目的 | 商品、仕入先、在庫、受注、発注、履歴、利用者の持ち方を残し、数量三区分が読めるようにする |
| 対象範囲 | 一次開発の学習用 DB。単一企業、単一倉庫 |
| 対象外 | 実装、マイグレーションファイル、認証方式の確定、API 仕様、超過入庫の採否、履歴の記録単位の確定 |
| 後続 | BD-011 履歴、BD-012 API、BD-013 認証、BD-014 認可、BD-017 超過入庫、BD-018 バックアップ、BD-021 テスト |
| 承認 | 2026-12-23 Version 1.0承認、2026-12-30 STEP 8-D Version 1.1個別承認。後続タスクは未完了 |

| Version | 日付 | 変更内容 |
|---|---|---|
| 0.1 | 2026-12-23 | BD-010 の初版 Draft。11テーブル、数量三区分、状態、トランザクション、排他、未決事項を記録した |
| 0.2 | 2026-12-23 | レビュー指摘 Major-001〜Major-005、Minor-001〜Minor-003 と、責任者の最終意思決定 6 項目を反映した。出庫・入庫の管理単位、SKU 一意、明細の SKU 重複禁止、入庫済み数量の集計、`users.is_active`、`products` / `users` の楽観ロック、引当数量の状態別更新、ロック順序、履歴一式の登録方針、TBD の分類を更新した。11テーブル構成と MVP 範囲は変えていない。既存の承認済み文書は更新していない |
| 1.0 | 2026-12-23 | 最終レビュー指摘を反映し、責任者承認により確定した。識別関係と非識別関係の区別、入庫済み数量の算出と未入庫時の 0、`products.is_active` を MVP では置かないこと、状態の物理値、履歴 FK と履歴理由の BD-011 引継ぎ、RDS 暗号化キーを BD-007 の未決として維持すること、デッドロックの完全防止を保証しないことを記載した。11テーブル構成、意思決定 19 項目、MVP 範囲は変えていない |
| 1.1 | 2026-12-30 | STEP 8-D DB個別承認、17表と入力制約・履歴・キー整合 |

## 2. 目的・対象範囲・対象外

データベースは、業務データの正本を持つ。画面と API は、この正本を参照し、承認済みの数量規則に従って更新する。

対象範囲:

- 17テーブルの責務、関係、主要カラム（基本11＋後続6）
- 実在庫、引当在庫、販売可能在庫の持ち方
- 受注と発注の状態
- トランザクション、排他、削除と履歴の方針
- マイグレーションと DB セキュリティの方針

対象外:

- マルチテナント、複数倉庫
- 部分引当、部分出庫
- システム内発注承認、一部納品ステータス、発注キャンセル
- 返品、棚卸し
- 外部 EC、POS、会計連携
- AI 機能
- セッション等、認証方式に依存するテーブル
- 売価、仕入値。OPEN-10 は未確認
- 商品の無効化。MVP 要件が無いため、必要になった時点で検討する

## 3. 参照資料・関連要件ID

| 資料 | Version / Status | 本書での使い方 |
|---|---|---|
| 機能要件 | 0.5 承認済み | FR-001〜FR-010、FR-013〜FR-020、EX-01 |
| 非機能要件 | 0.5 承認済み | NFR-REL-001〜003、NFR-SEC-002、NFR-SEC-003、NFR-SEC-007、NFR-REC-008 |
| スコープ | 0.4 承認済み | Must、第4.5節の履歴項目、SCOPE-TBD-002 / 006 / 007 / 008 |
| To-Be | 0.4 Draft | 目標業務の参考。範囲の正本にはしない |
| システム構成設計書 | 0.3 承認済み | モジュール境界、トランザクション境界の提案 |
| AWSサービス選定書 | 0.3 承認済み | RDS for PostgreSQL |
| コンピューティング・ストレージ設計書 | 0.3 Draft | RDS 非公開、TLS、保存時暗号化の有効化。暗号化キーは BD-007-TBD-003 のまま |
| 環境設計書 | 0.1 Draft | 環境ごとの DB。停止中のデプロイ保留 |
| WBS | 0.5 承認済み | BD-010 の完了条件 |

関連する要件 ID:

- 数量: FR-005、FR-007、FR-008、FR-009、FR-016、EX-01
- 商品と仕入先: FR-001、FR-002、FR-014
- 受注と発注: FR-004、FR-015、FR-017
- 履歴: FR-010、スコープ第4.5節
- 利用者: FR-018、FR-019、FR-020
- 品質: NFR-REL-001、NFR-REL-002、NFR-REL-003
- 未決: SCOPE-TBD-002、SCOPE-TBD-006、SCOPE-TBD-007、SCOPE-TBD-008、NFR-TBD-010、BD-004-TBD-006、BD-007-TBD-003

数量の三区分は、機能要件 0.5 の AI提案である。顧客が確定した定義ではない。MVP では、この三区分を検証できる持ち方にする。非機能要件 0.5 は、販売可能在庫の式を非機能の計算式としては確定していない。

## 4. 承認済み意思決定事項

### 4.1 初回の設計方針 13 項目

| No | 決定 |
|---|---|
| 1 | 当初11テーブルを基本構成とする。後続6テーブルを含む17テーブルが現行構成（第8節） |
| 2 | 主キーは BIGINT + IDENTITY を基本とする |
| 3 | `inventories` は `product_id` を PK 兼 FK とする |
| 4 | `products` の1レコードを1 SKU として管理する |
| 5 | 実在庫と引当在庫を保存し、販売可能在庫は算出する |
| 6 | `order_items` に引当数量を保存する。MVP では受注の全明細を一括で引き当てる。部分引当は追加しない |
| 7 | 受注・発注と入庫・出庫を別テーブルで管理する |
| 8 | READ COMMITTED を基本とし、業務処理に応じて排他制御を使い分ける |
| 9 | データ削除禁止、無効化、状態変更を使い分ける |
| 10 | snake_case、テーブル名は複数形を基本とする。数量は INTEGER、日時は TIMESTAMPTZ かつ UTC、ステータスは VARCHAR + CHECK 制約を基本とする |
| 11 | インデックスは必要最小限の B-tree を基本とし、性能測定後に改善する |
| 12 | SQLAlchemy + Alembic による DB マイグレーション管理を採用する |
| 13 | 一次開発は単一企業・単一倉庫とし、SaaS 化は二次開発で対応する |

計画書 1.1 では PostgreSQL と SQLAlchemy / Alembic は暫定である。BD-003 と BD-004 は RDS for PostgreSQL を承認済み選定・構成としている。本書の採用は BD-010 の意思決定として書き、計画書は更新しない。

### 4.2 レビュー後の最終意思決定 6 項目

| No | 決定 |
|---|---|
| 1 | 出庫は受注単位で管理する。`shipments.order_id` に UNIQUE を置く。MVP では部分出庫を行わない。入庫は発注明細単位で管理する。1件の発注明細に複数の入庫記録を許す。発注状態は納品前と納品済みのままとする |
| 2 | 同一受注・発注内で同じ SKU の重複明細を禁止する。`order_items` は `(order_id, product_id)`、`purchase_order_items` は `(purchase_order_id, product_id)` を UNIQUE とする |
| 3 | `products.sku_code` を必須とし、NOT NULL と UNIQUE を置く。商品名・色・サイズの組み合わせだけでは SKU の一意性を判断しない |
| 4 | 入庫済み数量は `receipts` の数量を集計して算出する。`purchase_order_items` に入庫済み数量を重複保存しない。同時入庫による数量不整合を防ぐ。超過入庫は BD-017 で全体拒否（SCOPE-TBD-007 決定済み） |
| 5 | `users.is_active` を置く。BOOLEAN、NOT NULL、DEFAULT TRUE。利用者の物理削除は禁止する。無効化された利用者はシステムを利用できない。セッション無効化と最後の Admin 制御は BD-013 / BD-014 |
| 6 | `products` と `users` に `version` を置く。初期値は 1。更新時に競合を検出し、成功時にインクリメントする。在庫引当・入庫・出庫・キャンセルは悲観的ロックを基本とする。分離レベルは READ COMMITTED を基本とする |

### 4.3 最終確定時の追加決定

意思決定 19 項目は維持する。最終確定では、次を追加で決めた。

| No | 決定 |
|---|---|
| 1 | `products.is_active` は MVP では置かない。商品無効化は、必要になった時点で検討する。`users.is_active` は維持する |
| 2 | 受注状態の保存値は `unallocated`、`allocated`、`shipped`、`cancelled` とする。発注状態の保存値は `before_delivery`、`delivered` とする。画面表示名は BD-015 で分ける |
| 3 | `inventory_movements` から受注・発注への外部キーの採否は BD-011 へ引き継ぐ。履歴理由の物理値も BD-011 とする |
| 4 | 入庫済み数量は `receipts.quantity` の合計とし、未入庫は 0 とする。発注状態は各明細の合計と整合させる。超過入庫は BD-017 で全体拒否 |
| 5 | RDS の保存時暗号化は必須とする。キー方式は BD-007 0.3 Draft の BD-007-TBD-003 のまま未決とする。BD-007 の提案は `aws/rds` である |

## 5. データベース設計方針

- 業務データの正本は PostgreSQL とする。BD-004、BD-007
- 現在庫は `inventories` に持ち、取引の経緯は受注、発注、入庫、出庫、履歴に分ける
- 販売可能在庫を、独立した更新可能カラムとして保存しない
- 販売可能在庫 = 実在庫 − 引当在庫
- 在庫数量を変える成功操作は、在庫・入出庫管理が、1業務処理に対する履歴一式を重複なく登録する
- 確定済みの入庫、出庫、履歴、受注数量は、後から商品情報や明細を変えても書き換えない
- 他モジュールの内部データへ、別モジュールが直接書き込む前提にはしない。BD-004
- 一次開発では `tenant_id` と `warehouse_id` を置かない
- 未承認の業務ルールは、制約として固定しない
- 商品登録時は、商品行と初期在庫行を同一トランザクションで作る

販売可能在庫の算出は、アプリケーションで行う案とする。VIEW でも公開するかは BD-010-TBD-008 とする。

構成設計 0.3 は「履歴を1回だけ登録する」「販売可能在庫を更新する」と書いている。本書では、前者を履歴一式の重複防止、後者を算出結果の変化として読む。BD-004 本文は更新しない。

## 6. 命名規則

決定済み:

- テーブル名とカラム名は snake_case
- テーブル名は複数形
- 主キーは、`inventories` を除き `id`
- 制約名の接頭辞は `pk_`、`fk_`、`uq_`、`ck_`、`ix_` とする。`idx_` は使わない

提案:

- 外部キー列は `{参照先単数形}_id`
- 真偽値は `is_` で始める
- 日時は `_at` で終える
- 数量は `_qty` または `_quantity` で終える。在庫集約を `_qty`、取引数量を `_quantity` とする

命名例:

| 種別 | 例 |
|---|---|
| PK | `pk_products`、`pk_inventories` |
| FK | `fk_order_items_order_id` |
| UNIQUE | `uq_products_sku_code`、`uq_order_items_order_id_product_id` |
| CHECK | `ck_inventories_allocated_qty` |
| INDEX | `ix_orders_status_ordered_at` |

予約語との衝突を避ける。`orders` は PostgreSQL の予約語ではないが、SQL では識別子として扱う。

## 7. データ型の選定方針

決定済み:

- 数量は INTEGER
- 日時は TIMESTAMPTZ。基準は UTC
- ステータスは VARCHAR + CHECK
- 受注状態の保存値は `unallocated`、`allocated`、`shipped`、`cancelled`
- 発注状態の保存値は `before_delivery`、`delivered`
- 主キーは BIGINT + IDENTITY。`inventories.product_id` は例外
- `users.is_active` は BOOLEAN
- `products.version` と `users.version` は INTEGER

公式制約:

- TIMESTAMPTZ は、入力時のタイムゾーンを考慮して時点を保存する。元のタイムゾーン名そのものを保持する型ではない
- 画面表示時のタイムゾーン変換は BD-015 で明確にする

提案:

- 名称、コード、ログイン ID は VARCHAR(255)。空文字・空白のみ拒否。認証ハッシュ・内部識別子は専用型・制約を優先
- 金額カラムは置かない。OPEN-10

CHECK で表せる範囲は、単一行の数量と状態に限る。テーブルをまたぐ合計一致は、トランザクションとアプリの検証で守る。画面表示名と DB の保存値は分離する。表示名は BD-015 とする。

## 8. テーブル一覧・責務

| テーブル | 責務 | 主な要件 |
|---|---|---|
| `users` | 利用者。Admin と Staff。無効化 | FR-018、FR-019、FR-020 |
| `products` | 1レコード1 SKU。`sku_code` で一意 | FR-001、FR-014 |
| `suppliers` | 仕入先の登録と参照 | FR-002 |
| `inventories` | 現在の実在庫と引当在庫 | FR-006、FR-016 |
| `inventory_movements` | 在庫変更履歴 | FR-010 |
| `orders` | 受注ヘッダと状態 | FR-015、FR-017、EX-01 |
| `order_items` | 受注明細と現在の引当数量 | FR-007、FR-009 |
| `shipments` | 受注単位の出庫実績 | FR-008 |
| `purchase_orders` | 発注ヘッダと納品状態 | FR-004 |
| `purchase_order_items` | 発注明細 | FR-004、FR-005 |
| `receipts` | 発注明細単位の入庫実績 | FR-005 |
| `idempotency_keys` | 冪等性結果の保存 | NFR-REL-003 |
| `sessions` | サーバー側セッション | FR-018 |
| `login_attempts` | 試行制限 | FR-018 |
| `login_csrf_tokens` | ログイン前 CSRF | FR-018 |
| `audit_logs` | 認証・認可監査 | NFR-SEC-010 |
| `auth_bootstrap` | 初期 Admin 初期化状態 | FR-019 |

BD-010 基本11テーブルと後続6テーブルを合わせた17テーブル構成とする。Cognito・Redisは採用しない。

決定済みの関係:

- `products` と `inventories` は共有主キーの 1 対 1。識別関係とする
- 独立した主キーを持つ子テーブルとの関係は、非識別関係とする
- 受注と発注はヘッダと明細。同一伝票内の同一 SKU は 1 行まで
- `receipts` は発注明細に対する 0 件以上の入庫実績
- `shipments` は受注に対して 0 または 1 件
- 入庫ヘッダテーブルと出庫明細テーブルは置かない

共有主キー制約だけでは、すべての商品に在庫行が存在することまでは保証できない。商品登録の同一トランザクションと、後続の検証で守る。

## 9. Mermaidによる全体ER図

次図は、第8節と第10節のテーブル定義に合わせる。識別関係は実線、非識別関係は破線で描く。履歴は受注または入庫と任意の外部キーで関連する。認証・冪等性の関係も含めた全体図である。

```mermaid
erDiagram
  users ||..o{ orders : registers
  users ||..o{ purchase_orders : registers
  users ||..o{ inventory_movements : changes
  users ||..o{ shipments : ships
  users ||..o{ receipts : receives
  users ||..o{ sessions : owns
  users ||..o{ idempotency_keys : owns
  users |o..o{ audit_logs : acts
  orders |o..o{ inventory_movements : relates
  receipts |o..o{ inventory_movements : relates
  login_attempts {
    bigint id PK
  }
  login_csrf_tokens {
    bigint id PK
  }
  auth_bootstrap {
    int id PK
  }

  products ||--|| inventories : shared_pk
  products ||..o{ inventory_movements : recorded
  products ||..o{ order_items : ordered
  products ||..o{ purchase_order_items : purchased

  suppliers ||..o{ purchase_orders : supplies

  orders ||..|{ order_items : contains
  orders ||..o| shipments : shipped_as

  purchase_orders ||..|{ purchase_order_items : contains
  purchase_order_items ||..o{ receipts : received_as
```

関係の読み方:

| 関係 | 識別 / 非識別 | 必須 / 任意 | 意味 |
|---|---|---|---|
| `products` と `inventories` | 識別。`inventories.product_id` が PK 兼 FK | 商品側は在庫行を必須とする運用。制約だけでは保証しない | 共有主キーの 1 対 1 |
| `orders` と `order_items` | 非識別。明細は独立した `id` を持つ | 受注は 1 件以上の明細を持つ | ヘッダと明細 |
| `orders` と `shipments` | 非識別。出庫は独立した `id` を持つ | 出庫前は 0、出庫後は 1 | 受注単位出庫 |
| `purchase_orders` と `purchase_order_items` | 非識別。明細は独立した `id` を持つ | 発注は 1 件以上の明細を持つ | ヘッダと明細 |
| `purchase_order_items` と `receipts` | 非識別。入庫は独立した `id` を持つ | 未入庫は 0、複数回入庫は複数 | 発注明細単位 |
| `users` と各取引 | 非識別 | 取引は登録者を必須とする。利用者は取引 0 件でもよい | 操作者 |
| `products` と明細・履歴 | 非識別 | 商品は参照される | SKU |
| `suppliers` と `purchase_orders` | 非識別 | 発注は仕入先を必須とする | 仕入先 |

カーディナリティは 0.2 と同じである。識別関係と非識別関係を描き分けた。

## 10. 各テーブルの主要カラム定義

一般入力列は255文字、空文字・空白のみ禁止。DB/APIで同じ文字比較・正規化を使用し、具体的な照合順序と正規化は責任者が実装前に確定する。内部ハッシュ・コードの物理長は専用制約に従う。識別子、数量、状態、決定済みの必須列は NOT NULL とする。

### 10.1 users

| 論理名 | 物理名 | データ型 | PK/FK | NULL | UNIQUE | CHECK | デフォルト | 役割 |
|---|---|---|---|---|---|---|---|---|
| 利用者ID | `id` | BIGINT IDENTITY | PK | 不可 | PK | なし | IDENTITY | 内部識別子 |
| ログインID | `login_id` | VARCHAR(255) | なし | 不可 | UNIQUE | 空文字・空白のみ禁止 | なし | ログイン識別。最大255文字 |
| 表示名 | `display_name` | VARCHAR(255) | なし | 不可 | なし | なし | なし | 画面表示。最大255文字 |
| 権限区分 | `role` | VARCHAR | なし | 不可 | なし | `admin` / `staff` | なし | FR-020 |
| 有効 | `is_active` | BOOLEAN | なし | 不可 | なし | なし | TRUE | 無効化。無効な利用者は利用不可 |
| 版番号 | `version` | INTEGER | なし | 不可 | なし | `version >= 1` | 1 | 楽観ロック |
| 作成日時 | `created_at` | TIMESTAMPTZ | なし | 不可 | なし | なし | なし | UTC |
| 更新日時 | `updated_at` | TIMESTAMPTZ | なし | 不可 | なし | なし | なし | UTC |
| パスワードハッシュ | `password_hash` | VARCHAR | なし | 不可 | なし | なし | なし | Argon2id PHC文字列 |
| パスワード変更必須 | `must_change_password` | BOOLEAN | なし | 不可 | なし | なし | なし | 画面登録時 TRUE、CLI 本パスワード時 FALSE |
| 仮パスワード期限 | `temporary_password_expires_at` | TIMESTAMPTZ | なし | 可 | なし | なし | なし | 発行 + 24 時間 |
| パスワード更新日時 | `password_changed_at` | TIMESTAMPTZ | なし | 可 | なし | なし | なし | 再検証用 |

上記の認証列も users の統合定義に含める（BD-014 1.0 第14節、#66）。セッションは sessions、初期 Admin の初期化状態は auth_bootstrap が保持する。利用者の物理削除は禁止する。

### 10.2 products

| 論理名 | 物理名 | データ型 | PK/FK | NULL | UNIQUE | CHECK | デフォルト | 役割 |
|---|---|---|---|---|---|---|---|---|
| 商品ID | `id` | BIGINT IDENTITY | PK | 不可 | PK | なし | IDENTITY | 内部識別子 |
| SKUコード | `sku_code` | VARCHAR(255) | なし | 不可 | UNIQUE | 空文字・空白のみ禁止 | なし | SKU の一意キー |
| 名称 | `name` | VARCHAR(255) | なし | 不可 | なし | なし | なし | FR-001、FR-014 |
| 色 | `color` | VARCHAR(255) | なし | 不可 | なし | なし | なし | FR-001 |
| サイズ | `size` | VARCHAR(255) | なし | 不可 | なし | なし | なし | FR-001 |
| 版番号 | `version` | INTEGER | なし | 不可 | なし | `version >= 1` | 1 | 楽観ロック |
| 作成日時 | `created_at` | TIMESTAMPTZ | なし | 不可 | なし | なし | なし | UTC |
| 更新日時 | `updated_at` | TIMESTAMPTZ | なし | 不可 | なし | なし | なし | UTC |

色またはサイズが違えば別 SKU とする。FR-001。一意性は `sku_code` で判断する。SKUは登録後変更不可。名称・色・サイズは必須。名称 + 色 + サイズの UNIQUE は置かない。`is_active` は置かない。商品無効化は、必要になった時点で検討する。

### 10.3 suppliers

| 論理名 | 物理名 | データ型 | PK/FK | NULL | UNIQUE | CHECK | デフォルト | 役割 |
|---|---|---|---|---|---|---|---|---|
| 仕入先ID | `id` | BIGINT IDENTITY | PK | 不可 | PK | なし | IDENTITY | 内部識別子 |
| 仕入先名 | `name` | VARCHAR(255) | なし | 不可 | なし | なし | なし | FR-002。名称重複可、IDで区別 |
| 作成日時 | `created_at` | TIMESTAMPTZ | なし | 不可 | なし | なし | なし | UTC |
| 更新日時 | `updated_at` | TIMESTAMPTZ | なし | 不可 | なし | なし | なし | UTC |

変更と無効化の要件は無く、MVP には含めない。SCOPE-TBD-002。無効化カラムは置かない。

### 10.4 inventories

| 論理名 | 物理名 | データ型 | PK/FK | NULL | UNIQUE | CHECK | デフォルト | 役割 |
|---|---|---|---|---|---|---|---|---|
| 商品ID | `product_id` | BIGINT | PK / FK | 不可 | PK | なし | なし | 商品と1対1 |
| 実在庫数 | `on_hand_qty` | INTEGER | なし | 不可 | なし | `>= 0` | 0 | 入庫と出庫の結果 |
| 引当在庫数 | `allocated_qty` | INTEGER | なし | 不可 | なし | `>= 0` かつ `<= on_hand_qty` | 0 | 未出庫の確保数量 |
| 更新日時 | `updated_at` | TIMESTAMPTZ | なし | 不可 | なし | なし | なし | UTC |

販売可能在庫数のカラムは置かない。販売可能在庫 = `on_hand_qty` − `allocated_qty` とする。SQLで都度算出し専用VIEWも設けない（STEP 8-D A）。商品登録時は、初期在庫 0 の行を同一トランザクションで作る。

### 10.5 inventory_movements

変更された数量区分ごとに1レコード（BD-011、SCOPE-TBD-008）。発注IDは receipt 経由で参照し、保存しない。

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

- `after_qty = before_qty + change_qty`（計算時はBIGINTへ拡張しINTEGER範囲を検証）
- 理由・数量区分・符号の組合せは在庫設計1.0 第13.3節の8パターンのみ許可：receipt/on_hand +、receipt/available +、allocation/allocated +、allocation/available −、shipment/on_hand −、shipment/allocated −、cancellation/allocated −、cancellation/available +。単一行CHECKで保証する。
- 同じ操作内のペア、数量差・商品と取引の整合は同一トランザクションと結合試験で保証する。
- `receipt` では `receipt_id` 必須、`order_id` は NULL
- `allocation` / `shipment` / `cancellation` では `order_id` 必須、`receipt_id` は NULL
- `order_id` と `receipt_id` の両方 NULL、または両方設定は禁止

理由・数量区分は許可値CHECKを優先し、一般入力の最大255文字とは区別する。

引当前の取消は数量が変わらないため、FR-010 の増減理由にしない。EX-01。販売可能在庫は保存しないが、履歴上の前後値としては追跡対象に含める。確定済みの履歴行は、後から商品情報を変えても書き換えない。

### 10.6 orders

| 論理名 | 物理名 | データ型 | PK/FK | NULL | UNIQUE | CHECK | デフォルト | 役割 |
|---|---|---|---|---|---|---|---|---|
| 受注ID | `id` | BIGINT IDENTITY | PK | 不可 | PK | なし | IDENTITY | 内部識別子 |
| 販売経路 | `channel` | VARCHAR | なし | 不可 | なし | `store` / `online` | なし | FR-015 |
| 状態 | `status` | VARCHAR | なし | 不可 | なし | `unallocated` / `allocated` / `shipped` / `cancelled` | `unallocated` | FR-017 |
| 受注日時 | `ordered_at` | TIMESTAMPTZ | なし | 不可 | なし | なし | なし | UTC |
| 登録者 | `created_by` | BIGINT | FK | 不可 | なし | なし | なし | `users.id` |
| 作成日時 | `created_at` | TIMESTAMPTZ | なし | 不可 | なし | なし | なし | UTC |
| 更新日時 | `updated_at` | TIMESTAMPTZ | なし | 不可 | なし | なし | なし | UTC |

MVPでは専用受注番号を持たずDBのIDで識別する。受注系の競合は悲観的ロックで制御する。`orders.version` は置かない。画面表示名は BD-015 で、保存値と分ける。

### 10.7 order_items

| 論理名 | 物理名 | データ型 | PK/FK | NULL | UNIQUE | CHECK | デフォルト | 役割 |
|---|---|---|---|---|---|---|---|---|
| 受注明細ID | `id` | BIGINT IDENTITY | PK | 不可 | PK | なし | IDENTITY | 内部識別子 |
| 受注ID | `order_id` | BIGINT | FK | 不可 | `(order_id, product_id)` | なし | なし | 親受注 |
| 商品ID | `product_id` | BIGINT | FK | 不可 | `(order_id, product_id)` | なし | なし | SKU |
| 受注数量 | `quantity` | INTEGER | なし | 不可 | なし | `> 0` | なし | 履歴として保持する注文数量 |
| 引当数量 | `allocated_quantity` | INTEGER | なし | 不可 | なし | `>= 0` かつ `<= quantity` | 0 | 現在保持している引当数量 |

同一受注内で同じ SKU の明細は置けない。引当後は、明細の変更と削除を制限する。受注数量は、後から書き換えない。

### 10.8 shipments

| 論理名 | 物理名 | データ型 | PK/FK | NULL | UNIQUE | CHECK | デフォルト | 役割 |
|---|---|---|---|---|---|---|---|---|
| 出庫ID | `id` | BIGINT IDENTITY | PK | 不可 | PK | なし | IDENTITY | 内部識別子 |
| 受注ID | `order_id` | BIGINT | FK | 不可 | UNIQUE | なし | なし | 受注単位。1受注1出庫 |
| 出庫日時 | `shipped_at` | TIMESTAMPTZ | なし | 不可 | なし | なし | なし | UTC |
| 出庫者 | `shipped_by` | BIGINT | FK | 不可 | なし | なし | なし | `users.id` |

出庫数量は、対象受注の明細の受注数量を使う。MVP では部分出庫を行わない。出庫明細テーブルは置かない。確定済みの出庫記録は、後から書き換えない。

### 10.9 purchase_orders

| 論理名 | 物理名 | データ型 | PK/FK | NULL | UNIQUE | CHECK | デフォルト | 役割 |
|---|---|---|---|---|---|---|---|---|
| 発注ID | `id` | BIGINT IDENTITY | PK | 不可 | PK | なし | IDENTITY | 内部識別子 |
| 仕入先ID | `supplier_id` | BIGINT | FK | 不可 | なし | なし | なし | FR-002、FR-004 |
| 状態 | `status` | VARCHAR | なし | 不可 | なし | `before_delivery` / `delivered` | `before_delivery` | FR-004 |
| 発注日時 | `ordered_at` | TIMESTAMPTZ | なし | 不可 | なし | なし | なし | UTC |
| 登録者 | `created_by` | BIGINT | FK | 不可 | なし | なし | なし | `users.id` |
| 作成日時 | `created_at` | TIMESTAMPTZ | なし | 不可 | なし | なし | なし | UTC |
| 更新日時 | `updated_at` | TIMESTAMPTZ | なし | 不可 | なし | なし | なし | UTC |

MVPでは専用発注番号を持たずDBのIDで識別する。承認者、承認日時、一部納品、キャンセル状態は置かない。画面表示名は BD-015 で、保存値と分ける。

### 10.10 purchase_order_items

| 論理名 | 物理名 | データ型 | PK/FK | NULL | UNIQUE | CHECK | デフォルト | 役割 |
|---|---|---|---|---|---|---|---|---|
| 発注明細ID | `id` | BIGINT IDENTITY | PK | 不可 | PK | なし | IDENTITY | 内部識別子 |
| 発注ID | `purchase_order_id` | BIGINT | FK | 不可 | `(purchase_order_id, product_id)` | なし | なし | 親発注 |
| 商品ID | `product_id` | BIGINT | FK | 不可 | `(purchase_order_id, product_id)` | なし | なし | SKU |
| 発注数量 | `ordered_quantity` | INTEGER | なし | 不可 | なし | `> 0` | なし | 発注数 |

入庫済み数量のカラムは置かない。入庫済み数量は、当該明細の `receipts.quantity` 合計とする。入庫が 0 件なら 0 とする。同一発注内で同じ SKU の明細は置けない。超過入庫は許容誤差0%で全体拒否（SCOPE-TBD-007 / BD-017）。確定済みの入庫記録は、明細の参照関係を変えて書き換えない。

### 10.11 receipts

| 論理名 | 物理名 | データ型 | PK/FK | NULL | UNIQUE | CHECK | デフォルト | 役割 |
|---|---|---|---|---|---|---|---|---|
| 入庫ID | `id` | BIGINT IDENTITY | PK | 不可 | PK | なし | IDENTITY | 内部識別子 |
| 発注明細ID | `purchase_order_item_id` | BIGINT | FK | 不可 | なし | なし | なし | 対象明細 |
| 入庫数量 | `quantity` | INTEGER | なし | 不可 | なし | `> 0` | なし | 実納品数。FR-005 |
| 入庫日時 | `received_at` | TIMESTAMPTZ | なし | 不可 | なし | なし | なし | UTC |
| 入庫者 | `received_by` | BIGINT | FK | 不可 | なし | なし | なし | `users.id` |

複数回の入庫は、同じ発注明細に複数の `receipts` 行として残す。確定済みの入庫行は削除も書き換えもしない。1回の入庫APIは発注明細1件。複数明細の一括入庫はMVP対象外。

## 11. 主キー・外部キー・一意制約・NOT NULL・CHECK

決定済み:

- 主キーは BIGINT + IDENTITY。`inventories` は `product_id`
- `inventories.product_id` は `products.id` への FK かつ PK
- 数量の非負と、引当が実在庫を超えないこと
- `products.sku_code` は NOT NULL かつ UNIQUE
- `order_items` は `(order_id, product_id)` が UNIQUE
- `purchase_order_items` は `(purchase_order_id, product_id)` が UNIQUE
- `shipments.order_id` は UNIQUE
- `users.is_active` は NOT NULL、DEFAULT TRUE
- `products.version` と `users.version` は NOT NULL、DEFAULT 1
- `orders.status` は `unallocated`、`allocated`、`shipped`、`cancelled`
- `purchase_orders.status` は `before_delivery`、`delivered`

主な制約:

| 対象 | 制約 |
|---|---|
| `users.login_id` | UNIQUE、NOT NULL |
| `users.role` | CHECK (`admin`, `staff`) の案 |
| `users.version` | `>= 1` |
| `products.sku_code` | NOT NULL、UNIQUE |
| `products.version` | `>= 1` |
| `inventories` | `on_hand_qty >= 0`、`allocated_qty >= 0`、`allocated_qty <= on_hand_qty` |
| `orders.status` | CHECK (`unallocated`, `allocated`, `shipped`, `cancelled`) |
| `orders.channel` | CHECK（store, online） |
| `order_items.quantity` | `> 0` |
| `order_items.allocated_quantity` | `>= 0` かつ `<= quantity` |
| `purchase_orders.status` | CHECK (`before_delivery`, `delivered`) |
| `purchase_order_items.ordered_quantity` | `> 0` |
| `receipts.quantity` | `> 0` |
| `shipments.order_id` | UNIQUE |

採用する外部キー:

- `inventories.product_id` → `products.id`
- `order_items.order_id` → `orders.id`
- `order_items.product_id` → `products.id`
- `shipments.order_id` → `orders.id`
- `shipments.shipped_by` → `users.id`
- `purchase_orders.supplier_id` → `suppliers.id`
- `purchase_order_items.purchase_order_id` → `purchase_orders.id`
- `purchase_order_items.product_id` → `products.id`
- `receipts.purchase_order_item_id` → `purchase_order_items.id`
- `receipts.received_by` → `users.id`
- `orders.created_by` → `users.id`
- `purchase_orders.created_by` → `users.id`
- `inventory_movements.product_id` → `products.id`
- `inventory_movements.changed_by` → `users.id`

追加採用外部キー（BD-011/012/014）:

- `inventory_movements.order_id` → `orders.id`（NULL可）
- `inventory_movements.receipt_id` → `receipts.id`（NULL可）
- `sessions.user_id` → `users.id`
- `idempotency_keys.user_id` → `users.id`
- `audit_logs.actor_user_id` → `users.id`（NULL可）

削除時の動作は、取引と履歴を残すため RESTRICT とする。利用者の無効化は、物理削除ではなく `is_active` で扱う。商品の無効化カラムは MVP では置かない。

単一テーブルの CHECK だけでは、次を保証できない。

- `inventories.allocated_qty` と、状態が `allocated` の受注明細の `allocated_quantity` 合計が一致すること
- 発注状態が、各明細の `receipts.quantity` 合計と整合すること。未入庫の明細は合計 0 とする
- 全明細が引き当たったときだけ受注が `allocated` になること
- すべての商品に `inventories` 行があること

これらは、同一トランザクション内の更新と、後続の検証で守る。入庫済み数量は保存列ではないため、保存値と集計値の突合は行わない。

## 12. 在庫数量の管理方式

決定済み:

販売可能在庫 = 実在庫 - 引当在庫

維持する整合性:

- 実在庫 >= 0
- 引当在庫 >= 0
- 引当在庫 <= 実在庫
- 受注、発注、入出庫の処理数量は正の整数
- 受注明細の引当数量は 0 以上、受注数量以下
- 現在庫の引当数量と、状態が `allocated` の受注明細の引当合計が一致する

`order_items.allocated_quantity` は、現在保持している引当数量である。

| 時点 | 受注状態 | `allocated_quantity` |
|---|---|---|
| 受注登録直後 | `unallocated` | 0 |
| 引当成功後 | `allocated` | 受注数量と同じ |
| 出庫完了後 | `shipped` | 0 |
| キャンセル後 | `cancelled` | 0 |

受注数量 `quantity` は履歴として保持する。引当後の受注明細の変更と削除は制限する。確定済みの入庫、出庫、履歴は、後から商品情報を変えても書き換えない。

業務操作と数量変化:

| 操作 | 実在庫 | 引当在庫 | 販売可能在庫 | 根拠 |
|---|---|---|---|---|
| 発注登録 | 変わらない | 変わらない | 変わらない | FR-004 |
| 入庫 | 実納品数だけ増える | 変わらない | 増える | FR-005 |
| 受注登録 | 変わらない | 変わらない | 変わらない | FR-015 |
| 在庫引当 | 変わらない | 増える | 減る | FR-007 |
| 出庫 | 減る | 減る | 変わらない | FR-008 |
| 引当前の取消 | 変わらない | 変わらない | 変わらない | EX-01 |
| 引当済・未出庫の取消 | 変わらない | 減る | 増える | EX-01 |
| 在庫不足の引当 | 変わらない | 変わらない | 変わらない | FR-009 |

引当は受注の全明細を一括で処理する。1明細でも販売可能在庫が足りなければ、全体を成立させない。出庫も全明細を一括で処理する。出庫時と引当解除時は、`inventories` だけでなく `order_items.allocated_quantity` も更新する。状態更新も同じトランザクションに含める。

同一伝票内の同一 SKU 重複は禁止するため、引当判定は明細1行の数量で行う。

商品登録時は、`products` の挿入と、`on_hand_qty = 0`、`allocated_qty = 0` の `inventories` 挿入を同一トランザクションで行う。

入庫済み数量は、対象発注明細の `receipts.quantity` 合計とする。入庫が 0 件なら 0 とする。発注が `delivered` になる条件は、全明細でその合計が発注数量に達することである。1明細でも未達なら `before_delivery` のままとする。FR-004。超過入庫は拒否し、全明細の累計が発注数量と一致した場合のみ delivered とする（BD-017）。

## 13. 受注・発注の状態遷移図

受注の保存値と、要件上の区別:

| 保存値 | 要件上の区別 |
|---|---|
| `unallocated` | 引当前 |
| `allocated` | 引当済 |
| `shipped` | 出庫済 |
| `cancelled` | キャンセル済 |

出庫済み受注のキャンセルは MVP 対象外である。画面表示名は BD-015 で扱う。

```mermaid
stateDiagram-v2
  [*] --> unallocated: 受注登録
  unallocated --> allocated: 全明細の一括引当
  unallocated --> cancelled: 未出庫取消
  allocated --> shipped: 一括出庫
  allocated --> cancelled: 未出庫取消。引当解除
  shipped --> [*]
  cancelled --> cancelled: 再実行。数量は変えない
```

発注の保存値と、要件上の区別:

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

複数回の入庫を許す。入庫済み数量は `receipts.quantity` の合計とし、未入庫は 0 とする。一部納品という独立状態、システム内承認、発注キャンセルは持たない。超過入庫および delivered への新規入庫は拒否する。成功済みキーの再送は冪等性規則を優先する（BD-017）。状態の更新は、第15節の同一トランザクションに含める。

履歴理由の物理値は receipt / allocation / shipment / cancellation に確定（BD-011）。要件上の理由は、入庫、引当、出庫、未出庫の取消である。FR-010。

## 14. 業務操作と更新対象テーブルの対応

| 操作 | 更新するテーブル | 更新しないもの |
|---|---|---|
| 利用者登録・変更 | `users`。変更時は `version` を確認して更新する | 在庫、履歴 |
| 商品登録 | `products`、`inventories` | 履歴 |
| 商品変更 | `products`。`version` を確認して更新する | 在庫数量。確定済みの入庫、出庫、履歴、受注数量 |
| 仕入先登録 | `suppliers` | 在庫 |
| 受注登録 | `orders`、`order_items`。`allocated_quantity` は 0。状態は `unallocated` | 在庫、履歴 |
| 在庫引当 | `inventories`、`order_items`、`orders`、`inventory_movements`。状態は `allocated` | 実在庫 |
| 出庫 | `inventories`、`order_items`、`orders`、`shipments`、`inventory_movements`。状態は `shipped` | 販売可能在庫の保存値。保存値自体を持たない |
| 未出庫取消 | `orders`。状態は `cancelled`。引当済なら `inventories`、`order_items`、`inventory_movements` | 実在庫。引当前は数量と履歴 |
| 発注登録 | `purchase_orders`、`purchase_order_items`。状態は `before_delivery` | 在庫、履歴 |
| 入庫 | `receipts`、`purchase_orders`、`inventories`、`inventory_movements` | 引当在庫。`purchase_order_items` の数量列は更新しない。入庫済み数量は保存しない |

履歴は、数量が変わった成功操作について、1業務処理の履歴一式を重複なく登録する。

## 15. トランザクション管理

決定済みの方針:

- 当該操作に必要な、在庫更新、受注明細更新、取引状態更新、入出庫記録、在庫変更履歴一式を同一トランザクションに含める
- 一部処理が失敗した場合は全体を ROLLBACK する
- トランザクションは必要最小限の時間にする
- 途中失敗で一部だけ反映しない。NFR-REL-001
- 状態遷移は、対応する数量更新と同じトランザクションで行う

操作ごとの境界: 下表の6業務操作（受注登録・発注登録・引当・出庫・入庫・取消）は操作者 users 行のロック/認可再確認、冪等性キー確保、業務ロック、成功応答保存を同一トランザクションに含める。再取消の新規キーは応答情報のみCOMMIT、業務データ不変。1伝票の明細は1〜100行、重複SKU拒否（DB行をまたぐ条件は業務ロジックで検証）。

| 操作 | 同一トランザクションに含めるもの | 失敗時 |
|---|---|---|
| 商品登録 | `products` と初期 `inventories` | 商品も在庫行も残さない |
| 受注登録 | `orders` と `order_items`。状態は `unallocated` | 受注を残さない |
| 在庫引当 | 在庫、明細引当数量、受注状態 `allocated`、履歴一式 | 処理前へ戻す。不足時は何も変えない |
| 出庫 | 在庫、明細引当数量、受注状態 `shipped`、出庫記録、履歴一式 | 処理前へ戻す |
| 未出庫取消 | 受注状態 `cancelled`。引当済なら在庫、明細引当数量、履歴一式 | 処理前へ戻す |
| 発注登録 | 発注ヘッダと明細。状態は `before_delivery` | 発注を残さない |
| 入庫 | 入庫記録、発注状態、在庫、履歴一式。全明細の合計が達したときだけ `delivered` | 処理前へ戻す |

トランザクションの外で、利用者への通知や画面再表示を行う。ロック待ちのあいだに外部 API を呼ばない。

## 16. 排他制御・競合対策・二重更新防止方針

決定済み:

- READ COMMITTED を基本とする
- `products` と `users` の変更は楽観的ロックを使う
- 在庫引当、入庫、出庫、キャンセルは悲観的ロックを基本とする
- 複数商品のロック取得順序を統一する
- 同一受注への引当、出庫、キャンセルの競合を制御する
- 発注ロック後に `receipts` を集計し、入庫記録と発注状態の更新を一貫して行う
- 二重入庫、二重出庫を防ぐ設計方針とする。実装後の確認は BD-021 とする

受注系の処理順序:

1. トランザクション開始
2. 操作者 users 行を FOR UPDATE し（終了まで保持）、認証・認可を再確認する。有効・同内容の既存成功キーは状態検証に進まず、業務変更なしでトランザクションを終了して保存結果を返す。新規キーを確保後、対象の受注レコードをロック
3. 最新の受注状態を確認
4. 対象在庫を商品 ID の昇順でロック
5. 最新の在庫数量と業務上の制約を確認
6. 関連するデータを更新
7. 在庫変更履歴一式を登録
8. 冪等性成功結果を保存し COMMIT

失敗時は ROLLBACK する。

入庫の処理順序:

1. トランザクション開始
2. 操作者 users 行を FOR UPDATE し（終了まで保持）、認証・認可を再確認する。有効・同内容の既存成功キーは状態検証に進まず、業務変更なしでトランザクションを終了して保存結果を返す。新規キーを確保後、対象の発注レコードをロック
3. 最新の発注状態を確認
4. 対象明細をロックして `receipts` を集計し、最新の入庫済み数量を確認する。未入庫は 0 とする
5. 対象在庫を商品 ID の昇順でロック
6. 入庫記録、在庫、発注状態、履歴一式を更新する。入庫済み数量の保存列は更新しない
7. 冪等性成功結果を保存し COMMIT

同一発注への入庫は、このロック規則を使う。

設計上の対策:

- Lost Update: 在庫行をロックするか、条件付き UPDATE で更新する。読んだ値の書き戻しだけにしない
- 二重引当: 受注ロック後に状態を確認し、`unallocated` 以外は拒否する
- 二重出庫: 受注ロック後に `allocated` 以外を拒否し、`shipments.order_id` の UNIQUE でも防ぐ
- 同時入庫: 発注ロック後に `receipts` を集計する
- デッドロック: 認証系ロック、冪等性キー、受注または発注ヘッダ、対象明細（入庫）の順に取得し、在庫は `product_id` 昇順にする。発生可能性を下げる方針であり、完全防止は実装前に保証しない
- 失敗時: トランザクション全体を取り消す

キャンセル済み受注への再キャンセルはHTTP 200、業務データ・在庫・履歴は更新しない。新規の有効な冪等性キーは成功結果のみCOMMIT。同一キーの再送と異内容は既存冪等性規則に従う。EX-01、BD-022-D03。

READ COMMITTED では、ロックしていない行の再読込で値が変わり得る。在庫更新は、ロックした最新値に対して行う。

最大3回の再試行、同一利用者・操作・キー・同一内容の条件、24時間保持は決定済み。待機/ハッシュ正規化/期限削除の詳細は実装前。API1.0/BD-021参照。取消の再実行で数量を変えないことは EX-01 であり、NFR-REL-003 の同一入出庫には含めない。

## 17. インデックス設計方針

決定済み:

- 必要最小限の B-tree を基本とする
- 性能測定後に改善する
- PK と UNIQUE が作るインデックスと重複する単一列インデックスは作らない
- 不要なインデックスを無条件に作成しない

PK / UNIQUE により既に使えるもの:

| 対象 | 理由 |
|---|---|
| 各主キー | 行の特定 |
| `users.login_id` | ログイン |
| `products.sku_code` | SKU 検索 |
| `inventories.product_id` | 共有主キー |
| `order_items (order_id, product_id)` | 明細取得。先頭列 `order_id` の検索にも使える |
| `purchase_order_items (purchase_order_id, product_id)` | 明細取得。先頭列 `purchase_order_id` の検索にも使える |
| `shipments.order_id` | 受注からの出庫確認 |

追加候補。実装後の測定で採否を見直す:

| 対象 | 理由 |
|---|---|
| `ix_orders_status_ordered_at` | 受注状況の確認。状態を先、日時を後にする案 |
| `ix_order_items_product_id` | 商品ごとの引当合計照合 |
| `ix_purchase_orders_status` | 発注状態の確認 |
| `ix_purchase_orders_supplier_id` | 仕入先からの発注参照 |
| `ix_receipts_purchase_order_item_id` | 入庫済み数量の集計 |
| `ix_inventory_movements_product_id_changed_at` | 履歴一覧。商品を先、日時を後にする案 |
| その他の FK 列 | 参照整合の確認で必要になった場合だけ足す |

NFR-PER-002 の 10,000 SKU と NFR-PER-003 の 100,000 件は改善目標である。初期インデックスは、その未達だけで不合格にしない。詳細な性能検証は実装後に行う。

## 18. データ削除・履歴保持方針

決定済み:

- データ削除禁止、無効化、状態変更を使い分ける
- 利用者は物理削除しない。`is_active` で無効化する
- 無効化された利用者はシステムを利用できない
- 商品の `is_active` は MVP では置かない

方針:

- 受注、発注、入庫、出庫、履歴は削除しない
- キャンセルは状態変更で残す
- 引当後の受注明細は変更・削除しない
- 確定済みの入庫、出庫、履歴、受注数量は書き換えない
- 商品の無効化は要件に明示が無い。必要になった時点で検討する
- 仕入先の無効化は SCOPE-TBD-002 まで行わない
- 履歴の保存期間は、在庫履歴以外の監査ログと分けて扱う。NFR-TBD-009

既存セッションやトークンの無効化、最後の Admin を無効化する場合の制御は、BD-013 と BD-014 で詳細化する。

バックアップの保存 7日と、最後に成功した1世代の保持は NFR-REC-002 である。手順は BD-018 で書く。

## 19. DBマイグレーション管理

決定済み:

- SQLAlchemy + Alembic を採用する
- マイグレーションファイルを Git 管理する
- 自動生成した内容はレビューする
- CI で、新規 DB への適用と既存 DB からの更新を検証する
- Development、Staging、Production で同一のマイグレーション履歴を使う
- Staging 停止中はデプロイを保留する
- Production では手動リリース判断に従う
- 破壊的変更時は、バックアップと復旧方法を確認する
- アプリケーションのロールバックと DB の復旧は別々に考慮する

既存の CI/CD 方針、AWS の学習時のみ稼働、予算制約は変えない。無断で AWS を起動しない。NFR-CICD-003、NFR-CICD-004。

BD-020 A7 に従い、デプロイ時の専用処理として検証済み Backend イメージを用い、SSM 経由で専用 DB Role により実行する。重要変更直前のバックアップを運用者が取得・成功確認後に許可する。通常のアプリ DB Role は DDL 不可。失敗時復旧の詳細・GRANT・SSM Document は詳細設計で確定し、本書では実装しない。

## 20. DBセキュリティ方針

- RDS はインターネットへ直接公開しない。NFR-SEC-003
- 保存データとバックアップを暗号化する。NFR-SEC-002
- RDS の保存時暗号化は有効。BD-007 0.7 Approved
- 暗号化キーは AWS 管理キー `aws/rds`（STEP 8-C 承認済み）。
- 接続は TLS、証明書と接続先ホスト名を検証（libpq系 sslmode=verify-full）。BD-007 0.7 Approved
- DB 接続情報は FastAPI だけが持つ。Next.js には渡さない。BD-007
- 秘密情報を Git に置かない。NFR-SEC-007
- アプリ用 DB ユーザーはマスターユーザーと分ける。GRANT の詳細は実装前に決める
- 架空データだけを使う
- 本書に接続文字列、パスワード、実在の個人情報を書かない
- 無効化された利用者は、認証後の利用を拒否する。方式は BD-013

認可は Admin と Staff の区分までを要件とし、細目は BD-014 とする。DB ロールだけで画面権限を代替しない。BD-007 本文は更新しない。

## 21. テスト観点・検証方法

本書の段階では、設計レビューで次を確認する。実装後の試験項目の正本は BD-021 とする。デッドロックの完全防止や、同時実行時の全競合解消は、設計方針であり、実装前の保証ではない。

| 観点 | 確認内容 |
|---|---|
| 数量三区分 | 実在庫と引当を保存し、販売可能を算出できる。販売可能 = 実在庫 − 引当 |
| 商品登録 | 初期在庫 0 が同一トランザクションで作られる |
| 発注登録 | 在庫数量が変わらない。状態は `before_delivery` |
| 入庫 | 実納品数だけ実在庫が増える。複数回入庫できる。入庫済み数量は `receipts` から算出し、未入庫は 0。全明細が達したときだけ `delivered` |
| 受注登録 | 在庫数量が変わらない。`allocated_quantity` は 0。状態は `unallocated` |
| 引当 | 全明細一括。不足時は全体が成立しない。成功時は引当数量が受注数量と同じ。状態は `allocated` |
| 出庫 | 実在庫と引当が減り、販売可能は変わらない。明細の引当数量は 0 になる。状態は `shipped` |
| 未出庫取消 | 引当前と引当済で数量規則が分かれ、再実行で二重に変わらない。状態は `cancelled` |
| 状態 | 受注4状態、発注2状態の保存値が読める。表示名は BD-015 |
| 一意制約 | `sku_code`、伝票内 SKU、`shipments.order_id` |
| 履歴の不変 | 商品変更後も、確定済みの入庫、出庫、履歴、受注数量が変わらない |
| 原子性 | 途中失敗で一部だけ残らない。NFR-REL-001 |
| 非負 | 同時操作でも販売可能在庫を負にしない。NFR-REL-002 |
| 二重反映 | 同一入出庫を二度反映しない方針がある。条件は BD-021 |
| 対象外 | 部分引当、部分出庫、一部納品状態、発注キャンセル、返品、棚卸し、商品無効化を追加していない |

詳細な同時実行テストと二重反映テストは BD-021 で検討する。

## 22. 将来の拡張方針

一次開発では実施しない。二次開発または Release 1.0 の候補として、拡張しやすい点だけを残す。

- 複数倉庫が必要になった場合の倉庫キー
- SaaS 化する場合のテナント分離
- 返品、棚卸し、発注承認、一部納品状態、発注キャンセル
- 商品無効化が必要になった場合の持ち方
- 履歴の記録単位を BD-011 で決めたあとの履歴テーブル見直し
- 認証方式決定後の資格情報カラムまたは別テーブル

拡張のために、未承認のテーブルやカラムを先に作らない。

## 23. 未決事項・後続タスク

### 23.1 解消した事項

| ID | 内容 | 解消結果 |
|---|---|---|
| BD-010-TBD-002 | 入庫・出庫の管理単位 | 出庫は受注単位。入庫は発注明細単位 |
| BD-010-TBD-003 | 同一伝票内の同一 SKU | 重複明細を禁止する |
| BD-010-TBD-004 | SKU の一意キー | `sku_code` を NOT NULL かつ UNIQUE とする |
| BD-010-TBD-005 | 累計入庫数量の持ち方 | `receipts` から集計する。明細へ重複保存しない。未入庫は 0 |
| BD-010-TBD-006 | `users.is_active` と `products.is_active` | `users.is_active` は置く。`products.is_active` は MVP では置かない |
| BD-010-TBD-007 | 楽観ロック用 `version` | `products` と `users` に置く。初期値 1 |
| BD-010-TBD-011 の状態 | 受注・発注状態の物理値 | 受注は `unallocated` / `allocated` / `shipped` / `cancelled`。発注は `before_delivery` / `delivered`。表示名は BD-015 |

### 23.2 基本設計完了前に確認する事項

なし。最終レビューで残っていた BD-010 内の確認事項は、第4.3節と第23.1節のとおり解消した。未決の後続事項は完了扱いにしない。

### 23.3 後続タスクで確定する事項

| ID | 内容 | 担当 | 未決理由 | 影響範囲 | 確定時期 |
|---|---|---|---|---|---|
| BD-010-TBD-001 | 一般入力 VARCHAR(255)、空白のみ禁止 | プロジェクト責任者 | 決定済みSTEP 8-D。文字比較/正規化・内部型の詳細のみ残 | 全マスタ | 実装前 |
| BD-010-TBD-008 | SQL都度算出、専用VIEWなし | プロジェクト責任者 | 決定済みSTEP 8-D | 在庫一覧 | 反映済み |
| BD-010-TBD-009 | 専用業務番号なし、DB ID | プロジェクト責任者 | 決定済みBD-015-F07 | 受注・発注 | 反映済み |
| BD-010-TBD-010 | 履歴の受注IDと入庫ID FK を採用、発注IDは保存しない | プロジェクト責任者 | 決定済み BD-011 | 履歴参照 | #83差分レビュー待ち |
| BD-010-TBD-011 の履歴理由 | 4値と8組合せCHECK | プロジェクト責任者 | 決定済みBD-011 / STEP 8-D | 履歴 | 反映済み |
| SCOPE-TBD-002 | 仕入先の変更・無効化 | プロジェクト責任者 | MVP 要件が無い | `suppliers` | 必要になった時点 |
| SCOPE-TBD-006 | 初期AdminはCLI、auth_bootstrap | プロジェクト責任者 | 決定済みBD-014 | users | 反映済み |
| SCOPE-TBD-007 | 超過入庫全体拒否・許容誤差0% | プロジェクト責任者 | 決定済みBD-017 | 入庫 | 反映済み |
| SCOPE-TBD-008 | 変更数量区分ごとに1レコード | プロジェクト責任者 | 決定済み | `inventory_movements` | BD-011 |
| NFR-TBD-010 | PostgreSQLセッション | プロジェクト責任者 | 決定済みBD-014 | 認証 | 反映済み |
| NFR-TBD-009 | 監査ログの範囲と保存期間 | プロジェクト責任者 | 在庫履歴以外が未決 | 運用、保存 | BD-019 |
| NFR-TBD-016 | 同一利用者・操作・キー | プロジェクト責任者 | 決定済みBD-021-D01 | 入出庫 | 反映済み |
| BD-004-TBD-006 | リトライ回数、エラー応答 | プロジェクト責任者 | 実装詳細 | API、テスト | BD-012、BD-021 |
| BD-007-TBD-003 | RDS保存時暗号化キー aws/rds | プロジェクト責任者 | 決定済みSTEP 8-C | DB | 反映済み |
| BD-007-TBD-004 | PostgreSQL の版 | プロジェクト責任者 | 構築前決定 | 互換性 | 構築前 |
| BD-009-TBD-013 | DB マイグレーションの実行タイミングと失敗時復旧 | プロジェクト責任者 | 環境設計が Draft | デプロイ、復旧 | BD-018、詳細設計 |
| OPEN-10 | 売価・仕入値 | プロジェクト責任者 | 未確認 | 金額カラム | 未確認のまま |
| 無効ユーザーのセッション | PostgreSQL上の全セッション失効 | プロジェクト責任者 | 決定済み BD-014 | ログイン、認可 | #66差分レビュー待ち |
| 最後の Admin | 最後の有効Adminの無効化・降格を拒否 | プロジェクト責任者 | 決定済みBD-014 | users | 反映済み |
| 画面の日時表示 | Asia/Tokyo | プロジェクト責任者 | 決定済みBD-015-F01 | 画面 | 反映済み |
| 状態の画面表示名 | 保存値に対する表示名 | プロジェクト責任者 | 画面設計前 | 画面 | BD-015 |
| 商品無効化 | 必要になった場合の持ち方 | プロジェクト責任者 | MVP 要件が無い | `products` | 必要になった時点 |

### 23.4 将来の拡張時に検討する事項

- 複数倉庫、マルチテナント
- 返品、棚卸し、発注承認、一部納品状態、発注キャンセル
- 部分引当、部分出庫
- 商品無効化

## 24. BD-010の完了条件との対応

WBS と Issue #27 の完了条件は、Must の数量三区分が読めることである。

| 完了条件 | 本書での対応 |
|---|---|
| 商品、仕入先、在庫、受注、発注、履歴、利用者を描く | 第8節、第9節、第10節 |
| Must の数量三区分が読める | 第12節。実在庫と引当を保存し、販売可能は実在庫 − 引当として算出する |
| 成果物が ER 図を含む | 第9節。識別関係と非識別関係を区別する |

Version 1.0 は、責任者承認により確定した。後続タスクの未決は完了扱いにしない。Issue #27 は CLOSED のまま維持する。

## 25. レビュー指摘事項の対応結果

### 25.1 0.2 までの対応

| ID | 指摘 | 0.2 での対応 |
|---|---|---|
| Major-001 | 引当数量の整合性 | 状態別の `allocated_quantity`、出庫・解除時の明細更新、一括処理、同一トランザクション、再キャンセルを記載した |
| Major-002 | ER 図とテーブル定義 | 11テーブル、共有主キー、出庫 0..1、入庫 0..n、採用 FK と検討中 FK を揃えた |
| Major-003 | 履歴の登録方針 | 追跡項目を揃え、「履歴一式を重複なく登録する」に改めた。記録単位は BD-011 |
| Major-004 | トランザクション・排他 | 受注系と入庫系のロック順序、ROLLBACK、防止対象を記載した。リトライ詳細は後続 |
| Major-005 | 未決事項の整理 | 解消、基本設計完了前、後続、将来拡張に分類した |
| Minor-001 | 命名規則 | 制約接頭辞を `ix_` に統一した |
| Minor-002 | 日時管理 | TIMESTAMPTZ と UTC、タイムゾーン名を保持しないことを記載した |
| Minor-003 | インデックス | PK / UNIQUE との重複回避、複合列順、追加候補の限定を記載した |

### 25.2 最終レビュー結果

最終レビューでは、Version 0.2 を基本設計として合格と判定した。残存指摘への対応は次のとおりである。

| 指摘 | 1.0 での対応 |
|---|---|
| RDS 暗号化キー | 暗号化は必須とした。キーは BD-007-TBD-003 のまま未決とし、`aws/rds` は BD-007 の提案として参照した。BD-007 本文は更新していない |
| ER 図の識別関係 | `products` と `inventories` を識別関係、独立主キーを持つ子との関係を非識別関係とした。カーディナリティは維持した |
| 入庫済み数量 | `receipts.quantity` の合計とし、未入庫は 0 とした。発注状態との整合を書き、超過入庫は BD-017 で全体拒否と確定した |
| BD-010-TBD-006 | `products.is_active` は MVP では置かない。`users.is_active` は維持した |
| BD-010-TBD-010 | 履歴の受注IDと入庫ID FK を採用、発注IDは保存しない | プロジェクト責任者 | 決定済み BD-011 | 履歴参照 | #83差分レビュー待ち |
| BD-010-TBD-011 | 状態の物理値を確定した。表示名は BD-015、履歴理由の物理値は BD-011 とした。要件の日本語区分との矛盾は無い |
| 追加確認 | 販売可能在庫の式、引当・出庫・キャンセルの整合、確定履歴の不変、状態遷移とトランザクションの一致を明記した。デッドロックの完全防止は保証しない |

## 参考

- 機能要件の数量規則は、承認済み要件として維持する
- 計画書 1.1 の PostgreSQL / SQLAlchemy 暫定表記は、変更管理の対象になり得る。本書では計画書を更新しない
- 構成設計 0.3 の「販売可能在庫を更新」は、数量の変化として読む。保存カラムの追加根拠にはしない
- 構成設計 0.3 の「履歴を1回だけ登録する」は、履歴一式の重複防止として読む。BD-004 本文は更新しない
- BD-007 0.3 の暗号化キー提案を決定済みへ進める場合は、BD-007 の承認と、必要なら変更管理で扱う。本書では BD-007 を更新しない

## BD-022 統合追加定義（#66・#83）

次の定義は承認済み方針の参照元 BD-014 第14節と BD-012 第7.2節を統合したもの。具体的 VARCHAR 長、マイグレーション・権限・テストは詳細設計で検証する。

### users

第10.1節に BD-014 の認証列を統合した。同じ列の重複定義は置かない。一般入力VARCHAR(255)はSTEP 8-Dで決定済み、内部ハッシュ等は詳細設計。

### sessions

| 論理名 | 物理名 | 型 | NULL | 制約 |
|---|---|---|---|---|
| セッションID | `id` | BIGINT IDENTITY | 不可 | PK |
| 利用者 | `user_id` | BIGINT | 不可 | FK `users.id` |
| Session ハッシュ | `session_token_hash` | CHAR(64) | 不可 | UNIQUE |
| CSRF ハッシュ | `csrf_token_hash` | CHAR(64) | 不可 | なし |
| 作成日時 | `created_at` | TIMESTAMPTZ | 不可 | なし |
| 最終操作 | `last_seen_at` | TIMESTAMPTZ | 不可 | なし |
| 絶対期限 | `absolute_expires_at` | TIMESTAMPTZ | 不可 | `absolute_expires_at > created_at` |
| 失効日時 | `revoked_at` | TIMESTAMPTZ | 可 | なし |
| 失効理由 | `revoke_reason` | VARCHAR | 可 | なし |

索引:

- `UNIQUE (session_token_hash)`
- `UNIQUE (user_id) WHERE revoked_at IS NULL`
- `(user_id, revoked_at)`
- 述語に `now()` や `last_seen_at` との比較は使わない

### login_attempts

| 論理名 | 物理名 | 型 | NULL | 制約 |
|---|---|---|---|---|
| ID | `id` | BIGINT IDENTITY | 不可 | PK |
| 単位 | `scope_type` | VARCHAR | 不可 | CHECK (`account`, `ip`, `csrf_ip`) |
| 対象 | `scope_key` | VARCHAR | 不可 | `login_id` または IP |
| 窓開始 | `window_started_at` | TIMESTAMPTZ | 不可 | なし |
| 回数 | `attempt_count` | INTEGER | 不可 | `attempt_count >= 0` |
| 制限解除 | `locked_until` | TIMESTAMPTZ | 可 | なし |
| 更新日時 | `updated_at` | TIMESTAMPTZ | 不可 | なし |

`UNIQUE (scope_type, scope_key)`。アカウント行の `attempt_count` は失敗回数、ip行はログイン要求回数、csrf_ip行は匿名CSRF発行要求回数である。

### login_csrf_tokens

| 物理名 | 型 | 制約 |
|---|---|---|
| `id` | BIGINT IDENTITY | PK |
| `browser_id_hash` | CHAR(64) | UNIQUE。同一ブラウザは 1 行 |
| `token_hash` | CHAR(64) | UNIQUE。再発行時に置き換える |
| `expires_at` | TIMESTAMPTZ | NOT NULL。再発行時に更新する |
| `consumed_at` | TIMESTAMPTZ | NULL 可。再発行時は NULL に戻す |

### audit_logs

| 物理名 | 型 | NULL | 制約 |
|---|---|---|---|
| `id` | BIGINT IDENTITY | 不可 | PK |
| `occurred_at` | TIMESTAMPTZ | 不可 | なし |
| `actor_user_id` | BIGINT | 可 | FK `users.id` |
| `actor_login_id` | VARCHAR | 可 | 失敗ログイン用 |
| `action` | VARCHAR | 不可 | なし |
| `target_type` | VARCHAR | 可 | なし |
| `target_id` | VARCHAR | 可 | なし |
| `result` | VARCHAR | 不可 | CHECK (`success`, `failure`, `denied`) |
| `request_id` | UUID | 不可 | なし |
| `client_ip` | VARCHAR | 可 | なし |
| `detail` | JSONB | 可 | 秘密を入れない |

索引: `(occurred_at)`、`(actor_user_id, occurred_at)`、`(request_id)`。

### auth_bootstrap

| 物理名 | 型 | 制約 |
|---|---|---|
| `id` | INTEGER | PK。値は 1 のみ |
| `initialized_at` | TIMESTAMPTZ | NULL 可 |
| `updated_at` | TIMESTAMPTZ | NOT NULL |


### idempotency_keys

| カラム | 型（案） | 制約・意味 |
|---|---|---|
| id | BIGINT IDENTITY | PK |
| user_id | BIGINT | NOT NULL FK users.id / RESTRICT |
| operation | VARCHAR | NOT NULL、固定operationId |
| idempotency_key | UUID | NOT NULL |
| request_hash | CHAR(64) | NOT NULL、SHA-256小文字hex |
| response_status | SMALLINT | 処理中NULL、確定時200/201 |
| response_body | JSONB | 処理中NULL、確定時許可済みJSON。機密情報禁止 |
| response_location | VARCHAR | nullable、201の取得URI |
| created_at | TIMESTAMPTZ | NOT NULL |
| expires_at | TIMESTAMPTZ | NOT NULL、成功時から24h（処理中は暫定値を設定） |

UNIQUE(user_id, operation, idempotency_key)、expires_atのB-tree、PK/UNIQUEの重複索引は不要。CHECK response_status IS NULLとresponse_body IS NULLの一致、成功ステータスの許可値、expires_at > created_at（DB同一時点精度を確認）。確保中行は未COMMITで外部に見せない。COMMIT前に成功応答を必ず設定することはサービス規約と結合テストで保証し、途中状態の行をCOMMITしない。期限削除は履歴のappend-only制約とは別のメンテナンス権限。通常業務ロールは履歴をDELETEできない。

監査ログは通常アプリ Role の UPDATE/DELETE を禁止し、90日保持。期限削除は分離された保守権限。履歴の Append-only と冪等性の期限削除を分離する。認証、冪等性、業務更新の一貫したロック順序と結合テストを #66/#83 で検証する。17テーブルの実DDL・Migration・実PostgreSQL検証は未実施。


## BD-022 STEP 7 再レビュー差分（2026-12-30）

第8節の17テーブル一覧を単一の表へ修正し、第10.1節へ認証列を統合した。BD-014-P18、BD-017 のロック順序と再送を第15節・第16節に明記。DDL・実DB・正式承認は未実施。

## BD-022 STEP 8-D 個別承認（2026-12-30）
Version 1.1 Approved。17テーブル、数量・履歴CHECK、外部キー、排他、再取消、六操作の冪等性、専用伝票番号なし、仕入先同名許容、販売可能在庫のSQL算出を確定。ログインID変更時は旧/新のアカウント試行行→必要なAdmin共通advisory lock→関係users ID昇順→sessions→監査の順で原子的に更新する（認証設計のSTEP 8-D節参照）。ログイン後の再検証に login_id を含める。DDL、Migration、GRANT、実DB結合検証は未実施。正規化・型の詳細、期限削除ジョブ、復元後照合、PostgreSQL版は責任者が実装/構築前に確定。過去版の記録は歴史的参照。

## BD-022 STEP 8-E（2026-12-30）

17表を維持。認証設計1.2のNFC・大小文字区別・前後空白拒否・正規化後255文字のlogin_idを一意制約と試行キーに適用。旧新試行行の保守的合算・期限継承とロック順は同設計の通り。scope_type=csrf_ipを追加、独立60/5分。失効7日、CSRF期限後24h、試行窓/ロック終了後24h、監査90日。保守権限・行ロック再確認。最後の有効Adminリセットは共通advisory lockで409、再有効化は変更必須状態と期限を保持。鍵選択に既存csrf_token_hashを利用。DDL/GRANT/Migration・実DB検証は未実施。
