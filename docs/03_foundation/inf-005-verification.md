# INF-005 PostgreSQL・マイグレーション基盤 検証記録

- Version: 0.1 / Status: Draft（STEP 3・実DB未実施、正式承認前）
- Date: 2027-01-01 JST
- 管理: Issue #93 / WBS 3.5 / [基盤構築計画](foundation-plan.md) F02/F04/F05
- 基準main: `7e0a695c616822e4eb49e38f3def21f860204d55`
- ブランチ: feat/93-inf-005-postgresql-foundation
- 対象HEAD・ファイル照合結果はPR/Issueで記録する。

## STEP 2 責任者意思決定

2027-01-01 JST 全6件A。PostgreSQL 17.12の専用ローカル一時Docker DB、固定Python/uv/SQLAlchemy/Alembic/Psycopgと正式lock、業務DDLなしの初期Alembic履歴、実DBの短いreadiness、実DB正常・異常・回復/品質検証、専用Draft PR・F02管理を承認。業務17テーブル、AWS作成/変更/削除・契約変更・CD、mainマージ、Issue Closeは対象外。

## STEP 3 実装

- `backend/app/db/connection.py`: 明示的PostgreSQL＋psycopg URL、未設定/不正はfail closed、秘密なしのエラー境界。readinessはPsycopgのネイティブ非同期I/OでSELECT 1（接続2秒、statement_timeout 1秒、既存4秒協調的timeout）。Windows向けSelector loopを明示。
- SQLAlchemy asyncio importの初回検査はgreenlet不足で失敗。未承認依存追加を避け、Psycopg非同期readinessとSQLAlchemy同期Alembicに分離し、固定lockを維持。業務セッション/プールは未実装。5秒未満の実DB応答についてはSTEP 4実測が必要。
- `backend/alembic.ini`・`migrations/`: 明示MIGRATION_DATABASE_URLのみ使用、初期revision 0001_baseline。業務テーブルなし、Alembic管理テーブル以外のDDLなし、起動時migrationなし。実環境TLS・ロール分離/GRANT、migrationの本番手順/復旧は後続。
- `backend/scripts/inf005_smoke.py`: Windows Docker Desktopのlocal named pipeに限定した明示実行スモーク。INF-001確認済みdigest `sha256:00bac32e99d4924150fa2a55aa5ae7ef0cea493b04f9484af55219ca20152a57`。専用一時DBのみ、loopback動的port、架空データ、ランダム試験credential、stop/--rm。実DB試験の未実施を単体試験で代替しない。
- API正本OpenAPI 3.1/1.2.0不変、運用readinessの本文なし200/503、no-store、UUID、Cookieなしを維持。基盤対象のみ、RTMの製品Passは更新しない。

## STEP 3 初期検証（Linux x64隔離環境）

Python 3.14.11、uv 0.14.0、既存正式lockを使用。基準mainの対象ファイルを取得・SHA照合し作業。対象変更の検証結果（実DB/WindowsはNot Run）。

| 検査 | 期待 | 実結果 | 判定 |
|---|---|---|---|
| uv sync --locked --python 3.14.11 | 既存lockから再現 | 34 packages installed、終了0 | Pass |
| Ruff check / format check（app tests migrations scripts） | 無指摘、整形一致 | 全合格、17ファイル整形済み | Pass |
| mypy strict（同上） | 型エラーなし | 17ファイル成功 | Pass |
| pytest -q | 既存回帰と新規設定拒否テスト | 15 passed、既存HTTPX/TestClient警告1件（INF-008） | Pass |
| compileall | 構文エラーなし | 終了0 | Pass |
| alembic heads / history | 0001_baseline単一head | 一致、終了0 | Pass |
| MIGRATION_DATABASE_URL未設定 upgrade head | 非0、秘密なし失敗 | RuntimeError固定文言、期待通り非0 | Pass（接続前の異常） |
| 実Uvicorn loopback（URL未設定、Selector loop） | 503、空本文、no-store | 一致、起動プロセス停止 | Pass |
| uv lock --check / SHA256 | 正式lock不変 | 37 resolved、SHA256一致 | Pass |
| pip-audit 2.10.1 --strict --path .venv/lib/python3.14/site-packages | 既知脆弱性なし | No known vulnerabilities found、終了0 | Pass |
| Docker実DBスモーク | 17.12/空DB/upgrade・再実行・失敗/200・503・遅延・回復/停止削除 | 実行環境にDockerなし | Not Run（必須、STEP 4） |
| Windows上の上記手順 | 対象SHA・lock一致、実DB検証合格 | 未実施 | Not Run（必須、STEP 4） |

uv.lock SHA256: `2e7b709584cb2d5d71802430f8b57ef39e1aabbdafed8ca339484270329c9dc0`。初回Ruff/mypy/依存不備は修正して再試験。監査は実行時点・対象依存に限定、正式イメージスキャンはINF-015。

## 残存・引継ぎ

- STEP 4：Windows Docker Desktopにて実DBの全必須スモークを実行、対象SHA・結果・終了0・一時コンテナ削除を記録。失敗時は未完、原因修正後再試験。STEP 5責任者レビュー・正式承認は別。
- INF-006：Compose、DB非公開の統合起動。INF-007：設定/秘密・実環境接続方式。INF-008：HTTPX警告、正式品質。INF-010：結合DB分離、正式SQL/migrationテスト。INF-011：契約、INF-013〜016：証跡/CI/検査。Phase 4：既承認業務DDLと権限・実業務トランザクション。実AWS/契約/デプロイは別承認。
- F02限定のDraft PR、mainマージ・Issue Close未実施。必須検証の未実施は合格・正式承認としない。
