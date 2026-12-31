# Phase 3 開発基盤・品質基盤構築計画

- Version: 1.1
- Status: Approved（Phase 3差分、2026-12-31 JST・責任者STEP 6全7件A、静的再検証済み。従前承認と履歴を維持。AWS実行/マージ/工程移行承認ではない）。INF-001追記差分も2026-12-31 JST STEP 5全5件A・静的再検証合格でApproved。
- 管理: #87、[WBS](../00_project/wbs.md)、[計画書](../00_project/project-plan.md)、[意思決定記録](phase3-decision-review.md)、[ADR-010](../adr/ADR-010-development-quality-foundation.md)

## 範囲・着手条件
Phase 2B BD-024/#41・BD-025/#42はOpen/No-Go。AWS非依存のINF-001〜017を部分先行する。変更PR承認・マージ、INF登録と前提確認後に原則1件ずつFS・High優先で着手。Phase 3全体の正式完了とPhase 4移行にはPhase 2Bの再判定と責任者判断が必要。AWS作成・変更・削除、契約変更、AWS CD実行禁止。実際のAWS管理・費用・認証条件は既承認計画に従う。計画38.5h、週5h未満、予備追加なし。

## 開発環境と依存管理
- INF-001はOS/Dockerの利用可否、承認済みPython 3.14/Node 24 LTS/Next 16/React 19系/PostgreSQL 17、FastAPI/Pydantic v2/SQLAlchemy 2.x/Alembicの具体版と互換性を確認する。2026-12-31の責任者STEP 4/5 Aに基づくApproved差分は[技術バージョン一覧](development-versions.md)・[構築手順](development-environment-setup.md)・[検証記録](inf-001-verification.md)を参照。PostgreSQL 17.12はバイナリ起動確認済み、DB接続・イメージセキュリティは後続。変更必要時は責任者判断。
- uv.lock と package-lock.json を追跡し、uv sync --locked / npm ci で再現。コンテナタグ・digestを固定、latestの無条件使用なし。Windows/WSL2 Docker Desktopの実測、一時lockによるWindows/Linux依存再現・既知脆弱性検査をINF-001で確認済み（製品lock・製品検査は後続）。
- backend/app, backend/tests, backend/migrations, frontend/src, frontend/tests, generated, docs, .github/workflows, compose.yaml, .env.example を基本とする。実秘密は登録禁止、サンプルのみ。DBは実PostgreSQL、必要時のみloopback接続。frontend/backend/dbのhealth/readiness、同一origin /api/v1/* をパス変換なしで内部へ転送。認証・Cookie/CSRF・サーバー実行時設定と分離維持。

## 品質・CI基盤
- backend：Ruff/mypy/pytest/HTTPX/TestClient。frontend：ESLint/tsc/Vitest/Testing Library。結合は実PostgreSQL（SQLite不可）、CI service container。Playwright Chromiumで基盤Smoke、対応Chrome/Edge PC/タブレットの実機・業務E2Eは後続。
- 正本 docs/02_basic_design/openapi.yaml（3.1、1.2.0、37操作）を変更せず、実装生成 generated/openapi.json は分離。oasdiffで設計main–PR差分、実装済み契約を照合、openapi-typescriptで検証済みschemaから型生成、Schemathesisは実装済み範囲。未実装の操作はNot Run。
- PR/main CI（lint-type-backend/frontend、unit-backend/frontend、integration、contract、migration、security、ci-gate）。ci-gateは全必須Jobのneedsとif: always()、success以外またはゲート未実行は不合格。PR旧実行のconcurrency制御、最小権限、サードパーティAction固定。原則自動再試行なし。依存pip-audit/npm audit、秘密Gitleaks、両イメージTrivy、Critical/High原則ブロック、既承認の期限付き例外のみ。CI構築後に失敗/skip/cancelを実証する。
- GitHub Public維持。設定変更や有料機能の有効化は行わず、保護・実権限・利用量・Actions機能をINF-016で確認。CDは設計のみ。ECR、SSM、OIDC等実行なし。Staging自動/Production手動・Build Once Deploy Manyの承認済み方針維持。
- Artifact原則14日。必要証跡は期限前に機密除外して安全な記録に保存。長期保存先Shared S3はAWS別承認後、具体期限・費用・権限は未決。RTM要件84・73 Not Run・11 N/A、認証92必須、業務Line80%改善目標・Branch計測を維持。

## 基盤完了候補の判定
INF-017でローカルクリーン再現・正常/異常検査・CIゲート実証・証跡・未決/不具合と引継ぎをレビュー。基盤Smoke成功と製品合格を分離。必須失敗・未実行・証跡不足は合格不可。Phase 2B保留中はPhase 4正式移行なし。全体移行は責任者別承認。参照：[CI/CD](../02_basic_design/ci-cd-design.md)、[テスト方針](../02_basic_design/test-strategy.md)、[テスト管理](../02_basic_design/test-management-rules.md)、[RTM](../02_basic_design/requirements-traceability-matrix.md)。

## 未決・管理
| 項目 | 担当 | 確認点 |
|---|---|---|
| 各パッチ・digest・互換性・実OS | 責任者/実装担当 | INF-001 STEP 4 A・実測済み、STEP 5成果物承認済み、完了処理は別。PostgreSQL実DB/OS-arch確認と製品検査はINF-005/015等 |
| 具体テスト子ID・証跡配置 | 責任者/QA | INF-013 |
| GitHub設定権限・費用・保護実証 | 責任者 | INF-016、設定前に別承認 |
| 長期証跡設定・実AWS/CD | 責任者 | AWS構築前別承認 |
| Projects Actual・現残工数 | 責任者 | 2027-01-13または移行前の早い方 |

## Phase 3 STEP 6 最終レビュー修正（2026-12-31 JST）

F01：基盤作業のローカル完了候補とPhase 3全体の正式完了は区別する。Phase 2B実検証・保全/削除完了とPhase 3基盤受入を別々に確認し、両方完了後に責任者がPhase 4正式移行を判断する。PR #88のマージ・INF登録・着手は別指示までしない。

F02：CI未構築の移行期間に限り、対象をAWS非依存の計画・基盤構築PRに限定し、各PRの対象SHA・適用可能なローカル検証（文書なら静的検証、コードならLint・型・テスト・ビルド等）・結果・未実施理由・解消予定タスク・レビュー指摘解消を記録し、責任者の個別マージ承認を必須とする。実行可能な検査の失敗や証跡不足はマージ不可。未構築はNot Runであり、CI成功やリリースGoを意味しない。main直接Push禁止。INF-014〜016で必要Job/ci-gate・セキュリティ・Rulesetを整備し、全必須チェックの成功/失敗/未実行の制御を実証後、責任者が移行終了を明示する。以降は例外なしに通常ゲートを適用し、故障・権限不足・プラン制限を理由に移行期間へ逆戻りしない。

F03：INF-015で両ローカルビルドイメージのSBOM・Provenanceを段階導入し、対象Digest・コミットSHA・Workflow/実行IDを照合する。INF-016でGitHub Artifact Attestationの利用条件・最小権限を確認し、信頼するリポジトリ/Workflow・対象Digestに対する生成/検証（不一致は拒否）を可能な範囲で検証する。GitHubによる署名用OIDCとAWS用OIDCは区別し、AWS認証/デプロイは行わない。不可の場合は理由・担当・再確認期限を記録し、必要な実設定は別承認。初回Production前に全該当生成/検証を完了する。

F04：Next.js GET /health、FastAPI GET /api/v1/health（DB接続確認/readiness込み）を対象に、正常はHTTP 200のみ、DB未接続等は非200を確認する。既承認ALBの間隔・閾値は変更せず、実ALBは後続。health成功は業務Smoke Testの代替ではない。設計OpenAPI 3.1/1.2.0（37操作）を正本とし、実装生成schemaを別保存、oasdiffの設計main対PRと実装済み操作の契約照合を分け、破壊的差分は変更管理、未実装操作はNot Run。検証済みschemaから型生成し、差分・再現性と失敗検出を確認する。

F06：CI Artifacts原則14日。INF-013で期限前の必要証跡の選別・保存・再閲覧確認を手順化し、INF-014で保存設定を確認する。秘密や個人情報を除いた実行ID/Commit SHA/対象ID/期待・実結果/環境/日時/判定/証跡所在を、責任者が管理する安全なローカル保管場所等へ保存し、PR/Issueには公開可能な概要のみ記録。期限切れや未保存は合格にしない。将来のShared S3移管は別承認・費用/権限/期間確定後、失われた必須証跡は再検証する。 INF-016でPublic設定維持・main保護・Ruleset権限/費用/機能条件を確認し、具体設定は別承認。

### F05 INF受入条件（17件）

全タスクの共通完了条件：成果物・対象SHA・検証方法/期待/実結果・証跡・未実施理由・残存事項・責任者レビューを記録し、当該タスクの適用必須検査すべて合格。失敗・必須未実行・証跡欠落なら未完/Blockedとし修正・再試験、依存先は着手しない。未実装業務の検証はNot Run、基盤の段階的導入は後続タスクで検証する（製品合格にしない）。下表の後続参照はWBSの承認済みFSに従い、追加依存を生じさせない。具体ツールコマンド・テストデータは担当タスクで固定する。

| ID | 成果物 | 検証・合格条件 | 後続確認 |
|---|---|---|---|
| INF-001 | 版一覧・互換性/再現手順 | OS・Docker・各ランタイム版と依存互換を確認し記録、非互換なし | INF-002 |
| INF-002 | 構成/ルール・.gitignore等 | ディレクトリ・命名・秘密混入防止をレビューし適用可能検査合格 | 003/004 |
| INF-003 | FastAPI基盤 | 起動・/api/v1/healthの契約/基本動作・依存固定・型検査。DB readiness統合は005/006 | 005/006/008/011 |
| INF-004 | Next.js基盤 | 起動・/health 200・型厳格・npm ci/ビルド確認 | 006/009/011 |
| INF-005 | DB/Alembic | 実PostgreSQL接続・空DBupgrade・異常検出・DB readiness正常/異常 | 006/010 |
| INF-006 | compose.yaml・手順 | 3サービスをクリーン起動・health/readinessと停止、DB非公開確認 | 007/015 |
| INF-007 | 設定例・通信検証 | 相対API・パス/内部URL維持、Cookie/CSRF設計、secret非登録、DB公開なし | 010/012 |
| INF-008 | backend品質設定/テスト | Ruff/mypy/pytest成功、意図的失敗を検出 | 010/013/014 |
| INF-009 | frontend品質設定/テスト | ESLint/tsc/Vitest/Testing Library成功、意図的失敗を検出 | 012/013/014 |
| INF-010 | 結合テスト・DB分離設定 | 実PostgreSQLで正常/異常・分離/後始末を検証、SQLite不可 | 013/014 |
| INF-011 | 生成schema/型・契約テスト | 正本との差分・実装済み操作の一致、型再生成一致、異常差分検出、残操作Not Run | 013/014 |
| INF-012 | E2E設定/結果 | Playwright Chromium基盤Smokeと意図的失敗の証跡、業務実環境は後続 | 013/014 |
| INF-013 | ID対応/記録テンプレート | 既存ID維持・要件/子ID/結果・保存所在・14日期限前保存/再閲覧可能を確認 | 014 |
| INF-014 | CI workflow | PR/mainでAWS非依存の適用Jobを実行、正負結果・未構築を明記。015/016で完全化 | 015/016 |
| INF-015 | 検査設定・SBOM/Provenance | 検査成功/失敗を確認、両イメージ・Digest紐付け、Critical/High拒否・例外記録 | 016 |
| INF-016 | ci-gate/Ruleset確認・Attestation/ CD設計 | 必須success以外/未報告拒否と信頼/Digest検証、利用不可は未完記録、保護変更別承認、移行終了責任者判断 | 017 |
| INF-017 | 基盤レビュー/証跡・引継ぎ | クリーン再現・全適用必須検査/証跡を確認、未完はBlock/引継ぎ。製品合格・Phase4正式移行は別 | 責任者の基盤候補判定 |

## INF-001 STEP 4/5 差分（2026-12-31 JST・Approved）

責任者STEP 4全4件A、STEP 5全5件A。採用版・構築手順・検証記録は上記3文書を正とする。修正・再検証後に成果物を正式承認、承認記録は検証記録を参照。既承認のPhase 3全体計画1.0・F01〜F06・FS/見積・RTM・AWS制約を維持。実測は一時環境に限定、正式lock/実アプリ/DB/CI/イメージ品質は後続タスクで判定。INF-001完了まではINF-002未着手。mainマージ、Issue Close、AWS操作・契約変更なし。

改訂履歴：1.0（Phase 3 STEP 6承認）→1.1（INF-001 STEP 5差分正式承認。計画・工数・FS・既承認受入条件は維持）。
