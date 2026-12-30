# テスト方針書

- 文書ID: BD-DOC-021
- 文書名: テスト方針書
- Version: 0.5
- Status: Draft（BD-022 改訂差分の責任者承認待ち。旧版の承認履歴は維持する）
- タスクID: BD-021 / WBS 2.21 / [Issue #38](https://github.com/YuyaK0409/Inventory-Management--System/issues/38)
- 作成日: 2026-12-29
- 承認済み基準の履歴: 計画書1.1、WBS0.5、リスク0.4、スコープ0.4、機能0.5、非機能0.5、DB・認証・権限・認証テスト・監視・CI/CD各1.0。現行版の承認状態とは区別する。
- 現行参照: [基本設計レビュー記録の最新版一覧](basic-design-review.md) を使用する。STEP 8-Aで計画書1.2、WBS0.8、リスク0.7は個別Approved。スコープ0.5-draft.3、機能0.6、非機能0.9、OpenAPI0.2.2、認証テスト1.1-draft、RTM0.5等の改訂はDraft。[発注境界](purchase-order-boundary.md)1.0、[納品完了・超過入庫](delivery-receipt-design.md)1.0、[要件レビュー](../01_requirements/requirements-review.md)0.4は承認済み。
- 関連成果物: [基本RTM](requirements-traceability-matrix.md)、[テスト管理ルール](test-management-rules.md)
- 変更管理: BD-022 にて本文を改訂。差分の正式承認・実行試験は未実施。既存の OPEN は [#54](https://github.com/YuyaK0409/Inventory-Management--System/issues/54)、[#66](https://github.com/YuyaK0409/Inventory-Management--System/issues/66)、[#71](https://github.com/YuyaK0409/Inventory-Management--System/issues/71)、[#73](https://github.com/YuyaK0409/Inventory-Management--System/issues/73)、[#75](https://github.com/YuyaK0409/Inventory-Management--System/issues/75)、[#77](https://github.com/YuyaK0409/Inventory-Management--System/issues/77)。BD-CHANGE-010 の正式参照は [#80](https://github.com/YuyaK0409/Inventory-Management--System/issues/80)。本文反映は BD-022。同名の [#81](https://github.com/YuyaK0409/Inventory-Management--System/issues/81) は確認時点で duplicate として Closed。本作業では Issue を変更していない

本書は BD-021 のテスト方針である。Issue #38 の完了条件は、EX-04 と EX-05 を機能追加にしないことである。アプリケーション実装、テストコード、依存ライブラリの導入、GitHub Actions の実装、AWS 操作は対象外である。

文中の区分は次のとおりとする。

- 承認済み意思決定: 責任者が BD-021 の D1〜D18、追加意思決定 BD-021-D01〜D04、またはレビュー後の追加意思決定 A1〜A5 として示した事項
- 承認済み要件・設計: 既存の承認済み文書
- Draft 参照: 参照先が Draft の設計
- 提案: 承認前の詳細案
- 未決: 後続タスクまたは責任者が決める事項
- 変更管理: 既存文書の更新。本書の作成だけでは本文を変えない

## 1. 文書管理情報・変更履歴

| Version | 日付 | 変更内容 |
|---|---|---|
| 0.1 | 2026-12-29 | BD-021 の初版 Draft。意思決定 18 項目、追加意思決定 4 項目、テスト戦略、重要業務、認証認可、環境、非機能、CI/CD 連携、検証マトリクスを記載した |
| 0.2 | 2026-12-29 | 初回レビューを反映した。M-001 必須性能テストの実施時期、M-002 Production Go/No-Go、M-003 要件単位の合格判定、M-004 RTM 検証条件、M-005 テスト結果とリリース判定の分離。m-001 MVP 範囲の表記、m-002 RPO の評価条件、m-003 未解決不具合数、m-004 欠陥流出率。追加意思決定 A1〜A5。BD-CHANGE-010 の起票方針。後続タスクへの引継事項 |
| 0.2 | 2026-12-29 | 最終レビューを反映した。予算判定を税込 5,000円、予備費 500円、通常計画上限 4,500円とし、意思決定済み・本文反映未完了として区別した。Go/No-Go を BD-018、BD-019、BD-020 に合わせた。BD-CHANGE-010 の正式参照を #80 とした。承認記録は GitHub 上のコメント未確認を事実として残した |

## 2. 目的・対象範囲・対象外

| 項目 | 内容 |
|---|---|
| 目的 | 在庫整合性、認証認可、データ保護を優先し、検証方針と品質ゲートを定める |
| 対象範囲 | テスト戦略、重要業務、認証認可、環境、非機能、CI/CD 連携、RTM、管理ルール |
| 対象外 | テスト実装、Workflow 実装、AWS 構築、要件本文の更新、改善目標の必須化 |
| 後続 | BD-022、Phase 3 以降の実装と検証 |
| 承認 | 本書は Draft である。最終承認はプロジェクト責任者が行う |

## 3. 関連文書・要件ID

| 要件 ID | 内容 | 適用 |
|---|---|---|
| FR-001、FR-002、FR-004〜FR-010、FR-013〜FR-020、EX-01 | MVP の機能 | Release 0.1 |
| FR-003、FR-011、FR-012 | 発注承認、返品、棚卸 | Release 1.0。MVP 対象外 |
| NFR-REL-001〜003 | 原子性、同時実行、二重反映防止 | MVP必須または品質条件 |
| NFR-SEC-004、007、009 | 認証認可、秘密情報、依存関係検査 | MVP必須 |
| NFR-CICD-001、005、006 | AWS 非依存 CI、カバレッジ、必須確認 | 005 は改善目標 |
| NFR-PER-001 | 同時利用者 10人 | MVP必須。初回リリース前に検証 |
| NFR-PER-002〜005 | 保持件数、画面・API 応答時間 | 改善目標 |
| NFR-REC-001〜008 | バックアップと復旧 | 手順は MVP必須。4時間は改善目標 |

EX-04 と EX-05 は業務機能として未採用である。品質条件は NFR-REL-003 と NFR-REL-002 である。

## 4. 承認済み意思決定

### 4.1 意思決定 18 項目

| ID | 承認済み事項 | 本書での反映 |
|---|---|---|
| D1 | Risk-Based Testing。在庫整合性、認証認可、データ保護を優先 | 第5節 |
| D2 | Test Pyramid。重要な DB 結合と E2E を確保 | 第5節 |
| D3 | pytest、FastAPI TestClient、HTTPX、pytest-cov | 第5節 |
| D4 | Vitest、Testing Library。ブラウザ依存は Playwright | 第5節 |
| D5 | ローカルは Docker Compose、CI は PostgreSQL Service Container。実 PostgreSQL。RDS に依存しない | 第8節 |
| D6 | OpenAPI、openapi-typescript、oasdiff。Schemathesis は段階導入 | 第5節、第10節 |
| D7 | Playwright。Chromium から開始。Firefox と WebKit は必要に応じて追加 | 第5節 |
| D8 | Grafana k6。Smoke と Load を優先。Stress、Spike、Soak は段階導入 | 第9節 |
| D9 | BD-020 の DevSecOps を継承。ZAP は段階導入 | 第9節 |
| D10 | ローカルで論理バックアップ復元。AWS で定期復旧訓練。BD-018、BD-019 を継承 | 第9節 |
| D11 | Fixture と Factory。架空データ。テストごとまたは Worker ごとに分離 | 第8節 |
| D12 | Line Coverage 80% は改善目標。Branch Coverage も計測。必須業務・認可・整合性を優先 | 第10節 |
| D13 | RTM は Markdown。詳細設計と開発でテストケース ID と証跡を関連付け | RTM |
| D14 | 既存 GitHub Issues と Projects。バグ用テンプレートと View は方針 | 管理ルール |
| D15 | CI 結果と品質指標を確認。2週間ごとの見直しに品質レビューを含める | 管理ルール |
| D16 | CI 必須品質ゲート。Staging で検証。Production は手動 Go/No-Go | 第10節 |
| D17 | AI を活用する。人間が設計承認と最終品質判断を行う | 管理ルール |
| D18 | テスト方針書、基本 RTM、テスト管理ルール、必要な変更管理 | 本書、RTM、管理ルール、第12節 |

### 4.2 追加意思決定

2026-12-29 に責任者が承認した追加意思決定である。実装と検証は未実施である。要件本文への反映は変更管理とする。

| ID | 承認済み方針 | 本書での反映 |
|---|---|---|
| BD-021-D01 | NFR-REL-003 の同一条件は、同一利用者、同一操作、同一 Idempotency Key の再送とする。異なるキーの実世界の同一入庫は自動では同一としない。取消の再実行は EX-01 とし、NFR-REL-003 には含めない | 第6節 |
| BD-021-D02 | カバレッジの分母は Backend の業務ロジックとする。生成コード、Migration、テストコードは除外する。80% は改善目標のまま | 第10節 |
| BD-021-D03 | 重要変更は、DB 構造、認証認可、バックアップ方式、デプロイ方式、監視の主要変更とする | 第9節 |
| BD-021-D04 | 既存の `BD-014-TV-*`、`BD-011-TV-*`、`BD-012-TV-*`、`BR-T*`、`ML-T*`、`CD-T*` を再利用する。新規は `BD-021-TV-*` とする | 管理ルール |

### 4.3 レビュー後の追加意思決定

2026-12-29 に責任者が承認した追加意思決定である。D1〜D18 と BD-021-D01〜D04 は維持する。実装と検証は未実施である。

| ID | 承認済み方針 | 本書での反映 |
|---|---|---|
| A1 | MVP初回リリース前に同時利用者 10人を検証する。詳細な性能改善は段階的に行う | 第9節、第11節 |
| A2 | 関連する適用対象の必須テストすべてが合格し、必要な証跡が存在することを要件の合格条件とする | RTM、管理ルール |
| A3 | テスト実行結果、改善目標の達成状況、リリースへの影響を分離して管理する | 管理ルール |
| A4 | BD-CHANGE-010 を既存 Issue と重複確認の上で起票する。要件本文への反映は BD-022 で管理する | 第12節 |
| A5 | Issue #38 を Reopen する。最終レビュー、Version 1.0 確定、PR マージ後に Close する | 第12節、承認記録 |

BD-021-D01〜D04 と A1〜A5 の承認は、2026-12-29 のチャット承認として本書に記録している。確認時点で、Issue #38 と PR #79 に独立した承認コメントは無い。無い履歴は補完しない。GitHub 上の承認記録の正本化は責任者確認事項である。

## 5. テスト戦略

D1 により Risk-Based Testing を採用する。優先順位は、在庫整合性、認証認可、データ保護、その他の業務、改善目標の順とする。

D2 により Test Pyramid を基本とする。Unit を厚くし、重要な DB 結合と E2E を確保する。

| レベル | 内容 | 主な手段 |
|---|---|---|
| Unit | 業務ルール、数量計算、状態判定 | pytest、Vitest |
| Component | API ハンドラ、画面部品 | TestClient、Testing Library |
| Integration | 実 PostgreSQL での結合 | pytest、Docker Compose、Service Container |
| Contract | OpenAPI と実装の一致、互換性 | openapi-typescript、oasdiff |
| E2E | 主要業務の画面操作 | Playwright、Chromium |
| System Test | Staging での業務と非機能 | Staging |
| Acceptance Test | 責任者による受入 | Staging |
| 非機能 | 性能、セキュリティ、復旧、監視 | k6、検査ツール、復旧訓練 |

- 正常系、異常系、境界値を対象にする。
- デシジョンテーブルは、権限マトリクスと入庫・引当の成否判定に使う。
- 状態遷移は、受注の 12 パターンと発注の納品前・納品済みに使う。
- 探索的テストは、Staging の受入前に責任者が実施する案とする。

```mermaid
flowchart TB
  unit["Unit<br/>業務ルール"] --> comp["Component<br/>API・画面部品"]
  comp --> integ["Integration<br/>実 PostgreSQL"]
  integ --> contract["Contract<br/>OpenAPI"]
  contract --> e2e["E2E<br/>Playwright Chromium"]
  e2e --> stg["Staging<br/>System / Acceptance"]
  stg --> prod["Production<br/>手動 Go/No-Go"]
  risk["優先: 在庫整合性・認証認可・データ保護"] -.-> integ
  risk -.-> e2e
```

## 6. 重要業務テスト

既存の要件 ID、設計、状態名を使う。EX-04 と EX-05 を独立機能として追加しない。

| リスク | 期待結果 | 既存観点 | 要件 |
|---|---|---|---|
| 商品・SKU の一意性 | 同じ `sku_code` は登録できない | BD-012-TV-001 | FR-001 |
| 実在庫・引当在庫・販売可能在庫の整合性 | 販売可能在庫 = 実在庫 − 引当在庫 | BD-011-TV-001 | FR-006、FR-016 |
| 在庫不足時の引当拒否 | 数量は変わらない | BD-011-TV-007、BD-012-TV-004 | FR-009 |
| 複数明細の全件一括引当 | 1明細でも不足なら全体を拒否する | BD-012-TV-004 | FR-007、FR-009 |
| 同時引当時の過剰引当防止 | 販売可能在庫を負にしない | BD-011-TV-004、BD-012-TV-008 | NFR-REL-002 |
| 未引当受注の出庫拒否 | 出庫できない | BD-011-TV-006、BD-012-TV-005 | FR-008、FR-017 |
| 出庫時の数量更新 | 実在庫と引当が減り、販売可能在庫は変わらない | BD-011-TV-001 | FR-008 |
| 受注キャンセル・引当解除 | 引当済み未出庫は引当を戻す | BD-011-TV-006 | EX-01 |
| キャンセルの再実行 | 数量は変わらない | BD-012-TV-005 | EX-01 |
| 入庫時の数量更新 | 実在庫と販売可能在庫が増える | BD-011-TV-001 | FR-005 |
| 複数回入庫・納品完了判定 | 全明細達成のときだけ納品済み | BD-012-TV-006、BD-017 観点 2〜4 | FR-004、EX-03 |
| 超過入庫の拒否 | 全体を拒否し、数量を変えない | BD-017 観点 5 | FR-005、BD-017-D01 |
| 異なる明細への同時入庫 | 両方成功し得る。状態が矛盾しない | BD-017 観点 9 | NFR-REL-002 |
| 在庫履歴と現在在庫の突合 | 履歴合計と現在庫が一致する | BD-011-TV-011 | FR-010 |
| 履歴の Append-only | アプリ用 Role は履歴を更新・削除できない | BD-011-TV-010 | FR-010 |
| 履歴登録失敗時の ROLLBACK | 数量も履歴も残らない | BD-011-TV-002、BD-011-TV-003 | NFR-REL-001 |
| 同一冪等性キーの再送 | 2回目は数量が変わらない | BD-012-TV-007、BD-017 観点 11 | NFR-REL-003 |
| 同一キーで異なるリクエストの拒否 | 409。数量は変わらない | BD-012-TV-007、BD-017 観点 12 | NFR-REL-003 |
| 異なるキーによる競合 | 成立しない側の数量は変わらない | BD-012-TV-008 | NFR-REL-002 |
| Idempotency Key の保存期間・期限切れ | 24時間。期限切れは自動再送しない | BD-012-TV-007 | NFR-REL-003 |

BD-021-D01 により、同一とみなす条件は次のとおりとする。

- 同一利用者、同一操作、同一 Idempotency Key の再送を同一とする。
- 異なるキーの実世界の同一入庫は、自動では同一としない。
- 取消の再実行は EX-01 であり、NFR-REL-003 には含めない。
- 同一数量の履歴があることだけでは、同一操作と判断しない。

同時実行テストの確認方針:

- 競合条件を明示する。例: 販売可能在庫 10 に対し、同時に 6 と 6 を引き当てる。
- 独立した DB 接続と実 PostgreSQL を使う。Mock のみでは合格としない。
- COMMIT 順序を記録する。
- 成功件数、拒否件数、最終数量、履歴件数を確認する。
- 成立しない側の実在庫、引当在庫、販売可能在庫は変わらない。

```mermaid
sequenceDiagram
  participant A as 接続A
  participant B as 接続B
  participant DB as PostgreSQL
  A->>DB: 在庫行をロックして引当
  B->>DB: 同じ在庫行のロック待ち
  A->>DB: 数量と履歴を更新して COMMIT
  B->>DB: ロック取得後に最新値で再判定
  alt 販売可能在庫が足りる
    B->>DB: 引当して COMMIT
  else 不足
    B->>DB: 拒否して ROLLBACK
  end
  Note over A,DB: 成功件数・拒否件数・最終数量・履歴件数を確認する
```

一部納品という状態は EX-03 であり Release 1.0 である。複数回入庫は正常系として扱い、一部納品状態は作らない。

## 7. 認証・認可テスト

BD-013 と BD-014 を継承する。期待値は [認証テストケース](authentication-test-cases.md) 1.0 を正とし、本書では重複定義しない。すべて未実施である。

| 観点 | 既存テスト ID |
|---|---|
| 未ログイン時のアクセス拒否 | BD-014-TV-011 |
| Admin・Staff の権限マトリクス | BD-014-TV-008 |
| 不正操作拒否後の DB 未変更 | BD-014-TV-008、BD-014-TV-012 |
| Idle Timeout・Absolute Timeout | BD-014-TV-021〜023 |
| 同時ログイン制限 | BD-014-TV-032、BD-014-TV-033 |
| セッション失効 | BD-014-TV-003、BD-014-TV-034 |
| CSRF | BD-014-TV-018、BD-014-TV-019 |
| パスワード管理 | BD-014-TV-024、BD-014-TV-005 |
| ログイン試行制限 | BD-014-TV-051〜057 |
| 最後の Admin の保護 | BD-014-TV-041、BD-014-TV-042 |
| 監査ログ | BD-014-TV-061〜063、ML-T25 |
| 初期 Admin・緊急復旧 CLI | BD-014-TV-045、BD-014-TV-050、BD-014-TV-080 |

BD-019 D10 により、認証・認可監査ログは MVP の検証対象。要件・スコープの改訂差分を #75/PR #82 で確認する。他の監査範囲は拡大しない。

## 8. テスト環境・テストデータ

| 環境 | 役割 |
|---|---|
| Local | 開発と結合。Docker Compose の PostgreSQL |
| CI | PostgreSQL Service Container。AWS と RDS に依存しない |
| Staging | デプロイ後の Smoke、E2E、性能、復旧 |
| Production | 学習用の疑似本番。通常の自動テストデータ登録と破壊的テストは禁止 |

- 試験 DB は Alembic で構築する。
- Fixture と Factory を使い、架空データだけを使う。
- 通常の結合テストはトランザクションで後処理する。
- 同時実行テストは独立接続を使い、テスト後にデータを初期化する。
- Playwright は Browser Context をテストごとに分離する。
- DB データはテストごと、または Worker ごとに分離する。
- 並列化する場合は、データとポートを衝突させない。
- Flaky Test は隔離し、原因を直すまで必須ゲートの成功扱いにしない。

```mermaid
flowchart LR
  local["Local<br/>Docker Compose"] --> ci["CI<br/>Service Container"]
  ci --> stg["Staging<br/>稼働時のみ"]
  stg --> prod["Production<br/>破壊的テスト禁止"]
  pr["PR"] --> ci
  merge["main"] --> ci
  deploy["Staging デプロイ後"] --> stg
  release["手動 Go/No-Go"] --> prod
```

## 9. 非機能テスト

性能指標は承認済み要件を引用する。学習用サンプルの閾値を新しい必須条件にしない。

| 項目 | 実施環境 | 実施タイミング | 合格条件 | 証跡 | 区分 |
|---|---|---|---|---|---|
| k6 Smoke と Load | Staging 実環境 | MVP初回リリース前 | 10人同時、10分間、操作間隔 1〜3秒。必須業務操作が成立し、在庫数量と履歴が崩れない。NFR-PER-001 | k6 結果、数量・履歴の確認記録 | MVP必須 |
| 画面・API 応答時間 | Staging | 詳細改善は段階的 | p95 2秒、500ms は改善目標。未達だけでは Go を止めない | 計測結果、原因、対応方針 | 改善目標 |
| 保持件数 | Staging | 詳細改善は段階的 | 10,000 SKU、100,000件は改善目標 | 計測結果 | 改善目標 |
| Stress、Spike、Soak | Staging | 段階導入 | 新しい必須条件にしない | 実施時の記録 | 段階導入 |
| エラー率 | Staging | 後半 | 記録する。新しい必須閾値は置かない | 計測結果 | 記録 |
| CPU・メモリ・DB 接続・SQL | Staging | 後半 | 記録する | メトリクス | 記録 |
| セキュリティ検査 | CI | 毎回 | 検査の実行は必須。Critical と High は原則ブロック | CI ログ | MVP必須 |
| DAST | 隔離した Staging | 段階導入 | 許可された環境だけで実施 | 検査結果 | 段階導入 |
| WCAG 2.2 AA | Staging | 画面確認時 | 設計目標。必須リリース条件にしない | 確認記録 | 設計目標 |
| PC・タブレット | Staging | E2E | 主要画面を操作できる | Playwright | MVP必須 |
| バックアップ・復旧 | Local、Staging | BD-018 の頻度 | 取得成功と復元成功を区別する | BR-T01〜T15 | MVP必須 |
| RTO・RPO・SLO | Staging、Production | 訓練と運用 | RPO 24時間は必須。RTO 4時間と SLO 99.5% は改善目標 | 訓練記録 | 区分どおり |
| 監視・障害通知 | CI、Staging | BD-019、BD-020 | CI 分は毎回。実環境分は初回構築時と重要変更時 | ML-T01〜T25 | MVP必須分 |
| バックアップ失敗、未取得、独立監視障害 | CI、Staging | 初回と重要変更 | 失敗と未実施を区別する | ML-T08、T09、T19〜T22 | MVP必須 |
| 計画停止時の通知制御 | CI、Staging | 停止手順の確認時 | 実停止時だけ対象通知を抑制する | ML-T10 | MVP必須 |
| AWS 残存コスト | AWS | 停止後 | 残存を確認する | 請求内訳 | MVP必須 |
| AWS 月額見込み | AWS | 初回リリース前、費用影響時 | 税込月額 5,000円以内の運用見込み。予備費 500円、通常計画上限 4,500円。BD-008 の試算、実績、残存料金を使う。請求参照だけでは合格にしない。4,500円超過は見直し対象とし、新しい必須 No-Go にはしない | 試算と確認記録 | MVP必須 |
| デプロイ失敗・ロールバック | Staging | Phase 5 | 直前の正常な組み合わせへ戻る | CD-T14 | MVP必須 |
| DB マイグレーション | Local、Staging | CI と Phase 5 | 失敗時は後続を止める | CD-T09、CD-T27 | 手順は MVP必須 |

A1 により、NFR-PER-001 の未実施、不合格、証跡不足では Production を Go としない。詳細な性能改善は段階的に行う。

復旧訓練は BD-018 を継承する。実施時期は、初回 AWS 構築後、本番初回リリース前、重要変更後、運用中は 3か月ごとである。保存世代保護、セッション失効、業務整合性確認、再送確認を含める。バックアップ取得成功だけでは復元成功としない。通常稼働中の RPO 24時間は BR-T13 で検証する。長期計画停止中の保全は BR-T13L とし、新規業務データが無い場合は経過時間だけで RPO 違反としない。

BD-021-D03 の重要変更は、DB 構造、認証認可、バックアップ方式、デプロイ方式、監視の主要変更である。

## 10. CI/CD との連携

BD-020 Version 1.0 を基準とする。

| 項目 | 方針 |
|---|---|
| PR 時の必須検査 | Lint、型チェック、Unit、Integration、Contract、マイグレーション検証、秘密情報検査、依存関係検査、`ci-gate` |
| Build | CI 成功後。Digest で識別。Build Once, Deploy Many |
| Staging | 稼働時に自動デプロイ。Smoke と E2E |
| Production | 手動 Go/No-Go |
| AWS 停止時 | 保留。再開時は再検証。Production は改めて手動判断 |
| 脆弱性 | Critical と High は原則ブロック。例外は期限付き承認 |
| スキップ防止 | 必須 Job の failure、cancelled、skipped、未実行は不合格 |
| 証跡 | テスト結果は GitHub Artifacts。永続記録は Shared S3 |

必須テストが失敗、未実施、キャンセルの場合、カバレッジや合格率が高くても成功扱いにしない。

BD-021-D02 により、Line Coverage の分母は Backend の業務ロジックとする。生成コード、Migration、テストコードは除外する。80% は改善目標であり、未達だけではマージを止めない。Branch Coverage も計測する。

### 10.1 Production Go/No-Go チェックリスト

スコープ 0.5-draft.3 第10.1節と CI/CD 1.1-draft を参照する。旧版の承認方針は維持する。BD-020 のデプロイ仕様は変えない。必須条件の未実施、不合格、証跡不足は Go としない。改善目標の未達だけでは No-Go としない。

| 条件 | 初回リリース | 重要変更 | 通常リリース |
|---|---|---|---|
| CI 必須検査と `ci-gate` の成功 | 必須 | 必須 | 必須 |
| MVP必須の機能・非機能の検証合格と証跡 | 必須 | 影響範囲 | 影響範囲 |
| Staging の両ALBターゲット正常（FastAPI DB接続確認込み）、Smoke と E2E 成功 | 必須 | 必須 | 必須 |
| 検証済み Frontend / Backend Digest の一致 | 必須 | 必須 | 必須 |
| 信頼できる実行元とリリース証跡、Environment利用可否・A4条件 | 必須 | 必須 | 必須 |
| 重大な未解決欠陥が無いこと | 必須 | 必須 | 必須 |
| 秘密情報検査、依存関係検査の合格 | 必須 | 必須 | 必須 |
| Critical / High は原則ブロック。例外は期限付き承認 | 必須 | 必須 | 必須 |
| NFR-PER-001 の実施と合格 | 必須 | 性能影響時 | 性能影響時 |
| バックアップ復元検証 | 必須。初回リリース前 | 重要変更後。BD-021-D03 | 対象外。定期は BD-018 |
| DB マイグレーションの準備と直前バックアップ | スキーマ変更時。BD-020 | スキーマ変更時。BD-020 | スキーマ変更時。BD-020 |
| ロールバック手順の確認 | 必須 | 必須 | 必須 |
| 監視・ログ・通知の MVP必須分 | 必須 | 監視の主要変更時 | 確認 |
| AWS 月額見込みと残存料金 | 必須。税込 5,000円以内 | 費用影響時 | 確認 |
| HTTPS、暗号化、DB 非公開、認証認可、MFA | 必須 | 該当変更時 | 確認 |
| AWS 上で動作すること。起動と停止の手順 | 必須 | 確認 | 確認 |
| AWS 停止中も CI が実行できること | 必須 | 確認 | 確認 |
| 停止前バックアップの成功確認 | 計画停止を伴う場合は必須 | 計画停止を伴う場合は必須 | 計画停止を伴う場合は必須 |
| 責任者の明示的な手動リリース判断 | 必須 | 必須 | 必須 |

```mermaid
flowchart TB
  pr["Pull Request"] --> gate{"ci-gate は成功か"}
  gate -->|"いいえ"| block["マージ不可"]
  gate -->|"はい"| merge["main へマージ"]
  merge --> build["Build と Digest"]
  build --> stg{"Staging はデプロイ可能か"}
  stg -->|"保留"| hold["保留"]
  stg -->|"可能"| e2e{"Smoke と E2E は成功か"}
  e2e -->|"いいえ"| stop["Production へ進めない"]
  e2e -->|"はい"| chk{"Go/No-Go チェックリストは充足か"}
  chk -->|"いいえ"| stop
  chk -->|"はい"| gng{"責任者の手動 Go/No-Go"}
  gng -->|"No-Go"| stop
  gng -->|"Go"| prod["Production デプロイ"]
```

## 11. 図・検証マトリクス

| テスト種別 | Local | CI | Staging | Production | タイミング | 区分 |
|---|---|---|---|---|---|---|
| Lint、型チェック | 実施 | 必須 | N/A。CI で実施済み | N/A | PR、main | 必須 |
| Unit | 実施 | 必須 | N/A | N/A | PR、main | 必須 |
| Integration | 実施 | 必須 | 重要テストを再実行 | 禁止 | PR、Staging デプロイ後 | 必須 |
| Contract | 実施 | 必須 | N/A | N/A | PR、main | 必須 |
| E2E | 任意 | 原則対象外 | 必須 | 破壊的操作は禁止 | Staging デプロイ後 | 必須 |
| 性能 | N/A | N/A | Smoke と Load | 禁止 | NFR-PER-001 は初回リリース前。詳細改善は段階的 | 10人は必須。応答時間と保持件数は改善目標 |
| セキュリティ検査 | 実施 | 必須 | DAST は段階導入 | 禁止 | PR、Staging | 検査実行は必須 |
| 復旧 | 論理復元 | N/A | 定期訓練 | 訓練は承認後 | BD-018 の頻度 | 必須 |
| 監視 | 判定ロジック | CI 分は毎回 | 実環境分 | 監視確認 | BD-020 A3 | MVP必須分 |
| カバレッジ | 計測 | 計測 | N/A | N/A | PR、main | 改善目標 |

## 12. 未決事項・変更管理

| 項目 | 扱い |
|---|---|
| NFR-REL-003 の同一条件 | BD-021-D01 で決定。要件本文は反映済み（#80）、実装・試験は未実施 |
| NFR-TBD-008 | BD-021-D02 で分母の方針を決定。要件本文は反映済み（#80）、実装・試験は未実施 |
| NFR-TBD-013 | BD-020 A5 と要件本文反映済み（#77）。実行はPhase 3 |
| NFR-SEC-010 の監査範囲 | BD-019 D10 の認証認可監査をMVP必須として本文とRTMに反映済み（#75） |
| SCOPE-TBD-007 | BD-017 の全体拒否を期待値にする。本文反映済み（#71）、試験未実施 |
| NFR-USE-002 | Chrome・Edge中心、PC・タブレット検証は決定。詳細ブラウザ・版・実機条件は NFR-TBD-012、詳細設計、責任者 |
| WCAG 2.2 AA | 画面設計 0.2 の設計目標。必須条件にしない |
| 予算方針の本文反映 | 税込 5,000円、予備費 500円、通常計画上限 4,500円は意思決定済み。コスト設計 0.4、NFR、計画書、スコープへ反映済み。BD-023で最新料金再見積もり。予備費は #73。要件本文は BD-022 |
| Issue #38 | 2026-12-30確認時点でClosed。Issue状態と文書承認は別。文書単位レビューをBD-022で行う |
| 承認記録 | D1〜D18、BD-021-D01〜D04、A1〜A5 の GitHub 承認コメントは未確認。責任者確認事項 |
| Issue #81 | 確認時点で duplicate として Closed。本作業では Issue を変更していない |

A4 により、BD-CHANGE-010 の正式参照は [#80](https://github.com/YuyaK0409/Inventory-Management--System/issues/80) である。対象は NFR-REL-003 の同一条件、NFR-TBD-008 の分母、A2 と A3 に関する文書差分である。#77 は NFR-TBD-013 と 017 であり重複しない。要件本文の反映は BD-022 で管理する。既存文書の本文は本書の更新だけでは変えない。#81 は本作業では変更していない。

ADR は、既存 ADR-001〜008 と重複しない場合だけ検討する。今回の判定補強は設計書で足りるため、新規 ADR は作らない。ADR-002 は Proposed のままとする。

## 13. 後続工程への引継事項

| 引継ぎ先 | 内容 |
|---|---|
| BD-022 | 要件との突合、未決の担当と時期、BD-CHANGE-010（#80）を含む変更管理の進捗 |
| Phase 3 | テスト基盤、CI 品質ゲート、カバレッジ計測 |
| Phase 4 | テスト実装と RTM の実行結果更新。要件 Pass は A2 で判定する |
| Phase 5 | Staging の E2E、NFR-PER-001、復旧、デプロイ検証、Go/No-Go |
| BD-023〜BD-025 | 完了条件は変えない |
| Issue #38 | Closedのまま、文書単位レビューはBD-022で行う |

## 14. 承認記録

| 項目 | 内容 |
|---|---|
| 承認者 | 未承認 |
| 承認日 | 未記入 |
| Issue #38 | 確認時点で Reopen 済み。Close は最終レビュー、Version 1.0 確定、PR マージ後 |
| GitHub 承認コメント | 確認時点で Issue #38 と PR #79 に無い。チャット承認の記録はある。無い履歴は補完しない |

本書は Draft である。テストの実装と実行は未実施である。

## BD-022 STEP 7-C

RTM 0.5 の必須テスト関連付けを採用。BD-012-TV-017、ML-T12、CD-T40/41はAWS関連の決定を検証。DB readiness、認証不要・副作用なし、Environment利用不可時の保留と迂回防止、配布失敗判定を検証する。通知MON-108は後半。

Chrome・Edge を初期の重点確認対象とし、PC・タブレットで主要操作を検証する。Safari 等の具体的な対応範囲・ブラウザ版・タブレットOS/実機条件は詳細設計で責任者が実装開始前に決定する。Playwright は Chromium から開始するが、エミュレーションを実機検証とみなさない。

全要件IDは維持。カバレッジ80%は改善目標、要件Passは必須テスト全合格と証跡。

## BD-022 STEP 8-A 参照版更新（0.5）

計画書1.2、WBS0.8、リスク登録簿0.7の個別承認に合わせて参照を更新した。本書は引き続きDraftであり、テスト方針・ゲート・実行結果の変更や承認を行わない。
