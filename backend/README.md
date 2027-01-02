# Backend

INF-003のFastAPI初期基盤に、INF-005でPostgreSQL接続とAlembic初期履歴を追加します（最終実DB再検証合格・F02対象成果物正式承認済み、2027-01-01 JST）。業務API・認証・業務テーブル・正式CIは未構築です。INF-006のCompose/DockerfileはSTEP 5修正後のWindows実Docker再検証合格・正式承認済み（PR #111、mainマージ済み）です。

## 起動・停止

Windows PowerShell / Cursorで、対象ブランチを取得した**リポジトリルート**から実行します。既存作業を破壊せず、必要なら専用の一時cloneを使います。INF-001の指定版（uv 0.14.0、CPython 3.14.11）を用います。指定版・対象コミットの不一致は責任者へ報告し停止してください。

```powershell
function Invoke-CheckedNative {
    param([string]$Program, [string[]]$CommandArgs)
    & $Program @CommandArgs
    if ($LASTEXITCODE -ne 0) { throw "$Program failed: $LASTEXITCODE" }
}

& {
    Invoke-CheckedNative 'git' @('rev-parse','HEAD')
    Set-Location -LiteralPath backend -ErrorAction Stop
    Get-Item pyproject.toml, uv.lock -ErrorAction Stop | Out-Null
    Invoke-CheckedNative 'uv' @('--version')
    Invoke-CheckedNative 'uv' @('python','find','3.14.11')
    $before = (Get-FileHash uv.lock -Algorithm SHA256).Hash
    Invoke-CheckedNative 'uv' @('sync','--locked','--python','3.14.11')
    Invoke-CheckedNative 'uv' @('lock','--check')
    $after = (Get-FileHash uv.lock -Algorithm SHA256).Hash
    if ($before -ne $after) { throw "Lockfile changed" }
    Write-Output "Lockfile SHA256: $after"
    Invoke-CheckedNative 'uv' @('run','--locked','uvicorn','app.main:app','--host','127.0.0.1','--port','8000','--loop','app.core.loop:new_selector_loop','--reload')
}
```

別のPowerShellで `curl.exe -i http://127.0.0.1:8000/api/v1/health` を実行します。DATABASE_URL未設定・DB異常時は **503、空本文、Cache-Control: no-store、X-Request-ID（UUID）、Set-Cookieなし** が期待結果です。503を運用readiness合格とはみなしません。ブラウザで `http://127.0.0.1:8000/docs` を開くと開発用Swagger UI、`/openapi.json` で実装生成スキーマを確認できます。HTTP 200と画面視認は別の証跡とします。設計正本は [OpenAPI](../docs/02_basic_design/openapi.yaml) であり上書きしません。Swagger UIなどはローカル開発限定、外部公開・本番のdocs制御はINF-006/007以降の環境設計で管理します。Ctrl+Cで開発サーバーを停止し、起動したプロセスの終了・loopbackの応答停止を確認します。他プロセスを無断停止しません。

## 初期検証

必ず `backend/`（pyproject.toml/uv.lockが存在する場所）で、起動手順の関数を定義してから実行します。別PowerShellでは関数を再定義してください。nativeコマンドが失敗した場合はそこで停止します。

```powershell
& {
    Get-Item pyproject.toml, uv.lock -ErrorAction Stop | Out-Null
    $before = (Get-FileHash uv.lock -Algorithm SHA256).Hash
    Invoke-CheckedNative 'uv' @('lock','--check')
    Invoke-CheckedNative 'uv' @('run','--locked','ruff','check','app','tests')
    Invoke-CheckedNative 'uv' @('run','--locked','ruff','format','--check','app','tests')
    Invoke-CheckedNative 'uv' @('run','--locked','mypy','app','tests')
    Invoke-CheckedNative 'uv' @('run','--locked','python','-m','pytest','-q')
    Invoke-CheckedNative 'uv' @('run','--locked','python','-m','compileall','-q','app','tests')
    Invoke-CheckedNative 'uvx' @('--python','3.14.11','pip-audit@2.10.1','--strict','--path','.venv\Lib\site-packages')
    $after = (Get-FileHash uv.lock -Algorithm SHA256).Hash
    if ($before -ne $after) { throw "Lockfile changed" }
    Write-Output "Lockfile SHA256: $after"
    Invoke-CheckedNative 'git' @('rev-parse','HEAD')
    Invoke-CheckedNative 'git' @('status','--short')
}
```

Linuxでは監査パスを `.venv/lib/python3.14/site-packages` とします。同期・検査前後の `uv.lock` SHA256の全値一致、必須コマンドの終了コード0、対象SHAと追跡変更なしを確認します。単体テストの依存差し替えによる200と、下記実DBスモークの200は別の証跡です。HTTPX/TestClientの非推奨警告は抑制せず、INF-008で対応を検討します。

## 構成・制約

- app/main.py：アプリ起点、app/api/v1：バージョン付きルーティング、app/core：共通処理。
- HTTP例外境界はRequest IDをサーバーで生成し、未処理例外は固定の安全なProblem本文・相関IDを返します。例外メッセージを再送出・記録しません。応答開始後は再応答せず安全な例外で中断します。包括的な業務エラー・ログマスキング・アクセスログ・ストリーミング運用は後続設計/実装で検証します。
- tests/：初期health契約・実Uvicornログ回帰テスト（loopbackの空きポート、試験専用ルートと架空値のみ）。migrations/：Alembic初期履歴、業務DDLなし。
- pyproject.toml / uv.lock / .python-version：正規依存・Python固定。実環境設定や秘密値はコミットしない。
- 本基盤のテストは製品の業務・認証・実DBの全品質・SLOの合格を意味しない。Ruff/mypy/pytestの正式品質ゲートはINF-008、契約統合はINF-011、CIはINF-014で構築。

