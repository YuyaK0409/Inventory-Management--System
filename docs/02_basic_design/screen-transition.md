# 画面遷移

- 文書ID: BD-DOC-015-FLOW
- Version: 1.0
- Status: Approved（2026-12-30、BD-022 STEP 8-F 責任者A・設計静的再検証。実装・実試験・全体承認は別）
- 作成日: 2026-12-27
- 親文書: [画面基本設計書](screen-design.md)
- 関連: [画面一覧](screen-list.md)

画面IDとURLは [画面一覧](screen-list.md) を正とする。遷移先は、同一覧の画面またはダイアログだけを書く。失敗時は、表に書いた場合を除き同じ画面に留まる。

## 1. サイトマップ

```text
/login                                 SCR-AUTH-001 ログイン
/account/password                      SCR-AUTH-002 パスワード変更
/inventories                           SCR-INV-001 在庫一覧
/inventories/{product_id}              SCR-INV-002 在庫詳細
/products                              SCR-PRD-001 商品一覧
/products/new                          SCR-PRD-003 商品登録
/products/{id}                         SCR-PRD-002 商品詳細
/products/{id}/edit                    SCR-PRD-004 商品変更
/suppliers                             SCR-SUP-001 仕入先一覧
/suppliers/new                         SCR-SUP-003 仕入先登録
/suppliers/{id}                        SCR-SUP-002 仕入先詳細
/orders                                SCR-ORD-001 受注一覧
/orders/new                            SCR-ORD-003 受注登録
/orders/{id}                           SCR-ORD-002 受注詳細
/purchase-orders                       SCR-POR-001 発注一覧
/purchase-orders/new                   SCR-POR-003 発注登録
/purchase-orders/{id}                  SCR-POR-002 発注詳細
/receipts                              SCR-RCV-001 入庫一覧
/receipts/{id}                         SCR-RCV-002 入庫詳細
/shipments                             SCR-SHP-001 出庫一覧
/shipments/{id}                        SCR-SHP-002 出庫詳細
/users                                 SCR-USR-001 利用者一覧（Admin）
/users/new                             SCR-USR-003 利用者登録（Admin）
/users/{id}                            SCR-USR-002 利用者詳細（Admin）
/users/{id}/edit                       SCR-USR-004 利用者変更（Admin）
```

SCR-CMN-001 は認証後画面の共通レイアウトであり、独立URLを持たない。

## 2. 画面遷移図

### 2.1 全体

```mermaid
flowchart TD
  Login[SCR-AUTH-001 ログイン]
  Pwd[SCR-AUTH-002 パスワード変更]
  InvList[SCR-INV-001 在庫一覧]
  InvDetail[SCR-INV-002 在庫詳細]
  Products[SCR-PRD-001 商品一覧]
  Suppliers[SCR-SUP-001 仕入先一覧]
  Orders[SCR-ORD-001 受注一覧]
  Purchases[SCR-POR-001 発注一覧]
  Users[SCR-USR-001 利用者一覧]

  Login -->|成功かつ変更不要| InvList
  Login -->|成功かつ変更必須| Pwd
  Pwd -->|変更成功。再ログイン| Login
  Pwd -->|ログアウト| Login
  InvList --> InvDetail
  InvDetail --> InvList
  InvList --> Products
  InvList --> Suppliers
  InvList --> Orders
  InvList --> Purchases
  InvList -->|Admin のみ| Users
  InvList -->|ログアウト| Login
  InvList -->|共通Headerの本人変更| Pwd
```

### 2.2 認証・認可

```mermaid
flowchart TD
  Start[保護画面を開く] --> Session{セッションは有効か}
  Session -->|いいえ 401| Login[SCR-AUTH-001]
  Session -->|はい| MustChange{パスワード変更必須か}
  MustChange -->|はい 403 PASSWORD_CHANGE_REQUIRED| Pwd[SCR-AUTH-002]
  MustChange -->|いいえ| Role{Role は足りるか}
  Role -->|いいえ 403 FORBIDDEN| Forbidden[同じ画面で権限なし]
  Role -->|はい| Screen[対象画面]
  Login -->|成功| AfterLogin{変更必須か}
  AfterLogin -->|はい| Pwd
  AfterLogin -->|いいえ| Inv[SCR-INV-001]
  Pwd -->|変更成功| Login
```

