# API基本設計書

- 文書ID: BD-DOC-012
- Version: 1.3
- Status: Approved（既承認維持、2026-12-30 STEP 9 関連改訂：ADR/TBD/参照の整合のみ。実試験・基本設計全体承認は別）
- タスクID: BD-012 / WBS 2.12 / [Issue #29](https://github.com/YuyaK0409/Inventory-Management--System/issues/29)
- 作成日: 2026-12-25
- API契約: [openapi.yaml](openapi.yaml)
- 基準: 計画書1.2、WBS0.8、スコープ0.5、機能0.7、非機能1.0（個別Approved）。現行参照は[最新版一覧](basic-design-review.md)。
- 設計: [システム構成](system-architecture.md) 0.6（Approved）、[DB設計](database-design.md) 1.2（Approved）、[在庫設計](inventory-design.md) 1.0（Approved）、[ADR-001](../adr/ADR-001-inventory-movement-history.md) Accepted

| Version | 日付 | 変更 |
|---|---|---|
| 0.1 | 2026-12-25 | BD-012 STEP 8 の14決定、API一覧、契約案、冪等性、テスト方針、変更管理を追加 |
| 1.0 | 2026-12-30 | STEP 8-D API個別承認、OpenAPI1.0.0整合 |

## 1. 目的と範囲

MVP（Release 0.1）に必要な API と、入庫・引当・出庫・未出庫取消を別操作として定義する。業務の正本はスコープと機能要件、承認済みDB設計。API項目・URI・エラーコードはOpenAPI 1.0.0と本書で確定。履歴は在庫設計1.0を参照。

対象外: 発注のシステム内承認、発注取消、一部納品状態、部分引当・部分出庫、返品、棚卸し、通知、CSV、ダッシュボード、仕入先変更・無効化、商品無効化・削除、在庫直接編集、外部連携、複数倉庫、SaaS・AI機能。発注に対する実納品数量の複数回入庫は Must（FR-005）であり、一部納品という状態を持つこととは別。認証・権限は BD-014、超過入庫拒否は BD-017、画面は BD-015 の決定に従う。CI実装、DBマイグレーション、AWS構築は後続。

## 2. 責任者の意思決定

以下は STEP 8 の回答で採用した方針。第3節以降はSTEP 8-Dで個別承認済み。実装詳細は別。

| ID | 決定 |
|---|---|
| BD-012-D01 | /api/v1・複数形・ケバブケース |
| BD-012-D02 | POST /orders/{id}/allocate・ship・cancel |
| BD-012-D03 | 発注明細単位で入庫 |
| BD-012-D04 | 用途別Pydanticスキーマ、厳格な入力検証 |
| BD-012-D05 | 統一エラーレスポンス |
| BD-012-D06 | 楽観的・悲観的ロックを処理別に使う |
| BD-012-D07 | PostgreSQLに冪等性管理テーブルを追加 |
| BD-012-D08 | 24時間保存、期限超過時は手動で処理結果確認 |
| BD-012-D09 | 最大3回のリトライ、指数バックオフ、ジッター |
| BD-012-D10 | Offset方式、将来Cursor方式 |
| BD-012-D11 | シンプルなDB構成から始め、性能測定後に改善 |
| BD-012-D12 | Design First + Code First |
| BD-012-D13 | OpenAPIからTypeScript型定義を生成 |
| BD-012-D14 | CIで単体・結合・契約・互換性テスト |

## 3. API構成・共通規約

```mermaid
flowchart LR
  U[Browser] -->|HTTPS| A[ALB]
  A -->|画面| F[Next.js]
  A -->|/api/* パス変換なし| B[FastAPI]
  F -. "Docker内部・実行時設定" .-> B
  subgraph API
    B --> V[Pydantic / 認証・認可]
    V --> S[業務サービス]
    S --> R[SQLAlchemy / Repository]
  end
  R --> D[(PostgreSQL)]
```

論理責務図であり、確定したポート・パス転送・サブネット・コンテナ配置を変更しない。LocalではAWS不要。StagingとProductionは環境別データと秘密情報を使う。認可はFastAPI側で毎回検証し、画面のボタン制御に依存しない。アプリのAdmin/StaffはAWS IAMと別。

- API共通接頭辞: `/api/v1`。リソース名は複数形、複数単語はハイフン区切り（例: purchase-orders）。業務操作は明示的POST。JSONの項目は snake_case。
- GETは参照のみ、POSTは新規作成・業務操作、PATCHは一部更新。DELETEによる物理削除を提供しない。APIバージョンv1と製品Release 0.1、文書Version 0.1は別。
- HTTP JSON UTF-8。日付時刻はタイムゾーン付きISO 8601、UTCを基準に返す。IDはDBのBIGINT IDENTITYを維持する。APIではJSでの整数精度喪失を避けるため10進文字列とする（1〜9223372036854775807、上限はサーバ検証）。DBのIDで識別し、専用伝票番号はMVPでは保持しない（BD-015-F07）。
- 数量は整数、正の入力は1〜2147483647。増減・加算のオーバーフローも業務側で拒否。金額は現行DBに無いため追加しない。一般入力文字数の上限255、文字列の空白のみ拒否、Unicode・大文字小文字等の正規化はDB制約と合意する。SKUは変更不可。名称・色・サイズのみ変更。商品登録時に初期在庫0の行を同一トランザクションで作成。
- リクエスト・レスポンス・内部ORMを分離。Pydantic V2のstrictなJSON整数（真偽値、文字列、浮動小数表記は拒否）とextra=forbidを候補とする。URL/queryは文字列から明示的に検証し型変換。PATCHは省略と明示nullを区別し、非NULL項目にnullは拒否。versionだけは拒否し、更新対象を1項目以上要求。レスポンスは許可リストでシリアライズし、秘密情報・パスワードハッシュ・トークンを漏らさない。既存DBのCHECK/UNIQUE/FKも維持する。
- 作成・操作日時と操作者はサーバが確定。入力された任意のcreated_by、状態、在庫、履歴、引当数を信用しない。受注・発注は1明細以上、同一SKU重複を拒否。件数上限は詳細設計で決め、DBと性能試験に反映する。

## 4. エンドポイント一覧

全URIに /api/v1 が付く。権限は FR-018〜020 とスコープの既存区分に基づく候補。Admin専用ユーザー管理以外の Must は両者。認証方式は BD-014 の PostgreSQL セッション、RBAC は権限マトリクスに従う。業務操作の認証・認可は維持する。ALB用の読み取り専用ヘルスチェックのみ非業務の認証不要例外（BD-022 STEP 7-B）。

| operationId | メソッド・パス | 機能 | 権限 | 成功 | 冪等性キー | 要件ID |
|---|---|---|---|---|---|---|
| `getHealth` | GET `/health` | 運用readiness（DB接続確認） | 認証不要 | 200 | — | NFR-AVL-001、NFR-OPS-006 |
| `login` | POST `/auth/login` | ログイン | 未認証 | 200 | — | FR-018 |
| `logout` | POST `/auth/logout` | ログアウト | Admin / Staff | 204 | — | FR-018 |
| `getMe` | GET `/auth/me` | 自分の情報 | Admin / Staff | 200 | — | FR-018 |
| `getCsrf` | GET `/auth/csrf` | CSRF取得 | 未認証・Admin / Staff | 200 | — | FR-018 |
| `changeOwnPassword` | POST `/auth/password` | 自分のパスワード変更 | Admin / Staff | 204 | — | FR-018 |
| `resetUserPassword` | POST `/users/{id}/password-reset` | 仮パスワード発行 | Admin | 200 | — | FR-019 |
| `listUsers` | GET `/users` | ユーザー一覧 | Admin | 200 | — | FR-019、FR-020 |
| `getUser` | GET `/users/{id}` | ユーザー詳細 | Admin | 200 | — | FR-019、FR-020 |
| `createUser` | POST `/users` | ユーザー登録 | Admin | 201 | — | FR-019、FR-020 |
| `updateUser` | PATCH `/users/{id}` | ユーザー変更 | Admin | 200 | — | FR-019、FR-020 |
| `listProducts` | GET `/products` | 商品一覧・検索 | Admin / Staff | 200 | — | FR-001、FR-014 |
| `getProduct` | GET `/products/{id}` | 商品詳細 | Admin / Staff | 200 | — | FR-001 |
| `createProduct` | POST `/products` | 商品登録 | Admin / Staff | 201 | — | FR-001、FR-013 |
| `updateProduct` | PATCH `/products/{id}` | 商品変更 | Admin / Staff | 200 | — | FR-014 |
| `listSuppliers` | GET `/suppliers` | 仕入先一覧 | Admin / Staff | 200 | — | FR-002 |
| `getSupplier` | GET `/suppliers/{id}` | 仕入先詳細 | Admin / Staff | 200 | — | FR-002 |
| `createSupplier` | POST `/suppliers` | 仕入先登録 | Admin / Staff | 201 | — | FR-002 |
| `listInventories` | GET `/inventories` | 在庫一覧・検索 | Admin / Staff | 200 | — | FR-006、FR-013、FR-016 |
| `getInventory` | GET `/inventories/{product_id}` | 商品別在庫 | Admin / Staff | 200 | — | FR-006、FR-016 |
| `listOrders` | GET `/orders` | 受注一覧 | Admin / Staff | 200 | — | FR-015、FR-017、EX-01 |
| `getOrder` | GET `/orders/{id}` | 受注詳細 | Admin / Staff | 200 | — | FR-017、EX-01 |
| `listOrderItems` | GET `/orders/{id}/items` | 受注明細一覧 | Admin / Staff | 200 | — | FR-017 |
| `createOrder` | POST `/orders` | 受注登録 | Admin / Staff | 201 | 必須 | FR-015、FR-013 |
| `allocateOrder` | POST `/orders/{id}/allocate` | 在庫引当 | Admin / Staff | 200 | 必須 | FR-007、FR-009 |
| `shipOrder` | POST `/orders/{id}/ship` | 出庫 | Admin / Staff | 201 | 必須 | FR-008、NFR-REL-003 |
| `cancelOrder` | POST `/orders/{id}/cancel` | 受注取消・引当解除 | Admin / Staff | 200 | 必須 | EX-01、FR-017 |
| `listPurchaseOrders` | GET `/purchase-orders` | 発注一覧 | Admin / Staff | 200 | — | FR-004 |
| `getPurchaseOrder` | GET `/purchase-orders/{id}` | 発注詳細 | Admin / Staff | 200 | — | FR-004、FR-005 |
| `listPurchaseOrderItems` | GET `/purchase-orders/{id}/items` | 発注明細一覧 | Admin / Staff | 200 | — | FR-004、FR-005 |
| `createPurchaseOrder` | POST `/purchase-orders` | 発注登録 | Admin / Staff | 201 | 必須 | FR-002、FR-004、FR-013 |
| `listReceipts` | GET `/receipts` | 入庫履歴参照 | Admin / Staff | 200 | — | FR-005、FR-010、NFR-REL-003 |
| `getReceipt` | GET `/receipts/{id}` | 入庫詳細 | Admin / Staff | 200 | — | FR-005、FR-010 |
| `createReceipt` | POST `/receipts` | 入庫登録 | Admin / Staff | 201 | 必須 | FR-005、FR-004、FR-010、NFR-REL-003 |
| `listShipments` | GET `/shipments` | 出庫履歴参照 | Admin / Staff | 200 | — | FR-008、FR-010、NFR-REL-003 |
| `getShipment` | GET `/shipments/{id}` | 出庫詳細 | Admin / Staff | 200 | — | FR-008、FR-010 |
| `listInventoryMovements` | GET `/inventory-movements` | 在庫変更履歴一覧 | Admin / Staff | 200 | — | FR-010 |

GETの一覧・詳細は受注/発注・履歴の参照と再送前照合のための候補。追加の業務機能を意味しない。明細一覧のアクセス権は親と同じ。リクエスト/レスポンス項目、必須性、検索パラメータ、応答スキーマの詳細は [openapi.yaml](openapi.yaml) を併読する。初回登録のレスポンスは201とLocation（取得URI）を返す。引当・取消は200で更新後の受注、出庫は201で出庫レコードと状態、入庫は201で入庫レコードと発注状態。ログアウトは204で本文なし。

認証は BD-014 のサーバー側 PostgreSQL セッション。LoginRequest は login_id と password、成功後は __Host-session Cookie。ログイン前は __Host-login-csrf と X-CSRF-Token、状態変更時はサーバー側 CSRF 検証と Origin 検証を行う。登録・リセットの成功時のみ仮パスワードを一度返し、認証・CSRF・仮パスワード応答は no-store。x-roles は認可実装を代替しない。OpenAPI 1.0.0のJSONフィールド名は確定契約。

## 5. 業務操作・状態・数量

| 操作 | 前提と成功時 | 在庫変化（実/引当/販売可能） | 履歴（BD-011確定） |
|---|---|---|---|
| 受注登録 | unallocated、store/online、1明細以上 | 0/0/0 | なし |
| 在庫引当 | unallocated → allocated、全商品充足 | 0/+q/-q | allocated・available |
| 出庫 | allocated → shipped、全明細引当済、shipments.order_id UNIQUE | -q/-q/0 | on_hand・allocated |
| 未引当取消 | unallocated → cancelled | 0/0/0 | なし |
| 引当済取消 | allocated → cancelled、明細引当数を0 | 0/-q/+q | allocated・available |
| 再取消 | cancelled → cancelled（200） | 0/0/0 | なし |
| 発注登録 | before_delivery、仕入先と全明細 | 0/0/0 | なし |
| 入庫 | before_delivery、発注明細1件、全明細累計達成で delivered | +q/0/+q | on_hand・available |

q は正の数量。出庫済取消、未引当出庫、引当済の再引当等は409。全明細引当で1件でも不足した場合は全体をROLLBACK、unallocatedのまま。再取消で数量変更なし。入庫済み累計は SUM(receipts.quantity) と COALESCE、明細に重複保存しない。全明細の発注数達成までは before_delivery。一部納品状態を新設しない。超過入庫・deliveredへの新規追加入庫は BD-017 で拒否と確定（409 OVER_RECEIPT / INVALID_ORDER_STATE）。既存成功キーの再送は冪等性方針を優先する。初期在庫0は履歴の増減を意味しない。

## 6. トランザクション・排他制御

READ COMMITTEDを基本とし、サービス層がトランザクション境界を管理。Repositoryは途中COMMITしない。操作結果のレスポンス組み立て・冪等性結果保存もCOMMIT前。COMMIT成功後にのみ成功を返す。DB/通信障害で結果不明の場合を成功またはROLLBACK済みと決めつけない。

- 商品とユーザー: versionを条件とした UPDATE（idとversionが一致した行だけ変更、versionを+1）。対象なし404、競合409 VERSION_CONFLICT。画面へ再取得を促す。SQLAlchemyの適切な更新方式でDB上の競合を検知。
- 全業務更新: BEGIN 後に操作者 users 行を FOR UPDATE し、セッション・is_active・role・must_change_password を再確認し、COMMIT/ROLLBACK まで保持する（BD-014-P18）。受注系: 続いて冪等性キー、受注ヘッダ、在庫をproduct_id昇順でロック。状態・明細・在庫をロック後に検証。入庫系: キー、発注ヘッダ、対象明細/在庫の順（DB設計と順序統一）。発注ヘッダロック中に全明細の累計を再集計。関連操作も同じ順序を遵守。デッドロックやロック待ちタイムアウトを例外処理し、必要時に全体を再実行（第9節）。
- 実在庫>=0、0<=引当<=実在庫、販売可能=実-引当、明細の引当数合計と在庫側引当を一致させる。数量や状態だけでなく履歴も同じトランザクションに含める。
- 出庫済・取消済の状態保護、出庫UNIQUEはキーと独立に機能する。異なるキーで同じ商品を引き当てても過剰引当しない。履歴の数量区分、理由、operation_id、外部キーは 在庫1.0・DB1.1に反映済み。履歴はappend-only。

```mermaid
sequenceDiagram
  participant C as Next.js
  participant A as FastAPI
  participant D as PostgreSQL
  C->>A: POST /orders/{id}/allocate + Key
  A->>A: 認証・認可・入力検証
  A->>D: BEGIN / 操作者 users 行 FOR UPDATE
  A->>A: ロック後に認証・認可を再確認（失敗は ROLLBACK）
  A->>D: 冪等性キー確保・既存成功結果確認
  A->>D: 受注 FOR UPDATE
  A->>D: 在庫をproduct_id昇順ロック
  A->>D: 全明細の在庫再確認
  alt 全商品充足
    A->>D: 引当・明細・状態・履歴更新
    A->>D: 成功応答保存 / COMMIT
    A-->>C: 200
  else 不足・異常
    A->>D: ROLLBACK
    A-->>C: 409 または障害に応じたエラー
  end
```

```mermaid
sequenceDiagram
  participant C as Next.js
  participant A as FastAPI
  participant D as PostgreSQL
  C->>A: POST /receipts + Key
  A->>A: 認証・認可・入力検証
  A->>D: BEGIN / 操作者 users 行 FOR UPDATE
  A->>A: ロック後に認証・認可を再確認（失敗は ROLLBACK）
  A->>D: 冪等性キー確保・既存成功結果確認
  A->>D: 発注ヘッダ FOR UPDATE
  A->>D: 対象明細 FOR UPDATE / 累計入庫数量確認
  A->>D: 対象在庫 FOR UPDATE
  alt 入庫可能
    A->>D: 入庫行・実在庫・履歴登録
    A->>D: 全明細達成を確認・発注状態更新
    A->>D: 成功応答保存 / COMMIT
    A-->>C: 201 + Location
  else 超過・状態不正・途中障害
    A->>D: ROLLBACK
    A-->>C: 409 または障害に応じたエラー
  end
```

上の2図は新規キーの経路を示す。認証再確認失敗や不一致はトランザクション終了、有効な同内容の既存キーは業務ロックに進まず保存結果を返す（第7.3節）。

## 7. 冪等性管理（変更管理対象）

### 7.1 識別子

| 識別子 | 目的 | 生成 |
|---|---|---|
| Request ID | HTTPリクエスト、ログ、エラーの相関。再送ごとに別 | サーバUUID |
| Idempotency Key | 同一の論理操作の再実行防止 | クライアントUUID。同じ操作で保持 |
| Operation ID | 1業務操作の複数在庫履歴を関連付け | サーバUUID、初回成功時。同じ結果の再送で再生成しない |
| version | 更新競合の検出 | DB行の整数 |

対象は入庫・引当・出庫・取消、および受注・発注登録（STEP 8-D A、六操作すべて必須）。その他のPOST/PATCHはキー必須とはせず、結果不明時に自動再送しない。資格情報・認証応答を冪等性テーブルに保存しない。

### 7.2 冪等性テーブル

DB 1.1 の17テーブル構成に idempotency_keys は統合済み。DDLは実装前。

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

```mermaid
erDiagram
    USERS ||--o{ IDEMPOTENCY_KEYS : owns
    IDEMPOTENCY_KEYS {
        bigint id PK
        bigint user_id FK
        string operation
        uuid idempotency_key
        string request_hash
        int response_status
        jsonb response_body
        string response_location
        timestamp created_at
        timestamp expires_at
    }
```

### 7.3 処理と競合

1. 毎回、認証・認可・入力検証を行う。キーはUUID。未指定/形式不正は422。利用者・固定operationId・キーをスコープとし、ハッシュ対象はHTTPメソッド、正規化済みの具体URI（対象IDを含む）、正規化済みの検証済みJSON（キー順等の揺れを吸収）。明細配列の順序は保持。パスが違えば内容違いとなる。キー、Request ID、認証情報はハッシュから除外。正規化規則は詳細設計で固定する。
2. BEGIN後、操作者 users 行を FOR UPDATE し、セッション・最新権限・変更必須状態・期限を再確認する。失敗時は ROLLBACK。ロックは終了まで保持し、再送でも省略しない。その後、INSERT ... ON CONFLICT DO NOTHING 等で先に一意キーを確保。同一スコープの同時到着はDBの一意制約で直列化する。勝者がCOMMITしたら敗者は別SELECTで新しいsnapshotから既存行を読む（READ COMMITTED）。勝者ROLLBACKなら再確保できる。待機時間には上限を設け、超過は503 OPERATION_IN_PROGRESSで終了。後続の業務ロックはキー確保後。
3. 未期限切れ、同一ハッシュならトランザクションを終了して保存された成功status/body/Locationを返し、業務・履歴を再実行しない。Request IDヘッダーのみ新規の値。保存結果は当時のスナップショットであり現在の在庫/状態ではない。異ハッシュは409 IDEMPOTENCY_KEY_CONFLICT。期限切れ行がまだ存在すれば409 IDEMPOTENCY_KEY_EXPIRED。いずれも数量を変更しない。
4. 新規キーの場合、対象の最新状態と数量をロック後に確認。業務更新、履歴、応答スナップショットと有効期限を同一トランザクションで確定しCOMMIT。途中失敗・業務拒否ではキー確保を含めROLLBACK。失敗応答は永続化しないため、修正した別操作では新規キーを使う。リクエスト同一性はキーとハッシュで判断するが、異なるキーの実世界の同一入庫は自動識別しない。
5. 再取消（cancelled）は200で現在の取消済み状態を返す。新規キーでも業務・在庫・履歴は一切変更せず、成功結果の冪等性情報のみCOMMITする（BD-022-D03 決定済み）。BD-011 の旧案は変更する。これにより同キー成功結果の再現と異内容拒否を他操作と統一する。既に保存された同キーの取消成功結果は手順3で返す。
6. 有効期限はUTCの成功結果保存時刻から24時間（COMMIT直前、境界はロック取得後の実時刻 clock_timestamp() >= expires_at で期限切れ）。期限切れ行を定期削除する候補は BD-019 / 詳細設計。長期停止中に削除されなくても有効期間を延長しない。削除後サーバは旧キーを判別できない。クライアントは初回送信時刻とキーを保持し、24時間を過ぎた結果不明の操作を自動再送しない。再起動でキー不明なら同様。入庫履歴・受注状態・出庫履歴、Request ID/Operation IDを確認し、人が同一入庫でないと判断した場合に限り新しい操作を開始。異なる実入庫が同数量でも合法。復元でキー・履歴が失われた可能性がある場合は再送保留、BD-018で再照合を設計。

```mermaid
flowchart TD
  A[認証・認可・入力検証] --> U[BEGIN / 操作者 users 行ロック]
  U --> V{認証・認可再確認}
  V -->|失敗| M[ROLLBACK / エラー]
  V -->|成功| B[冪等性キー確保]
  B --> C{既存キー}
  C -->|同じ内容・有効| D[業務変更なし / トランザクション終了後に保存結果返却]
  C -->|不一致または期限切れ| E[409 / ROLLBACK]
  C -->|ロック待ち期限超過| F[503 / ROLLBACK]
  C -->|新規| G[業務ロック・状態確認]
  G --> H{実行可能}
  H -->|新規成功| I[業務更新・履歴・応答保存]
  I --> J[COMMIT]
  J --> K[成功応答]
  H -->|再取消| L[冪等性結果のみ保存・COMMIT / 200]
  H -->|拒否または失敗| M[ROLLBACK / エラー]
```

## 8. HTTPステータス・統一エラー

RFC 9457を参考にapplication/problem+jsonを使用。typeはabout:blankまたは合意した安定識別子。title、status、code、request_idを必須、detail、instance、errorsを必要に応じ追加。statusはHTTPと一致させる。すべてのFastAPI応答にX-Request-IDを付与。ALB等が直接返すエラーは形式を保証できないためクライアントが汎用エラーとして扱う。

| Status | 用途・code例 |
|---|---|
| 200 | 参照、PATCH、引当・取消成功 |
| 201 | 新規リソース作成（Location） |
| 204 | ログアウト成功、本文なし |
| 400 | 不正なJSON構文等 MALFORMED_REQUEST（FastAPIの標準検証応答との差は例外ハンドラで統一） |
| 401 | AUTHENTICATION_REQUIRED。独自Cookieセッション challenge `WWW-Authenticate: Session realm="inventory"` 必須（Bearer/Basicではない） |
| 403 | FORBIDDEN |
| 404 | NOT_FOUND（参照先を含む） |
| 409 | INSUFFICIENT_STOCK、INVALID_ORDER_STATE、OVER_RECEIPT、VERSION_CONFLICT、DUPLICATE_SKU、DUPLICATE_LOGIN_ID、IDEMPOTENCY_KEY_CONFLICT、IDEMPOTENCY_KEY_EXPIRED |
| 422 | VALIDATION_ERROR（型・空・範囲・必須・不正な明細/キー） |
| 429 | RATE_LIMITED（制御導入時の候補） |
| 500 | INTERNAL_ERROR（内部詳細非公開） |
| 503 | TEMPORARILY_UNAVAILABLE、OPERATION_IN_PROGRESS（ロック待ち等）、MAINTENANCE_MODE（新規業務更新拒否） |
| 502/504 | ゲートウェイ障害・タイムアウト。DBがROLLBACK済みとは限らない |

例（在庫不足）:

```json
{"type":"about:blank","title":"Conflict","status":409,"code":"INSUFFICIENT_STOCK","detail":"販売可能在庫が不足しています。","request_id":"e881d3d4-3bfe-4a4e-91f9-ef067e88ab9a"}
```

不正入力のerrorsにはfield、code、messageを返す（例 items.0.quantity）。SQL、スタックトレース、パスワード、秘密鍵、トークン、入力値の機密データを含めない。例外を一律500に隠さず、業務エラーと区別し安全に記録する。

## 9. リトライ・タイムアウト

最大3回の再試行（初回1＋再試行3）。例: 1、2、4秒を基準とした範囲内でランダム待機（full jitter案）。Retry-Afterを尊重し、全体待機上限やキー有効期限を超えない。タイムアウト・ジッター幅・待機上限は実装前に設定。DBトランザクション内の再試行を無制限に積まない。サービス内部とクライアントの重複リトライで試行数が膨らまないように管理する。

| 条件 | 方針 |
|---|---|
| GETの一時的ネットワーク失敗、429/502/503/504 | 上限内で再試行候補 |
| キー必須POSTで同条件 | 同じキー・同じ内容で再試行。結果不明前提 |
| キー無しPOST/PATCH、汎用500 | 自動再送しない。再取得と人の判断 |
| 400/401/403/404/409/422 | 無条件再試行なし。データ・権限・入力・状態を確認 |
| 有効期限超過、キー喪失、復元後の疑義 | 自動再送禁止、手動突合 |

バックオフ待機中はDBロックを保持しない。二重クリック防止の画面制御は補助でありDBの保証に代えない。

## 10. 検索・性能

- Offset方式: page=1、page_size=20、上限100（確定）。1受注・1発注の明細数は1〜100件、重複SKUおよび101件以上は422、業務更新なし。OFFSET=(page-1)*page_size。APIスキーマで範囲チェックし、DB計算のオーバーフロー・過大なoffsetやタイムアウトを防ぐ上限は詳細設計。ページ範囲外は200、items=[]。
- 共通ページ応答 items、page、page_size、total。データの追加・変更でページ間重複/欠落が起こり得る。totalは同じ条件の件数を返すがREAD COMMITTEDではページ取得と件数の瞬間差があり得る。厳密な時点固定は保証しない。
- 初期は固定ソートのみ: マスタ id ASC、在庫 product_id ASC、明細 id ASC、受注/発注 ordered_at DESC, id DESC、入出庫 received_at/shipped_at DESC, id DESC、履歴 changed_at DESC, id DESC。同時刻にidで決定する。任意のsort文字列は受け付けない。将来許可リスト方式へ拡張。検索は仕様案の列に限定、SKU等は完全一致、名称は文字列部分一致案、時間範囲は changed_from <= changed_at < changed_to。未指定はフィルタ無し。組み合わせはAND。開始>終了は422、同時刻は空範囲。
- DBで絞り込み、SQLAlchemyのselectinload等でN+1を回避、ページを取得後に必要な関連レコードをまとめて読む。DBコネクションプールの大きさは実測してRDS接続数に合わせる。バインドパラメータを利用し、文字列連結SQLを禁止。インデックスは必要最小限のB-treeから。EXPLAINを用いて検証し、追加は実測後。
- 実在庫と引当在庫から販売可能在庫を算出する。専用VIEWなし（STEP 8-D確定）。Redis等は導入しない。古いキャッシュだけで在庫引当を判断しない。
- NFR-PER-001は10人同時、10分、操作間隔1〜3秒のMVP必須条件。正常動作の必須負荷試験で必須業務が成立し、在庫・履歴不整合0件、予期しないHTTP 5xx 0件（STEP 8-B A）。意図的障害注入や想定済み業務エラーの検証は別に判定、件数と証跡を保存。PER-002/003の10,000 SKU/100,000受注、PER-004の画面p95 2秒、PER-005の通常API p95 500msはいずれも改善目標。APIのサーバ処理時間と画面時間を区別。監視方針は BD-019、詳細性能試験は BD-021。達成を保証しない。

## 11. セキュリティ・ログ

認証済みであることと権限があることを別に確認。ユーザー無効化、権限変更後の認証失効、CSRF、CORS、パスワード・試行制限等は BD-014 1.0 のセッション認証・認可設計に従う。外部公開は承認済み契約と必須品質ゲートの合格後とする。HTTPS必須、DB非公開、秘密をGitに置かない。業務ログはrequest_id、method、route template、status、duration、業務エラーcode、必要に応じactor_id/operation_id。生の認証ヘッダー、Cookie、リクエスト・レスポンス全体、秘密や冪等性キーは記録しない。Request IDを外部入力任せにせずサーバで生成。アプリログと在庫変更履歴は別。ログ保存期間と監視通知は BD-019 で既存NFR・BD-008方針との整合を取る。業務履歴削除はAPIに存在しない。

## 12. OpenAPI・型生成・CI/CD

基本設計では本書と [openapi.yaml](openapi.yaml) が合意対象（OpenAPI 3.1.0を候補としバージョン固定）。本書が業務ルール、yamlが具体的なHTTP契約・型の正本となる。相違時は独断で一方を更新せず変更管理。実装フェーズでは承認した設計契約を基にFastAPI/Pydanticを実装し、生成OpenAPIを検証する。承認済み契約を更新しないまま生成物で上書きしない。生成物は別パス（一例 generated/openapi.json）を用い、契約差・破壊的変更をCIで検出。型生成元は検証済み実装OpenAPIへ一本化し、生成された型の手動変更は禁止。IDは文字列としてTS側で利用。ツールバージョンは Phase 3 で固定。

```mermaid
flowchart LR
  S[承認済みAPI契約] --> I[FastAPI実装]
  I --> O[生成OpenAPI]
  S --> C[契約・互換性比較]
  O --> C
  C -->|一致| T[openapi-typescript]
  T --> F[Next.js型チェック]
  F --> P[CI品質ゲート]
  C -->|不一致| X[CI失敗]
```

Development/StagingのSwagger UIと仕様URLは検証用途。外部Stagingは適切にアクセス制限、本番では原則docs・redoc・OpenAPI公開を無効化する候補。Staging/Productionのビルドを分けず検証済みDigestを利用。CIはAWS停止中でもGitHub Actions runnerのテスト用PostgreSQLで実行し、実際のスキーマとマイグレーションを用いる。PRで失敗すればマージしない運用、必須チェック設定は BD-020/Phase 3。Staging自動デプロイ、停止中は保留、本番は手動判断。無断起動なし。

- 初回OpenAPIは比較ベースラインをレビュー・マージしてから後続差分を比較。oasdiff等でmainとPR間の互換性チェック、意図した破壊的変更はバージョン方針に従い承認。生成仕様対設計の差分チェックとは別に行う。
- CIで仕様の構文・参照、operationIdの一意性、契約テスト、pytest、型生成差分とTypeScript型チェック。実装・スキーマ未構築のためこのPRでは実行しない。APIスキーマ一致だけでは業務制約は保証されない。

## 13. テスト観点と要件トレーサビリティ

詳細ケース・合格基準・RTM正本は BD-021。ここでは設計観点のみ記録する。

| ID | 観点・期待結果 | 種別 | 要件 |
|---|---|---|---|
| BD-012-TV-001 | SKU別登録、検索、変更後確認。商品と在庫0が同時登録 | API結合 | FR-001,014,016 |
| BD-012-TV-002 | 仕入先選択と発注全明細、未登録参照を拒否。登録だけでは在庫不変 | API結合 | FR-002,004,013 |
| BD-012-TV-003 | store/online共通在庫、受注登録はunallocated | API結合 | FR-006,013,015,017 |
| BD-012-TV-004 | 全明細引当、数量0/不足/ちょうど/超過、明細重複を拒否 | 単体・DB結合 | FR-007,009,NFR-REL-002 |
| BD-012-TV-005 | 出庫・取消の12パターン。出庫済取消拒否、再取消不変 | 状態遷移・DB結合 | FR-008,017,EX-01 |
| BD-012-TV-006 | 部分入庫を正しく累計、全明細達成のみdelivered、超過は要求全体拒否（BD-017 確定） | DB結合 | FR-004,005 |
| BD-012-TV-007 | 同キー同内容・異内容、同時到着、失敗後再送、期限境界、期限超過自動再送なし。受注・発注を含む6操作すべてにキー必須、同一キー・同一内容再送と異内容409。 | 実DB結合・クライアント | NFR-REL-003 |
| BD-012-TV-008 | 異なるキー同時引当、出庫対取消、並行入庫、デッドロック/待ち失敗 | 実DB結合 | FR-009,NFR-REL-002 |
| BD-012-TV-009 | 履歴/応答保存失敗を注入し全ROLLBACK。COMMIT後応答喪失で保存済み結果返却 | 実DB結合 | FR-010,NFR-REL-001,003 |
| BD-012-TV-010 | 履歴にSKU・変更者・理由・日時・前後数量・増減、数量区分、同一Operation ID。不変数量は履歴なし | DB結合 | FR-010 |
| BD-012-TV-011 | version不一致409、状態・数量不変 | DB結合 | FR-014,019 |
| BD-012-TV-012 | 未認証拒否、Staffユーザー操作403、無効利用者拒否、ログアウト後拒否、秘密非返却 | API結合・E2E | FR-018,019,020,NFR-SEC-004,007 |
| BD-012-TV-013 | 201/Location、204本文なし、Problem形式、型・null/省略・追加項目、パス/ページ境界。100/101明細、255/256文字、空白のみ、BIGINT上限超過、1.0拒否、仕入先同名成功、全応答Request ID、401 challenge、入庫発注ID/操作者表示名。 | 契約 | FR-001〜020（MVP対象のみ） |
| BD-012-TV-014 | ページ順安定、フィルタ一致、上限100、10人負荷（正常負荷で予期しないHTTP 5xx 0件、在庫・履歴不整合0件、証跡）、N+1測定 | 結合・性能 | FR-016,NFR-PER-001〜005 |
| BD-012-TV-015 | 生成OpenAPIと契約比較、必須追加等の互換性検知、型定義差分 | CI | BD-012-D12〜14 |
| BD-012-TV-016 | リトライ上限、同キー再送、Retry-After、409業務エラー非再試行、504後照合。MAINTENANCE_MODE 503で業務/在庫/履歴/キー不変、解除前再送なし、既知時Retry-After。 | 単体・結合 | NFR-REL-003 |
| BD-012-TV-017 | GET /api/v1/health：DB正常200、接続不能・遅延503、認証不要、Cookie発行・業務更新・秘密出力なし、キャッシュなし。X-Request-ID必須。メンテナンス中もreadinessはDB接続で判定。 | 契約・API結合 | NFR-AVL-001、NFR-OPS-006、NFR-SEC-004 |

## 14. 変更管理・未決事項

| ID | 内容・扱い | 担当・期限 |
|---|---|---|
| BD-012-TBD-001 | 認証、初期Admin、独自401 challenge、ID変更安全策決定済み | 責任者 / #66、実装前ロック試験詳細 |
| BD-012-TBD-002 | ID文字列、一般VARCHAR(255)、SKU不変、一覧20/100、伝票明細100決定済み。比較/正規化、過大offset防止の詳細残 | 責任者 / 実装前 |
| BD-012-TBD-003 | 専用業務番号なし（BD-015-F07） | 決定済み・反映済み |
| BD-012-TBD-004 | 超過入庫・納品済への新規追加入庫を拒否（SCOPE-TBD-007） | 決定済み BD-017 |
| BD-012-TBD-005 | DB17テーブル、履歴制約、冪等性統合 | STEP 8-D設計反映済み / #66、#83 / 実装前DDL・テスト詳細 |
| BD-012-TBD-006 | 再取消は200・冪等性結果のみCOMMIT、同一入出庫は同一利用者・操作・キー（決定済み）。ハッシュ正規化、待機・期限削除・復元時の残詳細 | 責任者 / 詳細設計前 |
| BD-012-TBD-007 | SQL都度算出・専用VIEWなし | 決定済みSTEP 8-D / 性能評価は実装後 |
| BD-012-TBD-008 | OpenAPI/型生成・差分チェックのツール版、採用ルール・認証確定後契約更新、ブランチ保護 | 責任者 / BD-020・021、Phase3 |
| BD-012-TBD-009 | 在庫1.0 Approved、ADR-001 Accepted | STEP 9 設計反映・個別ADR承認済み / 実試験別 |

当初の変更要求Issue案（履歴。現在は #66/#83 と #80 に対応付け、最終照合は設計指摘登録簿を参照）:

- 件名: [BD-CHANGE] BD-012 冪等性管理テーブル追加とAPI/DB設計整合
- 理由: D07/D08・NFR-REL-003、既存DB 1.0の11テーブルでは成功応答とキーを一体管理できない。
- 変更対象: database-design.mdの一覧/ER/制約/権限/インデックス/トランザクション/未決事項、inventory-design.mdのキー確保順序・再取消・BD-011既存変更差分、ADR・WBS。既存確定文書は本PRで改変しない。
- 影響: PostgreSQLストレージ・削除処理・Alembic・テスト追加。追加クラウドサービスなし。容量・費用・工数の定量見積は後続でレビュー（未測定、現行WBSを無断変更しない）。
- 受入条件: 責任者承認、冪等性テーブルと履歴の設計整合、DB差分・マイグレーション案と安全なロールバック、テスト観点、未決の担当・期限を記録。実装前にはBD-012-TBD-001〜009の関連未決を確定または保留明記。
- ADR: [ADR-002](../adr/ADR-002-api-idempotency.md)、[ADR-003](../adr/ADR-003-openapi-contract.md) を STEP 9 Accepted とした。

## 15. BD-012 完了条件対応

Issue #29 / WBSはMust操作一覧を作り、入庫 / 引当 / 出庫 / 未出庫取消を分けること。第4節とopenapi.yamlに全Mustと4独立操作を提示。権限・例外・CI/CD・変更影響を第5〜14節に記録。STEP 8-D設計レビュー・責任者承認済み。アプリ・DDL・クラウド操作は行っていない。

## 参考

- [RFC 9110 HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html)
- [RFC 9457 Problem Details](https://www.rfc-editor.org/rfc/rfc9457.html)
- [OpenAPI 3.1.0](https://spec.openapis.org/oas/v3.1.0)

## BD-022 関連変更の記録（2026-12-30）

認証契約4件・Cookie/CSRF・DB冪等性テーブルを反映済み。ヘルスチェック契約は BD-005-TBD-003 / BD-022 STEP 7-B により OpenAPI 0.2.2 に追加した。#66/#75/#77 で検証する。当時の契約記録。現行はOpenAPI 1.0.0 Approved、未実装。

関連 Issue: #83、#71、#66。この変更は既決定事項の本文反映であり、新しい業務要件の承認、実装・実環境の検証、Issue の完了を意味しない。以前の版の履歴・参考試算は当時の記録として維持する。


## BD-022 再レビューによる整合補足（2026-12-30）

メンテナンス状態では新規業務更新を拒否し、実行中更新の完了を確認してから停止前バックアップを取得する（BD-018 A2）。HTTP 503 MAINTENANCE_MODE（再開時刻既知ならRetry-After）、新規業務データ・在庫・履歴・キーの更新なし。認可/CSRFを迂回しない。既存処理の完了・停止前バックアップを確認。再開確認後のみ、同キー・同内容・24時間内で結果不明操作を再送、期限超過/復元後は手動照合。具体的な切替・処理ドレイン方式は責任者が実装前に#73で確定。ReadinessはDB接続の可否だけを判定。


## BD-022 STEP 7 再レビュー差分（2026-12-30）

- BD-014-P18 に基づく認証系ロック先行を本文と図に反映。認証・認可の再確認は既存成功キーの再送でも必須。
- OpenAPI 0.2.1 は既決定のログイン前Cookie + CSRF、セッションCookie、初回変更必須状態、仮パスワード一度限りの返却、no-store を契約候補に反映。JSONの具体的形状（UserCreateResponse の user / temporary_password、User の must_change_password）は責任者の契約レビュー候補であり新規の業務決定ではない。
- 認証・CSRF・仮パスワードの全応答で Cache-Control: no-store、状態変更では Origin または Referer を検証。ログイン制限時 Retry-After。実装・契約の正式承認・結合テストは未実施。

## BD-022 STEP 7-B ヘルスチェック契約（0.5）

FastAPI は実際の PostgreSQL 接続を短い読取専用クエリ（例 SELECT 1）で確認し、接続不能・タイムアウト時は503を返す。DBアクセスは5秒未満に収まるよう制限し、具体的な接続・クエリの予算配分は詳細設計で確認する。Next.js は自プロセスの応答可否を判定する。認証不要の読み取り専用運用エンドポイントで、Cookie・CSRF・セッション・業務データの参照・更新を行わず、秘密情報・障害原因詳細を応答しない。

GET /api/v1/health の200/503応答は本文なし、Cache-Control: no-store・X-Request-ID必須とする最小契約（通常業務JSON/Problem形式とは別）。Next.js GET /health は OpenAPI の /api/v1 配下の対象外。認証不要はこの運用専用GETだけに追加し、業務APIの認可・CSRF・メンテナンス時更新拒否は維持する。実装詳細と結合試験は後続。

## BD-022 STEP 8-B 参照整合（0.6）

要件1.0のNFR-PER-001/NFR-TBD-007とBD-012-TV-014を整合。対象は性能判定のみ、OpenAPI0.2.2・HTTP契約・既存ステータスの変更なし。機能要件0.7・スコープ0.5は個別承認済み、API設計自体はDraft。

現行参照版は[基本設計レビュー記録の文書一覧](basic-design-review.md)を正とする。旧版の参照・承認履歴は当時の記録。本文の追加差分は個別承認待ち（Draft）。

## BD-022 STEP 8-C（0.7）

ブラウザは同一オリジンの相対パス `/api/v1/*`、ALB は `/api/*` を FastAPI に振り分け、パス変換しない。必要な Next.js サーバー側通信は Docker Compose 内部ネットワークのサービス名（例 `http://backend:8000/api/v1`）を実行時設定で利用し、ALB を再経由しない。Cookie・CSRF・Origin/Referer・認証認可・no-store・Request ID の既決条件を維持し、認証情報は必要なものだけ伝達、ログに出さず、利用者別応答を共有キャッシュしない。具体的な呼出箇所・転送ヘッダー・設定名は実装前に確定（STEP 8-C A）。

OpenAPI契約のURI・操作・スキーマは変更しない。既存認証・CSRF・契約観点で照合し、同一オリジン・内部経路での認証回避なし、誤った環境接続なしを実装時に検証する。Draft維持。

## BD-022 STEP 8-D 個別承認（2026-12-30）
API 1.0 / OpenAPI 1.0.0 Approved（API URL /api/v1、MVP Release 0.1は変更しない）。六操作必須キー、24時間、最大3回。成功済み同キー再送は元の応答スナップショット（表示名も当時の応答値）を返却、X-Request-IDは当該要求の新規ID。通常参照はusers結合による現在の表示名（created_by_display_name、received_by_display_name、shipped_by_display_name、changed_by_display_name）を対応IDと返す。入庫応答・参照はpurchase_order_idを発注明細経由で返す。Staffにユーザー管理APIを開放しない。仕入先名称重複可。文字列の空白のみ拒否、BIGINT上限はサーバで検証、数量の1.0/文字列/真偽値は厳格なパーサ・Pydanticで拒否（JSON Schema整数型だけでは1.0を区別しない）。401は独自Session challenge、認証/CSRF/仮パスワード成功失敗はno-store、すべてのFastAPI応答はX-Request-ID必須。認証エラー・入力エラーはProblem統一（healthのみ本文なし）。ログインID変更はAdminのみ、version・UNIQUE・全セッション失効・試行制限引継ぎ・監査を同一トランザクション（認証設計STEP 8-D節）。再試行条件にMAINTENANCE_MODEを例外として追加（解除確認前の自動再送なし）。設計承認は実装テストを意味しない。

## BD-022 STEP 8-E（2026-12-30）

OpenAPI1.1.0契約（URL /api/v1変更なし）。getCsrf匿名60/5分、429 RATE_LIMITED＋Retry-After必須。resetUserPasswordは最後の有効Adminを409 LAST_ADMIN_PROTECTEDで拒否。login_idは認証設計1.2のNFC・大小文字区別・空白・試行引継ぎ規則。再有効化は既存must_change_password等維持。ALB右端IP信頼条件と鍵ローテーションは認証設計参照。全応答X-Request-ID、401 challenge、認証等no-store維持。

## BD-022 STEP 8-F（2026-12-30）

OpenAPI1.2.0（URL /api/v1、37 operation不変）。GET /api/v1/auth/csrf が提示された __Host-session を失効・期限切れ・無効とサーバで確定した場合、401 AUTHENTICATION_REQUIRED、Session challenge、no-store、X-Request-ID、Set-Cookie: __Host-session=; Max-Age=0; Path=/; Secure; HttpOnly; SameSite=Lax（Domainなし）を返し、CSRF Tokenは発行しない。Cookie削除後、画面は保護データ・CSRF・未解決キーを破棄してログイン画面で匿名CSRFを1回だけ再取得する。再取得が401/429/503等なら自動ループせず利用者に再操作を求める（429はRetry-Afterを尊重）。DB障害・検証不能・不明な結果は503等の安全側応答としCookieを無条件に削除せず認証を迂回しない。保護APIの401は従来のchallenge・拒否を維持し、失効Cookie削除契約はgetCsrfだけに限定。複数タブの競合で新Cookieを失った場合も再認証し、旧セッションを復活させない。

本人のログインID変更・降格・無効化成功で自身のセッションが失効する場合は保護データ・CSRF・操作中キーを消去し、詳細への遷移をせずログインへ。本人の管理リセット成功が許可された場合だけ、通常の保護画面を破棄して成功応答の仮パスワードを一時メモリの独立ダイアログに一度表示し、閉じる/離脱で消去してログインへ。再取得・再表示・永続保存なし。結果不明のリセットは自動再送せず、他の有効Adminによる確認・再発行へ。最後の有効Adminへの管理リセットは409のまま。他人の変更/リセットは既存詳細遷移。本人の表示名のみ変更でセッションが有効なら詳細へ。
明細最大100を既存listで取得、getProduct参照重複排除。画面正本1.0、キー等はメモリ保存、汎用ALBエラーはProblem前提にしない。

## BD-022 STEP 9（2026-12-30）

既承認仕様の本文・要件ID・API契約・テスト実行状態は維持。ADR-001〜008は個別Accepted。過去のDraft/Proposedの記載、当初の版や起票前の記録は当時の履歴。現行参照は[基本設計レビュー記録](basic-design-review.md)、未決と実設定・実試験の区分は[設計指摘登録簿](design-issue-register.md)を正とする。
