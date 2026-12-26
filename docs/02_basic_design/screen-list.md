# 画面一覧

- 文書ID: BD-DOC-015-LIST
- Version: 0.1
- Status: Draft
- 作成日: 2026-12-27
- 親文書: [画面基本設計書](screen-design.md)
- 関連: [画面遷移](screen-transition.md)、[権限マトリクス](permission-matrix.md) 1.0、[openapi.yaml](openapi.yaml) 0.1.0

画面URLは 2026-12-27 の追加意思決定で承認済みである。API パスは `/api/v1` 配下であり、画面URLとは別である。

Role の「両方」は Admin と Staff を指す。未ログインはログイン画面だけを使える。パスワード変更必須の利用者は、SCR-AUTH-002 とログアウトだけを使える。

## 1. 画面一覧

| 画面ID | 画面名 | URL | 種類 | 機能概要 | 操作内容 | Role | 要件ID | 関連API | テスト設計への引継事項 |
|---|---|---|---|---|---|---|---|---|---|
| SCR-AUTH-001 | ログイン | `/login` | 入力 | 登録済み利用者が操作を開始する | CSRF 取得、ログインIDとパスワードの入力、ログイン | 未ログイン | FR-018 | `getCsrf`、`login` | 成功時の遷移先、失敗時に利用者の有無を出さないこと、429 で自動再送しないこと |
| SCR-AUTH-002 | パスワード変更 | `/account/password` | 入力 | 初回またはリセット後に本パスワードへ変更する | 現在のパスワードと新しいパスワードの入力、変更、ログアウト | Admin / Staff | FR-018 | `getMe`、`getCsrf`、`changeOwnPassword`、`logout` | 変更必須のあいだ業務画面へ入れないこと。成功後は再ログインが必要なこと |
| SCR-CMN-001 | 共通レイアウト | 認証後の各画面 | レイアウト | Header、Sidebar、MainContent を提供する | メニュー移動、Role 表示、ログアウト | Admin / Staff | FR-018、FR-020 | `getMe`、`logout` | Staff にユーザー管理が出ないこと。ログアウト後に保護画面へ戻れないこと |
| SCR-PRD-001 | 商品一覧 | `/products` | 一覧 | 商品を検索し、登録と詳細へ進む | 検索、クリア、ページ移動、登録、詳細 | 両方 | FR-001、FR-014 | `listProducts` | SKU、名称、色、サイズで検索できること。0件表示 |
| SCR-PRD-002 | 商品詳細 | `/products/{id}` | 詳細 | SKU の内容を確認する | 一覧へ戻る、変更へ進む | 両方 | FR-001 | `getProduct` | 存在しない ID は 404 表示になること |
| SCR-PRD-003 | 商品登録 | `/products/new` | 入力 | 色・サイズ違いを別 SKU として登録する | SKU、商品名、色、サイズの入力、登録 | 両方 | FR-001、FR-013 | `createProduct` | 登録後に在庫 0 の行ができること。SKU 重複は登録できないこと |
| SCR-PRD-004 | 商品変更 | `/products/{id}/edit` | 入力 | 名称、色、サイズを変更する | 変更項目の入力、保存。SKU は表示のみ | 両方 | FR-014 | `getProduct`、`updateProduct` | SKU を変えられないこと。version 競合時は再取得すること |
| SCR-SUP-001 | 仕入先一覧 | `/suppliers` | 一覧 | 仕入先を検索する | 名称検索、ページ移動、登録、詳細 | 両方 | FR-002 | `listSuppliers` | 変更・無効化の操作が無いこと |
| SCR-SUP-002 | 仕入先詳細 | `/suppliers/{id}` | 詳細 | 仕入先を参照する | 一覧へ戻る | 両方 | FR-002 | `getSupplier` | 参照のみであること |
| SCR-SUP-003 | 仕入先登録 | `/suppliers/new` | 入力 | 仕入先を登録する | 仕入先名の入力、登録 | 両方 | FR-002 | `createSupplier` | 登録した仕入先を発注で選べること |
| SCR-INV-001 | 在庫一覧 | `/inventories` | 一覧 | SKU ごとの数量三区分を確認する | 検索、クリア、ページ移動、詳細 | 両方 | FR-006、FR-016 | `listInventories` | 実在庫、引当在庫、販売可能在庫が見えること。店舗とオンラインで同じ在庫であること |
| SCR-INV-002 | 在庫詳細 | `/inventories/{product_id}` | 詳細 | 商品の現在庫と変更履歴を確認する | 一覧へ戻る、履歴のページ移動 | 両方 | FR-006、FR-010、FR-016 | `getInventory`、`listInventoryMovements` | 履歴に日時、理由、数量区分、前後数量、増減、操作者が出ること。履歴を編集できないこと |
| SCR-ORD-001 | 受注一覧 | `/orders` | 一覧 | 受注状態を区別して確認する | 状態と販売経路の絞り込み、ページ移動、登録、詳細 | 両方 | FR-015、FR-017、EX-01 | `listOrders` | 引当前、引当済、出庫済、キャンセル済みを区別できること |
| SCR-ORD-002 | 受注詳細 | `/orders/{id}` | 詳細 | 明細を確認し、引当、出庫、取消を行う | 引当、出庫、取消、出庫詳細への移動、一覧へ戻る | 両方 | FR-007、FR-008、FR-009、FR-017、EX-01 | `getOrder`、`listOrderItems`、`allocateOrder`、`shipOrder`、`cancelOrder`、`listShipments` | 登録だけでは引当しないこと。不足時は引当できないこと。出庫済みは取消できないこと。再取消で数量が変わらないこと |
| SCR-ORD-003 | 受注登録 | `/orders/new` | 入力 | 店舗またはオンラインの受注を登録する | 販売経路、明細の入力、登録 | 両方 | FR-015、FR-013 | `createOrder`、`listProducts` | 登録直後は引当前で、在庫が変わらないこと。冪等性キーを付けること |
| SCR-POR-001 | 発注一覧 | `/purchase-orders` | 一覧 | 納品前と納品済みを確認する | 状態と仕入先の絞り込み、ページ移動、登録、詳細 | 両方 | FR-004 | `listPurchaseOrders` | 承認操作が無いこと |
| SCR-POR-002 | 発注詳細 | `/purchase-orders/{id}` | 詳細 | 発注内容と入庫済み数を確認し、入庫する | 明細ごとの入庫、入庫詳細への移動、一覧へ戻る | 両方 | FR-004、FR-005 | `getPurchaseOrder`、`listPurchaseOrderItems`、`createReceipt`、`listReceipts` | 実納品数で入庫できること。累計未達は納品前のままであること。登録だけでは在庫が変わらないこと |
| SCR-POR-003 | 発注登録 | `/purchase-orders/new` | 入力 | 仕入先、商品、数量を指定して発注する | 仕入先と明細の入力、登録 | 両方 | FR-002、FR-004、FR-013 | `createPurchaseOrder`、`listSuppliers`、`listProducts` | 仕入先、商品、数量が無い登録は成立しないこと。直後は納品前であること |
| SCR-RCV-001 | 入庫一覧 | `/receipts` | 一覧 | 入庫記録を参照し、結果不明時に照合する | 明細IDでの絞り込み、ページ移動、詳細 | 両方 | FR-005、FR-010 | `listReceipts` | 入庫の更新・削除が無いこと |
| SCR-RCV-002 | 入庫詳細 | `/receipts/{id}` | 詳細 | 入庫数量と対象明細を確認する | 一覧へ戻る、発注詳細へ戻る | 両方 | FR-005、FR-010 | `getReceipt` | 数量と日時が確認できること |
| SCR-SHP-001 | 出庫一覧 | `/shipments` | 一覧 | 出庫記録を参照し、結果不明時に照合する | 受注IDでの絞り込み、ページ移動、詳細 | 両方 | FR-008、FR-010 | `listShipments` | 出庫の単独作成画面が無いこと |
| SCR-SHP-002 | 出庫詳細 | `/shipments/{id}` | 詳細 | 出庫と対象受注を確認する | 一覧へ戻る、受注詳細へ戻る | 両方 | FR-008、FR-010 | `getShipment` | 出庫記録と受注状態が出庫済で対応すること |
| SCR-USR-001 | 利用者一覧 | `/users` | 一覧 | Admin が利用者を確認する | ログインIDと有効状態の絞り込み、登録、詳細 | Admin | FR-019、FR-020 | `listUsers` | Staff は 403 になること |
| SCR-USR-002 | 利用者詳細 | `/users/{id}` | 詳細 | 利用者の内容を確認する | 変更、パスワードリセット、一覧へ戻る | Admin | FR-019、FR-020 | `getUser`、`resetUserPassword` | リセット成功時だけ仮パスワードが一度出ること |
| SCR-USR-003 | 利用者登録 | `/users/new` | 入力 | Admin が利用者を追加する | ログインID、表示名、Role の入力、登録 | Admin | FR-019、FR-020 | `createUser` | 仮パスワードが URL に出ないこと。Staff は登録できないこと |
| SCR-USR-004 | 利用者変更 | `/users/{id}/edit` | 入力 | 表示名、Role、有効状態を変更する | 変更、保存 | Admin | FR-019、FR-020 | `getUser`、`updateUser` | 最後の Admin を無効化・降格できないこと。物理削除が無いこと |