### 2.3 ログアウトとセッション失効

```mermaid
flowchart TD
  Any[認証後の任意画面] --> Action{事象}
  Action -->|ログアウト操作| LogoutApi[POST /auth/logout]
  LogoutApi -->|204| Login[SCR-AUTH-001]
  LogoutApi -->|401| Login
  Action -->|無操作30分または最大8時間| Expired[次の API が 401]
  Action -->|他端末で再ログイン| Expired
  Action -->|無効化、Role 変更、ログインID変更、パスワード変更、リセット| Expired
  Expired --> Clear[画面の保護データを破棄]
  Clear --> Login
  Login --> Relogin[再ログインが必要]
```

ログインID変更時のセッション失効はSTEP 8-D/Eで決定反映済み。本人失効時の遷移はSTEP 8-Fに従う。

### 2.4 受注

```mermaid
flowchart TD
  List[SCR-ORD-001 受注一覧] --> New[SCR-ORD-003 受注登録]
  List --> Detail[SCR-ORD-002 受注詳細]
  New -->|キャンセル| List
  New -->|登録成功。引当前| Detail
  Detail -->|確認ダイアログで実行| Detail
  Detail -->|確認ダイアログでキャンセル| Detail
  Detail -->|引当成功。引当済| Detail
  Detail -->|出庫成功。出庫済| Detail
  Detail -->|取消成功。キャンセル済み| Detail
  Detail -->|出庫記録を見る| Ship[SCR-SHP-002 出庫詳細]
  Detail --> List
  Ship --> Detail
  Ship -->|一覧へ戻る| ShipList[SCR-SHP-001 出庫一覧]
  List --> ShipList
  ShipList --> Ship
```

### 2.5 発注と入庫

```mermaid
flowchart TD
  List[SCR-POR-001 発注一覧] --> New[SCR-POR-003 発注登録]
  List --> Detail[SCR-POR-002 発注詳細]
  New -->|キャンセル| List
  New -->|登録成功。納品前| Detail
  Detail -->|確認ダイアログで実行| Detail
  Detail -->|確認ダイアログでキャンセル| Detail
  Detail -->|入庫成功| Detail
  Detail -->|入庫記録を見る| Receipt[SCR-RCV-002 入庫詳細]
  Detail --> List
  Receipt -->|purchase_order_id（必須）| Detail
  Receipt -->|一覧へ戻る| ReceiptList[SCR-RCV-001 入庫一覧]
  List --> ReceiptList
  ReceiptList --> Receipt
```

入庫詳細から発注詳細への遷移は現行OpenAPI必須purchase_order_idで成立する。直接URLも同じ。

### 2.6 登録・変更とダイアログ

```mermaid
flowchart TD
  PrdNew[SCR-PRD-003 商品登録] -->|キャンセル| PrdList[SCR-PRD-001 商品一覧]
  PrdEdit[SCR-PRD-004 商品変更] -->|キャンセル| PrdDetail[SCR-PRD-002 商品詳細]
  SupNew[SCR-SUP-003 仕入先登録] -->|キャンセル| SupList[SCR-SUP-001 仕入先一覧]
  UsrNew[SCR-USR-003 利用者登録] -->|キャンセル| UsrList[SCR-USR-001 利用者一覧]
  UsrEdit[SCR-USR-004 利用者変更] -->|キャンセル| UsrDetail[SCR-USR-002 利用者詳細]
  UsrNew -->|登録成功| TempDlg[DLG-USR-001 仮パスワード]
  UsrDetail -->|リセット成功| TempDlg
  TempDlg -->|他人の操作で閉じる| UsrDetail
  TempDlg -->|本人管理リセット後に閉じる| Login[SCR-AUTH-001 ログイン]
  Confirm[DLG-CMN-001 確認] -->|キャンセル| Stay[起動元画面]
  Confirm -->|業務実行| Api[対象API]
  Confirm -->|未保存破棄を確認| Leave[移動先へ。APIなし]
```