参照：[開発ルール](../docs/03_foundation/development-rules.md)、[技術バージョン一覧](../docs/03_foundation/development-versions.md)、[INF-003検証記録](../docs/03_foundation/inf-003-verification.md)。

## INF-005 PostgreSQL/Alembic（Approved・PR #110 mainマージ済み）

- `DATABASE_URL` と `MIGRATION_DATABASE_URL` は別のプロセス環境変数。形式は `postgresql+psycopg://<user>:<password>@<host>:<port>/<database>`（構文例のみ、実値はGit/ログ/Issueに残さない）。未設定・不正時はfail closed。明示的な単一host/port（1〜65535）、簡易識別子のuser/database、非空パスワードを要求する。URL queryと環境のPG*（libpq暗黙設定）はこの基盤段階では受け付けない。より広い命名/TLSなどの実環境設定は後続で承認・検証する。readiness接続はPsycopgに個別引数を渡す。環境変数の自動読込・共有DBへの接続はしない。正式環境設定・TLS verify-full・DB権限・業務セッション管理はINF-007/010・Phase 4以降で承認済み設計に従う。
- HealthはPsycopgの非同期接続でSELECT 1を実行する。接続2秒、statement_timeout 1秒、既存の協調的全体タイムアウト4秒（実測は5秒未満が必須）。応答は200/503・空本文・no-store・UUIDのX-Request-ID、Cookieなし。WindowsでPsycopg非同期I/Oを使用するため起動時は明示的Selector loopを指定する。SQLAlchemyのasyncio extraは未承認greenletが必要になるため導入せず、固定lockを維持した。
- AlembicはSQLAlchemyの同期接続を使用し、明示されたマイグレーション用URLのみ使用する。履歴は `0001_baseline`（業務DDLなし、Alembic管理テーブルのみ）。アプリ起動時に自動migration/create_allをしない。業務DDL、所有者/GRANT、TLS、バックアップ・復元・実データ移行は後続工程。実環境や共有DBに対するupgrade/downgradeは本タスクで実施しない。

### Windows専用ローカル実DBスモーク

Docker Desktopを起動し、既承認のローカルdesktop-linuxコンテキストとWindows named pipeを使用する。AWS、外部DB、既存DB、固定ポートへの接続は不要。下記は **backend/** で実行（対象SHAとlock SHAは先に照合）。

```powershell
uv run --locked python -m scripts.inf005_smoke
if ($LASTEXITCODE -ne 0) { throw 'INF-005 real DB smoke failed' }
```

スクリプトはINF-001のPostgreSQL 17.12公式digestをpull/照合し、ランダム名の一時コンテナをloopback動的ポート・ランダム試験用パスワードで起動。実PostgreSQLバージョン/空DB、upgrade/current（出力のrevisionまで）/再upgrade、未存在revision・誤認証失敗、再実行・各失敗後の管理テーブルと履歴1行不変、readiness 200/503、実UvicornのOS割当loopbackポートからのHTTP 200と停止（同一スモークプロセス内のSelector loopで起動、ログファイルや子プロセスを作らず、終了時にserve taskと待受停止を確認）、停止時503、pause/unpauseでタイムアウトと回復を検証する。スクリプトのプロセス内だけPG*を除外し、親シェルの環境は変更しない。生成された接続情報は表示しない。試験専用の同一ロールを使用（正式ロール分離・権限検証ではない）。起動コマンドをfinallyの保護下に置き、固有ラベルと完全なIDで今回のコンテナだけを特定する。pause状態ならunpauseし、稼働中はstop/--rm、停止済み・未起動ならその専用コンテナだけrm -vを行う。識別が曖昧、Docker応答不能、強制終了等で削除確認できない場合は不合格とし、表示された専用名・ラベルに基づき責任者が確認する。無関係なコンテナやvolumeは削除しない。取得済みイメージは残す。
テストが失敗したら未完とし、PASS最終行と終了0、秘密を含まない個々の結果を記録する。実DBの試験はローカル単体/結合スモークであり、製品・正式CI・AWSリリース合格ではない。

[INF-005検証記録](../docs/03_foundation/inf-005-verification.md)

## INF-006 ローカルCompose（Approved）

コンテナ内のみ8000へbind、ホストに公開しません。DB正常時のみreadiness 200。明示的なAlembic upgradeはbackendサービス内で実行し、自動migrationしません。Compose起動停止・ローカル専用設定と実測手順は[INF-006検証記録](../docs/03_foundation/inf-006-verification.md)を参照。

## INF-007 設定・通信契約（Approved）

2027-01-02 JST、STEP 5修正後の必須再検証合格・正式承認済み。PR #112のmainマージは別承認。

実行時の `DATABASE_URL` と明示migration専用の `MIGRATION_DATABASE_URL` を区別し、未設定・不正時はfail closed。ローカルComposeのみ同じ試験用ロールを使用する。正式環境のロール分離・TLS・Secrets Managerは後続工程。単独起動時は設定不備でもreadiness 503を返し、Composeの必須設定・ネットワーク属性は起動前検証で防ぎ、試験preflight不合格ならup/downしない。秘密ファイル・認証情報はGit/Docker buildに含めない。 詳細は[INF-007検証記録](../docs/03_foundation/inf-007-verification.md)。
