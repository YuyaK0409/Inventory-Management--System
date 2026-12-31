# ADR-010: 開発・品質基盤の技術選定

- Status: Accepted（2026-12-31 JST・責任者STEP 6 A、静的再検証通過）
- Date: 2026-12-31 JST
- 承認対象: Phase 3技術選定・F01〜F07、PR #88。実装/実試験・AWS実行・mainマージは別。
- 関連: #87、[Phase 3計画](../03_foundation/foundation-plan.md)、[意思決定記録](../03_foundation/phase3-decision-review.md)

## 背景
AWS先行検証は未完。実環境を操作せず、ローカルとCIの学習・再現性・品質基盤を先行整備する。既存のモジュラーモノリス、OpenAPI、PostgreSQL、CI/CD設計を維持する。

## 決定（STEP 4 A）
- Python 3.14/FastAPI/Pydantic v2/SQLAlchemy 2.x/Alembic、Node.js 24 LTS/Next.js 16/React 19系/TypeScript strict、PostgreSQL 17。具体版はINF-001の互換性確認後固定。
- uv/uv.lock・npm/package-lock.json、Docker Composeモノレポ。同一origin・APIパス保持、秘密情報を公開しない。
- pytest/HTTPX/TestClient、Ruff/mypy、ESLint/tsc、Vitest/Testing Library、Playwright、実PostgreSQL、oasdiff/Schemathesis/openapi-typescript、pip-audit/npm audit/Trivy/Gitleaks。設計と生成OpenAPIを分離する。
- GitHub Actions/ci-gate、Public維持、Artifacts原則14日。AWS実操作・CD実行は別承認。

## 代替案・理由
最新版を無条件採用すると互換性・再現性に影響するためサポート系列を選び具体版を固定する。pip手動管理ではなくuvで一貫したロック、npmで既存Node環境との親和性を優先。SQLite代替ではPostgreSQL固有挙動を検証できないため実DB。別repoや早期AWS/CDは依存と費用を増やすため不採用。公開リポジトリの利便性と情報公開リスクは機密情報禁止・最小権限で管理する。

## 影響と見直し
依存固定・再現手順・必須検証の実装が必要。互換失敗、サポート終了、費用/機能条件変更、品質ゲート阻害時は責任者判断。実装検証・マージ・Issue Close・AWS操作は未実施。既存ADR-001〜009の判断を変更しない。

## Phase 3 STEP 6 最終レビュー修正（2026-12-31 JST）

F01〜F07：基盤部分先行・初期PR限定ルール、SBOM/Provenance/Attestationの段階導入、health/API契約・受入条件、証跡/保護設定は[構築計画](../03_foundation/foundation-plan.md)、[意思決定記録](../03_foundation/phase3-decision-review.md)に従う。AWS用OIDC/CD・権限変更は別承認。既存リリース品質基準は維持。

## INF-001採用具体版の実測付記（2026-12-31 JST・Approved差分）

責任者STEP 4/5 Aにより、ADR-010の承認済み技術系列・代替案・理由は変更せず、具体版の固定と以後の変更管理を[技術バージョン一覧](../03_foundation/development-versions.md)・[構築手順](../03_foundation/development-environment-setup.md)・[検証記録](../03_foundation/inf-001-verification.md)で行う。ローカル一時環境のWindows/Linux依存再現・既知脆弱性監査は合格、製品lock/実装/CI/DB/イメージ品質は後続。ADR-010既存のAcceptedは維持し、この具体版付記・成果物はSTEP 5全5件A、静的再検証後に正式承認した。承認記録は検証記録を参照。AWS・契約・工程移行・マージは承認対象外。
