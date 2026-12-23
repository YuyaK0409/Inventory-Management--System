# データベース基本設計書

- 文書ID: BD-DOC-010
- 文書名: データベース基本設計書
- Version: 0.1
- Status: Draft（承認前）。レビュー前の初稿
- タスクID: BD-010
- 関連Issue: BD-010（[#27](https://github.com/YuyaK0409/Inventory-Management--System/issues/27)）
- 根拠: [プロジェクト計画書](../00_project/project-plan.md) 1.1、[WBS](../00_project/wbs.md) 0.5、[スコープ](../01_requirements/scope.md) 0.4、[機能要件](../01_requirements/functional-requirements.md) 0.5、[非機能要件](../01_requirements/non-functional-requirements.md) 0.5、[To-Be](../01_requirements/to-be.md) 0.4 Draft、[システム構成設計書](system-architecture.md) 0.3 承認済み、[AWSサービス選定書](aws-service-selection.md) 0.3 承認済み、[コンピューティング・ストレージ設計書](compute-storage-design.md) 0.3 Draft、[環境設計書](environment-design.md) 0.1 Draft
- 作成日: 2026-12-23

本書は BD-010 のデータベース基本設計案である。WBS の完了条件は、Must の数量三区分が読めることである。正式決定はプロジェクト責任者が行う。アプリケーションコード、DDL、Alembic 実装、AWSリソースの作成、DB への変更は対象外である。履歴の記録単位は BD-011、API と冪等性は BD-012、認証は BD-013、認可は BD-014、超過入庫は BD-017、バックアップ手順は BD-018、同時実行テストは BD-021 で扱う。

文中の区分は次のとおりとする。

- 決定済み: 責任者が BD-010 の設計方針として示した事項、または承認済み要件・選定・構成
- 提案: AI が整理したカラム案、制約案、図の描き方。責任者の承認前は未決
- 未決: 後続タスクまたは責任者が決める事項
- 公式制約: 公式資料で確認した PostgreSQL 等の動作。本書の承認事項とは分けて書く

既存の承認済み文書と、BD-005〜BD-009 の本文は、今回更新していない。

## 1. 文書管理情報・改訂履歴

| 項目 | 内容 |
|---|---|
| 目的 | 商品、仕入先、在庫、受注、発注、履歴、利用者の持ち方を残し、数量三区分が読めるようにする |
| 対象範囲 | 一次開発の学習用 DB。単一企業、単一倉庫 |
| 対象外 | 実装、マイグレーションファイル、認証方式の確定、API 仕様、超過入庫の採否、履歴の記録単位の確定 |
| 後続 | BD-011 履歴、BD-012 API、BD-013 認証、BD-014 認可、BD-017 超過入庫、BD-018 バックアップ、BD-021 テスト |
| 承認 | 本書は Draft である。既存文書の本文は更新していない |

| Version | 日付 | 変更内容 |
|---|---|---|
| 0.1 | 2026-12-23 | BD-010 の初版 Draft。11テーブル、数量三区分、状態、トランザクション、排他、未決事項を記録した |

## 2. 目的・対象範囲・対象外

データベースは、業務データの正本を持つ。画面と API は、この正本を参照し、承認済みの数量規則に従って更新する。

対象範囲:

- 11テーブルの責務、関係、主要カラム
- 実在庫、引当在庫、販売可能在庫の持ち方
- 受注と発注の状態
- トランザクション、排他、削除と履歴の方針
- マイグレーションと DB セキュリティの方針

対象外:

- マルチテナント、複数倉庫
- 部分引当、未承認の部分出庫
- システム内発注承認、一部納品ステータス、発注キャンセル
- 返品、棚卸し
- 外部 EC、POS、会計連携
- AI 機能
- セッション等、認証方式に依存するテーブル
- 売価、仕入値。OPEN-10 は未確認

## 3. 参照資料・関連要件ID

| 資料 | Version / Status | 本書での使い方 |
|---|---|---|
| 機能要件 | 0.5 承認済み | FR-001〜FR-010、FR-013〜FR-020、EX-01 |
| 非機能要件 | 0.5 承認済み | NFR-REL-001〜003、NFR-SEC-002、NFR-SEC-003、NFR-SEC-007、NFR-REC-008 |
| スコープ | 0.4 承認済み | Must、第4.5節の履歴項目、SCOPE-TBD-002 / 006 / 007 / 008 |
| To-Be | 0.4 Draft | 目標業務の参考。範囲の正本にはしない |
| システム構成設計書 | 0.3 承認済み | モジュール境界、トランザクション境界の提案 |
| AWSサービス選定書 | 0.3 承認済み | RDS for PostgreSQL |
| コンピューティング・ストレージ設計書 | 0.3 Draft | RDS 非公開、TLS、暗号化。未決は未決のまま |
| 環境設計書 | 0.1 Draft | 環境ごとの DB。停止中のデプロイ保留 |
| WBS | 0.5 承認済み | BD-010 の完了条件 |

関連する要件 ID:

- 数量: FR-005、FR-007、FR-008、FR-009、FR-016、EX-01
- 商品と仕入先: FR-001、FR-002、FR-014
- 受注と発注: FR-004、FR-015、FR-017
- 履歴: FR-010、スコープ第4.5節
- 利用者: FR-018、FR-019、FR-020
- 品質: NFR-REL-001、NFR-REL-002、NFR-REL-003
- 未決: SCOPE-TBD-002、SCOPE-TBD-006、SCOPE-TBD-007、SCOPE-TBD-008、NFR-TBD-010、BD-004-TBD-006

数量の三区分は、機能要件 0.5 の AI提案である。顧客が確定した定義ではない。MVP では、この三区分を検証できる持ち方にする。非機能要件 0.5 は、販売可能在庫の式を非機能の計算式としては確定していない。

## 4. 承認済み意思決定事項

プロジェクト責任者が BD-010 の設計方針として承認した事項は次のとおりである。

| No | 決定 |
|---|---|
| 1 | 11テーブルを基本構成とする |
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

## 5. データベース設計方針

- 業務データの正本は PostgreSQL とする。BD-004、BD-007
- 現在庫は `inventories` に持ち、取引の経緯は受注、発注、入庫、出庫、履歴に分ける
- 販売可能在庫を、独立した更新可能カラムとして保存しない
- 在庫数量を変える成功操作は、在庫・入出庫管理が履歴を1回だけ登録する。BD-004
- 他モジュールの内部データへ、別モジュールが直接書き込む前提にはしない。BD-004
- 一次開発では `tenant_id` と `warehouse_id` を置かない
- 未承認の業務ルールは、制約として固定しない

販売可能在庫の算出は、アプリケーションで行う案とする。VIEW でも公開するかは BD-010-TBD-008 とする。

## 6. 命名規則

決定済み:

- テーブル名とカラム名は snake_case
- テーブル名は複数形
- 主キーは、`inventories` を除き `id`

提案:

- 外部キーは `{参照先単数形}_id`
- 真偽値は `is_` で始める
- 日時は `_at` で終える
- 数量は `_qty` または `_quantity` で終える。本書の案では在庫集約を `_qty`、取引数量を `_quantity` とする
- 制約名は `pk_`、`fk_`、`uq_`、`ck_`、`ix_` で始める

予約語との衝突を避ける。`orders` は PostgreSQL の予約語ではないが、SQL では識別子として扱う。

## 7. データ型の選定方針

決定済み:

- 数量は INTEGER
- 日時は TIMESTAMPTZ。保存値は UTC
- ステータスは VARCHAR + CHECK
- 主キーは BIGINT + IDENTITY。`inventories.product_id` は例外

提案:

- 名称、コード、ログイン ID は VARCHAR。長さは BD-010-TBD-001
- 真偽値は BOOLEAN
- 金額カラムは置かない。OPEN-10
- 楽観ロック用の版番号を置く場合は INTEGER。採否は BD-010-TBD-007

CHECK で表せる範囲は、単一行の数量と状態に限る。テーブルをまたぐ合計一致は、トランザクションとアプリの検証で守る。

## 8. テーブル一覧・責務

| テーブル | 責務 | 主な要件 |
|---|---|---|
| `users` | 利用者。Admin と Staff | FR-018、FR-019、FR-020 |
| `products` | 1レコード1 SKU | FR-001、FR-014 |
| `suppliers` | 仕入先の登録と参照 | FR-002 |
| `inventories` | 現在の実在庫と引当在庫 | FR-006、FR-016 |
| `inventory_movements` | 在庫変更履歴 | FR-010 |
| `orders` | 受注ヘッダと状態 | FR-015、FR-017、EX-01 |
| `order_items` | 受注明細と引当数量 | FR-007、FR-009 |
| `shipments` | 出庫実績 | FR-008 |
| `purchase_orders` | 発注ヘッダと納品状態 | FR-004 |
| `purchase_order_items` | 発注明細 | FR-004、FR-005 |
| `receipts` | 入庫実績 | FR-005 |

認証方式に依存するセッション等は、BD-013 以降で検討する。

提案する関係:

- `products` と `inventories` は 1 対 1
- 受注と発注はヘッダと明細
- `receipts` は入庫の実績行とし、発注明細に複数行を持てる
- `shipments` は MVP では受注に対して 0 または 1 件
- 入庫ヘッダを別に持つと 11テーブルを超える。BD-010-TBD-002

## 9. Mermaidによる全体ER図

次図は提案である。履歴の粒度、同一伝票内の同一 SKU 複数明細、入庫ヘッダの要否は未決のため、確定した多重度としては読まない。

```mermaid
erDiagram
  users ||--o{ orders : registers
  users ||--o{ purchase_orders : registers
  users ||--o{ inventory_movements : changes
  users ||--o{ shipments : ships
  users ||--o{ receipts : receives

  products ||--|| inventories : has
  products ||--o{ inventory_movements : recorded
  products ||--o{ order_items : ordered
  products ||--o{ purchase_order_items : purchased

  suppliers ||--o{ purchase_orders : supplies

  orders ||--|{ order_items : contains
  orders ||--o| shipments : shipped_as

  purchase_orders ||--|{ purchase_order_items : contains
  purchase_order_items ||--o{ receipts : received_as
```

`receipts` を発注明細の子とするのは提案である。商品への参照を `receipts` に直接持つかは、明細経由で足りるかを見て決める。

## 10. 各テーブルの主要カラム定義

未承認の長さ、初期値、業務制約は提案または未決とする。NULL 可否のうち、識別子と数量と状態は NOT NULL の案とする。

### 10.1 users

| 論理名 | 物理名 | データ型 | PK/FK | NULL | UNIQUE | CHECK | デフォルト | 役割 |
|---|---|---|---|---|---|---|---|---|
| 利用者ID | `id` | BIGINT IDENTITY | PK | 不可 | PK | なし | IDENTITY | 内部識別子 |
| ログインID | `login_id` | VARCHAR | なし | 不可 | 一意の案 | 空文字禁止の案 | なし | ログイン識別。長さは未決 |
| 表示名 | `display_name` | VARCHAR | なし | 不可 | なし | なし | なし | 画面表示の案 |
| 権限区分 | `role` | VARCHAR | なし | 不可 | なし | `admin` / `staff` の案 | なし | FR-020 |
| 有効 | `is_active` | BOOLEAN | なし | 不可 | なし | なし | TRUE の案 | 無効化。採否は BD-010-TBD-006 |
| 作成日時 | `created_at` | TIMESTAMPTZ | なし | 不可 | なし | なし | なし | UTC |
| 更新日時 | `updated_at` | TIMESTAMPTZ | なし | 不可 | なし | なし | なし | UTC |

パスワード、セッション、初期管理者の作り方は置かない。NFR-TBD-010、SCOPE-TBD-006、BD-013、BD-014。

### 10.2 products

| 論理名 | 物理名 | データ型 | PK/FK | NULL | UNIQUE | CHECK | デフォルト | 役割 |
|---|---|---|---|---|---|---|---|---|
| 商品ID | `id` | BIGINT IDENTITY | PK | 不可 | PK | なし | IDENTITY | 内部識別子 |
| SKUコード | `sku_code` | VARCHAR | なし | 不可の案 | 一意の案 | 空文字禁止の案 | なし | 検索キーの案。BD-010-TBD-004 |
| 名称 | `name` | VARCHAR | なし | 不可 | なし | なし | なし | FR-001、FR-014 |
| 色 | `color` | VARCHAR | なし | 不可の案 | なし | なし | なし | FR-001 |
| サイズ | `size` | VARCHAR | なし | 不可の案 | なし | なし | なし | FR-001 |
| 有効 | `is_active` | BOOLEAN | なし | 不可 | なし | なし | TRUE の案 | 無効化。採否は BD-010-TBD-006 |
| 版番号 | `version` | INTEGER | なし | 不可の案 | なし | `version >= 1` の案 | 1 の案 | 楽観ロック。BD-010-TBD-007 |
| 作成日時 | `created_at` | TIMESTAMPTZ | なし | 不可 | なし | なし | なし | UTC |
| 更新日時 | `updated_at` | TIMESTAMPTZ | なし | 不可 | なし | なし | なし | UTC |

色またはサイズが違えば別 SKU とする。FR-001。名称 + 色 + サイズの一意制約を置くかは BD-010-TBD-004。

### 10.3 suppliers

| 論理名 | 物理名 | データ型 | PK/FK | NULL | UNIQUE | CHECK | デフォルト | 役割 |
|---|---|---|---|---|---|---|---|---|
| 仕入先ID | `id` | BIGINT IDENTITY | PK | 不可 | PK | なし | IDENTITY | 内部識別子 |
| 仕入先名 | `name` | VARCHAR | なし | 不可 | なし | なし | なし | FR-002。一意制約は未決 |
| 作成日時 | `created_at` | TIMESTAMPTZ | なし | 不可 | なし | なし | なし | UTC |
| 更新日時 | `updated_at` | TIMESTAMPTZ | なし | 不可 | なし | なし | なし | UTC |

変更と無効化の要件は無く、MVP には含めない。SCOPE-TBD-002。そのため無効化カラムは置かない案とする。

### 10.4 inventories

| 論理名 | 物理名 | データ型 | PK/FK | NULL | UNIQUE | CHECK | デフォルト | 役割 |
|---|---|---|---|---|---|---|---|---|
| 商品ID | `product_id` | BIGINT | PK / FK | 不可 | PK | なし | なし | 商品と1対1 |
| 実在庫数 | `on_hand_qty` | INTEGER | なし | 不可 | なし | `>= 0` | 0 の案 | 入庫と出庫の結果 |
| 引当在庫数 | `allocated_qty` | INTEGER | なし | 不可 | なし | `>= 0` かつ `<= on_hand_qty` | 0 の案 | 未出庫の確保数量 |
| 更新日時 | `updated_at` | TIMESTAMPTZ | なし | 不可 | なし | なし | なし | UTC |

販売可能在庫数のカラムは置かない。商品登録時は、初期在庫 0 の行を同一トランザクションで作る案とする。

### 10.5 inventory_movements

記録単位は SCOPE-TBD-008 / BD-011 で決める。次は、スコープ第4.5節の必須項目を置けるようにした候補であり、1操作1件とも数量種別ごととも確定しない。

| 論理名 | 物理名 | データ型 | PK/FK | NULL | UNIQUE | CHECK | デフォルト | 役割 |
|---|---|---|---|---|---|---|---|---|
| 履歴ID | `id` | BIGINT IDENTITY | PK | 不可 | PK | なし | IDENTITY | 内部識別子 |
| 商品ID | `product_id` | BIGINT | FK | 不可 | なし | なし | なし | 対象 SKU |
| 変更日時 | `changed_at` | TIMESTAMPTZ | なし | 不可 | なし | なし | なし | UTC |
| 変更者 | `changed_by` | BIGINT | FK | 不可 | なし | なし | なし | `users.id` |
| 変更理由 | `reason` | VARCHAR | なし | 不可 | なし | 入庫、引当、出庫、未出庫取消の案 | なし | FR-010。値の正式名は未決 |
| 数量区分 | `quantity_type` | VARCHAR | なし | 未決 | なし | 実在庫 / 引当 / 販売可能の案 | なし | BD-011 まで未決 |
| 変更数量 | `change_qty` | INTEGER | なし | 不可 | なし | 0 以外の案 | なし | 増減 |
| 変更前数量 | `before_qty` | INTEGER | なし | 不可 | なし | `>= 0` の案 | なし | 変更前 |
| 変更後数量 | `after_qty` | INTEGER | なし | 不可 | なし | `>= 0` の案 | なし | 変更後 |
| 受注ID | `order_id` | BIGINT | FK | 可の案 | なし | なし | なし | 引当、出庫、取消の追跡案 |
| 発注ID | `purchase_order_id` | BIGINT | FK | 可の案 | なし | なし | なし | 入庫の追跡案 |

引当前の取消は数量が変わらないため、FR-010 の増減理由にしない。EX-01。

### 10.6 orders

| 論理名 | 物理名 | データ型 | PK/FK | NULL | UNIQUE | CHECK | デフォルト | 役割 |
|---|---|---|---|---|---|---|---|---|
| 受注ID | `id` | BIGINT IDENTITY | PK | 不可 | PK | なし | IDENTITY | 内部識別子 |
| 受注番号 | `order_no` | VARCHAR | なし | 不可の案 | 一意の案 | なし | なし | 業務キー。BD-010-TBD-009 |
| 販売経路 | `channel` | VARCHAR | なし | 不可 | なし | `store` / `online` の案 | なし | FR-015 |
| 状態 | `status` | VARCHAR | なし | 不可 | なし | 第13節の4状態の案 | 引当前の案 | FR-017 |
| 受注日時 | `ordered_at` | TIMESTAMPTZ | なし | 不可 | なし | なし | なし | UTC |
| 登録者 | `created_by` | BIGINT | FK | 不可 | なし | なし | なし | `users.id` |
| 版番号 | `version` | INTEGER | なし | 不可の案 | なし | `>= 1` の案 | 1 の案 | 同一受注の競合。BD-010-TBD-007 |
| 作成日時 | `created_at` | TIMESTAMPTZ | なし | 不可 | なし | なし | なし | UTC |
| 更新日時 | `updated_at` | TIMESTAMPTZ | なし | 不可 | なし | なし | なし | UTC |

### 10.7 order_items

| 論理名 | 物理名 | データ型 | PK/FK | NULL | UNIQUE | CHECK | デフォルト | 役割 |
|---|---|---|---|---|---|---|---|---|
| 受注明細ID | `id` | BIGINT IDENTITY | PK | 不可 | PK | なし | IDENTITY | 内部識別子 |
| 受注ID | `order_id` | BIGINT | FK | 不可 | なし | なし | なし | 親受注 |
| 商品ID | `product_id` | BIGINT | FK | 不可 | なし | なし | なし | SKU |
| 受注数量 | `quantity` | INTEGER | なし | 不可 | なし | `> 0` | なし | 注文数量 |
| 引当数量 | `allocated_quantity` | INTEGER | なし | 不可 | なし | `>= 0` かつ `<= quantity` | 0 の案 | 確保済み数量 |

同一受注内で同じ `product_id` を複数行許すかは BD-010-TBD-003。許さない場合の一意制約は `(order_id, product_id)` の案とする。

MVP の一括引当では、成立時に各明細の `allocated_quantity` を `quantity` と同じにする案とする。部分引当は持たない。

### 10.8 shipments

| 論理名 | 物理名 | データ型 | PK/FK | NULL | UNIQUE | CHECK | デフォルト | 役割 |
|---|---|---|---|---|---|---|---|---|
| 出庫ID | `id` | BIGINT IDENTITY | PK | 不可 | PK | なし | IDENTITY | 内部識別子 |
| 受注ID | `order_id` | BIGINT | FK | 不可 | 一意の案 | なし | なし | MVP は受注単位。BD-010-TBD-002 |
| 出庫日時 | `shipped_at` | TIMESTAMPTZ | なし | 不可 | なし | なし | なし | UTC |
| 出庫者 | `shipped_by` | BIGINT | FK | 不可 | なし | なし | なし | `users.id` |

出庫数量は、引当済みの `order_items.allocated_quantity` を使う案とする。部分出庫は追加しない。出庫明細テーブルは置かない案とする。

### 10.9 purchase_orders

| 論理名 | 物理名 | データ型 | PK/FK | NULL | UNIQUE | CHECK | デフォルト | 役割 |
|---|---|---|---|---|---|---|---|---|
| 発注ID | `id` | BIGINT IDENTITY | PK | 不可 | PK | なし | IDENTITY | 内部識別子 |
| 発注番号 | `purchase_order_no` | VARCHAR | なし | 不可の案 | 一意の案 | なし | なし | 業務キー。BD-010-TBD-009 |
| 仕入先ID | `supplier_id` | BIGINT | FK | 不可 | なし | なし | なし | FR-002、FR-004 |
| 状態 | `status` | VARCHAR | なし | 不可 | なし | `before_delivery` / `delivered` の案 | 納品前の案 | FR-004 |
| 発注日時 | `ordered_at` | TIMESTAMPTZ | なし | 不可 | なし | なし | なし | UTC |
| 登録者 | `created_by` | BIGINT | FK | 不可 | なし | なし | なし | `users.id` |
| 作成日時 | `created_at` | TIMESTAMPTZ | なし | 不可 | なし | なし | なし | UTC |
| 更新日時 | `updated_at` | TIMESTAMPTZ | なし | 不可 | なし | なし | なし | UTC |

承認者、承認日時、一部納品、キャンセル状態は置かない。

### 10.10 purchase_order_items

| 論理名 | 物理名 | データ型 | PK/FK | NULL | UNIQUE | CHECK | デフォルト | 役割 |
|---|---|---|---|---|---|---|---|---|
| 発注明細ID | `id` | BIGINT IDENTITY | PK | 不可 | PK | なし | IDENTITY | 内部識別子 |
| 発注ID | `purchase_order_id` | BIGINT | FK | 不可 | なし | なし | なし | 親発注 |
| 商品ID | `product_id` | BIGINT | FK | 不可 | なし | なし | なし | SKU |
| 発注数量 | `ordered_quantity` | INTEGER | なし | 不可 | なし | `> 0` | なし | 発注数 |
| 累計入庫数量 | `received_quantity` | INTEGER | なし | 不可 | なし | `>= 0` | 0 の案 | 累計。持ち方は BD-010-TBD-005 |

同一発注内の同一 SKU 複数明細は BD-010-TBD-003。`received_quantity <= ordered_quantity` は、超過入庫が未決のため置かない。SCOPE-TBD-007。

### 10.11 receipts

| 論理名 | 物理名 | データ型 | PK/FK | NULL | UNIQUE | CHECK | デフォルト | 役割 |
|---|---|---|---|---|---|---|---|---|
| 入庫ID | `id` | BIGINT IDENTITY | PK | 不可 | PK | なし | IDENTITY | 内部識別子 |
| 発注明細ID | `purchase_order_item_id` | BIGINT | FK | 不可 | なし | なし | なし | 対象明細 |
| 入庫数量 | `quantity` | INTEGER | なし | 不可 | なし | `> 0` | なし | 実納品数。FR-005 |
| 入庫日時 | `received_at` | TIMESTAMPTZ | なし | 不可 | なし | なし | なし | UTC |
| 入庫者 | `received_by` | BIGINT | FK | 不可 | なし | なし | なし | `users.id` |

複数回の入庫は、同じ発注明細に複数の `receipts` 行として残す案とする。1回の操作で複数商品を入庫する場合の操作単位キーは、BD-012 と BD-021 まで未決とする。

## 11. 主キー・外部キー・一意制約・NOT NULL・CHECK

決定済み:

- 主キーは BIGINT + IDENTITY。`inventories` は `product_id`
- `inventories.product_id` は `products.id` への FK
- 数量の非負と、引当が実在庫を超えないこと

提案する主な制約:

| 対象 | 制約案 |
|---|---|
| `users.login_id` | UNIQUE、NOT NULL |
| `users.role` | CHECK (`admin`, `staff`) |
| `products.sku_code` | UNIQUE。採否は BD-010-TBD-004 |
| `inventories` | `on_hand_qty >= 0`、`allocated_qty >= 0`、`allocated_qty <= on_hand_qty` |
| `orders.status` | CHECK（引当前、引当済、出庫済、キャンセル済） |
| `orders.channel` | CHECK（店舗、オンライン） |
| `order_items.quantity` | `> 0` |
| `order_items.allocated_quantity` | `>= 0` かつ `<= quantity` |
| `purchase_orders.status` | CHECK（納品前、納品済み） |
| `purchase_order_items.ordered_quantity` | `> 0` |
| `receipts.quantity` | `> 0` |
| `shipments.order_id` | UNIQUE。受注単位出庫を採る場合 |

外部キーは、存在する親だけを参照する。削除時の動作は、取引と履歴を残すため RESTRICT の案とする。

単一テーブルの CHECK だけでは、次を保証できない。

- `inventories.allocated_qty` と、対象商品の未出庫受注明細の引当合計が一致すること
- 発注の累計入庫数量と `receipts` の合計が一致すること
- 全明細が引き当たったときだけ受注が引当済になること

これらは、同一トランザクション内の更新と、後続の検証で守る。

## 12. 在庫数量の管理方式

決定済み:

販売可能在庫 = 実在庫 - 引当在庫

維持する整合性:

- 実在庫 >= 0
- 引当在庫 >= 0
- 引当在庫 <= 実在庫
- 受注、発注、入出庫の処理数量は正の整数
- 受注明細の引当数量は 0 以上、受注数量以下
- 現在庫の引当数量と、対象受注明細の引当合計が一致する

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

引当は受注の全明細を一括で処理する。1明細でも販売可能在庫が足りなければ、全体を成立させない。

同じ商品の受注明細が複数ある場合の合算方法は、BD-010-TBD-003 まで未決とする。未決のあいだは、明細ごとに販売可能在庫と比較する実装を確定しない。

商品登録時は、`products` の挿入と、`on_hand_qty = 0`、`allocated_qty = 0` の `inventories` 挿入を同一トランザクションで行う案とする。

## 13. 受注・発注の状態遷移図

受注で区別する状態:

- 引当前
- 引当済
- 出庫済
- キャンセル済

出庫済み受注のキャンセルは MVP 対象外である。

```mermaid
stateDiagram-v2
  [*] --> unallocated: 受注登録
  unallocated --> allocated: 全明細の一括引当
  unallocated --> cancelled: 未出庫取消
  allocated --> shipped: 出庫
  allocated --> cancelled: 未出庫取消。引当解除
  shipped --> [*]
  cancelled --> cancelled: 再実行。数量は変えない
```

発注の MVP 状態:

- 納品前
- 納品済み

```mermaid
stateDiagram-v2
  [*] --> before_delivery: 発注登録
  before_delivery --> before_delivery: 一部入庫。累計が未達
  before_delivery --> delivered: 全明細の累計が入庫必要数に達する
  delivered --> [*]
```

複数回の入庫を許す。複数商品がある場合は、明細ごとの数量を見る。一部納品という独立状態、システム内承認、発注キャンセルは持たない。超過入庫の扱いは BD-017 で決める。

物理値の英語名は提案である。画面表示名は BD-015 で扱う。

## 14. 業務操作と更新対象テーブルの対応

| 操作 | 更新するテーブル案 | 更新しないもの |
|---|---|---|
| 利用者登録・変更 | `users` | 在庫、履歴 |
| 商品登録 | `products`、`inventories` | 履歴 |
| 商品変更 | `products` | 在庫数量 |
| 仕入先登録 | `suppliers` | 在庫 |
| 受注登録 | `orders`、`order_items` | 在庫、履歴、受注の引当済 |
| 在庫引当 | `inventories`、`order_items`、`orders`、`inventory_movements` | 実在庫 |
| 出庫 | `inventories`、`orders`、`shipments`、`inventory_movements` | 販売可能在庫の保存値。保存値自体を持たない |
| 未出庫取消 | `orders`。引当済なら `inventories`、`order_items`、`inventory_movements` | 実在庫。引当前は数量と履歴 |
| 発注登録 | `purchase_orders`、`purchase_order_items` | 在庫、履歴 |
| 入庫 | `receipts`、`purchase_order_items`、`purchase_orders`、`inventories`、`inventory_movements` | 引当在庫 |

履歴は、数量が変わった成功操作についてだけ登録する。構成設計 0.3 のシーケンスは、販売可能在庫の変化を文章で書いている。本書は、その変化を算出結果として扱い、保存カラムにはしない。BD-004 本文は更新しない。

## 15. トランザクション管理

決定済みの方針:

- 当該操作に必要な、在庫更新、受注明細更新、取引状態更新、入出庫記録、在庫変更履歴を同一トランザクションに含める
- 一部処理が失敗した場合は全体を ROLLBACK する
- トランザクションは必要最小限の時間にする
- 途中失敗で一部だけ反映しない。NFR-REL-001

操作ごとの境界案:

| 操作 | 同一トランザクションに含める案 | 失敗時 |
|---|---|---|
| 商品登録 | `products` と初期 `inventories` | 商品も在庫行も残さない |
| 受注登録 | `orders` と `order_items` | 受注を残さない |
| 在庫引当 | 在庫、明細引当数量、受注状態、履歴 | 処理前へ戻す。不足時は何も変えない |
| 出庫 | 在庫、受注状態、出庫記録、履歴 | 処理前へ戻す |
| 未出庫取消 | 受注状態。引当済なら在庫、明細、履歴 | 処理前へ戻す |
| 発注登録 | 発注ヘッダと明細 | 発注を残さない |
| 入庫 | 入庫記録、累計、発注状態、在庫、履歴 | 処理前へ戻す |

トランザクションの外で、利用者への通知や画面再表示を行う案とする。ロック待ちのあいだに外部 API を呼ばない。

BD-004-TBD-006 のうち、制御方式の詳細、SQL、リトライ回数は後続に残す。

## 16. 排他制御・競合対策・二重更新防止方針

決定済み:

- READ COMMITTED を基本とする
- 商品等の変更には楽観的ロックを検討する
- 在庫引当には、条件付き UPDATE または SELECT FOR UPDATE 等の行ロックを使う
- 複数商品のロック取得順序を統一する
- 同一受注への引当、出庫、キャンセルの競合を制御する
- 発注の累計入庫数量の確認と更新を一貫して行う
- デッドロック発生時の再試行方針を持つ
- 二重入庫、二重出庫を防止する

提案:

- 在庫行は `product_id` の昇順でロックする
- 引当は、対象受注行もロックするか、状態の条件付き UPDATE で「引当前」以外を拒否する
- 条件付き UPDATE の例は、`allocated_qty + 必要数 <= on_hand_qty` を満たす行だけを更新する
- 商品変更と利用者変更は、`version` を採る場合に楽観ロックする
- デッドロック時は、トランザクション全体をやり直し、上限回数を超えたら失敗として返す。回数は BD-012 / BD-021
- 出庫済み受注への再出庫、納品済みを崩す更新は、状態 CHECK とアプリの事前条件で拒否する

二重更新の防止:

- 同一入庫、同一出庫を二度数量へ反映しない。NFR-REL-003。同一とみなす条件は BD-021
- 取消の再実行で数量を変えないことは EX-01 であり、NFR-REL-003 の同一入出庫には含めない
- 冪等性キー等の具体仕様は BD-012

READ COMMITTED では、ロックしていない行の再読込で値が変わり得る。在庫更新は、読んだ値の書き戻しではなく、ロックまたは条件付き UPDATE で行う。

## 17. インデックス設計方針

決定済み:

- 必要最小限の B-tree を基本とする
- 性能測定後に改善する

提案する初期インデックス:

| 対象 | 理由 |
|---|---|
| 各主キー | 行の特定 |
| `users.login_id` | ログイン |
| `products.sku_code` | SKU 検索。採否は TBD-004 |
| `inventories.product_id` | 主キーで足りる |
| `orders.status`、`orders.ordered_at` | 受注状況の確認 |
| `order_items.order_id` | 明細取得 |
| `order_items.product_id` | 引当合計の照合 |
| `purchase_orders.supplier_id`、`purchase_orders.status` | 発注確認 |
| `purchase_order_items.purchase_order_id` | 明細取得 |
| `receipts.purchase_order_item_id` | 累計確認 |
| `inventory_movements.product_id`、`changed_at` | 履歴一覧 |
| 外部キー列 | 結合と参照整合の確認 |

NFR-PER-002 の 10,000 SKU と NFR-PER-003 の 100,000 件は改善目標である。初期インデックスは、その未達だけで不合格にしない。測定前に複合インデックスを増やしすぎない。

## 18. データ削除・履歴保持方針

決定済み:

- データ削除禁止、無効化、状態変更を使い分ける

提案:

- 受注、発注、入庫、出庫、履歴は削除しない
- キャンセルは状態変更で残す
- 利用者は、無効化を採る場合に `is_active` で操作を止める
- 商品の無効化は要件に明示が無い。採否は BD-010-TBD-006
- 仕入先の無効化は SCOPE-TBD-002 まで行わない
- 履歴の保存期間は、在庫履歴以外の監査ログと分けて扱う。NFR-TBD-009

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

マイグレーションの実行タイミングと失敗時復旧の詳細は、環境設計 0.1 の BD-009-TBD-013 および BD-018、BD-020 に残す。本書では実装しない。

## 20. DBセキュリティ方針

- RDS はインターネットへ直接公開しない。NFR-SEC-003
- 保存データとバックアップを暗号化する。方式の詳細は BD-007 の未決を維持する。NFR-SEC-002
- 接続は TLS とする。証明書検証の案は BD-007 Draft を参照する
- DB 接続情報は FastAPI だけが持つ。Next.js には渡さない。BD-007
- 秘密情報を Git に置かない。NFR-SEC-007
- アプリ用 DB ユーザーはマスターユーザーと分ける。GRANT の詳細は実装前に決める
- 架空データだけを使う
- 本書に接続文字列、パスワード、実在の個人情報を書かない

認可は Admin と Staff の区分までを要件とし、細目は BD-014 とする。DB ロールだけで画面権限を代替しない。

## 21. テスト観点・検証方法

本書の段階では、設計レビューで次を確認する。実装後の試験項目の正本は BD-021 とする。

| 観点 | 確認内容 |
|---|---|
| 数量三区分 | 実在庫と引当を保存し、販売可能を算出できる |
| 商品登録 | 初期在庫 0 が同一トランザクションで作られる案になっている |
| 発注登録 | 在庫数量が変わらない |
| 入庫 | 実納品数だけ実在庫が増える。複数回入庫できる |
| 受注登録 | 在庫数量が変わらない |
| 引当 | 全明細一括。不足時は全体が成立しない |
| 出庫 | 実在庫と引当が減り、販売可能は変わらない |
| 未出庫取消 | 引当前と引当済で数量規則が分かれ、再実行で二重に変わらない |
| 状態 | 受注4状態、発注2状態が読める |
| 原子性 | 途中失敗で一部だけ残らない。NFR-REL-001 |
| 非負 | 同時操作でも販売可能在庫を負にしない。NFR-REL-002 |
| 二重反映 | 同一入出庫を二度反映しない方針がある。条件は BD-021 |
| 対象外 | 部分引当、一部納品状態、発注キャンセル、返品、棚卸しを追加していない |

詳細な同時実行テストと二重反映テストは BD-021 で検討する。

## 22. 将来の拡張方針

一次開発では実施しない。二次開発または Release 1.0 の候補として、拡張しやすい点だけを残す。

- 複数倉庫が必要になった場合の倉庫キー
- SaaS 化する場合のテナント分離
- 返品、棚卸し、発注承認、一部納品状態、発注キャンセル
- 履歴の記録単位を BD-011 で決めたあとの履歴テーブル見直し
- 認証方式決定後の資格情報カラムまたは別テーブル

拡張のために、未承認のテーブルやカラムを先に作らない。

## 23. 未決事項・後続タスク

| ID | 内容 | 担当 | 決定予定 |
|---|---|---|---|
| BD-010-TBD-001 | VARCHAR の長さ | プロジェクト責任者 | 詳細設計または実装前 |
| BD-010-TBD-002 | `receipts` を実績行とするか、入庫ヘッダを足すか。`shipments` を受注単位1件とするか | プロジェクト責任者 | 本書のレビュー |
| BD-010-TBD-003 | 同一伝票内で同じ SKU の明細を複数許すか。複数ある場合の引当合計 | プロジェクト責任者 | 本書のレビューまたは BD-012 |
| BD-010-TBD-004 | SKU の一意キーを `sku_code` とするか、名称 + 色 + サイズとするか | プロジェクト責任者 | 本書のレビュー |
| BD-010-TBD-005 | 累計入庫数量を `purchase_order_items` に持つか、`receipts` から都度集計するか | プロジェクト責任者 | 本書のレビュー |
| BD-010-TBD-006 | 商品と利用者に `is_active` を置くか | プロジェクト責任者 | 本書のレビューまたは BD-014 |
| BD-010-TBD-007 | 楽観ロック用 `version` を置くか | プロジェクト責任者 | 本書のレビュー |
| BD-010-TBD-008 | 販売可能在庫の算出をアプリに限るか、VIEW でも公開するか | プロジェクト責任者 | BD-012 |
| BD-010-TBD-009 | 受注番号と発注番号を業務キーとして持つか | プロジェクト責任者 | BD-012、BD-015 |
| SCOPE-TBD-002 | 仕入先の変更・無効化 | プロジェクト責任者 | 必要になった時点 |
| SCOPE-TBD-006 | 初期管理者の作成方法 | プロジェクト責任者 | BD-014 |
| SCOPE-TBD-007 | 発注数を超える入庫 | プロジェクト責任者 | BD-017 |
| SCOPE-TBD-008 | 履歴を1件にまとめるか、数量ごとに分けるか | プロジェクト責任者 | BD-011 |
| NFR-TBD-010 | 認証方式 | プロジェクト責任者 | BD-013 |
| NFR-TBD-009 | 監査ログの範囲と保存期間 | プロジェクト責任者 | BD-019 |
| NFR-TBD-016 | 同一入出庫の条件と方式 | プロジェクト責任者 | BD-021 |
| BD-004-TBD-006 | トランザクション制御、ロック、リトライの詳細 | プロジェクト責任者 | BD-012、BD-021 |
| BD-007-TBD-003 | RDS の保存時暗号化キー | プロジェクト責任者 | BD-007 の承認時 |
| BD-007-TBD-004 | PostgreSQL の版 | プロジェクト責任者 | 構築前 |
| BD-009-TBD-013 | DB マイグレーションの実行タイミングと失敗時復旧 | プロジェクト責任者 | BD-018、詳細設計 |
| OPEN-10 | 売価・仕入値 | プロジェクト責任者 | 未確認のまま |

## 24. BD-010の完了条件との対応

WBS と Issue #27 の完了条件は、Must の数量三区分が読めることである。

| 完了条件 | 本書での対応 |
|---|---|
| 商品、仕入先、在庫、受注、発注、履歴、利用者を描く | 第8節、第9節、第10節 |
| Must の数量三区分が読める | 第12節。実在庫と引当を保存し、販売可能は算出する |
| 成果物が ER 図を含む | 第9節 |

本書は Draft である。レビュー前に Version 1.0 や承認済みにはしない。未決は完了扱いにしない。

## 参考

- 機能要件の数量規則は、承認済み要件として維持する
- 計画書 1.1 の PostgreSQL / SQLAlchemy 暫定表記は、変更管理の対象になり得る。本書では計画書を更新しない
- 構成設計 0.3 の「販売可能在庫を更新」は、数量の変化として読む。保存カラムの追加根拠にはしない
