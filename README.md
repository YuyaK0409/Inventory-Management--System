# Inventory-Management--System

システム開発の一連の流れを学ぶための練習。架空の小売業向け在庫・受発注管理システムの学習プロジェクトです。

## 開発状況

Phase 3のAWS非依存の開発・品質基盤を整備中です。基本設計は承認済みですが、製品の実装・稼働・公開承認は未完了です。INF-001〜004の開発環境・開発ルール・FastAPI・Next.js基盤は完了。INF-005のPostgreSQL/Alembic基盤は最終レビュー修正後のWindows実DB再検証に合格し、2027-01-01 JSTにF02対象の成果物を正式承認済みです（PR #110 mainマージ、Issue #93完了）。INF-006はSTEP 5レビュー修正後のWindows実Docker統合再検証に合格し、ローカルCompose基盤の成果物を正式承認済みです（PR #111、2027-01-01 JST）。PR #111はmainマージ済み、Issue #94は完了。INF-007の設定・秘密情報・通信契約は2027-01-02 JSTに最終再検証合格・正式承認済み（PR #112、マージ待ち、[検証記録](docs/03_foundation/inf-007-verification.md)）。起動手順は各サービスのREADMEおよび[INF-006検証記録](docs/03_foundation/inf-006-verification.md)を参照してください。

## リポジトリ構成

| パス | 役割 |
|---|---|
| [backend/](backend/README.md) | FastAPI、テスト、Alembic |
| [frontend/](frontend/README.md) | Next.js、テスト |
| [generated/](generated/README.md) | 契約から生成した成果物（INF-011） |
| [docs/](docs/) | 要件、設計、計画、検証、ADR |
| .github/workflows/ | CI（INF-014以降。現時点では未構築） |
| .env.example | ローカルCompose用の非秘密サンプル（INF-007の設定契約Approved） |
| compose.yaml | INF-006で整備（正式承認・マージ済み） |

## 開発を始める前に

1. [プロジェクト計画書](docs/00_project/project-plan.md)、[WBS](docs/00_project/wbs.md)、対象Issueと[AGENTS.md](AGENTS.md)を読む。
2. [技術バージョン一覧](docs/03_foundation/development-versions.md)と[開発環境構築手順](docs/03_foundation/development-environment-setup.md)に従う。
3. [開発ルール](docs/03_foundation/development-rules.md)を参照する（Approved）。既承認の方針に従い、Issue単位でブランチを作成し、検証・レビュー・本人承認後にPRをマージする。
4. 実秘密・個人情報・実顧客データはGit、Issue、PR、ログ、AI入力に含めない。

[開発基盤構築計画](docs/03_foundation/foundation-plan.md)と[ADR-010](docs/adr/ADR-010-development-quality-foundation.md)が承認済み技術方針の正本です。[INF-002検証記録](docs/03_foundation/inf-002-verification.md)に検証・未実施事項・承認情報を記録します。AWS操作・契約変更・CDを開始しないでください。