## 3. 画面遷移表

### 3.1 正常系

| 遷移ID | 起点 | 操作 | 条件 | 遷移先 |
|---|---|---|---|---|
| TR-001 | SCR-AUTH-001 | ログイン成功 | パスワード変更不要 | SCR-INV-001 |
| TR-002 | SCR-AUTH-001 | ログイン成功 | パスワード変更必須 | SCR-AUTH-002 |
| TR-003 | SCR-AUTH-002 | パスワード変更成功 | セッション失効 | SCR-AUTH-001 |
| TR-004 | SCR-AUTH-002 | ログアウト | 成功 | SCR-AUTH-001 |
| TR-005 | SCR-INV-001 | 詳細 | 対象あり | SCR-INV-002 |
| TR-006 | SCR-INV-002 | 一覧へ戻る | なし | SCR-INV-001 |
| TR-007 | SCR-CMN-001 | 商品管理 | 認証済み、変更不要 | SCR-PRD-001 |
| TR-008 | SCR-PRD-001 | 詳細 | 対象あり | SCR-PRD-002 |
| TR-009 | SCR-PRD-001 | 登録 | なし | SCR-PRD-003 |
| TR-010 | SCR-PRD-002 | 変更 | 対象あり | SCR-PRD-004 |
| TR-011 | SCR-PRD-003 | 登録成功 | 201 | SCR-PRD-002 |
| TR-012 | SCR-PRD-004 | 保存成功 | 200 | SCR-PRD-002 |
| TR-013 | SCR-PRD-002 | 一覧へ戻る | なし | SCR-PRD-001 |
| TR-014 | SCR-CMN-001 | 仕入先管理 | 認証済み、変更不要 | SCR-SUP-001 |
| TR-015 | SCR-SUP-001 | 詳細 | 対象あり | SCR-SUP-002 |
| TR-016 | SCR-SUP-001 | 登録 | なし | SCR-SUP-003 |
| TR-017 | SCR-SUP-003 | 登録成功 | 201 | SCR-SUP-002 |
| TR-018 | SCR-SUP-002 | 一覧へ戻る | なし | SCR-SUP-001 |
| TR-019 | SCR-CMN-001 | 在庫管理 | 認証済み、変更不要 | SCR-INV-001 |
| TR-020 | SCR-CMN-001 | 受注管理 | 認証済み、変更不要 | SCR-ORD-001 |
| TR-021 | SCR-ORD-001 | 詳細 | 対象あり | SCR-ORD-002 |
| TR-022 | SCR-ORD-001 | 登録 | なし | SCR-ORD-003 |
| TR-023 | SCR-ORD-003 | 登録成功 | 201 | SCR-ORD-002 |
| TR-024 | SCR-ORD-002 | 引当成功 | 状態が引当済になる | SCR-ORD-002 |
| TR-025 | SCR-ORD-002 | 出庫成功 | 状態が出庫済になる | SCR-ORD-002 |
| TR-026 | SCR-ORD-002 | 取消成功 | 状態がキャンセル済みになる | SCR-ORD-002 |
| TR-027 | SCR-ORD-002 | 出庫詳細 | 出庫済 | SCR-SHP-002 |
| TR-028 | SCR-ORD-002 | 一覧へ戻る | なし | SCR-ORD-001 |
| TR-029 | SCR-ORD-001 | 出庫一覧 | なし | SCR-SHP-001 |
| TR-030 | SCR-SHP-001 | 詳細 | 対象あり | SCR-SHP-002 |
| TR-031 | SCR-SHP-002 | 受注詳細 | `order_id` あり | SCR-ORD-002 |
| TR-032 | SCR-CMN-001 | 発注管理 | 認証済み、変更不要 | SCR-POR-001 |
| TR-033 | SCR-POR-001 | 詳細 | 対象あり | SCR-POR-002 |
| TR-034 | SCR-POR-001 | 登録 | なし | SCR-POR-003 |
| TR-035 | SCR-POR-003 | 登録成功 | 201 | SCR-POR-002 |
| TR-036 | SCR-POR-002 | 入庫成功 | 201 | SCR-POR-002 |
| TR-037 | SCR-POR-002 | 入庫詳細 | 対象あり | SCR-RCV-002 |
| TR-038 | SCR-POR-002 | 一覧へ戻る | なし | SCR-POR-001 |
| TR-039 | SCR-POR-001 | 入庫一覧 | なし | SCR-RCV-001 |
| TR-040 | SCR-RCV-001 | 詳細 | 対象あり | SCR-RCV-002 |
| TR-041 | SCR-RCV-002 | 発注詳細 | 現行必須の `purchase_order_id` | SCR-POR-002 |
| TR-042 | SCR-CMN-001 | ユーザー管理 | Admin | SCR-USR-001 |
| TR-043 | SCR-USR-001 | 詳細 | 対象あり | SCR-USR-002 |
| TR-044 | SCR-USR-001 | 登録 | なし | SCR-USR-003 |
| TR-045 | SCR-USR-002 | 変更 | 対象あり | SCR-USR-004 |
| TR-046 | SCR-USR-003 | 登録成功 | 201 | DLG-USR-001 |
| TR-047 | SCR-USR-004 | 保存成功 | 200、本人失効なし | SCR-USR-002 |
| TR-048 | SCR-USR-002 | 一覧へ戻る | なし | SCR-USR-001 |
| TR-049 | SCR-CMN-001 | ログアウト | 204 | SCR-AUTH-001 |
| TR-050 | SCR-PRD-002 | 在庫詳細 | 対象商品あり | SCR-INV-002 |
| TR-051 | SCR-RCV-002 | 一覧へ戻る | なし | SCR-RCV-001 |
| TR-052 | SCR-SHP-002 | 一覧へ戻る | なし | SCR-SHP-001 |
| TR-053 | SCR-USR-002 | パスワードリセット成功 | 200、他人対象 | DLG-USR-001 |
| TR-054 | DLG-USR-001 | 閉じる | 登録成功後 | SCR-USR-002 |
| TR-055 | DLG-USR-001 | 閉じる | 他人のリセット成功後 | SCR-USR-002 |
| TR-056 | SCR-PRD-003 | キャンセル | なし | SCR-PRD-001 |
| TR-057 | SCR-PRD-004 | キャンセル | なし | SCR-PRD-002 |
| TR-058 | SCR-SUP-003 | キャンセル | なし | SCR-SUP-001 |
| TR-059 | SCR-ORD-003 | キャンセル | なし | SCR-ORD-001 |
| TR-060 | SCR-POR-003 | キャンセル | なし | SCR-POR-001 |
| TR-061 | SCR-USR-003 | キャンセル | なし | SCR-USR-001 |
| TR-062 | SCR-USR-004 | キャンセル | なし | SCR-USR-002 |
| TR-063 | DLG-CMN-001 | 実行 | 確認済み | 起動元画面で API 実行（離脱モードはAPIなし） |
| TR-064 | DLG-CMN-001 | キャンセル | なし | 起動元画面。API は呼ばない |
| TR-065 | SCR-INV-001 | 検索 | SKU または商品名 | SCR-INV-001。page は 1 |

