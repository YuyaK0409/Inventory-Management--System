# Phase 3 開発基盤・品質基盤構築計画

- Version: 0.1 Draft（STEP 6最終承認待ち）
- 管理: #87、[WBS](../00_project/wbs.md)、[計画書](../00_project/project-plan.md)、[意思決定記録](phase3-decision-review.md)、[ADR-010](../adr/ADR-010-development-quality-foundation.md)

## 範囲・着手条件
Phase 2B BD-024/#41・BD-025/#42はOpen/No-Go。AWS非依存のINF-001〜017を部分先行する。変更PR承認・マージ、INF登録と前提確認後に原則1件ずつFS・High優先で着手。Phase 3全体の正式完了とPhase 4移行にはPhase 2Bの再判定と責任者判断が必要。AWS作成・変更・削除、契約変更、AWS CD実行禁止。実際のAWS管理・費用・認証条件は既承認計画に従う。計画38.5h、週5h未満、予備追加なし。

## 開発環境と依存管理
- INF-001でOS/Dockerの利用可否、Python 3.14/Node 24 LTS/Next 16/React 19系/PostgreSQL 17、FastAPI/Pydantic v2/SQLAlchemy 2.x/Alembicの具体版と互換性を確認。PostgreSQL 17.12は候補で、実利用可能・セキュリティと互換性を確認する。変更必要時は責任者判断。
- uv.lock と package-lock.json を追跡し、uv sync --locked / npm ci で再現。コンテナタグ・digestを固定、latestの無条件使用なし。WindowsならDocker/WSL2可否を確認（OS未確認）。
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
| 各パッチ・digest・互換性・実OS | 責任者/実装担当 | INF-001 |
| 具体テスト子ID・証跡配置 | 責任者/QA | INF-013 |
| GitHub設定権限・費用・保護実証 | 責任者 | INF-016、設定前に別承認 |
| 長期証跡設定・実AWS/CD | 責任者 | AWS構築前別承認 |
| Projects Actual・現残工数 | 責任者 | 2027-01-13または移行前の早い方 |