## 2. ダイアログ一覧

| ID | 名称 | 使う画面 | 操作 |
|---|---|---|---|
| DLG-CMN-001 | 確認 | 受注詳細、発注詳細、利用者詳細、利用者変更 | 引当、出庫、取消、入庫、無効化、降格、リセットの実行確認 |
| DLG-USR-001 | 仮パスワード表示 | 利用者登録、利用者詳細 | 成功直後に一度だけ表示し、閉じたら再表示しない |
| DLG-CMN-002 | 結果不明時の再送 | 受注登録、受注詳細、発注登録、発注詳細 | 同じ冪等性キーでの再送か、結果確認かを選ぶ |

## 3. 置かない画面

次は Must ではないか、API が無いため画面を置かない。

- 発注承認
- 発注取消
- 一部納品という状態の専用表示
- 返品、棚卸し
- 仕入先変更、仕入先無効化
- 商品削除、商品無効化
- 在庫の直接編集
- 在庫変更履歴の全件専用画面
- 自己登録
- ダッシュボード、CSV
- 初期 Admin 作成と緊急復旧の CLI

## 4. 認証 API の契約状態

`getMe`、`getCsrf`、`changeOwnPassword`、`resetUserPassword` は権限マトリクス 1.0 にあるが、OpenAPI 0.1.0 には未記載である。画面は権限マトリクスを正とし、契約反映は BD-CHANGE-004（#66）に残す。

## 5. 改訂履歴

| Version | 日付 | 変更 |
|---|---|---|
| 0.1 | 2026-12-27 | Must の画面一覧、ダイアログ、対象外画面を書いた |
