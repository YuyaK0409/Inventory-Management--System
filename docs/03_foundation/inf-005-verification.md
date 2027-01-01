# INF-005 PostgreSQL・マイグレーション基盤 検証記録

- Version: 0.4 / Status: Approved（STEP 5全6件A・最終再検証合格、F02限定）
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

- STEP 4修正前およびSTEP 5最終修正後Windows実DB・品質検証は下記の通り合格。途中の失敗・未実行は履歴として区別する。
- INF-006：Compose、DB非公開の統合起動。INF-007：設定/秘密・実環境接続方式。INF-008：HTTPX警告、正式品質。INF-010：結合DB分離、正式SQL/migrationテスト。INF-011：契約、INF-013〜016：証跡/CI/検査。Phase 4：既承認業務DDLと権限・実業務トランザクション。実AWS/契約/デプロイは別承認。
- F02限定のDraft PR、mainマージ・Issue Close未実施。必須検証の未実施は合格・正式承認としない。

## STEP 4 Windows実測（責任者提供出力、2027-01-01 JST）

対象HEAD `4c0dcbc25338ac5249cdd8ac8495e3ef0e579053`。Windows amd64、Docker Desktop 4.103.0/Engine 29.10.2、desktop-linux Linux amd64。Python 3.14.11/uv 0.14.0、36 packages同期、正式lock SHA256前後一致。実DBスモーク最終PASS/終了0、個別13/13（最終集約行を除く）。PostgreSQL 17.12/空DB、upgrade/current/再upgrade、未存在revision・誤認証のmigration非0、一時コンテナstop/削除確認。実DB＋TestClientで正常200 0.026秒、誤認証503 0.020秒、復帰200 0.022秒、pause時503 2.023秒、再開200 0.026秒、停止後503 2.013秒。全件5秒未満。修正前正常DB時の実Uvicorn HTTPは未実施。

Ruff/format/mypy 17ファイル合格、pytest 15 passed・既存HTTPX/TestClient警告1件、Alembic単一head 0001_baseline、pip-audit既知脆弱性0、lock check成功、HEAD一致、Git変更なし、inf005コンテナ一覧空、最終PASS。証跡は責任者提示コンソール出力の要約であり、AI側がWindows実行したものではない。

## STEP 5 最終レビュー対応（2027-01-01 JST）

