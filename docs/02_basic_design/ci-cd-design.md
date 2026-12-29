# CI/CD基本設計書

- 文書ID: BD-DOC-020
- 文書名: CI/CD基本設計書
- Version: 0.1
- Status: Draft（責任者レビュー前）
- タスクID: BD-020 / WBS 2.20 / [Issue #37](https://github.com/YuyaK0409/Inventory-Management--System/issues/37)
- 作成日: 2026-12-29
- 基準: [計画書](../00_project/project-plan.md) 1.1、[WBS](../00_project/wbs.md) 0.5、[リスク登録簿](../00_project/risk-register.md) 0.4、[スコープ](../01_requirements/scope.md) 0.4、[機能要件](../01_requirements/functional-requirements.md) 0.5、[非機能要件](../01_requirements/non-functional-requirements.md) 0.5、[要件レビュー](../01_requirements/requirements-review.md) 0.4、[AWSサービス選定](aws-service-selection.md) 0.3、[システム構成](system-architecture.md) 0.3、[DB設計](database-design.md) 1.0、[認証・認可](authentication-authorization-design.md) 1.0、[納品完了・超過入庫](delivery-receipt-design.md) 1.0、[監視・ログ](monitoring-logging-design.md) 1.0（以上、承認済みまたは Approved）
- 参照 Draft: [ネットワーク](network-design.md) 0.2、[IAM・SG](iam-security-design.md) 0.3、[計算・ストレージ](compute-storage-design.md) 0.3、[コスト](aws-cost-design.md) 0.1、[環境](environment-design.md) 0.1、[在庫](inventory-design.md) 0.2、[API](api-design.md) 0.1、[OpenAPI](openapi.yaml)、[バックアップ・復旧](backup-recovery-design.md) 0.2
- ADR: [ADR-001](../adr/ADR-001-inventory-movement-history.md)、[ADR-002](../adr/ADR-002-api-idempotency.md)、[ADR-003](../adr/ADR-003-openapi-contract.md)、[ADR-004](../adr/ADR-004-postgresql-session-authentication.md)、[ADR-006](../adr/ADR-006-backup-and-restore.md)、[ADR-008](../adr/ADR-008-ci-cd-strategy.md) は Proposed。[ADR-005](../adr/ADR-005-over-receipt-rejection.md)、[ADR-007](../adr/ADR-007-independent-backup-monitoring.md) は Accepted
- Runbook: [CI/CD Runbook](ci-cd-runbook.md)
- 変更管理: 関連文書の本文更新は未実施。候補は第30節。既存の OPEN は [#54](https://github.com/YuyaK0409/Inventory-Management--System/issues/54)、[#66](https://github.com/YuyaK0409/Inventory-Management--System/issues/66)、[#71](https://github.com/YuyaK0409/Inventory-Management--System/issues/71)、[#73](https://github.com/YuyaK0409/Inventory-Management--System/issues/73)、[#75](https://github.com/YuyaK0409/Inventory-Management--System/issues/75)

本書は BD-020 の CI/CD 基本設計である。Issue #37 の完了条件は、承認なしに課金リソースを起動しないことである。GitHub Actions の実装、AWS リソースの構築・起動・削除は対象外である。

文中の区分は次のとおりとする。

- 承認済み意思決定: 責任者が BD-020 の意思決定 D1〜D18 として示した事項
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

## 2. 目的・対象範囲

| 項目 | 内容 |
|---|---|
| 目的 | 変更を検証し、検証済みの成果物だけを Staging と Production へ配る流れを定める |
| 対象範囲 | ブランチ、PR、CI、ビルド、ECR、デプロイ、マイグレーション、ロールバック、DevSecOps、証跡、指標、費用 |
| 対象外 | Workflow の実装、AWS リソースの構築、要件本文の更新、未決事項の独断確定 |
| 後続 | BD-021 テスト方針・品質設計、BD-022 基本設計レビュー・承認、BD-023〜BD-025 AWS 先行検証、Phase 3 開発基盤 |
| 承認 | 本書は Draft である。最終承認はプロジェクト責任者が行う |

## 3. 関連文書・要件ID

| 要件 ID | 内容 | 適用 |
|---|---|---|
| NFR-CICD-001 | AWS 停止中も CI を実行できる | MVP必須 |
| NFR-CICD-002 | Staging は自動、Production は手動承認 | MVP必須 |
| NFR-CICD-003 | 停止中の CD は保留し、承認された起動の後に実行する | MVP必須。再承認の要否は NFR-TBD-017 |
| NFR-CICD-004 | 承認なしに課金リソースを起動しない | MVP必須 |
| NFR-CICD-005 | カバレッジ 80% | MVPでは改善目標。分母は NFR-TBD-008 |
| NFR-CICD-006 | Lint、型チェック、自動テストを PR の必須確認にする | MVP必須 |
| NFR-CICD-007 | 環境の論理分離 | MVP必須 |
| NFR-CICD-008 | 初回は手動構築、その後 IaC 化 | インフラ改善 |
| NFR-SEC-007、008、009 | 秘密情報を Git に置かない、長期キーを使わない、依存関係の検査 | MVP必須。NFR-SEC-009 の合格基準は NFR-TBD-013 |
| NFR-REL-001〜003 | トランザクション、同時実行、二重反映の防止 | MVP必須 |
| NFR-REC-007、008 | デプロイ失敗時の切戻し、マイグレーション失敗時の復旧手順 | MVP必須 |
| NFR-OPS-002 | ログの保存 | MVP必須 |

## 4. 承認済み意思決定 18 項目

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

## 5. CI/CD の全体構成

```mermaid
flowchart LR
  dev["開発者"] -->|"作業ブランチ"| pr["Pull Request"]
  pr --> ci["CI<br/>AWS 認証なし"]
  ci -->|"必須ゲート成功"| merge["Squash and Merge<br/>main"]
  merge --> build["Build<br/>Frontend / Backend"]
  build -->|"Push Role"| ecr["Shared Services<br/>ECR"]
  build --> rec["リリース記録<br/>GitHub Artifacts と Shared S3"]
  rec --> stg{"Staging は稼働中か"}
  stg -->|"いいえ"| hold["Staging デプロイ保留"]
  stg -->|"はい"| dstg["Staging デプロイ<br/>Staging Deploy Role"]
  ecr -->|"EC2 Role で Pull"| dstg
  dstg --> e2e{"Smoke と E2E は成功か"}
  e2e -->|"いいえ"| stop["Production へ進めない"]
  e2e -->|"はい"| wait["Production リリース判断待ち"]
  wait -->|"開発者の手動判断"| prod{"Production は稼働中か"}
  prod -->|"いいえ"| phold["Production デプロイ保留"]
  prod -->|"はい"| dprod["Production デプロイ<br/>Production Deploy Role"]
  ecr -->|"EC2 Role で Pull"| dprod
  hold -.->|"手動起動と再検証"| dstg
  phold -.->|"手動起動と手動判断"| dprod
  fut["IaC・ECS・Blue/Green"] -.-> dprod

  classDef mvp fill:#e8f5e9,stroke:#2e7d32
  classDef fut fill:#eeeeee,stroke:#757575,stroke-dasharray: 5 5
  class dev,pr,ci,merge,build,ecr,rec,stg,hold,dstg,e2e,stop,wait,prod,phold,dprod mvp
  class fut fut
```

凡例: 緑は初期構成、灰の破線は将来拡張である。

- CI は AWS に接続しない。
- ECR とリリース記録は Shared Services に置き、環境が停止していても利用できる前提とする。
- デプロイは対象環境が稼働している場合だけ行う。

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
| 必須品質ゲート | 第11.2節の必須ゲートが成功した PR だけをマージできる |
| 最新化 | マージ前に `main` の最新状態で CI を通す案 |
| 会話の解決 | レビュー指摘を解決してからマージする案 |
| Force Push と削除 | `main` では禁止する |

```mermaid
flowchart TB
  start["作業ブランチで変更"] --> push["Push"]
  push --> open["Pull Request を作成"]
  open --> ci{"必須品質ゲートは成功か"}
  ci -->|"いいえ"| fix["原因を修正して再度 Push"]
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
- 2026-12-29 時点で、`main` にブランチ保護は設定されていない。設定は Phase 3 で行う。
- 個人開発のため、レビューは責任者本人が行う。第三者レビューの必須化は行わない。

## 8. GitHub Actions Workflow 一覧

D3 により、責務ごとに Workflow を分ける。ファイル名は候補である。

| Workflow | 責務 |
|---|---|
| `ci.yml` | Lint、型チェック、テスト、契約、マイグレーション検証、セキュリティ検査 |
| `build.yml` | イメージのビルド、スキャン、ECR 登録、リリース記録の作成 |
| `deploy-staging.yml` | Staging への自動デプロイと検証 |
| `deploy-production.yml` | 手動判断による Production へのデプロイ |
| `resume-deployment.yml` | 保留したデプロイの再開 |
| `rollback.yml` | 直前の正常な組み合わせへの切戻し |

共通処理は Reusable Workflow または Composite Action の候補とする。対象は、依存関係の導入、テスト実行、OIDC による Role の引き受け、SSM によるデプロイ、リリース記録の照合である。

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
  ub --> gate{"ci-gate<br/>全 Job が成功したか"}
  uf --> gate
  it --> gate
  mig --> gate
  ct --> gate
  sec --> gate
  lf --> gate
  gate -->|"はい"| pass["マージ可能"]
  gate -->|"いいえ・未実行"| block["マージ不可"]
```

### 9.2 build.yml

| 項目 | 内容 |
|---|---|
| Trigger | `main` への `push`、`workflow_dispatch` |
| 対象ブランチ | `main` |
| Job | `verify-ci`、`build-push`、`record` |
| 依存関係 | `verify-ci` → `build-push` → `record` |
| 実行条件 | 同じコミットの CI が成功していること |
| 入力 | コミット SHA |
| 出力 | Frontend と Backend の Digest、リリース記録、Attestation |
| IAM Role | Shared Services の ECR Push Role |
| Token 権限 | `contents: read`、`id-token: write`、`attestations: write`、`artifact-metadata: write` |
| Timeout | 30分を案とする |
| Retry | ECR への一時的な通信失敗だけ最大 2回 |
| 失敗時 | リリース記録を作らず、デプロイへ進めない |
| Concurrency | `build-main`。直列化する |

### 9.3 deploy-staging.yml

| 項目 | 内容 |
|---|---|
| Trigger | `build.yml` の成功後（`workflow_run`） |
| 対象ブランチ | `main` |
| Job | `check-state`、`backup-migrate`、`deploy`、`smoke`、`e2e`、`record-result` |
| 依存関係 | 上記の順 |
| 実行条件 | リリース記録があり、Staging が稼働中であること |
| 入力 | リリース記録 ID |
| 出力 | Staging 検証結果、デプロイ記録 |
| IAM Role | Staging Deploy Role |
| Token 権限 | `contents: read`、`id-token: write`、`actions: read` |
| Timeout | 全体で 45分を案とする |
| Retry | 状態確認と結果取得の一時失敗だけ最大 2回 |
| 失敗時 | 配布を止め、Production へ進めない |
| Concurrency | `deploy-staging`。`cancel-in-progress: false` |

### 9.4 deploy-production.yml

| 項目 | 内容 |
|---|---|
| Trigger | `workflow_dispatch` |
| 対象ブランチ | `main` |
| Job | `verify-candidate`、`check-state`、`backup-migrate`、`deploy`、`smoke`、`record-result` |
| 依存関係 | 上記の順 |
| 実行条件 | 開発者がリリース記録 ID と理由を入力し、Staging 検証済みであること |
| 入力 | リリース記録 ID、リリース理由 |
| 出力 | Production デプロイ記録 |
| IAM Role | Production Deploy Role |
| Token 権限 | `contents: read`、`id-token: write`、`actions: read` |
| Timeout | 全体で 45分を案とする |
| Retry | 状態確認と結果取得の一時失敗だけ最大 2回 |
| 失敗時 | 配布を止め、ロールバック判断へ進む |
| Concurrency | `deploy-production`。`cancel-in-progress: false` |

### 9.5 resume-deployment.yml

| 項目 | 内容 |
|---|---|
| Trigger | `workflow_dispatch` |
| 対象ブランチ | `main` |
| Job | `revalidate`、対象環境のデプロイ Job 群 |
| 依存関係 | `revalidate` の後にデプロイ |
| 実行条件 | 保留中の候補があり、対象環境が稼働中であること |
| 入力 | 対象環境、リリース記録 ID |
| 出力 | デプロイ記録 |
| IAM Role | 対象環境の Deploy Role |
| Token 権限 | `contents: read`、`id-token: write`、`actions: read` |
| Timeout | 45分を案とする |
| Retry | 状態確認と結果取得の一時失敗だけ最大 2回 |
| 失敗時 | 保留状態を維持する |
| Concurrency | 対象環境のデプロイと同じグループ |

### 9.6 rollback.yml

| 項目 | 内容 |
|---|---|
| Trigger | `workflow_dispatch` |
| 対象ブランチ | `main` |
| Job | `verify-target`、`deploy`、`smoke`、`record-result` |
| 依存関係 | 上記の順 |
| 実行条件 | 開発者が対象環境、戻すリリース記録 ID、理由を入力したこと |
| 入力 | 対象環境、リリース記録 ID、理由 |
| 出力 | ロールバック記録 |
| IAM Role | 対象環境の Deploy Role |
| Token 権限 | `contents: read`、`id-token: write`、`actions: read` |
| Timeout | 30分を案とする |
| Retry | 状態確認と結果取得の一時失敗だけ最大 2回 |
| 失敗時 | 配布を止め、障害対応へ進む |
| Concurrency | 対象環境のデプロイと同じグループ |

### 9.7 成果物の受け渡しと検証

| 受け渡し | 方法 | 検証 |
|---|---|---|
| CI → Build | コミット SHA | 同じ SHA の CI が成功していること |
| Build → リリース記録 | Digest と SHA | ECR 上の Digest と一致すること |
| リリース記録 → Staging | 記録 ID | 記録の Digest と ECR の Digest が一致すること |
| Staging → Production | Staging 検証結果 | E2E 成功、Digest 一致、置き換えられていないこと |
| 記録の真正性 | Artifact Attestation | 検証コマンドで署名と発行元を確認する案 |

Workflow が成功したという事実だけでは、未検証の Digest を Production へ配れないようにする。Production の Job は、入力された記録 ID から Digest を取得し、Staging の検証結果と照合してから配布する。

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

### 11.1 ツール

| ツール | 用途 | 位置付け |
|---|---|---|
| pytest | Backend の Unit と Integration | 計画書 1.1 では暫定。本書で採用案 |
| Vitest、React Testing Library | Frontend の Unit | 計画書 1.1 では暫定。本書で採用案 |
| Playwright | E2E | 計画書 1.1 では暫定。本書で採用案 |
| k6 | 性能テスト | 一次開発後半の候補 |
| Ruff、mypy | Backend の Lint と型チェック | 候補 |
| ESLint、TypeScript Compiler | Frontend の Lint と型チェック | 候補 |
| PostgreSQL Service Container | 実 DB での結合テスト | 候補 |
| openapi-typescript | OpenAPI からの型生成 | ADR-003 と API 設計 0.1 の方針 |
| oasdiff | 契約の破壊的変更の検出 | ADR-003 の候補 |
| OpenAPI Contract Test | 実装と契約の一致確認 | 候補。ツールは Phase 3 で選定 |

### 11.2 品質ゲート

| ゲート | 区分 |
|---|---|
| Lint と型チェック | 必須 |
| Unit、Integration、Contract | 必須 |
| マイグレーション検証 | 必須 |
| 秘密情報検査 | 必須 |
| 依存関係とイメージの Critical・High | 必須の候補。合格基準は NFR-TBD-013 |
| Staging の Smoke と E2E | 必須 |
| Line Coverage 80% | 改善目標 |
| 性能テスト | 後半 |

### 11.3 テストの分類

| 時期 | テスト |
|---|---|
| PR 時 | Lint、型チェック、Unit、Integration、Contract、マイグレーション検証、セキュリティ検査 |
| `main` へのマージ後 | CI の再実行、ビルド、イメージスキャン |
| コンテナビルド後 | イメージの起動確認、イメージスキャン |
| Staging デプロイ後 | Smoke、Health Check、E2E、重要テストの Staging 実行 |
| Production デプロイ前 | リリース記録の照合、バックアップ成功確認 |
| Production デプロイ後 | Smoke、Health Check |
| 初回環境構築時 | 監視テスト、復元試験、権限の確認 |
| 重要変更時・定期検証時 | 復元試験、ロールバック演習、監視テスト |

重要テスト:

| 対象 | 要件・設計 |
|---|---|
| 在庫整合性 | NFR-REL-002、在庫設計 0.2 |
| 同時実行 | NFR-REL-002 |
| 二重更新 | NFR-REL-003、ADR-002 |
| 認証・認可 | NFR-SEC-004、認証・認可 1.0 |
| 超過入庫 | ADR-005、納品完了 1.0 |
| トランザクションの Rollback | NFR-REL-001 |

詳細なテストケースと RTM は BD-021 で確定する。本書は、テスト ID と要件 ID を対応付けられる構成にする。

## 12. カバレッジ管理

D6 により、Backend 業務ロジックの Line Coverage 80% を改善目標とする。

- Branch Coverage も計測する。
- 80% 未達だけを理由にマージを止めない。
- 計測結果は PR と `main` で記録する。
- 計測対象の詳細は NFR-TBD-008 のまま未決であり、Phase 3 で確定する。

## 13. Docker Build・ECR・Digest 管理

D7 により、次のとおりとする。

| 項目 | 方針 |
|---|---|
| ビルド | Multi-stage Build |
| イメージ | Frontend と Backend を別イメージにする |
| 置き場 | Shared Services の ECR。環境設計 0.1 |
| 識別 | Digest を正とし、タグは補助とする |
| タグ | コミット SHA を付ける案。`latest` は使わない |
| 保持 | 直近 3世代を基本とし、稼働中とロールバック用は削除しない。環境設計 0.1 |
| 保護 | 削除から守る具体的な方法は未決。BD-020-TBD-006 |

```mermaid
flowchart LR
  src["main のコミット"] --> bf["Frontend を 1回ビルド"]
  src --> bb["Backend を 1回ビルド"]
  bf --> scan{"イメージスキャンは合格か"}
  bb --> scan
  scan -->|"いいえ"| stop["登録しない"]
  scan -->|"はい"| ecr["Shared ECR<br/>Digest で識別"]
  ecr --> rec["リリース記録<br/>SHA・両 Digest・DB Revision"]
  rec --> stg["Staging<br/>同じ Digest"]
  stg --> ver{"E2E 成功を記録したか"}
  ver -->|"はい"| prod["Production<br/>同じ Digest"]
  ver -->|"いいえ"| block["Production へ配らない"]
  ecr -.->|"直近 3世代と保護対象"| keep["保持"]
```

## 14. Build Once, Deploy Many

- イメージは `main` のコミットごとに 1回だけビルドする。
- Staging と Production は同じ Digest を使う。
- Frontend と Backend の Digest を 1つの組み合わせとして扱う。片方だけ差し替えない。
- 環境差は実行時設定で吸収する。方式は BD-009-TBD-012 のまま未決である。
- 環境ごとに再ビルドしない。

## 15. AWS OIDC・IAM Role・権限境界

D8 により、OIDC と短期認証を使う。

### 15.1 Role

| Role | アカウント | 信頼する実行 | 主な権限 |
|---|---|---|---|
| ECR Push Role | Shared Services | `build.yml` | 対象リポジトリへの登録 |
| Staging Deploy Role | Staging | Staging のデプロイ、再開、ロールバック | 承認済み SSM Document による対象 EC2 への操作 |
| Production Deploy Role | Production | Production のデプロイ、再開、ロールバック | 同上 |
| リリース記録 Role（候補） | Shared Services | Build とデプロイ | 記録の読み書き |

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
    rec["リリース記録"]
  end
  subgraph stg["Staging"]
    srole["Staging Deploy Role"]
    sec2["Staging EC2 Role"]
  end
  subgraph prod["Production"]
    prole["Production Deploy Role"]
    pec2["Production EC2 Role"]
  end
  bld -->|"OIDC"| oidc --> push --> ecr
  dstg -->|"OIDC"| oidc --> srole
  dprod -->|"OIDC"| oidc --> prole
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

### 15.3 OIDC の条件

| 条件 | 値 |
|---|---|
| `aud` | `sts.amazonaws.com` |
| `sub` | immutable 形式の接頭辞と Environment |
| Environment | `staging`、`production` |
| ブランチ | Production は `main` に限定 |

- 2026-12-29 に GitHub API で確認した接頭辞は `repo:YuyaK0409@172795355/Inventory-Management--System@1493544680` であり、`use_immutable_subject` は true である。
- 完全な `sub` は、構築時に実際の Workflow でトークンの内容を確認してから Trust Policy に設定する。
- 2026-12-29 時点でリポジトリは Public であり、Environment を利用できる。IAM 設計 0.3 の Private という記載との差は変更管理とする。

### 15.4 手動実行と承認

- `workflow_dispatch` は手動実行であり、第三者による承認ゲートではない。
- 本プロジェクトは個人学習であり、Production は開発者本人の明示的な手動リリース判断で行う。D9
- Required reviewers は Public リポジトリで利用できるが、今回は正式な独立承認を実装しない。
- Production Deploy Role の有効化条件は未決である。BD-020-TBD-004

## 16. Staging の自動デプロイ

D9 により、Staging が稼働中の場合に自動デプロイする。

```mermaid
sequenceDiagram
  participant B as build.yml
  participant R as リリース記録
  participant S as deploy-staging.yml
  participant A as Staging AWS
  participant E as Staging EC2
  B->>R: Digest と SHA を記録
  B->>S: 成功を通知
  S->>R: 記録と Digest を照合
  S->>A: OIDC で Staging Deploy Role を取得
  S->>A: Staging の稼働状態を確認
  alt 停止中
    S->>R: Staging デプロイ保留を記録
  else 稼働中
    S->>A: バックアップ成功を確認
    S->>E: SSM でマイグレーションを実行
    S->>E: SSM で Digest を指定して配布
    E->>A: ECR から Pull
    S->>E: Smoke と Health Check
    S->>E: E2E
    S->>R: 検証結果を記録
  end
```

- Staging が停止中なら保留として記録し、失敗扱いにしない。
- E2E が失敗したら Production へ進めない。

## 17. Production の手動リリース

D9 により、Production は開発者による明示的な手動リリース判断を必要とする。

```mermaid
sequenceDiagram
  participant D as 開発者
  participant P as deploy-production.yml
  participant R as リリース記録
  participant A as Production AWS
  participant E as Production EC2
  D->>P: リリース記録 ID と理由を入力
  P->>R: Staging 検証済みか照合
  alt 未検証または置き換え済み
    P-->>D: 拒否して終了
  else 検証済み
    P->>A: OIDC で Production Deploy Role を取得
    P->>A: Production の稼働状態を確認
    alt 停止中
      P->>R: Production デプロイ保留を記録
    else 稼働中
      P->>A: バックアップ成功を確認
      P->>E: SSM でマイグレーションを実行
      P->>E: SSM で Digest を指定して配布
      P->>E: Smoke と Health Check
      P->>R: デプロイ結果を記録
    end
  end
```

- 入力された記録 ID が Staging 検証済みでなければ拒否する。
- Production が停止中なら保留として記録する。

## 18. AWS 停止中の保留・再開

D10 により、停止中も CI は継続し、デプロイは保留する。CI の成功と CD の成功は区別する。

### 18.1 状態

| 状態 | 意味 |
|---|---|
| CI 成功 | `main` のコミットが必須ゲートを通った |
| Build 待ち | ビルドがまだ終わっていない |
| リリース候補作成済み | Digest とリリース記録ができた |
| Staging デプロイ保留 | Staging が停止中 |
| Staging 検証済み | Staging の Smoke と E2E が成功した |
| Production リリース判断待ち | 開発者の判断を待つ |
| Production デプロイ保留 | Production が停止中 |
| デプロイ成功 | 対象環境で Smoke が成功した |
| デプロイ失敗 | 配布または検証に失敗した |
| ロールバック済み | 直前の正常な組み合わせへ戻した |
| 新しい候補による置き換え | より新しい候補が作られた |

```mermaid
stateDiagram-v2
  [*] --> CI成功
  CI成功 --> Build待ち
  Build待ち --> リリース候補作成済み
  リリース候補作成済み --> Stagingデプロイ保留: Staging 停止中
  リリース候補作成済み --> Staging検証中: Staging 稼働中
  Stagingデプロイ保留 --> Staging検証中: 手動起動と再検証
  Staging検証中 --> Staging検証済み: Smoke と E2E 成功
  Staging検証中 --> デプロイ失敗
  Staging検証済み --> Productionリリース判断待ち
  Productionリリース判断待ち --> Productionデプロイ保留: 判断後に停止中
  Productionリリース判断待ち --> Productionデプロイ中: 判断後に稼働中
  Productionデプロイ保留 --> Productionデプロイ中: 手動起動と手動判断
  Productionデプロイ中 --> デプロイ成功
  Productionデプロイ中 --> デプロイ失敗
  デプロイ失敗 --> ロールバック済み: 手動判断
  リリース候補作成済み --> 置き換え: 新しい候補
  Stagingデプロイ保留 --> 置き換え: 新しい候補
  Productionリリース判断待ち --> 置き換え: 新しい候補
  Productionデプロイ保留 --> 置き換え: 新しい候補
```

### 18.2 保留と再開の規則

- Workflow の中で、停止中の AWS が起動するのを無期限に待たない。
- 停止中は、デプロイ Job を実行せずに保留として記録する。保留を成功扱いにも失敗扱いにもしない。
- Shared Services の ECR が利用できる場合は、環境が停止中でもビルドと登録を行う。必要なリソースが無い場合は保留する。
- 保留情報とリリース記録の保存先は未決である。BD-020-TBD-002。候補は GitHub Artifacts と Shared Services の S3 である。
- 新しい候補ができた場合、古い候補の扱いは未決である。提案は、保留中の古い候補を「置き換え」とし、再開対象を最新の候補に限る案である。
- 保留中の Digest は、再開まで ECR から削除されないようにする。
- 再開時は、対象環境の稼働、Digest、Staging の検証結果、DB Revision を再確認する。
- Staging の再開を自動で続けるか、Production の再開時に改めて手動判断するかは NFR-TBD-017 のまま未決である。D10 は解消候補である。BD-020-TBD-001

## 19. DB マイグレーション

D12 により、Alembic を CI/CD の専用処理として実行する。

```mermaid
flowchart TB
  ci["CI<br/>新規 DB への適用と既存 DB からの更新を検証"] --> start["デプロイ開始"]
  start --> lock{"環境の排他を取得できたか"}
  lock -->|"いいえ"| abort["中止"]
  lock -->|"はい"| maint["メンテナンス状態で新規書き込みを拒否"]
  maint --> drain["実行中の更新処理の完了を確認"]
  drain --> bak{"バックアップは成功したか"}
  bak -->|"いいえ"| stop1["中止しメンテナンスを維持"]
  bak -->|"はい"| mig["検証済み Backend イメージで<br/>専用処理としてマイグレーション"]
  mig --> ok{"成功したか"}
  ok -->|"いいえ"| stop2["後続処理を中止<br/>復旧は BD-018 に従う"]
  ok -->|"はい"| rev{"期待する DB Revision か"}
  rev -->|"いいえ"| stop2
  rev -->|"はい"| app["アプリを配布"]
  app --> smoke{"Smoke は成功か"}
  smoke -->|"いいえ"| rb["ロールバック判断"]
  smoke -->|"はい"| open["メンテナンス解除"]
```

| 項目 | 方針 |
|---|---|
| CI 検証 | 新規 DB への適用と、既存 DB からの更新を検証する。DB 設計 1.0 |
| 排他 | 環境単位で同時実行を防ぐ |
| 実行方法 | デプロイ前に専用処理として 1回だけ実行する |
| 起動時実行 | FastAPI の起動処理で各コンテナが実行する方式は採らない |
| バックアップ | 適用前にバックアップの成功を確認する。BD-018 |
| 書き込み停止 | メンテナンス状態で新規書き込みを拒否し、実行中の更新完了を確認する。BD-018 |
| 権限 | マイグレーション用の DB Role をアプリ用と分ける。実行方法は未決。BD-020-TBD-007 |
| イメージ | 検証済みの Backend イメージを使う |
| Revision | 適用後に期待する DB Revision を確認する |
| 互換性 | アプリと DB Revision の互換性を確認する |
| 失敗時 | 後続処理を中止し、メンテナンス状態を維持する |
| 将来 | Expand and Contract を将来方針とする |

実行タイミングと失敗時復旧の詳細は BD-009-TBD-013 のまま未決である。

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

- ヘルスチェックのパスと成功条件は BD-005-TBD-003 のまま未決である。
- API 設計 0.1 と OpenAPI にヘルスチェック用エンドポイントは無い。追加は変更管理とする。
- Smoke Test では業務データを変更しない。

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

## 23. DevSecOps・セキュリティスキャン

D14 により、基本的な検査を CI に組み込む。

| 検査 | 分類 | 備考 |
|---|---|---|
| Secret Scanning | 必須 | Public リポジトリでは自動で有効 |
| Gitleaks などの秘密情報検査 | 必須の候補 | CI で履歴と差分を検査 |
| pip-audit、npm audit | 必須の候補 | 依存関係 |
| Trivy | 必須の候補 | 依存関係、イメージ、設定 |
| CodeQL | 改善 | Public リポジトリで利用可能 |
| Dependabot | 改善 | 依存関係の更新提案 |
| Dependency Review | 改善 | PR での依存関係の確認 |
| ECR Image Scanning | 後半 | 費用を確認して判断 |
| OWASP ZAP | 後半 | Staging での動的検査 |
| Amazon Inspector | 将来 | 費用を確認して判断 |
| SBOM | 改善 | 第24節 |
| GitHub Artifact Attestation | 改善 | Public リポジトリで利用可能 |

- Critical と High の脆弱性は原則ブロックする案とする。合格基準は NFR-TBD-013 のまま未決であり、BD-020-TBD-005 で扱う。
- 例外は、理由、期限、代替対策、再評価日を記録して責任者が承認する。
- スキャン自体が失敗した場合は成功扱いにしない。
- 外部 Action は完全な Commit SHA で固定する。
- 依存関係は Lockfile で管理する。
- Public リポジトリに秘密情報、実在の個人情報、顧客情報を置かない。NFR-SEC-007

## 24. SBOM・Provenance・Artifact Attestation

| 項目 | 内容 | 分類 |
|---|---|---|
| SBOM | イメージごとの部品表を生成し保存する | 改善 |
| Provenance | どのコミットと Workflow でビルドしたかを記録する | 改善 |
| Artifact Attestation | GitHub の Attestation を生成し、デプロイ前に検証する | 改善 |

- Artifact Attestation は、Free プランでは Public リポジトリに限り利用できる。
- 生成には `id-token: write`、`attestations: write`、`artifact-metadata: write` が必要である。
- 導入時期は未決である。

## 25. Concurrency・Timeout・Retry

D15 により、次のとおりとする。

| 項目 | 方針 |
|---|---|
| CI | 同じ PR の古い実行をキャンセルできる |
| デプロイ | 同一環境のデプロイ、再開、ロールバックを同じ Concurrency Group で直列化する |
| Timeout | Job ごとに設定し、無期限に実行しない |
| Retry | 一時的な通信失敗など、結果が明らかな失敗だけを最大 2回再試行する案 |
| 不明な結果 | マイグレーションやデプロイの結果が不明な場合は、状態を確認してから判断する |

## 26. ログ・テスト結果・成果物管理

D16 により、GitHub、ECR、CloudWatch を使い分ける。

| 対象 | 保存先 | 保存期間 |
|---|---|---|
| Workflow のログ | GitHub Actions | GitHub の既定 |
| テスト結果、カバレッジ、Playwright の証跡 | GitHub Artifacts | 14日を候補 |
| リリース記録 | GitHub Artifacts と Shared S3（候補） | 未決 |
| イメージ | ECR | 直近 3世代と保護対象 |
| アプリとデプロイのログ | CloudWatch Logs | 14日 |
| 認証・認可監査ログ | PostgreSQL | 90日 |

- 証跡に秘密情報を含めない。
- Artifacts の保存は、プランの無料枠と保存期間を確認して決める。

## 27. DORA 指標・継続的改善

D17 により、DORA の 5 指標を使い、2週間ごとに計画と実績を見直す。

| 指標 | 定義 | 測定方法 | 記録先 | 頻度 |
|---|---|---|---|---|
| Deployment Frequency | Production へのデプロイ回数 | デプロイ記録を数える | デプロイ記録、GitHub Projects | 2週間 |
| Change Lead Time | コミットから Production 反映までの時間 | コミット時刻とデプロイ時刻の差 | デプロイ記録 | 2週間 |
| Change Fail Rate | 失敗につながったデプロイの割合 | ロールバックや修正デプロイを伴った件数 ÷ 全件数 | デプロイ記録、障害記録 | 2週間 |
| Failed Deployment Recovery Time | 失敗したデプロイから復旧までの時間 | 失敗時刻と復旧時刻の差 | 障害記録 | 2週間 |
| Deployment Rework Rate | 障害対応のための計画外デプロイの割合 | 計画外デプロイ件数 ÷ 全件数 | デプロイ記録 | 2週間 |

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
| リリース記録用 S3（候補） | 保存とリクエスト |
| ECR Image Scanning、Inspector | 導入前に費用を確認 |
| デプロイ時の NAT Gateway 通信 | ECR Pull とログ送信 |

- CI/CD は課金リソースを起動しない。
- 停止中も ECR と記録の保存費用は残る。
- 未計上費用があるため、予算内とは断定しない。

## 29. CI/CD 自体のテスト・検証計画

すべて未実施である。

| ID | 検証対象 | 期待結果 | 実施工程 | 要件 ID |
|---|---|---|---|---|
| CD-T01 | 必須テスト失敗時のマージ | `main` へマージできない | Phase 3 | NFR-CICD-006 |
| CD-T02 | AWS 停止中の CI | CI が実行され成功する | Phase 3、BD-024 | NFR-CICD-001 |
| CD-T03 | AWS 停止中の CD | 起動操作を行わない | BD-024 | NFR-CICD-003、004 |
| CD-T04 | 停止中の CD の結果 | デプロイ成功扱いにならず保留になる | BD-024 | NFR-CICD-003 |
| CD-T05 | Staging E2E 失敗 | Production へ進めない | BD-024 | NFR-CICD-002 |
| CD-T06 | 未検証 Digest の本番デプロイ | 拒否される | BD-024 | NFR-CICD-002 |
| CD-T07 | Staging Role による Production 操作 | 拒否される | BD-023 | NFR-SEC-005、NFR-CICD-007 |
| CD-T08 | 同一環境への同時デプロイ | 直列化される | Phase 4 | NFR-CICD-002 |
| CD-T09 | マイグレーション失敗 | 後続処理が中止される | Phase 4 | NFR-REC-008 |
| CD-T10 | 非互換 DB への旧アプリ配布 | 配布されない | Phase 4 | NFR-REC-007 |
| CD-T11 | セキュリティ検査の失敗 | 品質ゲートが動作する | Phase 3 | NFR-SEC-007、009 |
| CD-T12 | 必須 Job の未実行 | 成功扱いにならない | Phase 3 | NFR-CICD-006 |
| CD-T13 | スキャン自体の失敗 | 成功扱いにならない | Phase 3 | NFR-SEC-009 |
| CD-T14 | ロールバック | 直前の正常な組み合わせへ戻る | BD-024 | NFR-REC-007 |
| CD-T15 | 再開時の再検証 | Digest と検証結果を再確認する | BD-024 | NFR-CICD-003 |

## 30. リスク・未決事項・変更管理

### 30.1 リスク

既存リスク ID を維持する。

| 関連 | 内容 |
|---|---|
| R-002 | CI/CD 関連の保存費用と停止中の残存費用 |
| R-003 | AI 生成の Workflow の品質不足 |
| R-006 | OIDC 条件の不備、権限の過剰付与、秘密情報の露出 |
| R-008 | GitHub と AWS の仕様変更 |
| R-012 | マイグレーション前のバックアップ不足 |
| R-014 | 関連文書への反映遅れ |

### 30.2 既存 TBD

| ID | 内容 | 判定 | 決定予定 |
|---|---|---|---|
| NFR-TBD-008 | カバレッジ 80% の分母 | 未決 | Phase 3 |
| NFR-TBD-013 | 脆弱性検査の合格基準 | 未決。BD-020-TBD-005 | BD-020 レビュー |
| NFR-TBD-017 | 保留した CD の再承認 | 未決。D10 は解消候補 | BD-020 レビュー |
| BD-005-TBD-003 | ヘルスチェックのパスと成功条件 | 未決 | 構築前 |
| BD-006-TBD-009 | GitHub 契約プランと Production の承認方式 | 部分解消。D9 で手動判断。Role の有効化条件は未決 | BD-020 レビュー |
| BD-009-TBD-004 | ACM の証明書検証方法 | 未決 | BD-020 では扱わない |
| BD-009-TBD-007 | GitHub 契約プランと承認機能 | 部分解消。Public で Environment と Required reviewers を利用可能 | BD-022 まで |
| BD-009-TBD-009 | 保留した CD の再承認 | NFR-TBD-017 と同じ | BD-020 レビュー |
| BD-009-TBD-012 | Next.js の実行時設定 | 未決 | 実装前 |
| BD-009-TBD-013 | マイグレーションの実行タイミングと失敗時復旧 | 部分解消。専用処理と失敗時の中止は本書。復旧詳細は未決 | 詳細設計 |

### 30.3 追加の未決事項

担当はプロジェクト責任者である。

| ID | 内容 | 提案 | 決定予定 |
|---|---|---|---|
| BD-020-TBD-001 | 保留した CD の再開方法 | Staging は再検証後に自動再開、Production は改めて手動判断 | BD-020 レビュー |
| BD-020-TBD-002 | 保留情報とリリース記録の保存先 | GitHub Artifacts と Shared S3 | BD-020 レビュー |
| BD-020-TBD-003 | 監視テストの実施頻度 | CI 分は毎回、Staging 分は初回構築時と監視変更時 | BD-020 レビュー |
| BD-020-TBD-004 | Production Deploy Role の有効化条件 | 手動リリース手順と Trust Policy の確認後 | 構築前 |
| BD-020-TBD-005 | 脆弱性の合格基準 | Critical と High をブロック | BD-020 レビュー |
| BD-020-TBD-006 | ECR の保護対象イメージを削除から守る方法 | 保護対象をライフサイクルの対象外にする | 構築前 |
| BD-020-TBD-007 | マイグレーション専用の DB Role と実行方法 | SSM 経由で検証済みイメージから実行 | 構築前 |
| BD-020-TBD-008 | 古い候補の扱い | 最新の候補だけを再開対象にする | BD-020 レビュー |
| BD-020-TBD-009 | Attestation と SBOM の導入時期 | Phase 3 以降 | Phase 3 |

### 30.4 既存設計との差分

| 対象 | 差分 |
|---|---|
| IAM 0.3 | リポジトリを Private と記載。現在は Public |
| IAM 0.3 | Deploy Role に ECR 登録権限がある。本書では Push Role と分離 |
| IAM 0.3 | Production Role の有効化条件 |
| 環境 0.1 | Environment が使えない場合の代替記載 |
| 環境 0.1 | NFR-TBD-017、BD-009-TBD-007、009 |
| API 0.1 | ヘルスチェック用エンドポイントが無い |
| 監視 1.0 | 監視テストの実施頻度 |
| バックアップ 0.2 | マイグレーション前のバックアップ確認 |
| DB 1.0 | マイグレーションの実行タイミング |
| NFR 0.5、スコープ 0.4 | NFR-TBD-013、017 の状態 |

### 30.5 変更管理 Issue 案

起票は行わない。起票時に最新の Issue 一覧で番号の重複を確認する。2026-12-29 時点で BD-CHANGE-009 の Issue は無い。

| 項目 | 案 |
|---|---|
| 件名 | BD-CHANGE-009：CI/CD 設計に伴う関連設計書の更新 |
| 目的 | BD-020 の決定事項を関連する要件・設計書へ反映する |
| 期限 | BD-022 まで |
| 管理情報 | Phase 2、Priority High |
| 関連 Issue | #37、#39、#54、#66、#73、#75 |

| 対象ファイル | 更新内容の候補 |
|---|---|
| `non-functional-requirements.md`、`scope.md` | NFR-TBD-013、017 の状態 |
| `iam-security-design.md` | リポジトリの公開状態、Role の分離、Production Role の有効化条件 |
| `environment-design.md` | Environment の利用、保留と再開、BD-009-TBD-007、009 |
| `api-design.md`、`openapi.yaml` | ヘルスチェック用エンドポイント |
| `backup-recovery-design.md` | マイグレーション前のバックアップ確認 |
| `database-design.md` | マイグレーションの実行タイミング |
| `monitoring-logging-design.md` | 監視テストの実施頻度 |
| `aws-cost-design.md` | CI/CD 関連の費用 |

既存 Issue との分担:

| Issue | 分担 |
|---|---|
| #54 BD-CHANGE-001 | ECR レイヤー取得の経路は #54 |
| #66 BD-CHANGE-004 | 認証関連の API と DB は #66 |
| #73 BD-CHANGE-007 | バックアップ用 IAM とメンテナンス状態の API 影響は #73 |
| #75 BD-CHANGE-008 | 監視用権限と監視設計は #75 |

### 30.6 ADR

[ADR-008](../adr/ADR-008-ci-cd-strategy.md) に CI/CD 戦略の判断を記録した。Status は Proposed である。

## 31. 後続工程への引継事項

| 引継ぎ先 | 内容 |
|---|---|
| BD-021 / #38 | テストケース、RTM、重要テストの詳細、カバレッジの計測対象 |
| BD-022 / #39 | 要件との突合、BD-CHANGE-009、未決の担当と時期 |
| BD-023 / #40 | OIDC と Role 分離の検証、費用上限 |
| BD-024 / #41 | 停止中の CI、保留、再開、ロールバックの検証 |
| BD-025 / #42 | マイグレーション前バックアップと復旧の検証 |
| Phase 3 | Workflow の実装、ブランチ保護、Environment、版の固定 |
| 運用設計 | 起動手順、リリース判断の記録 |

## 32. 完了条件・承認記録

| 完了条件 | 本書での対応 |
|---|---|
| 承認なしに課金リソースを起動しない | 第15節、第18節 |
| 意思決定 18 項目を反映 | 第4節 |
| 検証済みの成果物だけを Production へ配る | 第9.7節、第17節 |
| 停止中の保留と再開を定める | 第18節 |
| 未決事項と変更管理対象を明示 | 第30節 |

| 項目 | 内容 |
|---|---|
| 承認者 | 未承認 |
| 承認日 | 未記入 |

本書は Draft である。CI/CD の実装、AWS 構築、検証は未実施である。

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

確認日は 2026-12-29 である。構築前に再確認する。
