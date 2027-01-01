# Backend

INF-003で FastAPI の初期基盤を構築します。業務API・認証・実DB・Docker・正式CIは未構築です。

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
    Invoke-CheckedNative 'uv' @('run','--locked','uvicorn','app.main:app','--host','127.0.0.1','--port','8000','--reload')
}
```

別のPowerShellで `curl.exe -i http://127.0.0.1:8000/api/v1/health` を実行します。DB未構築の初期状態では **503、空本文、Cache-Control: no-store、X-Request-ID（UUID）、Set-Cookieなし** が期待結果です。503を運用readiness合格とはみなしません。ブラウザで `http://127.0.0.1:8000/docs` を開くと開発用Swagger UI、`/openapi.json` で実装生成スキーマを確認できます。HTTP 200と画面視認は別の証跡とします。設計正本は [OpenAPI](../docs/02_basic_design/openapi.yaml) であり上書きしません。Swagger UIなどはローカル開発限定、外部公開・本番のdocs制御はINF-006/007以降の環境設計で管理します。Ctrl+Cで開発サーバーを停止し、起動したプロセスの終了・loopbackの応答停止を確認します。他プロセスを無断停止しません。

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

Linuxでは監査パスを `.venv/lib/python3.14/site-packages` とします。同期・検査前後の `uv.lock` SHA256の全値一致、必須コマンドの終了コード0、対象SHAと追跡変更なしを確認します。テスト用の依存差し替えで200を確認し、実DBの成功はINF-005/006で検証します。HTTPX/TestClientの非推奨警告は抑制せず、INF-008で対応を検討します。

## 構成・制約

- app/main.py：アプリ起点、app/api/v1：バージョン付きルーティング、app/core：共通処理。
- HTTP例外境界はRequest IDをサーバーで生成し、未処理例外は固定の安全なProblem本文・相関IDを返します。例外メッセージを再送出・記録しません。応答開始後は再応答せず安全な例外で中断します。包括的な業務エラー・ログマスキング・アクセスログ・ストリーミング運用は後続設計/実装で検証します。
- tests/：初期health契約・実Uvicornログ回帰テスト（loopbackの空きポート、試験専用ルートと架空値のみ）。migrations/：INF-005で整備。
- pyproject.toml / uv.lock / .python-version：正規依存・Python固定。実環境設定や秘密値はコミットしない。
- 本基盤のテストは製品の業務・認証・実DB・SLOの合格を意味しない。Ruff/mypy/pytestの正式品質ゲートはINF-008、契約統合はINF-011、CIはINF-014で構築。

参照：[開発ルール](../docs/03_foundation/development-rules.md)、[技術バージョン一覧](../docs/03_foundation/development-versions.md)、[INF-003検証記録](../docs/03_foundation/inf-003-verification.md)。
