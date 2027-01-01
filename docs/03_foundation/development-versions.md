# INF-001 開発環境・技術バージョン一覧

- Version: 0.2
- Status: Approved（2026-12-31 JST・責任者STEP 5全5件A、修正HEAD f544cbcdc0477c19f1261db284587aa1b8a926f5 の静的再検証合格。成果物承認のみ）
- Date: 2026-12-31 JST
- 管理: [Issue #89](https://github.com/YuyaK0409/Inventory-Management--System/issues/89)、[基盤構築計画](foundation-plan.md)、[ADR-010](../adr/ADR-010-development-quality-foundation.md)

## 適用範囲・採用版

Windows PowerShell/Cursorを主作業環境とし、Docker DesktopのWSL2 Linux/amd64コンテナを利用する。Ubuntu WSL2をホストの主作業環境にはしない。OS・WSL・Docker等は実測の基準環境であり、OS更新を恒久禁止するものではない。既存のPython 3.13は残し、製品はuv管理の通常CPython 3.14を使う。

| 分類 | 技術 | 実測・採用版 | 適用・備考 |
|---|---|---|---|
| ホスト | Windows 11 Home | Version 10.0.26300 Build 26300 / 64-bit | 実測基準 |
| ホスト | WSL | 2.3.26.0 / kernel 5.15.167.4-1 | Ubuntu、docker-desktopともWSL2 |
| ホスト | WinGet | 1.30.320 | 実測導入補助 |
| バージョン管理 | Git for Windows | 2.56.1.windows.2 | ホスト |
| コンテナ | Docker Desktop | 4.103.0 (249122) | desktop-linux |
| コンテナ | Docker Engine / CLI | 29.10.2 / API 1.57 | client windows/amd64、server linux/amd64 |
| コンテナ | Docker Compose | 5.8.1 | 版確認のみ、構成はINF-006 |
| バックエンド | CPython | 3.14.11 | Windowsのuv管理版、Linux公式イメージ |
| パッケージ | uv | 0.14.0 | Windows/Linux |
| API | FastAPI | 0.170.8 | import Smoke合格 |
| 入力検証 | Pydantic | 2.14.4 | 同上 |
| ORM | SQLAlchemy | 2.1.10 | 同上 |
| DB変更管理 | Alembic | 1.20.1 | 同上 |
| DBドライバー | Psycopg[binary] | 3.3.11 | 同上 |
| フロントエンド | Node.js | 24.24.0 LTS | Windows/Linux |
| パッケージ | npm | 11.21.3 | Windows/Linux |
| フレームワーク | Next.js | 16.5.3 | CLI・依存 Smoke合格 |
| UI | React | 19.3.0 | Windows/Linux |
| UI | React DOM | 19.3.0 | Windows/Linux |
| DB | PostgreSQL | 17.12 | Linux公式イメージ、バイナリ起動のみ |
| 依存監査 | pip-audit | 2.10.1 | 隔離ツール環境。npm auditはnpm 11.21.3 |

既存Python 3.13.14の通常コマンド実行は維持。npm 12への更新通知は採否を変更しない。TypeScript、Ruff、mypy、pytest、HTTPX、ESLint、Vitest、Playwright、oasdiff等の具体版は各導入INFで承認済み系列・互換性・品質を確認して固定する。本書にないツールの版を確定したとはしない。

## コンテナイメージの固定値（取得済みRepoDigest）

| 用途 | 公式イメージタグ | RepoDigest | 実測 |
|---|---|---|---|
| Python | docker.io/library/python:3.14.11-slim | sha256:6d1ef73b35eb9aa9e2e268517bc82e2e8ec7a74dbac397b46c70b020331084d0 | linux/amd64 |
| Node.js | docker.io/library/node:24.24.0-slim | sha256:57701ab7c5e907b8a28c043c4ae5dad66156fc2016bc05602f07d688cf2c0202 | linux/amd64 |
| PostgreSQL | docker.io/library/postgres:17.12 | sha256:00bac32e99d4924150fa2a55aa5ae7ef0cea493b04f9484af55219ca20152a57 | linux/amd64のEngineでバイナリ起動（イメージinspectのOS/arch自体は未提示、INF-005で再確認） |

RepoDigestは取得時の参照値であり、manifest indexと個別platform manifestを混同しない。製品のDockerfile/Composeはタグとdigest（または対応する固定参照）を記録し、platformを再確認する。製品イメージのビルド・スキャン・SBOM・ProvenanceはINF-006/015/016。hello-world:latestは単発の疎通テスト限定、製品の版固定対象外。取得Digestは [検証記録](inf-001-verification.md)。

## 固定と変更管理

- uv.lock、package-lock.jsonを正式プロジェクトで追跡し、uv sync --locked / npm ciでクリーン再現する。実証の一時lockを製品lockと同一とみなさない。
- サポート終了、互換性の不具合、既知脆弱性、再現性・品質ゲートの阻害を検知したら、影響・代替版・再試験をIssueで提示し責任者承認後に変更。無条件latest、未承認のmajor更新、監査回避なし。
- 既知脆弱性検出0は2026-12-31の実行時点のPython/JavaScript一時依存に限定。PostgreSQL・OS・イメージ全体のセキュリティ承認、製品品質承認、AWS利用可能性を意味しない。
- 詳細: [構築・再現手順](development-environment-setup.md)、[検証記録](inf-001-verification.md)。既承認ADR、WBS見積・FS、AWS予算・契約・工程ゲートは変更しない。

## 改訂履歴

| 版 | 内容 |
|---|---|
| 0.1 | STEP 4採用方針・実測の初回案 |
| 0.2 | STEP 5正式承認。具体版とdigestは維持、今後の変更管理・製品検査引継ぎを確定 |

## INF-003 承認済みバックエンド追加具体版（2027-01-01 JST）

INF-001の0.2 Approved基準は不変。INF-003 STEP 5責任者全5件Aにより、追加の直接依存・開発ツールと正規製品lockを正式承認。検証記録：[INF-003](inf-003-verification.md)／PR #108／修正HEAD `0eafbafb623e023ca25f6f49c6141229bd328724`。以前の一時lockを製品lockとみなさない。

| 分類 | 技術 | 固定版 |
|---|---|---|
| APIサーバー | Uvicorn | 0.58.0 |
| 静的解析・整形 | Ruff | 0.17.8 |
| 型検査 | mypy | 2.5.0 |
| テスト | pytest | 9.2.0 |
| HTTPテスト | HTTPX | 0.29.0 |

`backend/uv.lock` SHA256 `2e7b709584cb2d5d71802430f8b57ef39e1aabbdafed8ca339484270329c9dc0`。Python 3.14.11/uv 0.14.0およびINF-001の既承認直接依存は維持。Windows修正前実測、Linux修正後クリーン再検証・pip-audit成功。HTTPX/TestClient非推奨警告は抑制せずINF-008へ引継ぎ。修正後Windows再実行・正式品質ルール・実DB/製品/CI・イメージ検査は未実施。版変更は変更管理、正式承認は製品全体・AWS利用・リリース承認ではない。

## INF-004 追加フロントエンド具体版（2027-01-01 JST・STEP 5正式承認・Approved）

INF-001の0.2 Approved基準・INF-003追加版は不変。INF-004 STEP 5責任者全5件A、追加直接依存を正式承認・固定。修正HEAD `0a791d89c8976cf72fd13c9b132c4695ce7e89bc` の関連15/15内容一致を確認。検証記録：[INF-004](inf-004-verification.md)／PR #109。

| 分類 | 技術 | 固定版 |
|---|---|---|
| 型検査 | TypeScript | 5.9.3 |
| 型定義 | @types/node | 24.19.5 |
| 型定義 | @types/react | 19.3.0 |
| 型定義 | @types/react-dom | 19.3.0 |

Node 24.24.0/npm 11.21.3/Next.js 16.5.3/React・React DOM 19.3.0を維持。正式 `frontend/package-lock.json` SHA256 `842907ecda00909ae353239306516586868e2b6c0d4aac79656ae477d8f40fd3`。Windows修正前の実測とLinux修正後クリーン再検証・npm audit（既知脆弱性0）合格。修正後Windows/Cursor実設定はNot Run。追加AGENTS生成/エージェント向け更新案内を無効化し、ルートAGENTSと版変更管理を維持、監査は無効化しない。正式品質/契約/CI/製品・イメージ検査は後続。変更は承認・監査・再試験を伴う。製品全体・AWS利用・リリース承認ではない。
