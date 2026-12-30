# 基本RTM

- 文書ID: BD-DOC-021-RTM
- 文書名: 基本要件トレーサビリティマトリクス
- Version: 0.4
- Status: Draft（BD-022 横断修正の反映。テスト未実施、正式承認前）
- タスクID: BD-021 / [Issue #38](https://github.com/YuyaK0409/Inventory-Management--System/issues/38)
- 作成日: 2026-12-29
- 親文書: [テスト方針書](test-strategy.md)
- 基準: [機能要件](../01_requirements/functional-requirements.md) 0.5、[非機能要件](../01_requirements/non-functional-requirements.md) 0.5、[スコープ](../01_requirements/scope.md) 0.4

本書は設計レベルの RTM である。仮の FR / NFR は発行しない。実行していないテストは Pass にしない。すべての実行結果は Not Run である。

## 1. 文書管理情報・変更履歴

| Version | 日付 | 変更内容 |
|---|---|---|
| 0.1 | 2026-12-29 | BD-021 の初版 Draft。MVP必須、改善目標、後半、対象外、未決を区別して記載した |
| 0.2 | 2026-12-29 | 初回レビューを反映した。M-001〜M-005、m-001〜m-004、A1〜A5。要件単位の合格判定、検証条件、RPO の区別、判定の分離を記載した |
| 0.2 | 2026-12-29 | 最終レビューを反映した。NFR-CST-001 を税込 5,000円以内とし、予備費 500円と通常計画上限 4,500円を記載した。本文反映未完了は #73 と BD-022 で扱う |

## 2. 読み方と区分

| 区分 | 意味 |
|---|---|
| MVP必須 | Release 0.1 の必須要件または品質条件 |
| 改善目標 | 未達だけでは不合格にしない |
| 一次開発後半 | Release 1.0 または後半 |
| 将来拡張・対象外 | MVP のテスト漏れではない |
| 未決 | 担当と決定時期がある未決事項 |

該当しない列は `N/A` と理由を書く。テスト実装状態は、観点があるものを「観点あり・未実装」、詳細手順が無いものを「未設計」とする。

設計カバレッジは、MVP必須要件に検証方針があることである。実行カバレッジは、実際に Pass した要件の割合である。現時点の実行カバレッジは未計測である。

A2 により、要件の Pass は次をすべて満たす場合だけとする。

- 当該要件に関連する、適用対象の必須テストがすべて実行されている
- それらがすべて合格している
- 必要な証跡が存在する

次を区別して集計する。

| 集計 | 意味 |
|---|---|
| 検証方針定義済み | 検証方法と期待結果がある |
| 必須テスト設計完了 | 必須テスト ID が割り当て済み |
| 必須テスト実行完了 | 適用対象の必須テストがすべて実行済み |
| 必須テスト全件合格 | 適用対象の必須テストがすべて Pass し、証跡がある |

テストケースが 1 件だけ成功した要件は、要件単位の Pass に数えない。N/A は理由を記録し、対象外要件を分母に含めない。必須テストの N/A 化によって合格率を操作しない。

A3 により、テスト実行結果、改善目標の達成状況、リリースへの影響を分ける。改善目標の未達は隠蔽しない。実行結果が期待条件に対して Fail なら Fail と記録する。改善目標の未達だけでは必須リリース品質ゲートを失敗としない。

既存のテスト ID を再利用する。既存観点が無い MVP必須項目だけ、`BD-021-TV-*` を新規に付ける。新規 ID の定義は [テスト管理ルール](test-management-rules.md) にある。

## 3. 機能要件

| 要件ID | 要件概要 | 区分 | 対象Release | 関連設計 | 画面ID | 関連API | テストレベル | 検証方法・期待結果 | テストケースID | 検証環境 | 実装状態 | 実行結果 | TBD・変更管理 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| FR-001 | SKU 登録と検索 | MVP必須 | 0.1 | DB 1.0、API 0.1 | SCR-PRD-001〜003 | createProduct、listProducts、getProduct | 結合、E2E | 色・サイズ違いは別 SKU。重複 SKU は拒否 | BD-012-TV-001 | Local、CI、Staging | 観点あり・未実装 | Not Run | なし |
| FR-002 | 仕入先登録と選択 | MVP必須 | 0.1 | API 0.1 | SCR-SUP-001〜003 | createSupplier、listSuppliers、getSupplier | 結合、E2E | 登録した仕入先を発注で選べる。変更と無効化は MVP に含めない | BD-012-TV-002 | Local、CI、Staging | 観点あり・未実装 | Not Run | SCOPE-TBD-002 |
| FR-003 | 発注のシステム内承認 | 一次開発後半 | 1.0 | N/A。MVP対象外 | N/A。画面を置かない | N/A | N/A | MVP の合格条件にしない | N/A | N/A | N/A | N/A | なし |
| FR-004 | 発注登録と納品前・納品済み | MVP必須 | 0.1 | BD-017 1.0 | SCR-POR-001〜003 | createPurchaseOrder、listPurchaseOrders、getPurchaseOrder、listPurchaseOrderItems | 結合、E2E | 仕入先、商品、数量が無い登録は成立しない。登録直後は納品前。在庫は変わらない。全明細達成のときだけ納品済み。一部納品状態は出さない | BD-012-TV-002、BD-012-TV-006、BD-011-TV-006、BD-017 観点 3、4 | Local、CI、Staging | 観点あり・未実装 | Not Run | #71 |
| FR-005 | 実納品数で入庫 | MVP必須 | 0.1 | BD-017 1.0 | SCR-POR-002、SCR-RCV-001、002 | createReceipt、listReceipts、getReceipt | 結合、E2E | 実納品数を記録する。超過時の期待値は BD-017 の全体拒否。要件本文の SCOPE-TBD-007 は未更新 | BD-011-TV-001、BD-011-TV-005、BD-017 観点 1、5、7 | Local、CI、Staging | 観点あり・未実装 | Not Run | SCOPE-TBD-007、#71 |
| FR-006 | 共通在庫の確認 | MVP必須 | 0.1 | 在庫 0.2 | SCR-INV-001、002 | listInventories、getInventory | 結合、E2E | 店舗とオンラインで同じ在庫が見える | BD-012-TV-003 | Local、CI、Staging | 観点あり・未実装 | Not Run | なし |
| FR-007 | 受注確定時の引当 | MVP必須 | 0.1 | 在庫 0.2 | SCR-ORD-002 | allocateOrder | 結合 | 引当が増え、販売可能が減る。実在庫は不変。1明細でも不足なら全体を拒否する | BD-011-TV-001、BD-011-TV-004、BD-011-TV-006、BD-012-TV-004 | Local、CI、Staging | 観点あり・未実装 | Not Run | なし |
| FR-008 | 出庫 | MVP必須 | 0.1 | 在庫 0.2 | SCR-ORD-002、SCR-SHP-001、002 | shipOrder、listShipments、getShipment | 結合 | 実在庫と引当が減る。販売可能は不変。未引当は出庫できない | BD-011-TV-001、BD-011-TV-005、BD-011-TV-006、BD-012-TV-005 | Local、CI、Staging | 観点あり・未実装 | Not Run | なし |
| FR-009 | 在庫を負にしない | MVP必須 | 0.1 | 在庫 0.2 | SCR-ORD-002 | allocateOrder | 結合 | 不足時は確定せず、数量は不変 | BD-011-TV-004、BD-011-TV-007、BD-011-TV-008、BD-012-TV-004 | Local、CI、Staging | 観点あり・未実装 | Not Run | なし |
| FR-010 | 在庫履歴 | MVP必須 | 0.1 | 在庫 0.2 | SCR-INV-002 | listInventoryMovements | 結合 | 時点、理由、数量、変更者、前後数量を確認できる。履歴は Append-only。アプリ用 DB Role の UPDATE と DELETE は拒否する。実在庫、引当、販売可能在庫と履歴を突合する | BD-011-TV-009、BD-011-TV-010、BD-011-TV-011、BD-012-TV-010 | Local、CI、Staging | 観点あり・未実装 | Not Run | 決定済み：数量区分ごと、#83の差分レビュー待ち |
| FR-011 | 返品 | 一次開発後半 | 1.0 | N/A。MVP対象外 | N/A。画面を置かない | N/A | N/A | MVP では実施しない | N/A | N/A | N/A | N/A | なし |
| FR-012 | 棚卸 | 一次開発後半 | 1.0 | N/A。MVP対象外 | N/A。画面を置かない | N/A | N/A | MVP では実施しない | N/A | N/A | N/A | N/A | なし |
| FR-013 | 数量を一つの記録として扱う | MVP必須 | 0.1 | DB 1.0 | 主要一覧 | 各 list API | 結合、E2E | 手入力の別台帳を持たない | BD-012-TV-001〜003 | Local、CI、Staging | 観点あり・未実装 | Not Run | なし |
| FR-014 | 商品情報の変更 | MVP必須 | 0.1 | API 0.1 | SCR-PRD-004 | updateProduct | 結合 | 変更後の内容を検索で確認できる | BD-012-TV-001、BD-012-TV-011 | Local、CI、Staging | 観点あり・未実装 | Not Run | なし |
| FR-015 | 受注登録 | MVP必須 | 0.1 | API 0.1 | SCR-ORD-003 | createOrder | 結合、E2E | 店舗とオンラインの販売経路を区別して保持する。登録だけでは引当も出庫もしない | BD-012-TV-003 | Local、CI、Staging | 観点あり・未実装 | Not Run | なし |
| FR-016 | 現在庫の一覧と検索 | MVP必須 | 0.1 | 在庫 0.2 | SCR-INV-001 | listInventories | 結合、E2E | 三つの数量を確認できる | BD-012-TV-014 | Local、CI、Staging | 観点あり・未実装 | Not Run | なし |
| FR-017 | 受注状態の確認 | MVP必須 | 0.1 | 在庫 0.2 | SCR-ORD-001、002 | listOrders、getOrder | 結合、E2E | 引当前、引当済、出庫済、キャンセル済みを区別 | BD-011-TV-006、BD-012-TV-005 | Local、CI、Staging | 観点あり・未実装 | Not Run | なし |
| FR-018 | ログイン | MVP必須 | 0.1 | BD-014 1.0 | SCR-AUTH-001、002 | login、logout | 結合、E2E | 登録済み利用者だけが操作を開始できる。ログアウトできる | BD-014-TV-001〜004、BD-014-TV-071 | Local、CI、Staging | 観点あり・未実装 | Not Run | なし |
| FR-019 | 利用者管理 | MVP必須 | 0.1 | BD-014 1.0 | SCR-USR-001〜004 | createUser、updateUser、listUsers、getUser | 結合、E2E | Admin だけが登録・変更できる | BD-014-TV-005、BD-014-TV-012 | Local、CI、Staging | 観点あり・未実装 | Not Run | なし |
| FR-020 | Admin と Staff の権限 | MVP必須 | 0.1 | 権限マトリクス 1.0 | SCR-CMN-001、SCR-USR-001〜004 | 保護 API 全般 | 結合、E2E | Staff はユーザー管理ができない。Admin も Staff も Must の業務操作はできる | BD-014-TV-008、BD-014-TV-012、BD-014-TV-072 | Local、CI、Staging | 観点あり・未実装 | Not Run | なし |
| EX-01 | 未出庫の取消 | MVP必須 | 0.1 | 在庫 0.2 | SCR-ORD-002 | cancelOrder | 結合 | 再実行でも数量は変わらない。NFR-REL-003 には含めない | BD-011-TV-006、BD-011-TV-008、BD-012-TV-005 | Local、CI、Staging | 観点あり・未実装 | Not Run | なし |
| EX-02 | 発注取消 | 一次開発後半 | 1.0 | N/A。MVP対象外 | N/A。画面を置かない | N/A | N/A | MVP では実施しない | N/A | N/A | N/A | N/A | なし |
| EX-03 | 一部納品状態 | 一次開発後半 | 1.0 | BD-017 1.0 | N/A。専用表示を置かない | N/A | N/A | 複数回入庫は FR-004 で検証。状態は作らない | N/A | N/A | N/A | N/A | #71 |
| EX-04 | 二重実行機能 | 対象外 | N/A | N/A | N/A | N/A | N/A | 機能追加しない。品質条件は NFR-REL-003 | N/A | N/A | N/A | N/A | なし |
| EX-05 | 同時受注機能 | 対象外 | N/A | N/A | N/A | N/A | N/A | 機能追加しない。品質条件は NFR-REL-002 | N/A | N/A | N/A | N/A | なし |
| AC-01 | 在庫僅少一覧 | 未決 | 未確定 | N/A | N/A | N/A | N/A | 範囲未確定のため MVP 対象外 | N/A | N/A | N/A | N/A | SCOPE-TBD-004 |
| AC-02 | 在庫不足通知 | 一次開発後半 | 1.0 | N/A | N/A | N/A | N/A | MVP では実施しない | N/A | N/A | N/A | N/A | なし |

## 4. 非機能要件

| 要件ID | 要件概要 | 区分 | 対象Release | 関連設計 | 画面ID | 関連API | テストレベル | 検証方法・期待結果 | テストケースID | 検証環境 | 実装状態 | 実行結果 | TBD・変更管理 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| NFR-PER-001 | 同時 10人 | MVP必須 | 0.1 | CI/CD 1.0 | 主要画面 | 主要 API | 性能 | MVP初回リリース前に Staging 実環境で、k6 の Smoke と Load により検証する。10人同時、10分間、間隔 1〜3秒。必須業務操作が成立し、在庫数量と履歴が崩れない。結果と証跡を保存する。未実施・不合格では Go としない | BD-012-TV-014 | Staging | 観点あり・未実装 | Not Run | なし |
| NFR-PER-002 | 10,000 SKU | 改善目標 | 0.1 | N/A | SCR-PRD-001 | listProducts | 性能 | 未達だけでは不合格にしない。達成状況とリリース影響を分けて記録する | BD-012-TV-014 | Staging | 観点あり・未実装 | Not Run | なし |
| NFR-PER-003 | 100,000件 | 改善目標 | 0.1 | N/A | SCR-ORD-001 | listOrders | 性能 | 未達だけでは不合格にしない。達成状況とリリース影響を分けて記録する | BD-012-TV-014 | Staging | 観点あり・未実装 | Not Run | なし |
| NFR-PER-004 | 画面 p95 2秒 | 改善目標 | 0.1 | N/A | 主要画面 | N/A | 性能 | 未達だけでは不合格にしない。達成状況とリリース影響を分けて記録する | BD-012-TV-014 | Staging | 観点あり・未実装 | Not Run | なし |
| NFR-PER-005 | API p95 500ms | 改善目標 | 0.1 | N/A | N/A | 主要 API | 性能 | 未達だけでは不合格にしない。例: 実測 700ms なら改善目標は未達、リリース影響は Non-Block | BD-012-TV-014、ML-T04 | Staging | 観点あり・未実装 | Not Run | なし |
| NFR-AVL-001 | SLO 99.5% | 改善目標 | 0.1 | 監視 1.1-draft、API 0.5 | N/A。画面要件ではない | getHealth（運用） | 運用 | SLA ではない。未達だけでは不合格にしない | ML-T14、BD-012-TV-017、CD-T41 | Staging、Production | 観点あり・未実装 | Not Run | なし |
| NFR-AVL-002 | 予定稼働時間を母数にする | 改善目標 | 0.1 | 監視 1.0 | N/A | N/A | 運用 | 計画停止と予定外停止を区別して記録 | ML-T14 | Staging、Production | 観点あり・未実装 | Not Run | NFR-TBD-001、002 |
| NFR-AVL-003 | 単一サーバー | MVP必須 | 0.1 | 構成 0.3 | N/A | N/A | レビュー | 初期構成が単一である | BD-021-TV-001 | AWS | 観点あり・未実装 | Not Run | NFR-TBD-004 |
| NFR-AVL-004 | 24時間対応は保証しない | MVP必須 | 0.1 | NFR 0.5 | N/A | N/A | レビュー | 対応時間帯が文書化されている | BD-021-TV-002 | 運用 | 観点あり・未実装 | Not Run | NFR-TBD-005 |
| NFR-AVL-005 | RTO 4時間 | 手順は必須。4時間は改善目標 | 0.1 | BD-018 0.2 | N/A | N/A | 復旧 | 訓練時間を記録。4時間以内は合格条件にしない | BR-T14、ML-T12 | Staging | 観点あり・未実装 | Not Run | なし |
| NFR-REL-001 | 途中失敗で一部反映しない | MVP必須 | 0.1 | 在庫 0.2 | N/A | 更新 API | 結合 | 失敗時は数量も履歴も処理前に戻る | BD-011-TV-002、BD-011-TV-003、BD-012-TV-009、BD-017 観点 14 | Local、CI、Staging | 観点あり・未実装 | Not Run | なし |
| NFR-REL-002 | 同時操作で在庫を崩さない | MVPの品質条件 | 0.1 | 在庫 0.2、BD-017 1.0 | N/A | allocateOrder、createReceipt、cancelOrder | 同時実行 | 販売可能在庫を負にしない。競合で拒否された操作では実在庫、引当、販売可能在庫と履歴が変わらない。成立しない取消でも数量は変わらない。実 PostgreSQL と独立 DB 接続を使う。成功件数、拒否件数、最終数量、履歴件数を確認する | BD-011-TV-004、BD-011-TV-008、BD-012-TV-008、BD-017 観点 8-1〜10 | Local、CI、Staging | 観点あり・未実装 | Not Run | なし |
| NFR-REL-003 | 同一入出庫を二度反映しない | MVPの品質条件 | 0.1 | API 0.1 | N/A | createReceipt、shipOrder | 結合 | BD-021-D01 の同一条件。2回目は数量が変わらない | BD-011-TV-005、BD-012-TV-007、BD-012-TV-016、BD-017 観点 11〜13、17、19、BR-T11 | Local、CI、Staging | 観点あり・未実装 | Not Run | 要件本文は未更新。BD-CHANGE-010（#80） |
| NFR-REC-001 | RPO 24時間 | MVP必須 | 0.1 | BD-018 0.2 | N/A | N/A | 復旧 | 通常稼働中は、障害時刻と実際に復元できたデータ時点の差が 24時間以内。BR-T13 を正とする。BR-T02 は指定時点復元の確認。計画停止中に新規業務データが無い場合、経過時間だけで RPO 違反としない | BR-T02、BR-T13、ML-T15 | Staging | 観点あり・未実装 | Not Run | なし |
| NFR-REC-002 | 保存 7日と保護世代 | MVP必須 | 0.1 | BD-018 0.2 | N/A | N/A | 復旧 | 7日超は削除。最後の成功世代は残す。長期計画停止中の保全は BR-T13L。通常稼働中の RPO 検証とは分ける | BR-T04、BR-T06、BR-T13L、ML-T16 | Staging | 観点あり・未実装 | Not Run | なし |
| NFR-REC-003 | 24時間以内と停止前取得 | MVP必須 | 0.1 | BD-018 0.2 | N/A | N/A | 運用 | 取得時刻を記録する | BR-T05、ML-T15 | Staging | 観点あり・未実装 | Not Run | なし |
| NFR-REC-004 | 独立した保存先 | MVP必須 | 0.1 | BD-018 0.2 | N/A | N/A | 復旧 | サーバー削除後も参照できる | BR-T03、ML-T16 | Staging | 観点あり・未実装 | Not Run | なし |
| NFR-REC-005 | 成功確認後に停止 | MVP必須 | 0.1 | BD-018 0.2 | N/A | N/A | 運用 | 失敗時は停止しない | BR-T05、ML-T08、CD-T26 | Staging | 観点あり・未実装 | Not Run | なし |
| NFR-REC-006 | 初回リリース前の復元 | MVP必須 | 0.1 | BD-018 0.2 | N/A | N/A | 復旧 | 復元後の在庫数量が一致する。取得成功だけでは合格にしない | BR-T01、BR-T10 | Staging | 観点あり・未実装 | Not Run | なし |
| NFR-REC-007 | デプロイ切戻し | MVP必須 | 0.1 | CI/CD 1.0 | N/A | N/A | デプロイ | 直前の正常な組み合わせへ戻る | CD-T10、CD-T14、CD-T30 | Staging | 観点あり・未実装 | Not Run | なし |
| NFR-REC-008 | マイグレーション失敗時の手順 | 手順は必須。演習は後半 | 0.1 | CI/CD 1.0 | N/A | N/A | デプロイ | 失敗時は後続を止める | CD-T09、CD-T26、CD-T27 | Local、Staging | 観点あり・未実装 | Not Run | なし |
| NFR-SEC-001 | HTTPS | MVP必須 | 0.1 | ネットワーク 0.2 | N/A | N/A | 設定確認 | HTTP の業務通信を外部へ出さない | BD-014-TV-074、BD-021-TV-011 | Staging、Production | 観点あり・未実装 | Not Run | なし |
| NFR-SEC-002 | 保存データとバックアップの暗号化 | MVP必須 | 0.1 | IAM 0.3 | N/A | N/A | 設定確認 | 暗号化設定を確認する。方式の詳細は未決 | BD-021-TV-003 | Staging、Production | 観点あり・未実装 | Not Run | 方式は基本設計 |
| NFR-SEC-003 | DB を直接公開しない | MVP必須 | 0.1 | ネットワーク 0.2 | N/A | N/A | 到達確認 | 直接の到達経路が無い | BD-021-TV-010 | Staging、Production | 観点あり・未実装 | Not Run | なし |
| NFR-SEC-004 | 認証と認可 | MVP必須 | 0.1 | BD-014 1.0 | SCR-AUTH-001 | 保護 API | 結合、E2E | 未認証は拒否。Admin と Staff の差を確認 | BD-014-TV-008、BD-014-TV-011、BD-012-TV-012、BD-017 観点 15、18、BR-T09、BR-T12 | Local、CI、Staging | 観点あり・未実装 | Not Run | なし |
| NFR-SEC-005 | IAM 最小権限 | MVP必須 | 0.1 | IAM 0.3、CI/CD 1.0 | N/A | N/A | 設定確認 | 権限一覧を確認する | CD-T07、CD-T20、CD-T22、CD-T33、CD-T34、CD-T40、BR-T08 | AWS | 観点あり・未実装 | Not Run | なし |
| NFR-SEC-006 | 管理者 MFA | AWS利用開始前の必須 | 0.1 | IAM 0.3 | N/A | N/A | 設定確認 | MFA が有効である。方式の詳細は未決 | BD-021-TV-004 | AWS | 観点あり・未実装 | Not Run | BD-006-TBD-004 |
| NFR-SEC-007 | 秘密情報を Git に置かない | MVP必須 | 0.1 | CI/CD 1.0 | N/A | N/A | CI | 検査の実行だけでは合格にしない。Git、ログ、Artifacts に秘密情報が含まれていないことを確認する。検出時は遮断し、BD-020 の無効化と再発行を適用する | CD-T11、ML-T02、BD-012-TV-012 | CI | 観点あり・未実装 | Not Run | なし |
| NFR-SEC-008 | 長期 AWS キーを使わない | MVP必須 | 0.1 | CI/CD 1.0 | N/A | N/A | CI | Workflow に長期キーが無い | BD-021-TV-005 | CI | 観点あり・未実装 | Not Run | なし |
| NFR-SEC-009 | 依存関係検査 | 検査実行は必須。合格基準は設計で決定 | 0.1 | CI/CD 1.0 | N/A | N/A | CI | 検査が実行される。Critical と High は原則ブロック | CD-T11、CD-T13、CD-T31、CD-T32 | CI | 観点あり・未実装 | Not Run | NFR-TBD-013、#77 |
| NFR-SEC-010 | 監査ログ | 在庫履歴は MVP。認証認可監査は BD-019 D10 | 0.1 | 監視 1.0、BD-014 1.0 | SCR-INV-002 | listInventoryMovements | 結合 | 在庫履歴と認証認可監査が残る | BD-011-TV-009、BD-014-TV-061、ML-T25 | Local、CI、Staging | 観点あり・未実装 | Not Run | NFR-TBD-009、#75 |
| NFR-OPS-001 | 学習時のみ稼働 | MVP必須 | 0.1 | 監視 1.0 | N/A | N/A | 運用 | 学習終了後に計算資源が停止している | ML-T18、CD-T24 | AWS | 観点あり・未実装 | Not Run | なし |
| NFR-OPS-002 | ログ保存 | ログが残ることは必須。30日は改善目標 | 0.1 | 監視 1.0 | N/A | N/A | 設定確認 | ログが残る。監視設計は 14日 | ML-T01、ML-T13、CD-T35 | Staging | 観点あり・未実装 | Not Run | #75 |
| NFR-OPS-003 | CPU・メモリ通知 | 一次開発後半 | 後半 | 監視 1.0 | N/A | N/A | 監視 | MVP の合格条件にしない | ML-T07 | Staging | 観点あり・未実装 | Not Run | なし |
| NFR-OPS-004 | ディスク通知 | 一次開発後半 | 後半 | 監視 1.0 | N/A | N/A | 監視 | MVP の合格条件にしない | ML-T07 | Staging | 観点あり・未実装 | Not Run | なし |
| NFR-OPS-005 | 5xx 通知 | 一次開発後半 | 後半 | 監視 1.0 | N/A | N/A | 監視 | MVP の合格条件にしない | ML-T07 | Staging | 観点あり・未実装 | Not Run | なし |
| NFR-OPS-006 | ヘルスチェック連続失敗通知 | 一次開発後半 | 後半 | 監視 1.1-draft | N/A | getHealth（運用） | 監視 | 通知は MVP の合格条件にしない（ALB測定はMVP） | ML-T12、BD-012-TV-017 | Staging | 観点あり・未実装 | Not Run | なし |
| NFR-OPS-007 | バックアップ失敗通知 | MVP必須 | 0.1 | 監視 1.0 | N/A | N/A | 監視 | 失敗を通知し、成功まで停止しない | ML-T08、ML-T22、BR-T05 | CI、Staging | 観点あり・未実装 | Not Run | なし |
| NFR-OPS-008 | 残存料金確認 | MVP必須 | 0.1 | コスト 0.1 | N/A | N/A | 運用 | 停止後の請求内訳を確認する | BR-T15 | AWS | 観点あり・未実装 | Not Run | なし |
| NFR-OPS-009 | Production は疑似本番 | MVP必須 | 0.1 | 環境 0.1 | N/A | N/A | レビュー | 環境の名称と用途が区別されている | BD-021-TV-006 | Production | 観点あり・未実装 | Not Run | なし |
| NFR-OPS-010 | 計画停止時の通知抑制 | MVP必須 | 0.1 | 監視 1.0 | N/A | N/A | 監視 | 実停止時だけ対象通知を抑制する | ML-T10、ML-T18 | CI、Staging | 観点あり・未実装 | Not Run | #75 |
| NFR-OPS-011 | バックアップ未実施通知 | MVP必須 | 0.1 | 監視 1.0 | N/A | N/A | 監視 | 失敗通知と区別する | ML-T09、ML-T19、ML-T20、ML-T21、BR-T07、CD-T35 | CI、Staging | 観点あり・未実装 | Not Run | なし |
| NFR-OPS-012 | API 応答時間の常時監視 | 一次開発後半 | 後半 | 監視 1.0 | N/A | N/A | 監視 | MVP の合格条件にしない | ML-T04 | Staging | 観点あり・未実装 | Not Run | なし |
| NFR-CICD-001 | AWS 停止中も CI | MVP必須 | 0.1 | CI/CD 1.0 | N/A | N/A | CI | AWS 停止中に CI が成功する | CD-T02 | CI | 観点あり・未実装 | Not Run | なし |
| NFR-CICD-002 | Staging 自動、Production 手動 | MVP必須 | 0.1 | CI/CD 1.0 | N/A | N/A | デプロイ | Staging 検証後に手動判断する | CD-T05、CD-T06、CD-T08、CD-T19、CD-T21、CD-T28、CD-T29、CD-T38、CD-T39 | CI、Staging、Production | 観点あり・未実装 | Not Run | なし |
| NFR-CICD-003 | 停止中の CD 保留 | MVP必須 | 0.1 | CI/CD 1.0 | N/A | N/A | デプロイ | 停止中は保留。再開時は再検証 | CD-T03、CD-T04、CD-T15、CD-T23、CD-T25、CD-T39、CD-T40 | CI、AWS | 観点あり・未実装 | Not Run | NFR-TBD-017、#77 |
| NFR-CICD-004 | 無断で課金資源を起動しない | MVP必須 | 0.1 | CI/CD 1.0 | N/A | N/A | デプロイ | 起動操作を行わない | CD-T03 | CI、AWS | 観点あり・未実装 | Not Run | なし |
| NFR-CICD-005 | カバレッジ 80% | 改善目標 | 0.1 | CI/CD 1.0 | N/A | N/A | CI | 分母は BD-021-D02。未達だけでは不合格にしない。達成状況とリリース影響を分けて記録する | BD-021-TV-012 | CI | 観点あり・未実装 | Not Run | NFR-TBD-008。本文反映は BD-CHANGE-010（#80） |
| NFR-CICD-006 | PR の必須確認 | MVP必須 | 0.1 | CI/CD 1.0 | N/A | N/A | CI | 失敗時はマージしない | CD-T01、CD-T12、CD-T16、CD-T17、CD-T18、CD-T36、CD-T37 | CI | 観点あり・未実装 | Not Run | なし |
| NFR-CICD-007 | 環境の論理分離 | MVP必須 | 0.1 | 環境 0.1 | N/A | N/A | 設定確認 | 接続先とデータが環境ごとに分かれる | CD-T07、ML-T13 | 全環境 | 観点あり・未実装 | Not Run | なし |
| NFR-CICD-008 | 手動構築の後の IaC | インフラ改善 | 後半 | N/A | N/A | N/A | レビュー | MVP の合格条件にしない | N/A | AWS | N/A | N/A | なし |
| NFR-MIG-001 | 既存データ移行 | 一次開発後半。実施可否は未決 | 後半 | N/A | N/A | N/A | N/A | MVP は架空データの投入 | N/A | N/A | N/A | N/A | NFR-TBD-014 |
| NFR-USE-001 | PC とタブレット | MVP必須 | 0.1 | 画面 0.2 | 主要画面 | N/A | E2E | PC とタブレットで主要画面を操作できる | BD-021-TV-009 | Staging | 観点あり・未実装 | Not Run | なし |
| NFR-USE-002 | ブラウザの種類と版 | 未決 | 未決 | N/A | N/A | N/A | E2E | Chromium から開始。種類と版は未決 | N/A | Staging | 未設計 | Not Run | NFR-TBD-012 |
| NFR-CST-001 | 月額 5,000円以内 | MVP必須 | 0.1 | コスト 0.1、監視 1.0、CI/CD 1.0 | N/A | N/A | 運用 | 税込月額 5,000円以内の運用見込みを確認する。予備費 500円、通常計画上限 4,500円。BD-008 の試算、実績、残存料金を使う。請求参照だけでは合格にしない。4,500円超過は見直し対象とし、新しい必須不合格条件にはしない | BR-T15、ML-T18 | AWS | 観点あり・未実装 | Not Run | 意思決定済み。NFR とコスト設計の本文反映は未完了。予備費は #73 |
| NFR-CST-002 | 予算通知 | MVP必須 | 0.1 | コスト 0.1 | N/A | N/A | 設定確認 | 50%、80%、100% の通知設定 | BD-021-TV-007 | AWS | 観点あり・未実装 | Not Run | なし |
| NFR-CST-003 | 超過見込み時の見直し | MVP必須 | 0.1 | コスト 0.1、監視 1.0 | N/A | N/A | レビュー | 税込 5,000円または通常計画上限 4,500円の超過見込みがあれば、試算と見直し記録がある | BD-021-TV-008 | AWS | 観点あり・未実装 | Not Run | なし |

## 5. 設計カバレッジと実行カバレッジ

| 項目 | 現時点 |
|---|---|
| 検証方針定義済み | 84 件すべてに方針がある。既存観点が無い項目は BD-021-TV-001〜012 で補った |
| 必須テスト設計完了 | 観点の割当はある。詳細ケースは未実装 |
| 必須テスト実行完了 | 未実施 |
| 必須テスト全件合格 | 0 件。要件 Pass は無い |
| 実行カバレッジ | 未計測。実行済みテストは無い |
| 未採用・対象外 | EX-04、EX-05、FR-003、FR-011、FR-012、EX-02、EX-03、AC-02 はテスト漏れではない。分母に含めない |

## 6. 承認記録

| 項目 | 内容 |
|---|---|
| 承認者 | 未承認 |
| 承認日 | 未記入 |
| GitHub 承認コメント | 確認時点で Issue #38 と PR #79 に無い。無い履歴は補完しない |

本書は Draft である。テストは未実施である。

## BD-022 契約・要件差分（2026-12-30）

認証API getMe/getCsrf/changeOwnPassword/resetUserPassword を OpenAPI 0.2.0 に追加した（契約レビュー候補）。認証・認可監査MVP、同時10人の初回リリース前検証、同一キー再送条件、カバレッジ分母、予算を NFR 0.6 に反映した。旧版参照は当時の記録であり、新しい差分の全面再照合と証跡は未実施。Not Run を維持する。ヘルスチェック API はパス・成功条件の確定待ち。

