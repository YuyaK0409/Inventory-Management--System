# BD-014 権限マトリクス

- 文書ID: BD-DOC-014-PM
- Version: 1.4
- Status: Approved（2026-12-30、BD-022 STEP 8-F 責任者A・設計静的再検証。実装・実試験・全体承認は別）
- 作成日: 2026-12-26
- 親文書: [認証・認可基本設計書](authentication-authorization-design.md)
- 対象 Issue: [BD-014 #31](https://github.com/YuyaK0409/Inventory-Management--System/issues/31)

本書は、既存 OpenAPI 0.1.0 の全 operation と、BD-014 で追加する認証 API の権限である。認可は FastAPI で行う。Frontend の非表示だけに依存しない。Deny by Default とする。

凡例:

- 許可: 実行できる
- 401: 未認証として拒否
- 403: 認証済みだが拒否
- 制限: パスワード変更必須時のみ許可される操作以外は 403 `PASSWORD_CHANGE_REQUIRED`
- 対象外: 当該状態ではログイン自体が失敗する

無効ユーザーは、ログインできず、残存セッションも拒否する。再有効化後も旧セッションは使えない。

保護 API は、未ログインなら 401、無効ユーザーの残存セッションも 401 とする。パスワード変更必須の利用者が業務 API またはユーザー管理 API を呼ぶと 403 `PASSWORD_CHANGE_REQUIRED` とする。

業務更新 API は、開始時の権限だけで確定しない。操作者の `users` 行をロックしたあと、最新のセッション、有効状態、Role を再確認する。再確認で失効していれば 401、権限不足なら 403 とし、業務データは変えない。

CLI による初期 Admin 作成と緊急復旧は、本マトリクスの HTTP operation ではない。CLI 実行権限を持つ運用者だけが実行する。Session Manager の接続権限だけでは実行できない。詳細は親文書第 6 節とする。

## 1. 認証 API

| operationId | メソッド・パス | 未ログイン | Staff | Admin | 無効ユーザー | パスワード変更必須 | 要件 |
|---|---|---|---|---|---|---|---|
| `login` | POST `/api/v1/auth/login` | 許可。成功時は変更必須でもセッション発行 | 許可 | 許可 | 401 | 許可 | FR-018 |
| `logout` | POST `/api/v1/auth/logout` | 401 | 許可 | 許可 | 401 | 許可 | FR-018 |
| `getMe` | GET `/api/v1/auth/me` | 401 | 許可 | 許可 | 401 | 許可 | FR-018 |
| `getCsrf` | GET `/api/v1/auth/csrf` | 許可。ログイン前 Token | 許可 | 許可 | 401 | 許可 | FR-018 |
| `changeOwnPassword` | POST `/api/v1/auth/password` | 401 | 許可 | 許可 | 401 | 許可 | FR-018 |
| `resetUserPassword` | POST `/api/v1/users/{id}/password-reset` | 401 | 403 | 許可 | 401 | 403 | FR-019 |

`getMe`、`getCsrf`、`changeOwnPassword`、`resetUserPassword` は OpenAPI 0.2.0 に追加した（#66）。フィールド名やセキュリティ・エラー応答の契約レビューと実装テストは未実施。

ログインは、Cookie のブラウザ識別子と CSRF Token の両方が有効なときだけ進む。失敗後は新しいログイン前 Token が必要である。

## 2. ユーザー管理 API

| operationId | メソッド・パス | 未ログイン | Staff | Admin | 無効ユーザー | パスワード変更必須 | 要件 |
|---|---|---|---|---|---|---|---|
| `listUsers` | GET `/api/v1/users` | 401 | 403 | 許可 | 401 | 403 | FR-019、FR-020 |
| `createUser` | POST `/api/v1/users` | 401 | 403 | 許可 | 401 | 403 | FR-019、FR-020 |
| `getUser` | GET `/api/v1/users/{id}` | 401 | 403 | 許可 | 401 | 403 | FR-019、FR-020 |
| `updateUser` | PATCH `/api/v1/users/{id}` | 401 | 403 | 許可。最後の Admin 制約あり | 401 | 403 | FR-019、FR-020 |

Staff が利用者管理できないことが、WBS と Issue #31 の完了条件である。自分の表示名変更 API は初期契約に含めない。

## 3. 業務 API

Admin と Staff は、Must の業務操作を同じ権限で実行できる。発注のシステム内承認 API は存在しない。履歴の更新・削除 API も存在しない。

| operationId | メソッド・パス | 未ログイン | Staff | Admin | 無効ユーザー | パスワード変更必須 | 要件 |
|---|---|---|---|---|---|---|---|
| `listProducts` | GET `/api/v1/products` | 401 | 許可 | 許可 | 401 | 403 | FR-001、FR-014 |
| `createProduct` | POST `/api/v1/products` | 401 | 許可 | 許可 | 401 | 403 | FR-001、FR-013 |
| `getProduct` | GET `/api/v1/products/{id}` | 401 | 許可 | 許可 | 401 | 403 | FR-001 |
| `updateProduct` | PATCH `/api/v1/products/{id}` | 401 | 許可 | 許可 | 401 | 403 | FR-014 |
| `listSuppliers` | GET `/api/v1/suppliers` | 401 | 許可 | 許可 | 401 | 403 | FR-002 |
| `createSupplier` | POST `/api/v1/suppliers` | 401 | 許可 | 許可 | 401 | 403 | FR-002 |
| `getSupplier` | GET `/api/v1/suppliers/{id}` | 401 | 許可 | 許可 | 401 | 403 | FR-002 |
| `listInventories` | GET `/api/v1/inventories` | 401 | 許可 | 許可 | 401 | 403 | FR-006、FR-016 |
| `getInventory` | GET `/api/v1/inventories/{product_id}` | 401 | 許可 | 許可 | 401 | 403 | FR-006、FR-016 |
| `listOrders` | GET `/api/v1/orders` | 401 | 許可 | 許可 | 401 | 403 | FR-015、FR-017、EX-01 |
| `createOrder` | POST `/api/v1/orders` | 401 | 許可 | 許可 | 401 | 403 | FR-015、FR-013 |
| `getOrder` | GET `/api/v1/orders/{id}` | 401 | 許可 | 許可 | 401 | 403 | FR-017、EX-01 |
| `listOrderItems` | GET `/api/v1/orders/{id}/items` | 401 | 許可 | 許可 | 401 | 403 | FR-017 |
| `allocateOrder` | POST `/api/v1/orders/{id}/allocate` | 401 | 許可 | 許可 | 401 | 403 | FR-007、FR-009 |
| `shipOrder` | POST `/api/v1/orders/{id}/ship` | 401 | 許可 | 許可 | 401 | 403 | FR-008 |
| `cancelOrder` | POST `/api/v1/orders/{id}/cancel` | 401 | 許可 | 許可 | 401 | 403 | EX-01、FR-017 |
| `listPurchaseOrders` | GET `/api/v1/purchase-orders` | 401 | 許可 | 許可 | 401 | 403 | FR-004 |
| `createPurchaseOrder` | POST `/api/v1/purchase-orders` | 401 | 許可 | 許可 | 401 | 403 | FR-002、FR-004、FR-013 |
| `getPurchaseOrder` | GET `/api/v1/purchase-orders/{id}` | 401 | 許可 | 許可 | 401 | 403 | FR-004、FR-005 |
| `listPurchaseOrderItems` | GET `/api/v1/purchase-orders/{id}/items` | 401 | 許可 | 許可 | 401 | 403 | FR-004、FR-005 |
| `listReceipts` | GET `/api/v1/receipts` | 401 | 許可 | 許可 | 401 | 403 | FR-005、FR-010 |
| `createReceipt` | POST `/api/v1/receipts` | 401 | 許可 | 許可 | 401 | 403 | FR-005、FR-004、FR-010 |
| `getReceipt` | GET `/api/v1/receipts/{id}` | 401 | 許可 | 許可 | 401 | 403 | FR-005、FR-010 |
| `listShipments` | GET `/api/v1/shipments` | 401 | 許可 | 許可 | 401 | 403 | FR-008、FR-010 |
| `getShipment` | GET `/api/v1/shipments/{id}` | 401 | 許可 | 許可 | 401 | 403 | FR-008、FR-010 |
| `listInventoryMovements` | GET `/api/v1/inventory-movements` | 401 | 許可 | 許可 | 401 | 403 | FR-010 |

状態変更の業務 API は、権限に加えて CSRF Token と Origin を検証する。Admin であっても、在庫不足、状態不正、履歴保護は迂回できない。

## 3.1 運用ヘルスチェック（非業務）

| operationId | メソッド・パス | 未ログイン | Staff | Admin | 無効ユーザー | パスワード変更必須 | 要件 |
|---|---|---|---|---|---|---|---|
| `getHealth` | GET `/api/v1/health` | 認証不要 | 認証不要 | 認証不要 | 認証不要 | 認証不要 | NFR-AVL-001、NFR-OPS-006、NFR-SEC-004 |

認証・RBACの対象外の読取専用運用確認。セッション、CSRF、Cookie、業務情報・更新を扱わない。保護APIの認可条件は変更しない。

## 4. 対象外

次は初期契約に含めない。

- 自己ユーザー登録
- 全端末ログアウト API
- 仕入先の変更・無効化
- 商品の無効化・削除
- 在庫の直接編集
- 発注承認、発注取消
- 監査ログの更新・削除 API

## 5. 変更履歴

| 日付 | 版 | 内容 |
|---|---|---|
| 2026-12-26 | 0.1 Draft | OpenAPI 0.1.0 の全 operation と追加認証 API の権限案を作成した |
| 2026-12-26 | 0.2 Draft | 保護 API の 401 / 403 の読み方を追記した。operation の権限自体は変えていない |
| 2026-12-26 | 0.3 Draft | 業務更新時のロック後再確認と、CLI が HTTP 権限表の対象外であることを追記した。operation の権限自体は変えていない |
| 2026-12-26 | 1.0 Approved | CLI 実行権限と SSM 接続権限を区別した。operation の権限自体は変えていない |

## BD-022 STEP 8-D 整合更新（2026-12-30）

37操作の権限と既決RBACを維持。updateUserはAdminのみ、ログインID変更時は全セッション失効・試行制限引継ぎ・監査。業務履歴の表示名は該当業務APIから取得しStaffへのユーザー管理API開放なし。401 challenge/no-store/X-Request-IDはAPI設計1.0に従う。当時のDraft記録。STEP 8-Eで正式承認。

## BD-022 STEP 8-E（2026-12-30）

37操作・Admin/Staffの許可範囲は不変。未認証getCsrfはIP別60回/5分、超過429 Retry-After。失効Cookieは401。resetUserPasswordは最後の有効Adminに対して409 LAST_ADMIN_PROTECTED、Staff403・未知対象404。再有効化は既存の変更必須状態・期限を保持。HTTP権限と対象環境InfraAdmin専用CLIを分離する。API1.1/OpenAPI1.1.0を参照。

## BD-022 STEP 8-F（2026-12-30）

37操作とRBAC変更なし。getCsrfは有効な未ログインなら匿名発行、失効Cookie確定401で削除Set-Cookie、障害時削除なし。本人の管理操作によるセッション失効時の画面遷移は画面設計1.0。最後の有効Adminの管理リセット409は維持。