[レビュー指摘R01〜R06](https://github.com/YuyaK0409/Inventory-Management--System/pull/110#issuecomment-8280472418)に対し責任者全6件A。R06は必要な再検証合格を条件とする正式承認。

- R01：明示単一host/port・非空認証・簡易識別子、URL query/PG*環境変数の拒否、Psycopg個別接続引数で上書きを防止。スモークでは専用プロセス限りの環境分離。実環境TLS/Secrets、より広い接続設定はINF-007。
- R02：current出力の期待revision、再upgrade/未存在revision/誤認証後の管理スキーマ・履歴1行不変を確認。業務DDLや意図的DDL途中失敗/rollbackはINF-010/Phase 4。
- R03：固有ラベル/完全IDで一時コンテナを識別し、起動失敗も含むfinallyで停止・削除確認。未起動/停止済みの当該一時コンテナのみrm -v、曖昧な識別は拒否。起動失敗・曖昧な識別などの回帰は偽Docker応答で検証、実Dockerではない。Docker/プロセス強制終了等でcleanup確認できない場合はFail、手動照合を要求。
- R04：実UvicornをOS割当loopback portで起動、実HTTP 200・空本文・no-store・Cookieなし・UUID・5秒未満と停止確認をスモークに追加。正常DB実HTTPはWindows再試験必須。Linuxで実Uvicorn異常時を閉じた専用loopback portで試験し、200でない場合を拒否することを確認。既知警告はINF-008。
- R05/R06：修正前の合格証跡と修正後の結果を区別し記録する。正本OpenAPI/RTM製品判定/lockに変更なし。変更後の実DB検証に影響するためWindows STEP 5再試験が通るまでDraft。F02限定。AWS/契約変更・mainマージ・Closeなし。

修正後Linux x64：固定Python 3.14.11/uv 0.14.0によるuv sync、Ruff/format/mypy（19ファイル）、pytest 32 passed・既知警告1、compileall、alembic heads/history、uv lock --check・SHA256不変。Dockerは利用不可のため修正後の実DB・Windows・正常DBの実HTTPはNot Run。対象SHAはPR/Issueへ記録。pip-audit 2.10.1 --strict（Linux仮想環境）は既知脆弱性0件・終了0。正式イメージ監査はINF-015。

必要な再検証：同一修正HEADをWindowsで取得し、固定lock同期、Ruff/format/mypy/pytest・pip-audit・実DBスモークを再実行し終了0、実Uvicorn正常DBのHTTP 200・停止、migration/schema/履歴不変、専用コンテナ削除を照合する。修正後Windowsが合格してから正式承認する。

### STEP 5 Windows再検証1回目の異常と再修正

対象 `b75e4d795d09b9227edaae4d948c01318c5eda47`。責任者Windows出力：固定lock同期36 packages、Ruff/format/mypy 19ファイル成功、pytest 31 passed / 1 failed / 1既知警告。実Uvicorn異常検出は想定どおり503を検出しSmokeFailureとなったが、TemporaryDirectory削除時にserver.logがWindowsで共有違反（WinError 32）となり、期待例外を上書きした。ファイルを保持したプロセスの特定は未確認。テストで停止したため実DBスモーク・Windows最終監査は今回未実施。

R04の実HTTP検証は同一の試験プロセス内でUvicorn Server.serveをSelector loop上に起動し、事前bindしたOS割当loopbackソケットにHTTPX AsyncClient（trust_env=False）で実HTTPを送る方式に修正。ログファイル・Uvicorn子プロセスを使わず、finallyで終了要求・task完了・待受停止確認、DATABASE_URL復元。実DB正常時のHTTP 200判定は維持する。既存の異常検出回帰と、合成probeによる実Uvicorn HTTP成功/停止・設定復元回帰を追加確認する（後者は実DB成功ではない）。

再修正後Linux：Ruff/format/mypy（19ファイル）、pytest 33 passed・既知警告1、compileall、Alembic単一head、lock・監査を再検証。修正後Windowsの全必須検査はNot Run。正式承認は保留。前回失敗時の親子プロセス残存は責任者PCで読み取り確認し、他プロセスは無断停止しない。対象SHAはPR/Issueで記録。

## STEP 5 最終再検証・正式承認（2027-01-01 JST）

責任者提供のWindows PowerShell実行結果を対象コードHEAD `7b37e44fbdc097756d58ee2e0e6835ff3cc3aa8c` と照合。fast-forward取得、固定lockから同期済み、最終lock照合成功、作業ツリー変更なし。前回のWinError 32再発なし。

| 必須検証 | 実結果 | 判定 |
|---|---|---|
| Ruff check / format | 全合格、19ファイル整形済み | Pass |
| mypy | 19ソースファイル型エラーなし | Pass |
| pytest | 33 passed、既知警告1件、6.14秒 | Pass |
| 実PostgreSQL 17.12 / migration | 空DB、upgrade/current/再upgrade、未存在revision・誤認証失敗検出、管理スキーマと履歴不変 | Pass |
| 実DB＋TestClient readiness | 正常200: 0.027秒、誤認証503: 0.027秒、復帰200: 0.023秒、pause時503: 2.020秒、再開200: 0.023秒、停止後503: 2.018秒 | Pass |
| 実Uvicorn＋PostgreSQL HTTP | HTTP 200: 0.025秒、待受停止確認 | Pass |
| 専用一時コンテナ | 停止・削除確認、最終一覧該当なし | Pass |
| 実DBスモーク集計 | 個別16/16（最終集約行除く）、全応答5秒未満、最終PASS | Pass |
| pip-audit 2.10.1 --strict | No known vulnerabilities found | Pass |
| uv lock --check / SHA256 | 37 packages解決、正式lock不変 | Pass |
| HEAD / Git / 総合 | 対象SHA一致、Git変更なし、最終PASS | Pass |

uv.lock SHA256: `2e7b709584cb2d5d71802430f8b57ef39e1aabbdafed8ca339484270329c9dc0`。証跡は責任者提供出力の要約であり、AI側のWindows実行ではない。前回失敗時の旧プロセス個別照合は出力に含まれないため確認済みとはしない（今回のUvicorn停止・コンテナ削除は確認済み）。必要に応じ責任者PCで読み取り確認を継続し、他プロセスを無断停止しない。

**正式承認（Approved）**：責任者STEP 5全6件Aの条件付き承認に基づき、上記必須再検証の合格をもってINF-005のF02対象成果物を正式承認する。修正履歴中のNot Run・保留は過去時点の記録で、この最終判定により更新する。既知HTTPX/TestClient非推奨警告1件はINF-008へ引継ぎ。INF-006/007/008/010/011/013〜016、業務DDL・実環境権限等の後続事項は前記の通り。製品RTMの合格・Phase 4承認・AWS実行承認ではない。承認記録の追記は文書のみとし、検証対象コード・lock・OpenAPI正本を変更しない。PR #110のmainマージ、Issue #93 Close、Projects完了処理、AWS作成/変更/削除・契約変更は未実施。