### 3.2 異常系

| 遷移ID | 起点 | 事象 | 画面動作 | 遷移先 |
|---|---|---|---|---|
| TR-E01 | SCR-AUTH-001 | 401 ログイン失敗 | 同じ画面にエラー。失効Cookie確定401は削除してCSRFを一度再取得 | SCR-AUTH-001 |
| TR-E02 | SCR-AUTH-001 | 429 | Retry-After を表示。自動再送しない | SCR-AUTH-001 |
| TR-E03 | SCR-AUTH-001 | 403 CSRF | CSRF を取り直し、再操作を求める | SCR-AUTH-001 |
| TR-E04 | 保護画面 | 401 未ログインまたは失効 | 保護データを破棄 | SCR-AUTH-001 |
| TR-E05 | 業務画面 | 403 PASSWORD_CHANGE_REQUIRED | 変更画面へ移す | SCR-AUTH-002 |
| TR-E06 | `/users` 以下 | Staff が直接アクセス | 権限なしを表示 | 同じURL。データは出さない |
| TR-E07 | 詳細画面 | 404 | 対象なしと一覧へ戻る操作 | 同じURL |
| TR-E08 | 商品変更、利用者変更 | 409 VERSION_CONFLICT | 再取得を促す | 同じ画面 |
| TR-E09 | 利用者変更 | 409 LAST_ADMIN_PROTECTED | 操作できないと表示 | SCR-USR-004 |
| TR-E10 | 受注詳細 | 409 INSUFFICIENT_STOCK | 在庫不足と表示。状態は引当前のまま | SCR-ORD-002 |
| TR-E11 | 受注詳細 | 出庫済の取消 | 409。取消できないと表示 | SCR-ORD-002 |
| TR-E12 | 発注詳細 | 409 OVER_RECEIPT | 超過入庫を受け付けないと表示 | SCR-POR-002 |
| TR-E13 | 入力画面 | 422 | 項目エラーと画面エラー | 同じ画面 |
| TR-E14 | キー必須操作 | 通信エラー、タイムアウト | 結果不明。同一キーと同一内容を維持し、DLG-CMN-002 | 同じ画面 |
| TR-E15 | キー無し更新 | 通信エラー、タイムアウト、500系 | 自動再送しない。再取得を求める | 同じ画面 |
| TR-E16 | 任意画面 | 403 CSRF_REJECTED | CSRF を取り直し、再操作を求める | 同じ画面 |
| TR-E17 | キー必須操作 | 汎用 500 | 自動再送しない。結果確認を求める | 同じ画面 |
| TR-E18 | キー必須操作 | 409 IDEMPOTENCY_KEY_CONFLICT | 再送も新規キー実行もしない。手動照合 | 同じ画面 |
| TR-E19 | キー必須操作 | 409 IDEMPOTENCY_KEY_EXPIRED | 自動再送しない。手動照合 | 同じ画面 |
| TR-E20 | キー必須操作 | 503 OPERATION_IN_PROGRESS | 同一キーと同一内容を維持する | 同じ画面 |
| TR-E21 | キー必須操作 | キー喪失、再起動、期限超過 | 自動再送しない。手動照合 | 同じ画面 |
| TR-E22 | 登録・変更画面 | 登録または保存の失敗 | 入力を残し、エラーを表示する | 同じ画面 |
| TR-E23 | SCR-CMN-001 | ログアウト失敗 | 成功扱いにしない | 同じ画面 |
| TR-E24 | SCR-RCV-002 | 契約異常で必須発注IDが無い | 発注詳細へ進めない旨を出し、入庫一覧へ戻れる | SCR-RCV-002 |
| TR-E25 | SCR-USR-004 | 409 DUPLICATE_LOGIN_ID | ログインIDの重複を表示する | SCR-USR-004 |
| TR-E26 | DLG-CMN-002 | キー競合、期限切れ、キー喪失 | 再送ボタンを出さない | 起動元画面 |

