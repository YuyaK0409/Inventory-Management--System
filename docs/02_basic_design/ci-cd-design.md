# CI/CD基本設計書

- 文書ID: BD-DOC-020
- 文書名: CI/CD基本設計書
- Version: 1.7
- Status: Approved（Phase 3差分、2026-12-31 JST・責任者STEP 6全7件A、静的再検証済み。従前承認と履歴を維持。AWS実行/マージ/工程移行承認ではない）
- タスクID: BD-020 / WBS 2.20 / [Issue #37](https://github.com/YuyaK0409/Inventory-Management--System/issues/37)
- Pull Request: [#76](https://github.com/YuyaK0409/Inventory-Management--System/pull/76)
- 作成日: 2026-12-29
- 基準: [計画書](../00_project/project-plan.md) 1.3、[WBS](../00_project/wbs.md) 0.9、[リスク登録簿](../00_project/risk-register.md) 0.7、[スコープ](../01_requirements/scope.md) 0.5、[機能要件](../01_requirements/functional-requirements.md) 0.7、[非機能要件](../01_requirements/non-functional-requirements.md) 1.0、[要件レビュー](../01_requirements/requirements-review.md) 0.4、[AWSサービス選定](aws-service-selection.md) 0.6、[システム構成](system-architecture.md) 0.6、[DB設計](database-design.md) 1.2、[認証・認可](authentication-authorization-design.md) 1.4、[納品完了・超過入庫](delivery-receipt-design.md) 1.1、[監視・ログ](monitoring-logging-design.md) 1.6（以上、承認済みまたは Approved）
- 当初参照 Draft（履歴、現行承認状態は最新版一覧）: [ネットワーク](network-design.md) 0.2、[IAM・SG](iam-security-design.md) 0.3、[計算・ストレージ](compute-storage-design.md) 0.3、[コスト](aws-cost-design.md) 0.1、[環境](environment-design.md) 0.1、[在庫](inventory-design.md) 0.2、[API](api-design.md) 0.1、[OpenAPI](openapi.yaml)、[バックアップ・復旧](backup-recovery-design.md) 0.2
- ADR: [ADR-001](../adr/ADR-001-inventory-movement-history.md)、[ADR-002](../adr/ADR-002-api-idempotency.md)、[ADR-003](../adr/ADR-003-openapi-contract.md)、[ADR-004](../adr/ADR-004-postgresql-session-authentication.md)、[ADR-006](../adr/ADR-006-backup-and-restore.md) は Accepted。[ADR-005](../adr/ADR-005-over-receipt-rejection.md)、[ADR-007](../adr/ADR-007-independent-backup-monitoring.md)、[ADR-008](../adr/ADR-008-ci-cd-strategy.md) は Accepted
- Runbook: [CI/CD Runbook](ci-cd-runbook.md)
- 変更管理: 関連文書の本文更新は未実施。BD-CHANGE-009（[#77](https://github.com/YuyaK0409/Inventory-Management--System/issues/77)）で管理する。第30節。既存の OPEN は [#54](https://github.com/YuyaK0409/Inventory-Management--System/issues/54)、[#66](https://github.com/YuyaK0409/Inventory-Management--System/issues/66)、[#71](https://github.com/YuyaK0409/Inventory-Management--System/issues/71)、[#73](https://github.com/YuyaK0409/Inventory-Management--System/issues/73)、[#75](https://github.com/YuyaK0409/Inventory-Management--System/issues/75)

本書は BD-020 の CI/CD 基本設計である。Issue #37 の完了条件は、承認なしに課金リソースを起動しないことである。GitHub Actions の実装、AWS リソースの構築・起動・削除、権限変更は対象外である。

文中の区分は次のとおりとする。

- 承認済み意思決定: 責任者が BD-020 の意思決定 D1〜D18、または追加意思決定 A1〜A9 として示した事項
- 承認済み要件・設計: 既存の承認済み文書
- Draft 参照: 参照先が Draft の設計
- 提案: 承認前の詳細案
- 公式制約: 公式資料で確認した GitHub または AWS の動作
- 未決: 後続タスクまたは責任者が決める事項
- 変更管理: 既存文書の更新。本書の作成だけでは本文を変えない

## 1. 文書管理情報・変更履歴

| Version | 日付 | 変更内容 |
|---|---|---|
| 0.1 | 2026-12-29 | BD-020 の初版 Draft。意思決定 18 項目、Workflow、品質ゲート、OIDC と権限、停止中の保留と再開、マイグレーション、DevSecOps、検証計画、未決事項、変更管理候補を記載した |
| 0.2 | 2026-12-29 | 初回レビューを反映した。M-001 品質ゲート自体のスキップ防止、M-002 CI と Build の実行順序、M-003 リリース記録の真正性、M-004 AWS 停止・再開の判定条件、M-005 マイグレーション前のバックアップ、M-006 Concurrency と実処理の排他制御。m-001 必須検査と候補の区別、m-002 ECR 保護対象、m-003 後続工程への引継ぎ。追加意思決定 A1〜A9 の反映。検証ケース CD-T16〜T35 の追加 |
| 1.0 | 2026-12-29 | 最終レビュー完了（Critical 0件、Major 0件、残存 Minor 3件。初回意思決定 18 項目、追加意思決定 9 項目、前回 Major 6 件の解消を確認済み）。m-004 ECR Lifecycle Policy、m-005 Build 手動実行時の連携、m-006 Production 再開時の手動判断。BD-CHANGE-009（#77）へのリンクを追加。未決事項と検証計画は後続工程への引継事項として維持。責任者承認により Approved |
| 1.4 | 2026-12-30 | BD-022 STEP 8-G：G-10〜15、必須品質ゲート・再開条件。責任者Aにより個別承認 |
| 1.5 | 2026-12-30 | STEP 8-H 関連改訂：必須証跡の永続保存・候補ごと/影響範囲別の再検証を品質3文書1.0に整合 |

## 2. 目的・対象範囲

| 項目 | 内容 |
|---|---|
| 目的 | 変更を検証し、検証済みの成果物だけを Staging と Production へ配る流れを定める |
| 対象範囲 | ブランチ、PR、CI、ビルド、ECR、リリース記録、デプロイ、マイグレーション、ロールバック、DevSecOps、証跡、指標、費用 |
| 対象外 | Workflow の実装、AWS リソースの構築、要件本文の更新、未決事項の独断確定 |
| 後続 | BD-021 テスト方針・品質設計、BD-022 基本設計レビュー・承認、BD-023〜BD-025 AWS 先行検証、Phase 3 以降の実装と検証 |
| 承認 | 2026-12-29 にプロジェクト責任者が承認した。残存する未決事項と検証計画は後続工程へ引き継ぐ |

## 3. 関連文書・要件ID

| 要件 ID | 内容 | 適用 |
|---|---|---|
| NFR-CICD-001 | AWS 停止中も CI を実行できる | MVP必須 |
| NFR-CICD-002 | Staging は自動、Production は手動承認 | MVP必須 |
| NFR-CICD-003 | 停止中の CD は保留し、承認された起動の後に実行する | MVP必須。NFR-TBD-017は決定済み（Staging再検証後再開、Production改めて手動判断） |
| NFR-CICD-004 | 承認なしに課金リソースを起動しない | MVP必須 |
| NFR-CICD-005 | カバレッジ 80% | MVPではLine Coverage改善目標、Branchも計測。分母はNFR-TBD-008決定済み（Backend業務ロジック、生成コード・Migration・テスト除外） |
| NFR-CICD-006 | Lint、型チェック、自動テストを PR の必須確認にする | MVP必須 |
| NFR-CICD-007 | 環境の論理分離 | MVP必須 |
| NFR-CICD-008 | 初回は手動構築、その後 IaC 化 | インフラ改善 |
| NFR-SEC-007、008、009 | 秘密情報を Git に置かない、長期キーを使わない、依存関係の検査 | MVP必須。NFR-SEC-009 の合格基準は NFR-TBD-013 |
| NFR-REL-001〜003 | トランザクション、同時実行、二重反映の防止 | MVP必須 |
| NFR-REC-005 | バックアップの成功を確認してから停止する | MVP必須 |
| NFR-REC-007、008 | デプロイ失敗時の切戻し、マイグレーション失敗時の復旧手順 | MVP必須 |
| NFR-OPS-002 | ログの保存 | MVP必須 |

## 4. 承認済み意思決定

### 4.1 初回意思決定 18 項目

| ID | 承認済み事項 | 本書での反映 |
|---|---|---|
| D1 | GitHub Flow。作業ブランチと PR、Squash and Merge | 第6節 |
| D2 | `main` の保護。PR 必須、必須品質ゲート、直接 Push 禁止 | 第7節 |
| D3 | CI、Build、Staging、Production、再開、Rollback を分離。共通処理は Reusable Workflow の候補 | 第8節、第9節 |
| D4 | GitHub-hosted Runner。CI は AWS の稼働に依存しない | 第10節 |
| D5 | Unit、Integration、Contract、E2E。実 PostgreSQL の結合テスト | 第11節 |
| D6 | Backend 業務ロジックの Line Coverage 80% は改善目標。Branch Coverage も計測 | 第12節 |
| D7 | Multi-stage Build、Digest、Build Once, Deploy Many。Frontend と Backend を別イメージ | 第13節、第14節 |
| D8 | OIDC、短期認証、環境別 IAM Role、最小権限 | 第15節 |
| D9 | CI は自動。Staging は稼働中なら自動。Production は明示的な手動リリース判断 | 第16節、第17節 |
| D10 | 停止中は CI を継続し、デプロイは保留。手動起動と再検証で再開。Production は改めて手動判断。課金リソースを起動しない | 第18節 |
| D11 | 初期は Recreate Deployment。ECS 移行後に Rolling、将来 Blue/Green・Canary | 第20節 |
| D12 | Alembic を CI/CD の専用処理で実行。BD-018 を継承 | 第19節 |
| D13 | ロールバックは手動判断。アプリと DB を分離 | 第22節 |
| D14 | 基本的なセキュリティ検査を CI に組み込み、高度な検査は段階導入 | 第23節 |
| D15 | CI はキャンセル可能。同一環境のデプロイは直列化。一時障害だけ限定再試行 | 第25節 |
| D16 | GitHub、ECR、CloudWatch を使い分け、保存期間と費用方針を継承 | 第26節 |
| D17 | DORA の 5 指標。2週間ごとに見直し | 第27節 |
| D18 | 設計書、Mermaid、Runbook、ADR、変更管理 | 本書、Runbook、ADR-008、第30節 |

### 4.2 追加意思決定 9 項目

2026-12-29 に責任者が承認した追加意思決定である。実装と検証は未実施である。

| ID | 対象 | 承認済み方針 | 本書での反映 | 実装前に決める値 |
|---|---|---|---|---|
| A1 | BD-020-TBD-001 | AWS は運用者が手動起動する。Staging は条件を再検証してから再開する。Production は改めて手動リリース判断を行う。起動を本番デプロイの承認とみなさない。CI/CD は AWS を自動起動しない | 第18節 | 再開 Workflow の入力項目 |
| A2 | BD-020-TBD-002 | 永続的なリリース記録は Shared S3、証跡は GitHub Artifacts。改変防止と書き込み権限の分離。既存記録を無条件に上書きしない。秘密情報と個人情報を保存しない | 第9.8節、第15節、第26節 | バケット名、キー設計、保持期間、Bucket Policy の条文 |
| A3 | BD-020-TBD-003 | CI で実行できる監視関連テストは毎回。AWS 実環境が必要な監視テストは初回構築時と重要変更時。BD-019 の方針を継承し、BD-018 の定期復元試験と区別する | 第11.4節 | 重要変更の判定基準 |
| A4 | BD-020-TBD-004 | 6つの確認条件を責任者が確認した後に Production Deploy Role を通常運用で有効化する。構築前の設定確認と、限定的な検証時の権限有効化を区別する | 第15.4節 | 検証時に使う限定 Role の内容 |
| A5 | BD-020-TBD-005 | Critical と High は原則ブロック。例外は期限付き承認。検査の失敗と未実施は成功扱いにしない。漏えいした認証情報は無効化と再発行で対応する。基本的な依存関係検査は MVP必須 | 第23節 | 例外の記録様式 |
| A6 | BD-020-TBD-006 | 稼働中、ロールバック用、有効な保留候補のイメージを削除から保護する。直近 3世代は基本方針とし、保護対象の削除より優先しない。構築前に Preview で確認する | 第13.2節 | Lifecycle Policy の具体的な条件 |
| A7 | BD-020-TBD-007 | 専用 DB Role、SSM 経由の専用処理、検証済み Backend イメージ、重要変更直前のバックアップ。初期は運用者が手動で取得し、成功確認後に実行する。アプリ用 DB Role に DDL 権限を付けない | 第19節 | DB Role の権限、SSM Document の内容 |
| A8 | BD-020-TBD-008 | 最新の有効な候補を優先する。置き換えられた候補は通常の再開対象から外す。ロールバック対象とは区別する。実行中のデプロイを無条件に中断しない。未検証の新候補は本番へ配らない | 第18.3節 | 置き換え判定の記録方法 |
| A9 | BD-020-TBD-009 | Phase 3 で段階導入し、本番初回リリース前に生成と検証を確認する。Digest と証跡を関連付け、信頼するリポジトリと Workflow を確認する。署名の有無だけで成功と判断しない | 第24節 | 検証コマンドと信頼条件 |

## 5. CI/CD の全体構成

```mermaid
flowchart LR
  dev["開発者"] -->|"作業ブランチ"| pr["Pull Request"]
  pr --> ci["CI<br/>AWS 認証なし"]
  ci -->|"ci-gate 成功"| merge["Squash and Merge<br/>main"]
  merge --> mci["main の CI"]
  mci -->|"CI 成功確認"| build["Build<br/>Frontend / Backend"]
  build -->|"Push Role"| ecr["Shared Services<br/>ECR"]
  build --> rec["リリース記録<br/>Shared S3 に追記"]
  rec --> stg{"デプロイ前判定"}
  stg -->|"計画停止・未構築"| hold["Staging デプロイ保留"]
  stg -->|"障害・状態不明"| stop["中止"]
  stg -->|"デプロイ可能"| dstg["Staging デプロイ<br/>Staging Deploy Role"]
  ecr -->|"EC2 Role で Pull"| dstg
  dstg --> e2e{"Smoke と E2E は成功か"}
  e2e -->|"いいえ"| stop
  e2e -->|"はい"| wait["Production リリース判断待ち"]
  wait -->|"開発者の手動判断"| prod{"デプロイ前判定"}
  prod -->|"計画停止・未構築"| phold["Production デプロイ保留"]
  prod -->|"障害・状態不明"| stop
  prod -->|"デプロイ可能"| dprod["Production デプロイ<br/>Production Deploy Role"]
  ecr -->|"EC2 Role で Pull"| dprod
  hold -.->|"手動起動と再検証"| stg
  phold -.->|"手動起動・再検証・手動判断"| prod
  fut["IaC・ECS・Blue/Green"] -.-> dprod

  classDef mvp fill:#e8f5e9,stroke:#2e7d32
  classDef fut fill:#eeeeee,stroke:#757575,stroke-dasharray: 5 5
  class dev,pr,ci,merge,mci,build,ecr,rec,stg,hold,stop,dstg,e2e,wait,prod,phold,dprod mvp
  class fut fut
```

凡例: 緑は初期構成、灰の破線は将来拡張である。

- 自動実行は、`main` への Push、CI、CI 成功確認、Build、Build 成功確認、Staging デプロイ、Staging 検証、Production の手動リリースの順とする。
- CI は AWS に接続しない。
- ECR とリリース記録は Shared Services に置き、環境が停止していても利用できる前提とする。
- デプロイは、第18.2節の判定が「デプロイ可能」の場合だけ行う。

## 6. ブランチ戦略・命名規則

D1 により GitHub Flow を採用する。

| 項目 | 方針 |
|---|---|
| 既定ブランチ | `main`。常にリリース可能な状態を保つ |
| 作業ブランチ | 1 Issue につき 1 ブランチ。短命にする |
| 命名 | `<type>/<issue>-<短い説明>`。例 `docs/37-ci-cd-design`。正式な規則は Phase 3 で確定 |
| type | `feat`、`fix`、`docs`、`test`、`ci`、`chore` など |
| コミット | Conventional Commits |
| マージ | Squash and Merge を基本とする |
| マージ後 | 作業ブランチを削除する |

## 7. Pull Request・main ブランチ保護

D2 により、次を採用する。

| 設定 | 内容 |
|---|---|
| PR 必須 | `main` への直接 Push を禁止する |
| 必須 Status Check | `ci-gate` を必須にする。第11.2節 |
| 最新化 | マージ前に `main` の最新状態で CI を通す案 |
| 会話の解決 | レビュー指摘を解決してからマージする案 |
| Force Push と削除 | `main` では禁止する |
| バイパス | バイパスできる主体を Phase 3 で確認し、原則として許可しない案 |

```mermaid
flowchart TB
  start["作業ブランチで変更"] --> push["Push"]
  push --> open["Pull Request を作成"]
  open --> ci{"ci-gate は成功か"}
  ci -->|"いいえ・未報告"| fix["原因を修正して再度 Push"]
  fix --> ci
  ci -->|"はい"| review["責任者が差分をレビュー"]
  review --> ok{"指摘は解消したか"}
  ok -->|"いいえ"| fix
  ok -->|"はい"| squash["Squash and Merge"]
  squash --> main["main"]
  main --> del["作業ブランチを削除"]
```

公式制約と現状:

- Ruleset は Public リポジトリで利用できる。
- 必須 Status Check が報告されない場合、その PR はマージ条件を満たさない。
- 2026-12-29 時点で、`main` にブランチ保護は設定されていない。設定は Phase 3 で行う。
- 個人開発のため、レビューは責任者本人が行う。第三者レビューの必須化は行わない。

## 8. GitHub Actions Workflow 一覧

D3 により、責務ごとに Workflow を分ける。ファイル名は候補である。

| Workflow | 責務 |
|---|---|
| `ci.yml` | Lint、型チェック、テスト、契約、マイグレーション検証、セキュリティ検査、`ci-gate` |
| `build.yml` | CI 成功確認、イメージのビルド、スキャン、ECR 登録、リリース候補記録の作成 |
| `deploy-staging.yml` | Staging への自動デプロイと検証、Staging 検証記録の作成 |
| `deploy-production.yml` | 手動判断による Production へのデプロイ、Production 実行記録の作成 |
| `resume-deployment.yml` | 保留したデプロイの再検証と再開 |
| `rollback.yml` | 直前の正常な組み合わせへの切戻し |

共通処理は Reusable Workflow または Composite Action の候補とする。対象は、依存関係の導入、テスト実行、OIDC による Role の引き受け、前段 Workflow の検証、リリース記録の照合、デプロイ前判定、SSM によるデプロイである。

## 9. Workflow の実行条件・Job 構成・依存関係

### 9.1 ci.yml

| 項目 | 内容 |
|---|---|
| Trigger | `pull_request`、`main` への `push` |
| 対象ブランチ | すべての作業ブランチと `main` |
| Job | `lint-type-backend`、`lint-type-frontend`、`unit-backend`、`unit-frontend`、`integration`、`contract`、`migration`、`security`、`ci-gate` |
| 依存関係 | `integration` は `lint-type-backend` の後。`contract` は `unit-backend` の後。`ci-gate` は全 Job の後 |
| 実行条件 | PR と `main` への反映時に常に実行 |
| 入力 | ソースコード、Lockfile、`openapi.yaml` |
| 出力 | テスト結果、カバレッジ、スキャン結果 |
| IAM Role | なし |
| Token 権限 | `contents: read` |
| Timeout | Job ごとに 10〜20分を案とする |
| Retry | Job 全体の自動再試行はしない |
| 失敗時 | マージを止める |
| Concurrency | `ci-${{ github.ref }}`。PR では古い実行をキャンセルする |

```mermaid
flowchart TB
  start["PR または main への push"] --> lb["lint-type-backend<br/>Ruff・mypy"]
  start --> lf["lint-type-frontend<br/>ESLint・tsc"]
  start --> sec["security<br/>秘密情報・依存関係"]
  lb --> ub["unit-backend<br/>pytest"]
  lf --> uf["unit-frontend<br/>Vitest"]
  lb --> it["integration<br/>実 PostgreSQL"]
  lb --> mig["migration<br/>Alembic 新規・更新"]
  ub --> ct["contract<br/>OpenAPI・型生成・互換性"]
  lb --> gate{"ci-gate<br/>always で全結果を評価"}
  lf --> gate
  ub --> gate
  uf --> gate
  it --> gate
  mig --> gate
  ct --> gate
  sec --> gate
  gate -->|"全 Job が success"| pass["マージ可能"]
  gate -->|"failure・cancelled・skipped・未実行"| block["マージ不可"]
```

### 9.2 build.yml

| 項目 | 内容 |
|---|---|
| Trigger | 自動: `main` の CI 完了後（`workflow_run`）。手動: `workflow_dispatch` |
| 対象ブランチ | `main` |
| Job | `verify-ci`、`build-push`、`record` |
| 依存関係 | `verify-ci` → `build-push` → `record` |
| 実行条件 | 自動と手動で起動条件は異なる。どちらも第9.7節の必須確認を満たすこと。手動実行による品質ゲートの回避は禁止する |
| 入力 | 自動: 前段 CI の Workflow Run ID。手動: 対象 Commit SHA と、その SHA の CI Workflow Run ID |
| 出力 | Frontend と Backend の Digest、リリース候補記録、Attestation |
| IAM Role | Shared Services の ECR Push Role と候補記録 Role |
| Token 権限 | `contents: read`、`actions: read`、`id-token: write`、`attestations: write`、`artifact-metadata: write` |
| Timeout | 30分を案とする |
| Retry | ECR への一時的な通信失敗だけ最大 2回 |
| 失敗時 | リリース候補記録を作らず、デプロイへ進めない |
| Concurrency | `build-main`。`cancel-in-progress: false` |

### 9.3 deploy-staging.yml

| 項目 | 内容 |
|---|---|
| Trigger | `build.yml` の成功後（`workflow_run`） |
| 対象ブランチ | `main` |
| Job | `verify-build`、`precheck`、`backup-migrate`、`deploy`、`smoke`、`e2e`、`record-result` |
| 依存関係 | 上記の順 |
| 実行条件 | 第9.7節の確認と、第18.2節の判定が「デプロイ可能」であること。自動 Build と、検証済みの手動 Build のどちらも引き継げる |
| 入力 | 前段 Build の Workflow Run ID |
| 出力 | Staging 検証記録 |
| IAM Role | Staging Deploy Role と Staging 記録 Role |
| Token 権限 | `contents: read`、`actions: read`、`id-token: write` |
| Timeout | 全体で 45分を案とする |
| Retry | 第25節の分類に従う |
| 失敗時 | 配布を止め、Production へ進めない |
| Concurrency | `deploy-staging`。`cancel-in-progress: false` |

### 9.4 deploy-production.yml

| 項目 | 内容 |
|---|---|
| Trigger | `workflow_dispatch` |
| 対象ブランチ | `main` |
| Job | `verify-candidate`、`precheck`、`backup-migrate`、`deploy`、`smoke`、`record-result` |
| 依存関係 | 上記の順 |
| 実行条件 | 開発者が Release ID と理由を入力し、Staging 検証済みで、判定が「デプロイ可能」であること |
| 入力 | Release ID、リリース理由 |
| 出力 | Production 実行記録 |
| IAM Role | Production Deploy Role と Production 記録 Role |
| Token 権限 | `contents: read`、`actions: read`、`id-token: write` |
| Timeout | 全体で 45分を案とする |
| Retry | 第25節の分類に従う |
| 失敗時 | 配布を止め、ロールバック判断へ進む |
| Concurrency | `deploy-production`。`cancel-in-progress: false` |

### 9.5 resume-deployment.yml

| 項目 | 内容 |
|---|---|
| Trigger | `workflow_dispatch` |
| 対象ブランチ | `main` |
| Job | `revalidate`、Production の場合は判断記録、対象環境のデプロイ Job 群 |
| 依存関係 | `revalidate` の後。Production は判断記録の後にデプロイする |
| 実行条件 | 保留中の候補が最新の有効な候補であり、判定が「デプロイ可能」であること。Production は、配布前に Release ID、理由、実行者を記録した明示的な手動リリース判断があること |
| 入力 | 対象環境、Release ID。Production はリリース理由も含める |
| 出力 | 対象環境の実行記録 |
| IAM Role | 対象環境の Deploy Role と記録 Role |
| Token 権限 | `contents: read`、`actions: read`、`id-token: write` |
| Timeout | 45分を案とする |
| Retry | 第25節の分類に従う |
| 失敗時 | 保留状態を維持する |
| Concurrency | 対象環境のデプロイと同じグループ |

### 9.6 rollback.yml

| 項目 | 内容 |
|---|---|
| Trigger | `workflow_dispatch` |
| 対象ブランチ | `main` |
| Job | `verify-target`、`deploy`、`smoke`、`record-result` |
| 依存関係 | 上記の順 |
| 実行条件 | 開発者が対象環境、戻す Release ID、理由を入力したこと |
| 入力 | 対象環境、Release ID、理由 |
| 出力 | ロールバック記録 |
| IAM Role | 対象環境の Deploy Role と記録 Role |
| Token 権限 | `contents: read`、`actions: read`、`id-token: write` |
| Timeout | 30分を案とする |
| Retry | 第25節の分類に従う |
| 失敗時 | 配布を止め、障害対応へ進む |
| Concurrency | 対象環境のデプロイと同じグループ |

### 9.7 Workflow 間の連携と検証

後続 Workflow は、前段 Workflow について次をすべて確認する。

| 確認項目 | 内容 |
|---|---|
| 成功 | 前段 Workflow の結論が `success` であること |
| Workflow Run ID | 入力または `workflow_run` の情報から取得した Run ID が存在すること |
| リポジトリ | 前段の実行が本リポジトリのものであること |
| 実行元イベント | 自動 Build の前段 CI は `main` への `push`。自動 Staging の前段 Build は CI の `workflow_run` または検証済みの `workflow_dispatch`。手動 Build の実行元は `workflow_dispatch` |
| ブランチ | 前段の `head_branch` が `main` であること |
| SHA | 前段の `head_sha` と、後続処理が使う Commit SHA が一致すること |
| 成果物 | Release ID、Commit SHA、Digest が互いに関連付いていること |

公式制約:

- `workflow_run` で起動した Workflow の `GITHUB_SHA` は、既定ブランチの最新コミットである。前段 Workflow の `head_sha` とは限らない。
- `workflow_run` は 3段階までしか連鎖できない。

このため、後続 Workflow は `GITHUB_SHA` を配布対象の SHA として使わず、前段の `head_sha` を使う。

- PR の CI 成功だけでは Build を起動しない。
- PR で作られた成果物やキャッシュを、特権付きの Build やデプロイへ引き継がない。
- 自動 Build と手動 Build の起動条件は区別する。手動 Build でも、次を必須とする。
  - 信頼できるリポジトリと `main` ブランチ
  - 対象 Commit SHA の CI 成功
  - Workflow Run ID との照合
  - 対象 Digest と成果物の照合
  - その他の必須品質ゲートの成功
- 手動実行による品質ゲートの回避は禁止する。
- 検証済みの手動 Build は Staging へ引き継げる。Staging は、前段 Build が自動か手動かによらず、Digest、成果物、候補記録を照合する。
- 同じ Release ID の候補記録が既にある場合は、記録済みの Digest を使う。無条件に再ビルドしたり、異なる Digest へ差し替えたりしない。

### 9.8 リリース記録

A2 により、永続的なリリース記録は Shared Services の S3 で管理し、テスト結果などの証跡は GitHub Artifacts を使う。

| 項目 | 内容 |
|---|---|
| Release ID | 候補を一意に識別する ID。Commit SHA を含める案 |
| Commit SHA | ビルド元のコミット |
| Frontend Digest | Frontend イメージの Digest |
| Backend Digest | Backend イメージの Digest |
| CI Workflow Run ID | `main` の CI の Run ID |
| Build Workflow Run ID | Build の Run ID |
| Staging Workflow Run ID | Staging デプロイの Run ID |
| DB Revision | 期待する Alembic の Revision |
| 検証結果 | CI、スキャン、Smoke、E2E の結果 |
| 対象環境 | Staging または Production |
| 記録時刻 | UTC |
| リリース状態 | 第18.1節の状態 |

記録の種類と書き込み主体:

| 記録 | 作成する主体 | 他の主体 |
|---|---|---|
| リリース候補記録 | Build 処理 | Staging と Production は参照だけ |
| Staging 検証記録 | Staging 処理 | Build は作成できない。Production は参照だけ |
| Production 実行記録 | Production 処理 | Build と Staging は作成できない |
| ロールバック記録 | 対象環境のロールバック処理 | 他の処理は参照だけ |

改変防止の比較:

| 対策 | 効果 | 限界 |
|---|---|---|
| S3 Versioning | 上書きや削除の履歴が残る | 上書き自体は防げない |
| 条件付き書き込み `If-None-Match` | 同じキーの既存オブジェクトを上書きしない | 呼び出し側がヘッダーを付けない場合は防げない |
| Bucket Policy による条件付き書き込みの強制 | ヘッダーの無い書き込みを拒否できる | Policy の設計が必要 |
| キーごとの書き込み権限分離 | 他の処理の記録を作成・変更できない | Role と Policy の管理が必要 |
| 削除権限の不付与 | Workflow から記録を消せない | 管理者の操作は別に管理する |

提案する設定:

- 記録は原則として追記方式とし、記録の種類ごとに別のキーへ書く。
- 書き込みは `If-None-Match: *` で行い、Bucket Policy で条件付き書き込みを強制する案とする。
- Versioning を有効にする。Versioning だけで改変防止が完成するとは扱わない。
- 各 Role には、自分の記録のキーへの `s3:PutObject` と、必要な記録の `s3:GetObject` だけを付ける。
- Workflow の Role に `s3:DeleteObject` と `s3:DeleteObjectVersion` を付けない。
- 記録に秘密情報と個人情報を保存しない。
- バケット名、キー設計、保持期間、Bucket Policy の条文は実装前に決める。

## 10. Runner・テスト環境

D4 により GitHub-hosted Runner を使う。

| 項目 | 方針 |
|---|---|
| Runner | `ubuntu-latest` などの標準 Runner |
| CI | AWS に接続しない。PostgreSQL は Service Container で起動する |
| テストデータ | 架空データだけを使う |
| 秘密情報 | CI ではテスト専用の値を使い、実環境の秘密を渡さない |
| 版 | Python、Node.js、PostgreSQL の版は Phase 3 で固定する |

公式制約: 標準の GitHub-hosted Runner は Public リポジトリでは無料である。Larger Runner は課金対象である。

## 11. 自動テスト・品質ゲート

D5 により、Unit、Integration、Contract、E2E を採用する。

### 11.1 検査の分類

| 区分 | 内容 |
|---|---|
| MVP で必須の検査 | Lint、型チェック、Unit、Integration、Contract、マイグレーション検証、秘密情報検査、依存関係の脆弱性検査、Staging の Smoke と E2E |
| ツールの候補 | 第11.2節 |
| 合格基準 | 必須検査がすべて成功すること。脆弱性は A5 |
| 改善目標 | Line Coverage 80%、Branch Coverage の計測 |
| 将来導入 | k6、OWASP ZAP、Amazon Inspector、ECR Image Scanning など |

### 11.2 ツール

| ツール | 用途 | 位置付け |
|---|---|---|
| pytest | Backend の Unit と Integration | 計画書 1.1 では暫定。本書で採用案 |
| Vitest、React Testing Library | Frontend の Unit | 計画書 1.1 では暫定。本書で採用案 |
| Playwright | E2E | 計画書 1.1 では暫定。本書で採用案 |
| k6 | 性能テスト | MVP初回リリース前の正常負荷試験必須、改善目標・追加性能試験は後半 |
| Ruff、mypy | Backend の Lint と型チェック | 候補 |
| ESLint、TypeScript Compiler | Frontend の Lint と型チェック | 候補 |
| PostgreSQL Service Container | 実 DB での結合テスト | 候補 |
| openapi-typescript | OpenAPI からの型生成 | ADR-003 と API 設計 0.1 の方針 |
| oasdiff | 契約の破壊的変更の検出 | ADR-003 の候補 |
| OpenAPI Contract Test | 実装と契約の一致確認 | STEP 4 A：Schemathesis・oasdiff・openapi-typescript、適用範囲段階化 |
| pip-audit、npm audit、Trivy | 依存関係とイメージの検査 | 候補。検査の実行は必須 |
| Gitleaks | 秘密情報検査 | 候補。検査の実行は必須 |

### 11.3 品質ゲートと ci-gate

| ゲート | 区分 |
|---|---|
| Lint と型チェック | 必須 |
| Unit、Integration、Contract | 必須 |
| マイグレーション検証 | 必須 |
| 秘密情報検査 | 必須 |
| 依存関係の脆弱性検査 | 必須。Critical と High は原則ブロック。A5 |
| イメージの脆弱性検査 | Frontend/Backend両方のリリース候補に必須。A5と同じ基準 |
| Staging の Smoke と E2E | 必須 |
| Line Coverage 80% | 改善目標 |
| 性能テスト | MVP初回リリース前のNFR-PER-001必須（性能影響時も再検証）。追加性能試験は後半 |

STEP 8-G A：認証92件は全て必須。CIで実行可能な認証・認可、実DB結合、API契約、画面関連テストを必須のci-gateに接続し、実ALB/HTTPS/SSMはStaging公開ゲート。主要業務画面・PC/タブレット・異常系の業務E2EはStaging必須。実環境検証をMock成功で代替しない（STEP 8-E/F）。Frontend/Backend両イメージをBuild後に検査し、Critical/High原則ブロック、期限付き責任者承認例外のみ、検査失敗・未実施は不合格、Digestと結果を照合する。

`ci-gate` の設計:

- `ci-gate` は、すべての必須 Job を `needs` に指定し、`if: always()` で実行する。
- 必須 Job の結果が 1つでも `success` 以外なら、`ci-gate` を失敗させる。
- 必須 Job の `failure`、`cancelled`、`skipped`、未実行は不合格とする。
- 必須検査に `continue-on-error: true` を使わない。
- パスフィルターなどで必須 Job が実行されない構成にしない。
- `ci-gate` 自体が実行されなかった場合は、必須 Status Check が報告されないためマージできない。
- Ruleset のバイパス権限を Phase 3 で確認する。

### 11.4 テストの分類

| 時期 | テスト |
|---|---|
| PR 時 | Lint、型チェック、Unit、Integration、Contract、マイグレーション検証、セキュリティ検査、CI で実行できる監視関連テスト |
| `main` へのマージ後 | CI の再実行、ビルド、イメージスキャン |
| コンテナビルド後 | イメージの起動確認、イメージスキャン |
| Staging デプロイ後 | Smoke、Health Check、必須業務E2E、重要テスト、初回MVP必須負荷試験（性能影響時再検証） |
| Production デプロイ前 | リリース記録・両Digest照合、Go/No-Goチェックリスト全項目の該当条件・証跡確認、スキーマ変更時の直前バックアップ、責任者手動判断 |
| Production デプロイ後 | Smoke、Health Check |
| 初回環境構築時 | AWS 実環境が必要な監視テスト、復元試験、権限の確認 |
| 重要変更時 | AWS 実環境が必要な監視テスト、復元試験、ロールバック演習 |
| 定期検証時 | BD-018 の定期復元試験。監視テストとは区別する |

A3 により、監視テストの頻度は次のとおりとする。

| 監視テスト | 頻度 |
|---|---|
| CI で実行できるもの。ML-T01〜T03、T14、T15、T25 など | 毎回 |
| CI と Staging の両方で行うもののうち、判定ロジック部分 | 毎回 |
| AWS 実環境が必要なもの。ML-T05、T06、T11、T13、T19、T23、T24 など | 初回構築時と重要変更時 |

重要テスト:

| 対象 | 要件・設計 |
|---|---|
| 在庫整合性 | NFR-REL-002、在庫設計 0.2 |
| 同時実行 | NFR-REL-002 |
| 二重更新 | NFR-REL-003、ADR-002 |
| 認証・認可 | NFR-SEC-004、認証・認可 1.0 |
| 超過入庫 | ADR-005、納品完了 1.0 |
| トランザクションの Rollback | NFR-REL-001 |

詳細なテストケースと RTM は BD-021 で確定する。

## 12. カバレッジ管理

D6 により、Backend 業務ロジックの Line Coverage 80% を改善目標とする。

- Branch Coverage も計測する。
- 80% 未達だけを理由にマージを止めない。
- 計測結果は PR と `main` で記録する。
- 計測対象はNFR-TBD-008、BD-021-D02で決定済み。Backend業務ロジック、生成コード・Migration・テストコードを除外。計測設定の詳細はPhase 3。

## 13. Docker Build・ECR・Digest 管理

### 13.1 ビルドと識別

D7 により、次のとおりとする。

| 項目 | 方針 |
|---|---|
| ビルド | Multi-stage Build |
| イメージ | Frontend と Backend を別イメージにする |
| 置き場 | Shared Services の ECR。環境設計 0.1 |
| 配布 | Digest を指定して配布する |
| タグ | コミット SHA を付ける案。`latest` は使わない |
| Tag Immutability | タグの上書きを防ぐ。イメージの削除は防がない |
| 削除防止 | 第13.2節の保護対象と Lifecycle Policy で行う |

```mermaid
flowchart LR
  src["main の CI 成功コミット"] --> bf["Frontend を 1回ビルド"]
  src --> bb["Backend を 1回ビルド"]
  bf --> scan{"イメージスキャンは合格か"}
  bb --> scan
  scan -->|"いいえ"| stop["登録しない"]
  scan -->|"はい"| ecr["Shared ECR<br/>Digest で識別"]
  ecr --> rec["リリース候補記録<br/>SHA・両 Digest・DB Revision"]
  rec --> stg["Staging<br/>同じ Digest"]
  stg --> ver{"E2E 成功を記録したか"}
  ver -->|"はい"| prod["Production<br/>同じ Digest"]
  ver -->|"いいえ"| block["Production へ配らない"]
  ecr -.->|"Preview 確認後に保護対象以外を整理"| keep["保持"]
```

### 13.2 保持と保護

A6 により、次のイメージを削除対象から保護する。

| 保護対象 | 確認方法 |
|---|---|
| 現在稼働中のイメージ | 各環境の実行記録 |
| ロールバックに必要なイメージ | 各環境の直前の正常な実行記録 |
| 有効なデプロイ保留候補 | 保留状態のリリース候補記録 |

公式制約:

- Lifecycle Policy の Action は `expire`（削除）と `transition`（アーカイブ）だけである。永久保持を指定する専用 Action は無い。
- 高い優先度のルールに一致したイメージは、低い優先度のルールでは削除もアーカイブもされない。
- Policy 適用後、条件を満たしたイメージは 24時間以内に処理される。
- Tag Immutability はタグの上書きを防ぐ機能であり、イメージの削除は防がない。

保護の実現方針:

- 保護対象には保護用のタグを付ける案とする。タグの付け外しは、デプロイ、保留、ロールバックの記録と連動させる。
- 保護対象に一致する高い優先度のルールを置く。そのルール自体が、保護対象を削除もアーカイブもしない条件にする。条件の具体値は構築前に決める。
- 低い優先度のルールは、保護対象以外だけを対象にし、直近 3世代を残す基本保持とする。
- 直近 3世代の保持は、保護対象の削除より優先しない。
- Preview と実際の検証によって安全な削除対象を確認するまでは、自動削除を有効化しない。
- 具体的なタグ、優先度、`countType`、`countNumber` は Phase 5 の構築前に決め、後続工程へ引き継ぐ。

## 14. Build Once, Deploy Many

- イメージは `main` のコミットごとに 1回だけビルドする。
- Staging と Production は同じ Digest を使う。
- Frontend と Backend の Digest を 1つの組み合わせとして扱う。片方だけ差し替えない。
- ブラウザは同一オリジンの相対パス `/api/v1/*`、ALB は `/api/*` を FastAPI に振り分け、パス変換しない。必要な Next.js サーバー側通信は Docker Compose 内部ネットワークのサービス名（例 `http://backend:8000/api/v1`）を実行時設定で利用し、ALB を再経由しない。Cookie・CSRF・Origin/Referer・認証認可・no-store・Request ID の既決条件を維持し、認証情報は必要なものだけ伝達、ログに出さず、利用者別応答を共有キャッシュしない。具体的な呼出箇所・転送ヘッダー・設定名は実装前に確定（STEP 8-C A）。
- 環境ごとに再ビルドしない。

## 15. AWS OIDC・IAM Role・権限境界

D8 により、OIDC と短期認証を使う。

### 15.1 Role

既存設計の Role 名を尊重し、追加が必要な Role は提案とする。

| Role | アカウント | 信頼する実行 | 主な権限 | 位置付け |
|---|---|---|---|---|
| ECR Push Role | Shared Services | `build.yml` | 対象リポジトリへの登録 | 提案。IAM 0.3 では Deploy Role に登録権限がある |
| 候補記録 Role | Shared Services | `build.yml` | 候補記録の作成と参照 | 提案 |
| Staging Deploy Role | Staging | Staging のデプロイ、再開、ロールバック | 承認済み SSM Document による対象 EC2 への操作 | 既存設計の名称 |
| Staging 記録 Role | Shared Services | Staging のデプロイ | 候補記録と Staging 検証記録の参照、Staging 検証記録の作成 | 提案 |
| Production Deploy Role | Production | Production のデプロイ、再開、ロールバック | 同上 | 既存設計の名称 |
| Production 記録 Role | Shared Services | Production のデプロイ | 候補記録、Staging 検証記録、Production 実行記録の参照、Production 実行記録の作成 | 提案 |

```mermaid
flowchart TB
  subgraph gh["GitHub"]
    prci["PR の CI<br/>AWS 認証なし"]
    bld["build.yml<br/>main"]
    dstg["Staging のデプロイ<br/>Environment staging"]
    dprod["Production のデプロイ<br/>Environment production・main"]
  end
  oidc["GitHub OIDC Provider<br/>各アカウント"]
  subgraph shared["Shared Services"]
    push["ECR Push Role"]
    ecr["ECR"]
    crec["候補記録 Role"]
    srec["Staging 記録 Role"]
    prec["Production 記録 Role"]
    rec["リリース記録 S3"]
  end
  subgraph stg["Staging"]
    srole["Staging Deploy Role"]
    sec2["Staging EC2 Role"]
  end
  subgraph prod["Production"]
    prole["Production Deploy Role"]
    pec2["Production EC2 Role"]
  end
  bld -->|"OIDC"| oidc
  oidc --> push --> ecr
  oidc --> crec -->|"候補記録を作成"| rec
  dstg -->|"OIDC"| oidc
  oidc --> srole
  oidc --> srec -->|"Staging 検証記録を作成"| rec
  dprod -->|"OIDC"| oidc
  oidc --> prole
  oidc --> prec -->|"Production 実行記録を作成"| rec
  srole -->|"SSM Run Command"| sec2
  prole -->|"SSM Run Command"| pec2
  ecr -->|"Pull"| sec2
  ecr -->|"Pull"| pec2
  prci -.->|"接続しない"| oidc
```

### 15.2 権限の原則

- 通常の PR の CI には AWS 認証情報を付与しない。
- 信頼できない PR コードに特権を付与しない。Fork からの PR では `pull_request_target` を使わない。
- 長期の AWS アクセスキーを保存しない。NFR-SEC-008
- Staging の Role から Production を操作できない。
- Deploy Role に ECR Push 権限を付けない。
- Deploy Role に Secrets Manager の秘密取得権限を原則付けない。
- EC2 からの ECR Pull は EC2 Role が行う。
- デプロイは SSM Run Command で行い、承認済みの SSM Document と対象 EC2 に制限する。
- 任意のシェルコマンドを実行できる権限を Deploy Role に付けない。
- CI/CD に EC2、RDS などの起動・停止・作成・削除権限を原則付けない。NFR-CICD-004
- デプロイ前判定に必要な読み取り権限は、対象環境の参照だけに限る案とする。

### 15.3 OIDC の条件

| 実行 | Environment | ブランチ | Job 権限 |
|---|---|---|---|
| PR の CI | なし | 作業ブランチ | `contents: read` |
| `main` の CI | なし | `main` | `contents: read` |
| Build | なし。`main` に限定 | `main` | `contents: read`、`actions: read`、`id-token: write`、Attestation 用権限 |
| Staging | `staging` | `main` | `contents: read`、`actions: read`、`id-token: write` |
| Production | `production` | `main` | `contents: read`、`actions: read`、`id-token: write` |

- `aud` は `sts.amazonaws.com` とする。
- `sub` は immutable 形式の接頭辞と Environment で制限する。
- 2026-12-29 に GitHub API で確認した接頭辞は `repo:YuyaK0409@172795355/Inventory-Management--System@1493544680` であり、`use_immutable_subject` は true である。
- 完全な `sub` は、構築時に実際の Workflow でトークンの内容を確認してから Trust Policy に設定する。
- 2026-12-29 時点でリポジトリは Public で Environment を利用できる。Environment 利用不可時は影響するデプロイを保留し、代替方式を設計・使用しない（BD-022 STEP 7-B A）。利用可能に戻った後、環境・Role・main・検証済み Digest を再確認し、Staging は再検証後に再開、Production は改めて手動判断し A4 の6条件を維持する。
- Shared Services の Role を Staging と Production の Environment から引き受ける場合の `sub` は、構築時に確認する。

### 15.4 手動実行と承認

- `workflow_dispatch` は手動実行であり、第三者による承認ゲートではない。
- 本プロジェクトは個人学習であり、Production は開発者本人の明示的な手動リリース判断で行う。D9
- Required reviewers は Public リポジトリで利用できるが、今回は正式な独立承認を実装しない。

A4 により、Production Deploy Role は、次を責任者が確認した後に通常運用で有効化する。

1. IAM Trust Policy
2. 最小権限
3. 手動リリース手順
4. 不正な実行元の拒否
5. 未検証 Digest の拒否
6. Staging Role から Production を操作できないこと

構築前の設定確認と、承認済みの限定的な検証時の権限有効化は区別する。検証のために通常運用の権限を無条件に開放しない。

## 16. Staging の自動デプロイ

D9 により、Staging がデプロイ可能な場合に自動デプロイする。

```mermaid
sequenceDiagram
  participant C as main の CI
  participant B as build.yml
  participant R as リリース記録 S3
  participant S as deploy-staging.yml
  participant O as 運用者
  participant A as Staging AWS
  participant E as Staging EC2
  C->>B: CI 成功を通知
  B->>C: Run ID・リポジトリ・イベント・main・head_sha を確認
  B->>R: 候補記録が無ければビルドして追記
  B->>S: Build 成功を通知
  S->>B: Build の成功と head_sha を確認
  S->>R: 候補記録と Digest を照合
  S->>A: OIDC で Staging Deploy Role を取得
  S->>A: デプロイ前判定
  alt 保留
    S->>R: Staging デプロイ保留を記録
  else 中止
    S->>R: 中止理由を記録
  else デプロイ可能
    S->>E: 排他を取得
    O->>A: 重要変更直前のバックアップを取得
    S->>A: バックアップ成功を確認
    S->>E: SSM でマイグレーションを実行
    S->>E: SSM で Digest を指定して配布
    E->>A: ECR から Pull
    S->>E: Smoke と Health Check
    S->>E: E2E
    S->>R: Staging 検証記録を追記
  end
```

- 判定が保留なら、保留として記録し、成功扱いにしない。
- E2E が失敗したら Production へ進めない。

## 17. Production の手動リリース

D9 により、Production は開発者による明示的な手動リリース判断を必要とする。

```mermaid
sequenceDiagram
  participant D as 開発者
  participant P as deploy-production.yml
  participant R as リリース記録 S3
  participant A as Production AWS
  participant E as Production EC2
  D->>P: Release ID と理由を入力
  P->>R: 候補記録と Staging 検証記録を参照
  P->>P: 実行元・検証結果・両 Digest の一致を確認
  alt 未検証・不一致・置き換え済み
    P-->>D: 拒否して終了
  else 検証済み
    P->>A: OIDC で Production Deploy Role を取得
    P->>A: デプロイ前判定
    alt 保留
      P->>R: Production デプロイ保留を記録
    else 中止
      P->>R: 中止理由を記録
    else デプロイ可能
      P->>E: 排他を取得
      D->>A: 重要変更直前のバックアップを取得
      P->>A: バックアップ成功を確認
      P->>E: SSM でマイグレーションを実行
      P->>E: SSM で Digest を指定して配布
      P->>E: Smoke と Health Check
      P->>R: Production 実行記録を追記
    end
  end
```

- 記録の存在だけでは配布しない。信頼できる実行元、Staging の検証結果、Frontend と Backend の Digest の一致を確認するまで配布しない。
- Production配布前は[テスト方針書](test-strategy.md) 第10.1節のGo/No-Go全該当条件を満たすこと。初回MVP負荷試験（10人/10分/1〜3秒、予期しない5xx 0件、在庫不整合0件）、認証・画面品質、復元、両イメージ検査、セキュリティ、予算、AWS構成・運用の必須条件と証跡を確認する。未実施・不合格・証跡不足はNo-Go。改善目標のみの未達は別。A4の6条件・Environment利用不能時保留・手動判断を維持する。

- 判定が保留なら、保留として記録する。

## 18. AWS 停止中の保留・再開

D10 と A1 により、停止中も CI は継続し、デプロイは保留する。CI の成功と CD の成功は区別する。

### 18.1 状態

| 状態 | 意味 |
|---|---|
| CI 成功 | `main` のコミットが `ci-gate` を通った |
| Build 待ち | ビルドがまだ終わっていない |
| リリース候補作成済み | Digest と候補記録ができた |
| Staging デプロイ保留 | 計画停止中、または必要なリソースが未構築 |
| Staging 検証済み | Staging の Smoke と E2E が成功した |
| Production リリース判断待ち | 開発者の判断を待つ |
| Production デプロイ保留 | 計画停止中、または必要なリソースが未構築 |
| Production 再検証 | 手動起動後に、デプロイ条件とリリース候補を再確認している |
| デプロイ成功 | 対象環境で Smoke が成功した |
| デプロイ失敗 | 配布または検証に失敗した |
| デプロイ中止 | 障害または状態不明で配布しなかった |
| ロールバック済み | 直前の正常な組み合わせへ戻した |
| 新しい候補による置き換え | より新しい候補が作られた |

```mermaid
stateDiagram-v2
  [*] --> CI成功
  CI成功 --> Build待ち
  Build待ち --> リリース候補作成済み
  リリース候補作成済み --> Stagingデプロイ保留: 計画停止・未構築
  リリース候補作成済み --> デプロイ中止: 障害・状態不明
  リリース候補作成済み --> Staging検証中: デプロイ可能
  Stagingデプロイ保留 --> Staging検証中: 手動起動と再検証
  Staging検証中 --> Staging検証済み: Smoke と E2E 成功
  Staging検証中 --> デプロイ失敗
  Staging検証済み --> Productionリリース判断待ち
  Productionリリース判断待ち --> Productionデプロイ保留: 判断後に計画停止・未構築
  Productionリリース判断待ち --> デプロイ中止: 障害・状態不明
  Productionリリース判断待ち --> Productionデプロイ中: 判断後にデプロイ可能
  Productionデプロイ保留 --> Production再検証: 手動起動
  Production再検証 --> Productionリリース判断待ち: 再検証成功
  Production再検証 --> デプロイ中止: 障害・状態不明
  Productionデプロイ中 --> デプロイ成功
  Productionデプロイ中 --> デプロイ失敗
  デプロイ失敗 --> ロールバック済み: 手動判断
  リリース候補作成済み --> 置き換え: 新しい候補
  Stagingデプロイ保留 --> 置き換え: 新しい候補
  Productionリリース判断待ち --> 置き換え: 新しい候補
  Productionデプロイ保留 --> 置き換え: 新しい候補
```

### 18.2 デプロイ前判定

| 確認項目 | 内容 |
|---|---|
| 計画停止情報 | 監視・ログ設計 1.0 の記録状態 |
| EC2 | 稼働状態 |
| RDS | 稼働状態と接続性 |
| SSM | SSM Agent との通信 |
| ALB | ALB と必要な設定の存在 |
| ネットワーク | 必要な通信経路 |
| ECR | 対象 Digest の存在 |
| Secrets Manager | 利用条件 |
| DB | Revision と互換性 |
| リリース | 対象候補が有効であること |
| Staging | Production の場合は検証結果 |
| バックアップ | 重要変更の場合は取得状況 |

| 判定 | 条件 | 扱い |
|---|---|---|
| デプロイ可能 | すべての確認項目を満たす | デプロイする |
| 計画停止中による保留 | 記録状態が計画停止で、実状態も停止している | 保留として記録する |
| 必要なリソース未構築による保留 | ALB など必要なリソースが無い | 保留として記録する |
| 稼働予定中の障害 | 稼働予定なのに EC2、RDS、SSM などが異常 | 中止し、障害として扱う |
| 状態不明による中止 | 状態を取得できない、記録と実状態が一致しない | 安全側に倒して中止する |

- 旧アプリの障害復旧を目的とするデプロイやロールバックでは、旧アプリの Health Check 成功を必須にしない。
- CI/CD は、AWS を無断で起動したり構築したりしない。
- Workflow の中で、停止中の AWS が起動するのを無期限に待たない。
- Shared Services の ECR が利用できる場合は、環境が停止中でもビルドと登録を行う。

### 18.3 保留と再開の規則

A1 と A8 により、次のとおりとする。

- AWS は運用者が手動で起動する。
- Staging は、第18.2節の条件を再検証してから再開する。
- Production の再開は、次の順とする。
  1. AWS 環境の手動起動
  2. デプロイ条件とリリース候補の再検証
  3. 運用者による明示的なリリース判断
  4. Production への配布
  5. Health Check と Smoke Test
  6. 実行結果の記録
- 環境の起動そのものを、本番デプロイの承認とみなさない。
- 再開 Workflow の実行を明示的な手動リリース判断とする場合は、配布前に Release ID、理由、実行者、実行元 Workflow を記録する。
- 最新の有効なリリース候補を優先する。
- 置き換えられた候補は、通常の再開対象から除外する。
- ロールバック対象は、置き換えられた候補とは区別して扱う。
- 実行中のデプロイを、新しい候補の到着だけで中断しない。
- 新しい候補が Staging で未検証の場合は、Production へ配布しない。
- 保留中の Digest は、再開まで ECR から削除されないようにする。第13.2節

## 19. DB マイグレーション

D12 と A7 により、Alembic を CI/CD の専用処理として実行する。

```mermaid
flowchart TB
  ci["CI<br/>新規 DB への適用と既存 DB からの更新を検証"] --> lock{"1. 環境単位の排他を取得できたか"}
  lock -->|"いいえ"| abort["中止"]
  lock -->|"はい"| cur["2. 変更前の DB Revision を確認"]
  cur --> chg{"スキーマ変更があるか"}
  chg -->|"いいえ"| app0["10. 検証済みイメージでデプロイ"]
  chg -->|"はい"| maint["3. メンテナンス状態へ移行"]
  maint --> rej["4. 新規更新を拒否"]
  rej --> drain["5. 実行中の更新処理の完了を確認"]
  drain --> bakq["6. 今回の重要変更直前のバックアップ取得を待つ<br/>運用者が手動で取得"]
  bakq --> bak{"7. バックアップ成功を確認できたか"}
  bak -->|"いいえ"| stop1["中止しメンテナンスを維持"]
  bak -->|"はい"| mig["8. 専用 DB Role と検証済みイメージで<br/>SSM 経由のマイグレーション"]
  mig --> ok{"成功したか"}
  ok -->|"いいえ"| stop2["後続処理を中止<br/>BD-018 の復旧手順"]
  ok -->|"はい"| rev{"9. 期待する DB Revision か"}
  rev -->|"いいえ"| stop2
  rev -->|"はい"| app0
  app0 --> smoke{"11. Health Check と Smoke は成功か"}
  smoke -->|"いいえ"| rb["ロールバック判断"]
  smoke -->|"はい"| open["12. メンテナンス状態の解除を判断"]
```

| 項目 | 方針 |
|---|---|
| CI 検証 | 新規 DB への適用と、既存 DB からの更新を検証する。DB 設計 1.0 |
| 排他 | 環境単位で同時実行を防ぐ。DB 側にも専用の排他を設ける。第25節 |
| 実行方法 | SSM 経由で、デプロイ前に専用処理として 1回だけ実行する |
| DB Role | マイグレーション専用の DB Role を使う。通常のアプリ用 DB Role に DDL 権限を付けない |
| 起動時実行 | FastAPI の起動処理で各コンテナが実行する方式は採らない |
| バックアップ | 重要な DB 変更の直前に取得し、成功を確認してから実行する。古い定期バックアップの成功だけでは進めない |
| バックアップの取得 | 初期は運用者が手動で管理する。後続工程で自動化を検討する |
| 書き込み停止 | メンテナンス状態で新規書き込みを拒否し、実行中の更新完了を確認する。BD-018 |
| イメージ | 検証済みの Backend イメージを使う |
| Revision | 適用後に期待する DB Revision を確認する |
| 互換性 | アプリと DB Revision の互換性を確認する |
| 失敗時 | 後続処理を中止し、メンテナンス状態を維持して BD-018 の復旧手順に従う |
| 将来 | Expand and Contract を将来方針とする |

- 初期の手動バックアップを、Workflow の中で無期限に待たない。バックアップが未取得なら、メンテナンス状態を維持したまま処理を中断し、記録を残す。
- バックアップ取得後または中断後に再開する場合は、対象環境・Release ID・検証済み両Digest・DB Revision・業務更新停止とdrain・今回変更直前の成功バックアップ（世代ID/取得時点/結果、必要なVersion ID）・SSM Command IDと実処理終了・環境/DB排他を全て再確認する。不明・不一致なら保留し自動再実行しない。Productionは再度手動判断。
- スキーマ変更が無い場合は、変更前の DB Revision が期待値と一致することを確認し、バックアップとマイグレーションを省略してデプロイする案とする。
- Staging では E2E まで実施し、成功した候補だけを Production の対象とする。

## 20. デプロイ戦略

D11 により、初期の EC2 では Recreate Deployment を採用する。

| 段階 | 戦略 |
|---|---|
| 初期 EC2 | Recreate。旧コンテナを止めて新しい Digest で起動する |
| ECS 移行後 | Rolling Deployment を検討 |
| 将来 | Blue/Green、Canary を学習 |

Recreate では切り替え時に短い停止が発生する。メンテナンス状態と組み合わせる。

## 21. Smoke Test・Health Check

| 確認 | 内容 |
|---|---|
| Health Check | ALB のターゲットヘルスと、アプリのヘルスエンドポイント |
| Smoke Test | ログイン、主要画面、主要 API の読み取り |
| 実行時期 | Staging と Production のデプロイ後、ロールバック後 |

- Next.js GET /health（3000）、FastAPI GET /api/v1/health（8000）、HTTP 200 のみ成功、間隔60秒、タイムアウト5秒、3回連続失敗で異常、異常から2回連続成功で正常復帰（BD-005-TBD-003 / BD-022 STEP 7-B A）。
- FastAPI の GET /api/v1/health は OpenAPI 0.2.2 に反映。Next.js の /health は画面側。両ターゲットの正常を確認し、FastAPI はDB接続確認込み。Health Check は Smoke Test の代替ではない。
- Smoke Test では業務データを変更しない。
- 旧アプリの障害復旧では、旧アプリの Health Check 成功を前提にしない。

## 22. ロールバック・DB 復旧

D13 により、ロールバックは開発者の手動判断で行う。

```mermaid
flowchart TB
  fail["デプロイまたは検証に失敗"] --> stop["対象環境への配布を止める"]
  stop --> maint["メンテナンス状態を維持"]
  maint --> judge{"開発者が判断"}
  judge -->|"再デプロイ"| retry["原因修正後に再実行"]
  judge -->|"アプリのロールバック"| compat{"戻す版は現在の DB と互換か"}
  compat -->|"はい"| back["直前の正常な Digest の組み合わせを配布"]
  compat -->|"いいえ"| dbj{"DB 復旧が必要か"}
  judge -->|"DB 復旧"| dbj
  dbj -->|"はい"| restore["BD-018 に従い復元<br/>Alembic downgrade は無条件に行わない"]
  dbj -->|"いいえ"| hold["メンテナンスを維持して調査"]
  back --> smoke{"Smoke は成功か"}
  restore --> smoke
  smoke -->|"はい"| open["メンテナンス解除と記録"]
  smoke -->|"いいえ"| hold
```

- アプリのロールバックでは、Alembic downgrade や DB データの復元を無条件に実行しない。
- 非互換の DB に旧アプリを配布しない。
- DB 復旧が必要な場合は BD-018 の復旧手順に従う。
- ロールバックに使う Digest は、ECR に保持されていることを事前に確認する。
- ロールバック対象は、置き換えられた候補とは区別する。

## 23. DevSecOps・セキュリティスキャン

D14 と A5 により、基本的な検査を CI に組み込む。

| 検査 | 分類 | 備考 |
|---|---|---|
| Secret Scanning | 必須 | Public リポジトリでは自動で有効 |
| Gitleaks などの秘密情報検査 | 必須 | CI で履歴と差分を検査 |
| pip-audit、npm audit | 必須 | 依存関係。ツールは候補 |
| Trivy による依存関係検査 | 必須の候補 | |
| イメージ検査（Trivy等、Phase 3でツール確定） | 必須 | ビルド後 |
| CodeQL | 改善 | Public リポジトリで利用可能 |
| Dependabot | 改善 | 依存関係の更新提案 |
| Dependency Review | 改善 | PR での依存関係の確認 |
| ECR Image Scanning | 後半 | 費用を確認して判断 |
| OWASP ZAP | 後半 | Staging での動的検査 |
| Amazon Inspector | 将来 | 費用を確認して判断 |
| SBOM | Phase 3 で段階導入 | 第24節 |
| GitHub Artifact Attestation | Phase 3 で段階導入 | 第24節 |

合格基準:

- Critical と High の脆弱性は原則ブロックする。
- 例外は、理由、影響範囲、代替対策、期限、再評価日を記録し、責任者が期限付きで承認する。
- 期限を過ぎた例外は無効とし、再びブロックする。
- 検査自体の失敗や未実施は成功扱いにしない。
- 漏えいした認証情報は例外承認の対象にせず、無効化と再発行で対応する。
- 要件本文の NFR-TBD-013 へ反映・個別承認済み。実装・例外様式は#77/Phase 3で確認する。

その他:

- 外部 Action は完全な Commit SHA で固定する。
- 依存関係は Lockfile で管理する。
- Public リポジトリに秘密情報、実在の個人情報、顧客情報を置かない。NFR-SEC-007

## 24. SBOM・Provenance・Artifact Attestation

A9 により、Phase 3 で段階的に導入する。

| 項目 | 内容 |
|---|---|
| SBOM | イメージごとの部品表を生成し、Digest と関連付けて保存する |
| Provenance | どのコミットと Workflow でビルドしたかを記録する |
| Artifact Attestation | GitHub の Attestation を生成し、デプロイ前に検証する |

検証の条件:

- イメージの Digest と証跡が関連付いていること。
- 信頼するリポジトリと Workflow から発行されたこと。
- 署名が存在するだけで検証成功と判断しない。
- 本番初回リリース前に、生成と検証を確認する。

公式制約: Artifact Attestation は、Free プランでは Public リポジトリに限り利用できる。生成には `id-token: write`、`attestations: write`、`artifact-metadata: write` が必要である。

## 25. Concurrency・Timeout・Retry・排他制御

D15 と M-006 により、次のとおりとする。

### 25.1 GitHub Actions の Concurrency

| 対象 | 方針 |
|---|---|
| PR の CI | 同じ PR の古い実行をキャンセルできる |
| デプロイ | 同一環境のデプロイ、再開、ロールバックを同じ Concurrency Group で直列化する |
| Production | 実行中の Production デプロイを中断しない |
| 待機中の実行 | 既定では新しい実行に置き換えられてキャンセルされる。置き換えとキャンセルを記録する |
| Staging と Production | Staging の古い候補と、Production の承認済み操作を同じ扱いにしない |
| 操作の記録 | 重要な操作の受付、取消、実行状態を記録する |

### 25.2 実処理の排他制御

- GitHub Actions の Concurrency だけに頼らず、EC2 側のデプロイ処理にも排他制御を設ける。
- DB マイグレーションにも専用の排他制御を設ける。
- GitHub Actions が Timeout またはキャンセルされても、SSM 側の処理が終了したとは限らない。
- 実行結果が不明な場合は、SSM の Command ID と実際の状態を確認するまで、次の更新処理を開始しない。
- 排他制御の実装方式は実装前に決める。

### 25.3 Timeout と Retry

| 項目 | 方針 |
|---|---|
| Timeout | Job ごとに設定し、無期限に実行しない |

| 障害の分類 | 例 | 扱い |
|---|---|---|
| 再試行可能な一時障害 | 状態確認や結果取得の一時的な通信失敗 | 最大 2回まで再試行する案 |
| 再試行禁止の障害 | テスト失敗、Digest 不一致、マイグレーション失敗、権限エラー | 再試行せず中止する |
| 結果不明の障害 | SSM の Timeout、Workflow のキャンセル | 状態を確認するまで次の更新を始めない |

## 26. ログ・テスト結果・成果物管理

D16 と A2 により、GitHub、ECR、CloudWatch、Shared S3 を使い分ける。

| 対象 | 保存先 | 保存期間 |
|---|---|---|
| Workflow のログ | GitHub Actions | GitHub の既定 |
| テスト結果、カバレッジ、Playwright の証跡 | GitHub Artifacts | 原則14日（STEP 4 A、実設定未完） |
| リリース記録・必須テスト合格の根拠・受入/復元記録 | Shared Services の S3 | 実装/構築前に責任者が期間・費用・設定を決める |
| イメージ | ECR | 保護対象と直近 3世代 |
| アプリとデプロイのログ | CloudWatch Logs | 14日 |
| 認証・認可監査ログ | PostgreSQL | 90日 |

- 証跡と記録に秘密情報と個人情報を含めない。
- Artifacts の保存は、プランの無料枠と保存期間を確認して決める。

STEP 8-H A：品質3文書1.0の証跡管理に従い、短期Artifactの期限切れ前に必須合格の根拠（子ID/条件/実結果/Run ID/Commit SHA/Release ID/該当Digest等）を永続記録する。期限切れリンクや証跡不足をGoにしない。記録主体分離・追記/改変防止・秘密非出力を維持。候補ごと必須のCIとStaging Smoke/E2Eは省略せず、他の証跡再利用は関連仕様・成果物・構成・条件不変かつ有効な場合のみ。影響不明なら再検証。

## 27. DORA 指標・継続的改善

D17 により、DORA の 5 指標を使い、2週間ごとに計画と実績を見直す。

| 指標 | 定義 | 測定方法 | 記録先 | 頻度 |
|---|---|---|---|---|
| Deployment Frequency | Production へのデプロイ回数 | Production 実行記録を数える | リリース記録、GitHub Projects | 2週間 |
| Change Lead Time | コミットから Production 反映までの時間 | コミット時刻とデプロイ時刻の差 | リリース記録 | 2週間 |
| Change Fail Rate | 失敗につながったデプロイの割合 | ロールバックや修正デプロイを伴った件数 ÷ 全件数 | リリース記録、障害記録 | 2週間 |
| Failed Deployment Recovery Time | 失敗したデプロイから復旧までの時間 | 失敗時刻と復旧時刻の差 | 障害記録 | 2週間 |
| Deployment Rework Rate | 障害対応のための計画外デプロイの割合 | 計画外デプロイ件数 ÷ 全件数 | リリース記録 | 2週間 |

- 学習時のみ稼働するため、デプロイ件数は少なくなる。
- データが不足する場合は、測定不能または参考値として記録する。
- 実績を推定で埋めない。

## 28. CI/CD の費用管理

既存の方針を維持する。

- AWS 税込月額 5,000円以内、予備費 500円、通常計画上限 4,500円
- 予算通知 50%、80%、100%
- 必要な環境だけを稼働し、起動は学習者の手動操作とする

| 項目 | 費用の扱い |
|---|---|
| GitHub Actions | 標準 Runner は Public リポジトリでは無料 |
| Artifacts の保存 | プランの無料枠を超えると課金対象になり得る |
| ECR | 保存 0.10 USD/GB-月。コスト設計 0.1 |
| リリース記録用 S3 | 保存、リクエスト、Versioning による旧バージョン |
| ECR Image Scanning、Inspector | 導入前に費用を確認 |
| デプロイ時の NAT Gateway 通信 | ECR Pull とログ送信 |

- CI/CD は課金リソースを起動しない。
- 停止中も ECR と記録の保存費用は残る。
- 未計上費用があるため、予算内とは断定しない。

## 29. CI/CD 自体のテスト・検証計画

すべて未実施である。実施工程は WBS 0.5 に合わせ、CI と自動テスト基盤は Phase 3、デプロイと切戻しは Phase 5 とする。

| ID | 検証対象 | 期待結果 | 実施工程 | 要件 ID |
|---|---|---|---|---|
| CD-T01 | 必須テスト失敗時のマージ | `main` へマージできない | Phase 3 | NFR-CICD-006 |
| CD-T02 | AWS 停止中の CI | CI が実行され成功する | Phase 3 | NFR-CICD-001 |
| CD-T03 | AWS 停止中の CD | 起動操作を行わない | Phase 5 | NFR-CICD-003、004 |
| CD-T04 | 停止中の CD の結果 | デプロイ成功扱いにならず保留になる | Phase 5 | NFR-CICD-003 |
| CD-T05 | Staging E2E 失敗 | Production へ進めない | Phase 5 | NFR-CICD-002 |
| CD-T06 | 未検証 Digest の本番デプロイ | 拒否される | Phase 5 | NFR-CICD-002 |
| CD-T07 | Staging Role による Production 操作 | 拒否される | Phase 5 | NFR-SEC-005、NFR-CICD-007 |
| CD-T08 | 同一環境への同時デプロイ | 直列化される | Phase 5 | NFR-CICD-002 |
| CD-T09 | マイグレーション失敗 | 後続処理が中止される | Phase 5 | NFR-REC-008 |
| CD-T10 | 非互換 DB への旧アプリ配布 | 配布されない | Phase 5 | NFR-REC-007 |
| CD-T11 | セキュリティ検査の失敗 | 品質ゲートが動作する | Phase 3 | NFR-SEC-007、009 |
| CD-T12 | 必須 Job の未実行 | 成功扱いにならない | Phase 3 | NFR-CICD-006 |
| CD-T13 | スキャン自体の失敗・未実施（依存関係/両イメージ） | 成功扱いにせず候補を配布しない | Phase 3 | NFR-SEC-009 |
| CD-T14 | ロールバック | 直前の正常な組み合わせへ戻る | Phase 5 | NFR-REC-007 |
| CD-T15 | 再開時の再検証 | 対象環境、Release ID、両Digest、検証結果、Revision、drain、直前バックアップ、SSM終了と排他を該当時再確認。不明なら保留 | Phase 5 | NFR-CICD-003 |
| CD-T16 | 必須 Job の Skipped と Cancelled | `ci-gate` が失敗する | Phase 3 | NFR-CICD-006 |
| CD-T17 | `ci-gate` 自体の未実行 | マージできない | Phase 3 | NFR-CICD-006 |
| CD-T18 | CI 完了前の Build 要求 | Build が実行されない | Phase 3 | NFR-CICD-006 |
| CD-T19 | 異なる Commit SHA の CI 成功記録 | Build が拒否される | Phase 3 | NFR-CICD-002 |
| CD-T20 | 信頼できない Workflow からの成果物受け渡し | 引き継がれない | Phase 3 | NFR-SEC-005 |
| CD-T21 | Frontend と Backend の Digest の不一致 | 配布が拒否される | Phase 5 | NFR-CICD-002 |
| CD-T22 | リリース記録の不正な書き換え | 拒否される | Phase 5 | NFR-SEC-005 |
| CD-T23 | 必要な AWS リソースの一部が未構築 | 保留になる | Phase 5 | NFR-CICD-003 |
| CD-T24 | 計画停止情報と実リソースの不一致 | 中止される | Phase 5 | NFR-OPS-001 |
| CD-T25 | 古い保留候補の再開要求 | 再開対象にならない | Phase 5 | NFR-CICD-003 |
| CD-T26 | 直前バックアップが確認できない | マイグレーションへ進まない | Phase 5 | NFR-REC-005、008 |
| CD-T27 | DB Revision の不一致 | 後続処理が中止される | Phase 5 | NFR-REC-008 |
| CD-T28 | SSM 側の処理結果が不明 | 次の更新処理が始まらない | Phase 5 | NFR-CICD-002 |
| CD-T29 | デプロイ中の別デプロイ要求 | 実行中の処理が中断されない | Phase 5 | NFR-CICD-002 |
| CD-T30 | 保護対象 ECR イメージ | Preview と検証の前は自動削除を有効化しない。有効化後も保護対象は削除されない | Phase 5 | NFR-REC-007 |
| CD-T31 | Critical または High の脆弱性（依存関係/両イメージ） | 原則ブロック、例外は期限付き承認とDigestの照合 | Phase 3 | NFR-SEC-009 |
| CD-T32 | 期限切れの脆弱性例外 | 再びブロックされる | Phase 3 | NFR-SEC-009 |
| CD-T33 | 本番リリース前の Attestation 検証失敗 | 配布が拒否される | Phase 5、本番初回リリース前 | NFR-SEC-005 |
| CD-T34 | Production Deploy Role の有効化条件 | 6条件の確認前は通常運用で使えない | Phase 5 | NFR-SEC-005 |
| CD-T35 | 監視テストの頻度 | CI 分は毎回、実環境分は初回構築時と重要変更時に実行される | Phase 3、Phase 5 | NFR-OPS-002、011 |
| CD-T36 | 手動 Build で対象 SHA の CI が未成功 | Build が拒否される | Phase 3 | NFR-CICD-006 |
| CD-T37 | 手動 Build による品質ゲート回避 | 拒否される | Phase 3 | NFR-CICD-006 |
| CD-T38 | 検証済み手動 Build の Staging 引き継ぎ | Digest と成果物の照合後に Staging へ進める | Phase 5 | NFR-CICD-002 |
| CD-T39 | Production 再開で再検証前または判断前の配布 | 配布されない | Phase 5 | NFR-CICD-002、003 |
| CD-T40 | Environment 利用不可のデプロイ | 保留。mainのみのsub、他Role・長期キーで迂回せず、成功扱いしない。利用再開後は再検証、Productionは再判断 | Phase 3、Phase 5 | NFR-SEC-005、NFR-CICD-003 |
| CD-T41 | ヘルスチェック失敗時のデプロイ | Next.js /health と FastAPI /api/v1/health が200かつターゲット正常でなければ配布成功扱いしない。DB障害も検出しSmoke Testを別途実施 | Phase 5 | NFR-CICD-002、NFR-AVL-001 |

## 30. リスク・未決事項・変更管理

### 30.1 リスク

既存リスク ID を維持する。

| 関連 | 内容 |
|---|---|
| R-002 | CI/CD 関連の保存費用と停止中の残存費用 |
| R-003 | AI 生成の Workflow の品質不足 |
| R-006 | OIDC 条件の不備、権限の過剰付与、秘密情報の露出、記録の改変 |
| R-008 | GitHub と AWS の仕様変更 |
| R-012 | マイグレーション前のバックアップ不足 |
| R-014 | 関連文書への反映遅れ |

### 30.2 既存 TBD

| ID | 内容 | 判定 | 決定予定 |
|---|---|---|---|
| NFR-TBD-008 | カバレッジ 80% の分母 | 決定済みBD-021-D02、NFR1.0反映 | Phase 3実計測 |
| NFR-TBD-013 | 脆弱性検査の合格基準 | A5で決定・NFR1.0反映済み | Phase 3実装・検証 |
| NFR-TBD-017 | 保留した CD の再承認 | A1で決定・NFR1.0反映済み | Phase 3/5実装・検証 |
| BD-005-TBD-003 | ヘルスチェック設定 | 決定済み BD-022 STEP 7-B A | Phase 5 実設定・試験 |
| BD-006-TBD-009 | GitHub 契約プランと Production の承認方式 | 方針決定済み A4/STEP 7-B：Environment利用不可なら保留 | Phase 3/5で実設定確認 |
| BD-009-TBD-004 | ACM の証明書検証方法 | 決定済み STEP 8-C A | 実設定は外部公開前 |
| BD-009-TBD-007 | GitHub 契約プランと承認機能 | 方針決定済み、利用可否は実設定確認 | Phase 3/5、利用不可なら保留 |
| BD-009-TBD-009 | 保留した CD の再承認 | NFR-TBD-017決定済み：Staging再検証、Production再判断 | Phase 3/5実装・検証 |
| BD-009-TBD-012 | Next.js の実行時設定 | 決定済み STEP 8-C A | 相対API・サーバー実行時設定、具体値は実装前 |
| BD-009-TBD-013 | マイグレーションの実行タイミングと失敗時復旧 | 部分解消。手順は本書。復旧の詳細は未決 | 詳細設計 |

既決方針の記載元はSTEP 9で照合。未実施の実設定・試験は別とする。

### 30.3 追加意思決定で解消した方針と残る実装値

担当はプロジェクト責任者である。

| ID | 解消した方針 | 実装前に決める値 | 決定予定 | 関連 Issue | 構築の開始条件 |
|---|---|---|---|---|---|
| BD-020-TBD-001 | A1 | 再開 Workflow の入力項目 | Phase 3 | #37 | 再開手順の確認 |
| BD-020-TBD-002 | A2 | バケット名、キー設計、保持期間、Bucket Policy | Phase 3 | #37 | 記録の改変防止の確認 |
| BD-020-TBD-003 | A3 | BD-021-D03決定済み：DB構造、認証認可、バックアップ、デプロイ、監視の主要変更 | Phase 3/5実装時確認 | #38 | なし |
| BD-020-TBD-004 | A4 | 検証時に使う限定 Role | Phase 5 | #37 | 6条件の確認 |
| BD-020-TBD-005 | A5 | 例外の記録様式 | Phase 3 | #37 | なし |
| BD-020-TBD-006 | A6 | Lifecycle Policy の条件、保護タグ | Phase 5 | #37 | Preview と実際の検証。確認前は自動削除を有効化しない |
| BD-020-TBD-007 | A7 | DB Role の権限、SSM Document | Phase 5 | #37 | 権限分離の確認 |
| BD-020-TBD-008 | A8 | 置き換え判定の記録方法 | Phase 3 | #37 | なし |
| BD-020-TBD-009 | A9 | 検証コマンドと信頼条件 | Phase 3、本番初回リリース前 | #37 | 生成と検証の確認 |

その他の実装前の未決事項:

担当はプロジェクト責任者である。すべて解消したとは扱わない。

| 内容 | 決定予定 | 関連タスク | 構築の開始条件 |
|---|---|---|---|
| 詳細な IAM Policy | Phase 5 | Phase 5 の構築 | Trust Policy と最小権限の確認 |
| S3 Bucket Policy の条文 | Phase 3 | Phase 3 の CI 実装 | 記録の改変防止の確認 |
| ECR Lifecycle Policy の具体条件 | Phase 5 | Phase 5 の構築 | Preview と実際の検証 |
| DB Role の権限 | Phase 5 | Phase 5 のデプロイ | 権限分離の確認 |
| SSM Document の内容 | Phase 5 | Phase 5 のデプロイ | 任意コマンド実行の禁止確認 |
| EC2 側と DB 側の排他制御の実装方式 | Phase 5 | Phase 5 のデプロイ | 排他の確認 |
| Ruleset のバイパス権限 | Phase 3 | Phase 3 の CI 実装 | なし |
| ブランチ命名規則の正式値 | Phase 3 | Phase 3 の CI 実装 | なし |
| Timeout と Retry の正式値 | Phase 3 | Phase 3 の CI 実装 | なし |
| カバレッジの計測対象 | BD-021 | #38 | なし |
| ヘルスチェックの実設定・疎通 | Phase 5 | BD-005-TBD-003 決定済み | Smoke 手順の確認 |

### 30.4 既存設計との差分

| 対象 | 差分 |
|---|---|
| IAM 0.3 | リポジトリを Private と記載。現在は Public |
| IAM 0.3 | Deploy Role に ECR 登録権限がある。本書では Push Role と分離 |
| IAM 0.3 | Production Role の有効化条件 |
| 環境 0.1 | Environment が使えない場合の代替記載 |
| 環境 0.1 | NFR-TBD-017、BD-009-TBD-007、009 |
| API 0.1、旧OpenAPI | ヘルスチェック用エンドポイントが無かった（BD-022で0.2.2へ反映） |
| 監視 1.0 | 監視テストの実施頻度 |
| バックアップ 0.2 | マイグレーション前のバックアップ確認 |
| DB 1.0 | マイグレーションの実行タイミングと専用 Role |
| NFR 0.5、スコープ 0.4 | NFR-TBD-013、017 の状態 |
| コスト 0.1 | リリース記録用 S3 と Artifacts の費用 |
| WBS 0.5 | 検証の実施工程を Phase 3 と Phase 5 に振り分ける記載 |

### 30.5 変更管理 Issue

BD-CHANGE-009 は [#77](https://github.com/YuyaK0409/Inventory-Management--System/issues/77) として起票済みである。関連文書への本文反映は未実施である。

| 項目 | 内容 |
|---|---|
| 件名 | [BD-CHANGE-009] CI/CD設計に伴う関連設計書の更新 |
| 目的 | BD-020 で確定した意思決定を、関連する要件・設計書・WBS へ反映する |
| 期限 | BD-022 の基本設計最終レビューまで |
| 管理情報 | Phase 2 - Basic Design、Priority High、Status Backlog、Estimate 2時間（暫定）、Dependency BD-020 |
| 関連 Issue | #37、#38、#39、#54、#66、#71、#73、#75 |

| 対象ファイル | 更新内容の候補 |
|---|---|
| `non-functional-requirements.md` | NFR-TBD-013、017 の状態 |
| `iam-security-design.md` | リポジトリの公開状態、Role の分離、記録 Role、Production Role の有効化条件 |
| `environment-design.md` | Environment の利用、保留と再開、BD-009-TBD-007、009 |
| `backup-recovery-design.md` | マイグレーション前のバックアップ確認 |
| `monitoring-logging-design.md` | 監視テストの実施頻度 |
| `database-design.md` | マイグレーションの実行タイミングと専用 Role |
| `api-design.md`、`openapi.yaml` | ヘルスチェック用エンドポイント |
| `aws-cost-design.md` | CI/CD 関連の費用 |
| `wbs.md` | 検証の実施工程。WBS の目的と完了条件は変えない |

既存 Issue との分担:

| Issue | 分担 |
|---|---|
| #54 BD-CHANGE-001 | ECR レイヤー取得の経路は #54 |
| #66 BD-CHANGE-004 | 認証関連の API と DB は #66 |
| #73 BD-CHANGE-007 | バックアップ用 IAM とメンテナンス状態の API 影響は #73 |
| #75 BD-CHANGE-008 | 監視用権限と監視設計は #75 |

### 30.6 ADR

[ADR-008](../adr/ADR-008-ci-cd-strategy.md) に CI/CD 戦略の判断を記録した。Status は Accepted である。実装と検証は未実施である。

## 31. 後続工程への引継事項

WBS 0.5 の目的と完了条件は変えない。

| 引継ぎ先 | 内容 |
|---|---|
| BD-021 / #38 | テストケース、RTM、重要テストの詳細、カバレッジの計測対象、重要変更の判定基準 |
| BD-022 / #39 | 要件との突合、BD-CHANGE-009（#77）、未決の担当と時期 |
| BD-023 / #40 | 費用上限と停止条件。CI/CD 関連費用の見込み |
| BD-024 / #41 | 手動の起動、停止、削除。CI/CD の検証は完了条件にしない |
| BD-025 / #42 | バックアップの取得と復元。CI/CD の検証は完了条件にしない |
| Phase 3 | Workflow の実装、ブランチ保護、Environment、版の固定、CI 関連の検証 |
| Phase 5 | 初回構築、デプロイ、切戻し、デプロイ関連の検証、Production Role の有効化、ECR Lifecycle Policy の Preview と検証 |
| 運用設計 | 起動手順、リリース判断の記録、手動バックアップの手順 |

## 32. 完了条件・承認記録

| 完了条件 | 本書での対応 |
|---|---|
| 承認なしに課金リソースを起動しない | 第15節、第18節 |
| 意思決定 18 項目と A1〜A9 を反映 | 第4節 |
| 検証済みの成果物だけを Production へ配る | 第9.7節、第9.8節、第17節 |
| 停止中の保留と再開を定める | 第18節 |
| 未決事項と変更管理対象を明示 | 第30節 |

| 項目 | 内容 |
|---|---|
| 承認者 | プロジェクト責任者 |
| 承認日 | 2026-12-29 |

旧版1.0の承認履歴を維持し、現行1.5はSTEP 8-G個別承認を維持しSTEP 8-H関連改訂済み。残存する未決事項と検証計画は後続工程へ引き継ぐ。CI/CD の実装、AWS 構築、検証は未実施である。設計書の Approved は、実装や AWS 上の動作検証が完了したことを意味しない。

## 33. 公式参考資料

| 資料 | 参照先 |
|---|---|
| Deployments and environments | https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments |
| Rulesets | https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets |
| OpenID Connect | https://docs.github.com/en/actions/concepts/security/openid-connect |
| Artifact attestations | https://docs.github.com/en/actions/how-tos/secure-your-work/use-artifact-attestations/use-artifact-attestations |
| Code scanning | https://docs.github.com/en/code-security/code-scanning/introduction-to-code-scanning/about-code-scanning |
| Secret scanning | https://docs.github.com/en/code-security/secret-scanning/introduction/about-secret-scanning |
| GitHub Actions billing | https://docs.github.com/en/billing/concepts/product-billing/github-actions |
| Events that trigger workflows | https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows |
| Concurrency | https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#concurrency |
| S3 conditional writes | https://docs.aws.amazon.com/AmazonS3/latest/userguide/conditional-writes.html |
| ECR lifecycle policies | https://docs.aws.amazon.com/AmazonECR/latest/userguide/LifecyclePolicies.html |
| ECR lifecycle policy properties | https://docs.aws.amazon.com/AmazonECR/latest/userguide/lifecycle_policy_parameters.html |
| ECR tag immutability | https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-tag-mutability.html |

確認日は 2026-12-29 である。構築前に再確認する。

## BD-022 STEP 7-B（1.1-draft）

責任者決定Aを反映。1.0の承認履歴、A4の6条件・既存のテスト観点を保持する。Workflow実装、AWSの設定やデプロイは未実施。

## BD-022 STEP 8-B 要件照合（1.2-draft）

非機能要件1.0・スコープ0.5の個別承認後のCI・CD・セキュリティ基準を参照。NFR-PER-001の初回MVP必須負荷試験の正常動作で予期しないHTTP 5xx 0件をテスト方針とRTMで判定する。改善目標と実行結果は区別。パイプライン・実行工程・環境の既決条件は変更しない。

現行参照版は[基本設計レビュー記録の文書一覧](basic-design-review.md)を正とする。旧版の参照・承認履歴は当時の記録。本文の追加差分は個別承認待ち（Draft）。

## BD-022 STEP 8-C（1.3-draft）

ブラウザは同一オリジンの相対パス `/api/v1/*`、ALB は `/api/*` を FastAPI に振り分け、パス変換しない。必要な Next.js サーバー側通信は Docker Compose 内部ネットワークのサービス名（例 `http://backend:8000/api/v1`）を実行時設定で利用し、ALB を再経由しない。Cookie・CSRF・Origin/Referer・認証認可・no-store・Request ID の既決条件を維持し、認証情報は必要なものだけ伝達、ログに出さず、利用者別応答を共有キャッシュしない。具体的な呼出箇所・転送ヘッダー・設定名は実装前に確定（STEP 8-C A）。

Route 53 の環境別ホスト名から各 ALB へ Alias レコードを設定し、ACM の DNS 検証を採用する。ALB 再作成時に対象環境の Alias を更新し、証明書・ターゲット・HTTPS 疎通を確認する。ドメイン名・登録先・費用・ホストゾーンの具体値は外部公開前、料金は BD-023、責任者が決定する。未検証では外部業務公開しない（STEP 8-C A）。

IMDSv2 必須、HttpTokens=required、hop limit 2（BD-006-TBD-014、STEP 8-C A）。ホストの SSM・ECR・ログ等を維持し、AWS 認証情報が不要なコンテナ（Next.js 等）から IMDS への到達をホスト側制御で遮断する設計・否定試験を構築前に確定。必要主体の取得成功、不要主体の取得拒否、IMDSv1拒否、再起動後も制御維持を検証し、失敗時は公開・配布を保留。単一ホストの Role 共有・管理者や侵害された許可主体からの間接権限は残存リスクであり、完全分離ではない。

Session Manager 通常運用は Run As による限定 OS ユーザー（sudo・Docker ソケット・秘密参照・制御変更不可）。構築・緊急復旧時のみ InfraAdmin が管理者権限を使用し、対象・理由・証跡を記録。ユーザーが存在しない場合は拒否し、通常運用の ssm-user fallback は許容しない。Run As タグ/設定・権限昇格拒否・復旧経路を構築前に確認（BD-006-TBD-013、STEP 8-C A）。

同一Digest・A4・Environment利用不可時保留・承認済みSSM文書の限定は変更しない。構築・公開・配布前に既存の品質ゲート内で設定・否定試験を確認し、失敗時は保留する。

## BD-022 STEP 8-G（2026-12-30）

G-10〜15、D03/D11/D12/D13 A反映。CI適用範囲の認証92件と画面必須、Staging E2E/正常負荷・Go/No-Go全該当項目・両イメージ検査・再開時の状態照合を必須化。CD-T13/15/26/31/32/39/41と既存認証・画面・負荷・復元観点に関連付ける。A4・OIDC・同一Digest・保留・無断起動禁止を維持。検査ツール/SSM Document/排他/具体タイムアウトは責任者が既存期限までに決定。現行参照版は[レビュー記録](basic-design-review.md)、旧版は歴史的承認記録。実Workflow・AWS試験未実施。

## BD-022 STEP 8-H（2026-12-30）

品質3文書1.0の関連改訂1.5。旧1.4承認履歴保持。D06〜D10の証跡保存・再利用・判定を統合。CI/CDの既決OIDC、Environment保留、A4、同一Digest、課金資源自動起動禁止は変更なし。実Workflow/AWS試験未実施。

## BD-022 STEP 9（2026-12-30）

既承認仕様の本文・要件ID・API契約・テスト実行状態は維持。ADR-001〜008は個別Accepted。過去のDraft/Proposedの記載、当初の版や起票前の記録は当時の履歴。現行参照は[基本設計レビュー記録](basic-design-review.md)、未決と実設定・実試験の区分は[設計指摘登録簿](design-issue-register.md)を正とする。

## Phase 3 STEP 1〜5 改訂差分（2026-12-31 JST、STEP 6でApproved）

STEP 4 A：CIはPR/mainを対象にAWS非依存。既承認Jobとci-gate全必須Jobのneeds/always()を維持。failure/cancelled/skipped/未実行を不合格、ゲートなしも不合格。Ruff/mypy/pytest、ESLint/tsc/Vitest/Testing Library、実PostgreSQL、oasdiff（設計main/PR差分）・Schemathesis（実装済み範囲）・openapi-typescript、Playwrightを採用。Gitleaks、pip-audit、npm audit、Trivy（両イメージ）を採用し既承認Critical/Highゲートと期限付き例外を維持。依存/イメージ/第三者Actionを固定、PRの最小権限・秘密情報なし、AWS OIDC/ECR/SSM/CDは実行しない。Artifactsは原則14日、長期証跡は既承認の別管理（Shared S3は後続）。Public保持、ブランチ保護/Rulesetは権限・利用可能機能・CI実証をINF-016で確認し、設定変更は別承認。Phase 5/CD品質基準は維持。[Phase 3 開発基盤構築計画](../03_foundation/foundation-plan.md)参照。

## Phase 3 STEP 6 最終レビュー修正（2026-12-31 JST）

F02 初期PR管理： CI未構築の移行期間に限り、対象をAWS非依存の計画・基盤構築PRに限定し、各PRの対象SHA・適用可能なローカル検証（文書なら静的検証、コードならLint・型・テスト・ビルド等）・結果・未実施理由・解消予定タスク・レビュー指摘解消を記録し、責任者の個別マージ承認を必須とする。実行可能な検査の失敗や証跡不足はマージ不可。未構築はNot Runであり、CI成功やリリースGoを意味しない。main直接Push禁止。INF-014〜016で必要Job/ci-gate・セキュリティ・Rulesetを整備し、全必須チェックの成功/失敗/未実行の制御を実証後、責任者が移行終了を明示する。以降は例外なしに通常ゲートを適用し、故障・権限不足・プラン制限を理由に移行期間へ逆戻りしない。

F03：INF-015で両ローカルビルドイメージのSBOM・Provenanceを段階導入し、対象Digest・コミットSHA・Workflow/実行IDを照合する。INF-016でGitHub Artifact Attestationの利用条件・最小権限を確認し、信頼するリポジトリ/Workflow・対象Digestに対する生成/検証（不一致は拒否）を可能な範囲で検証する。GitHubによる署名用OIDCとAWS用OIDCは区別し、AWS認証/デプロイは行わない。不可の場合は理由・担当・再確認期限を記録し、必要な実設定は別承認。初回Production前に全該当生成/検証を完了する。

F04：Next.js GET /health、FastAPI GET /api/v1/health（DB接続確認/readiness込み）を対象に、正常はHTTP 200のみ、DB未接続等は非200を確認する。既承認ALBの間隔・閾値は変更せず、実ALBは後続。health成功は業務Smoke Testの代替ではない。設計OpenAPI 3.1/1.2.0（37操作）を正本とし、実装生成schemaを別保存、oasdiffの設計main対PRと実装済み操作の契約照合を分け、破壊的差分は変更管理、未実装操作はNot Run。検証済みschemaから型生成し、差分・再現性と失敗検出を確認する。

F06：CI Artifacts原則14日。INF-013で期限前の必要証跡の選別・保存・再閲覧確認を手順化し、INF-014で保存設定を確認する。秘密や個人情報を除いた実行ID/Commit SHA/対象ID/期待・実結果/環境/日時/判定/証跡所在を、責任者が管理する安全なローカル保管場所等へ保存し、PR/Issueには公開可能な概要のみ記録。期限切れや未保存は合格にしない。将来のShared S3移管は別承認・費用/権限/期間確定後、失われた必須証跡は再検証する。 mainのRuleset/保護は未設定と読取確認済み。INF-016で権限・利用可否・費用・設定条件を確認し、設定変更は明示承認後。利用不可時は保留し無断の有料化やバイパスはしない。仕様・既存リリースゲートは維持。