## 4. 主要業務操作フロー

### 4.1 ログインからログアウト

1. 利用者が `/login` を開く
2. 画面が CSRF を取得する
3. ログインに成功する
4. パスワード変更が不要なら在庫一覧を表示する
5. 在庫一覧から在庫詳細へ進み、一覧へ戻る
6. ログアウトする
7. ログイン画面へ戻る

この経路は、確認済み Prototype と Issue #32 の完了条件に対応する。

### 4.2 初回パスワード変更

1. Admin が利用者を登録し、DLG-USR-001 で仮パスワードを一度確認する
2. 対象利用者が仮パスワードでログインする
3. パスワード変更画面以外の業務画面は使えない
4. 本パスワードへ変更する
5. 再ログインする

### 4.3 受注、引当、出庫、取消

1. 商品と在庫がある状態で受注を登録する。状態は引当前。在庫は変わらない
2. 受注詳細で確認ダイアログを経て引当する。成功すると引当済。実在庫は変わらず、引当在庫が増え、販売可能在庫が減る
3. 販売可能在庫が足りなければ引当は成立しない
4. 引当済の受注を出庫する。実在庫と引当在庫が減り、販売可能在庫は変わらない
5. 未出庫の受注は取消できる。引当済なら引当を戻す。出庫済は取消できない

### 4.4 発注と入庫

1. 仕入先と商品を登録する
2. 発注を登録する。状態は納品前。在庫は変わらない
3. 発注詳細で実納品数を入庫する。実在庫と販売可能在庫が増える
4. 1明細でも累計入庫数量が発注数量に達していなければ、納品前のままとする
5. 全発注明細について、累計入庫数量が各明細の発注数量に達したとき納品済みにする

## 5. 認可による表示差

| 操作 | Admin | Staff |
|---|---|---|
| 業務メニュー | 表示 | 表示 |
| ユーザー管理 | 表示 | 非表示。直接URLでも 403 |
| 発注承認 | 画面なし | 画面なし |
| ログアウト | 可 | 可 |

Frontend の非表示は補助である。最終判定は Backend とする。

## 6. 改訂履歴

| Version | 日付 | 変更 |
|---|---|---|
| 0.1 | 2026-12-27 | サイトマップ、遷移図、遷移表、認証・失効・主要業務フローを書いた |
| 0.2 | 2026-12-27 | 入庫・出庫詳細の一覧戻り、仮パスワード表示、キャンセル、確認ダイアログ、冪等性の異常系を追加した。納品済み判定を全明細達成に直した |

## BD-022 STEP 8-F（2026-12-30）

画面設計1.0の決定を適用。追加・分岐遷移（既存IDは維持）：

| 遷移ID | 起点 | 事象 | 条件・画面動作 | 遷移先 |
|---|---|---|---|---|
| TR-066 | SCR-CMN-001 | 本人パスワード変更 | 有効セッション、Admin/Staff | SCR-AUTH-002 |
| TR-067 | SCR-USR-004 | 本人変更成功 | 改名・降格・無効化による失効、保護データ消去 | SCR-AUTH-001 |
| TR-068 | SCR-USR-002 | 本人管理リセット成功 | 許可された200のみ。保護画面を破棄し仮パスワードを一度表示 | DLG-USR-001 |
| TR-069 | DLG-USR-001 | 閉じる | 本人リセット後、仮パスワード消去 | SCR-AUTH-001 |
| TR-070 | DLG-CMN-001 | 未保存破棄を確認 | 更新APIなし | 元の移動予定先 |
| TR-071 | DLG-CMN-001 | 編集に戻る | 更新APIなし、入力保持 | 起動元 |
| TR-E27 | SCR-AUTH-001 | getCsrf 401失効Cookie確定 | サーバの削除Cookieを適用後匿名CSRF1回だけ再取得。再失敗は手動再操作 | SCR-AUTH-001 |
| TR-E28 | SCR-AUTH-001 | getCsrf 429 / 503等 | Retry-After尊重、無限再取得なし、障害時Cookie削除なし | SCR-AUTH-001 |
| TR-E29 | SCR-USR-002 | 管理リセット409 LAST_ADMIN_PROTECTED | 仮パスワード表示なし | SCR-USR-002 |
| TR-E30 | 業務更新 | 503 MAINTENANCE_MODE | 解除確認まで自動再送なし、既存キー保持、期限/復元疑義を確認 | 起動元 |
| TR-E31 | SCR-USR-002 | 本人管理リセット結果不明 | 自動再送なし、成功/仮パスワード捏造なし、他の有効Adminで確認 | 起動元または401時ログイン |
| TR-E32 | SCR-AUTH-002 | 仮パスワード期限切れ401 | 保護データ消去、再発行案内 | SCR-AUTH-001 |

詳細から一覧へ戻る場合はメモリ上の検索条件とpageを再利用する。ログアウト・401で破棄、再読込保持は保証しない。業務フォームの未保存離脱はDLG-CMN-001を再利用（失効は即時破棄）。認証前のgetCsrf429は自動再試行しない。API・認可・CSRFは迂回しない。

改訂履歴：2026-12-30 / 1.0 / STEP 8-F責任者A、横断修正・静的再検証、個別Approved（実装・全体承認とは別）。
