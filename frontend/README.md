# Frontend

INF-004で Next.js / App Router / TypeScript strict の初期開発基盤を構築します。業務画面・認証・業務API通信・正式CIは未構築です。INF-006のDockerと実DB readiness転送はSTEP 5修正後の実Docker再検証合格・正式承認済み（PR #111、mainマージ済み）です。

## 起動・停止

Windows PowerShell / Cursorで、対象ブランチを取得したリポジトリルートから実行します。既存の作業は上書きせず、必要なら一時cloneを利用してください。

INF-001採用版の Node.js 24.24.0 と npm 11.21.3 を使用し、PRまたは承認記録に記載された対象HEADの40桁SHAを事前に取得します。対象が異なる場合、コマンドが失敗した場合は後続を実行せず、原因を報告します。

### 1. 対象・依存・型・監査の確認

```powershell
function Invoke-CheckedNative {
    param([string]$Program, [string[]]$CommandArgs)
    & $Program @CommandArgs
    if ($LASTEXITCODE -ne 0) { throw "$Program failed: $LASTEXITCODE" }
}

function Assert-Port3000Free {
    $listeners = @(Get-NetTCPConnection -State Listen -ErrorAction Stop |
        Where-Object LocalPort -eq 3000)
    if ($listeners.Count -ne 0) { throw 'Port 3000 is in use; investigate without stopping unrelated processes' }
}

& {
    $expectedHead = Read-Host 'PR / approved record target HEAD (40 hex characters)'
    if ($expectedHead -notmatch '^[0-9a-fA-F]{40}$') { throw 'Invalid expected HEAD' }
    $head = git rev-parse HEAD
    if ($LASTEXITCODE -ne 0 -or $head -ne $expectedHead) { throw 'HEAD mismatch' }
    $changes = git status --short
    if ($LASTEXITCODE -ne 0 -or $changes) { throw 'Git working tree is not clean' }
    Set-Location -LiteralPath frontend -ErrorAction Stop
    Get-Item package.json, package-lock.json -ErrorAction Stop | Out-Null
    if ((node --version) -ne 'v24.24.0' -or $LASTEXITCODE -ne 0) { throw 'Node version mismatch' }
    if ((npm.cmd --version) -ne '11.21.3' -or $LASTEXITCODE -ne 0) { throw 'npm version mismatch' }
    $expectedLock = '842907ecda00909ae353239306516586868e2b6c0d4aac79656ae477d8f40fd3'
    $before = (Get-FileHash package-lock.json -Algorithm SHA256).Hash
    if ($before -ne $expectedLock) { throw 'Lockfile hash mismatch' }
    Invoke-CheckedNative 'npm.cmd' @('ci')
    Invoke-CheckedNative 'npm.cmd' @('ls','--depth=0')
    Invoke-CheckedNative 'npm.cmd' @('run','typecheck')
    Invoke-CheckedNative 'npm.cmd' @('audit','--audit-level=high')
    if ($before -ne (Get-FileHash package-lock.json -Algorithm SHA256).Hash) { throw 'Lockfile changed' }
    Assert-Port3000Free
}
```

### 2. 開発モード

- 同じ frontend ディレクトリで `Assert-Port3000Free` の成功を確認し、`npm.cmd run dev` を実行。Ready と loopback:3000 の表示を確認する。起動失敗・別ポートの場合はテストを進めない。
- ブラウザで http://127.0.0.1:3000/ の見出し・業務機能未提供の本文を確認。別PowerShellで**同じcloneのfrontend**へ移動し、`npm.cmd run test:smoke` を実行。3件合格・終了コード0を確認する。
- 起動側で Ctrl+C（バッチの終了確認が表示されれば終了を選択）。PowerShellに戻り `Assert-Port3000Free` を実行。待受が残る場合は原因を調べ、無関係なプロセスは停止しない。

### 3. 本番ビルドとローカル本番モード

開発停止・ポート解放を確認してから、改めて本番ビルドを行う。

```powershell
& {
    Assert-Port3000Free
    Invoke-CheckedNative 'npm.cmd' @('run','build')
    Assert-Port3000Free
    npm.cmd run start
    if ($LASTEXITCODE -ne 0) { throw 'Production server exited with an error' }
}
```

Ready と loopback:3000 を確認し、開発時と同様にブラウザ目視と別PowerShellでのSmoke 3件・終了コード0を確認。Ctrl+Cで停止しポート解放を確認する。中断終了コードは停止操作として記録し、意図しない起動エラーと区別する。最終確認：

```powershell
& {
    Assert-Port3000Free
    Invoke-CheckedNative 'npm.cmd' @('audit','--audit-level=high')
    if ((Get-FileHash package-lock.json -Algorithm SHA256).Hash -ne '842907ecda00909ae353239306516586868e2b6c0d4aac79656ae477d8f40fd3') { throw 'Lockfile changed' }
    $expectedHead = Read-Host 'Same target HEAD (40 hex characters)'
    if ($expectedHead -notmatch '^[0-9a-fA-F]{40}$') { throw 'Invalid expected HEAD' }
    $head = git rev-parse HEAD
    if ($LASTEXITCODE -ne 0 -or $head -ne $expectedHead) { throw 'HEAD mismatch' }
    Write-Output "HEAD: $head"
    $changes = git status --short
    if ($LASTEXITCODE -ne 0 -or $changes) { throw 'Git working tree is not clean' }
    Write-Output 'PASS'
}
```

最終HEADを事前の対象SHAと照合する。証跡は環境・対象SHA・期待/実結果・各モードの起動停止/画面確認・未実施理由を残す。公開記録には秘密・個人パス・生ログを転記しない。

## 構成・契約

- src/app/：App Router、最小トップ画面。
- src/app/health/route.ts：GET /health は Next.js プロセス単体の確認。HTTP 200、本文なし、no-store、認証不要。DB/FastAPIの正常性または業務利用可否は表さない。
- tests/smoke.test.mjs：Node標準テストランナーによる起動中のHTTP Smoke。正式テスト基盤はINF-009/012で導入。
- package.json と package-lock.json：正式な固定依存。依存の変更は互換性・監査・再試験を伴う変更管理に従う。next-env.d.ts と .next はNext.jsによる生成物。next-env.d.ts は環境に応じて再生成されるため frontend/.gitignore で除外し、typecheck は next typegen で型を生成してから実行する。ビルド生成物も除外する。
- Next.jsによる追加AGENTS.md生成・エージェント向け更新案内は無効化し、リポジトリルートの承認済みAGENTS.mdと依存変更管理を維持する。npm auditは無効化しない。
- ブラウザAPIは同一オリジンの相対パス /api/v1/* を維持する。ルーティング/実行時内部通信・環境変数・Cookie/CSRF実検証はINF-006/007。INF-006では実装済みGET /api/v1/healthに限定して同一パスで内部へ転送し、接続先未設定・異常時は503（空本文・no-store・UUID・Cookieなし）。固定形式のサーバーログで upstream/fallback と応答UUIDを区別し、秘密・接続先・例外内容は記録しない。業務APIは実装しない。FastAPIのDB readiness契約は変更しない。

正式Lint・コンポーネントテストはINF-009、API契約/型生成はINF-011、E2EはINF-012、CI・正式セキュリティ検査はINF-014/015/016。未実施はNot Runとし、製品品質やAWSデプロイの承認とはしません。

[開発ルール](../docs/03_foundation/development-rules.md) / [INF-004検証記録](../docs/03_foundation/inf-004-verification.md)

## INF-006 ローカルCompose（Approved）

BACKEND_INTERNAL_ORIGINはサーバー実行時の設定（Compose内はhttp://backend:8000）。ビルド時のNEXT_PUBLIC_変数は使用しない。スタンドアロンの従来のSmoke Testは接続先未設定503が期待値、proxy合成試験は `node --test tests/health-proxy.test.mjs`。実DB・Compose検証は[INF-006検証記録](../docs/03_foundation/inf-006-verification.md)を参照。

## INF-007 設定・通信契約（Approved）

2027-01-02 JST、STEP 5修正後の必須再検証合格・正式承認済み。PR #112のmainマージは別承認。

ブラウザは相対パス `/api/v1/*`、実装済み転送はhealth限定。サーバー実行時の `BACKEND_INTERNAL_ORIGIN` はComposeで固定、単独試験では明示loopbackポートのみ許可。不正・未設定は通信せず503。異常upstream応答は全量蓄積せず早期拒否・stream中断する。Cookie/CSRFは設計確認のみで、Local/CIの認証試験もHTTPS必須（HTTP healthは認証合格ではない）。認証や任意パスの転送は未実装。ローカルnpmの型生成・build・start前には `$env:NEXT_TELEMETRY_DISABLED = "1"` を設定し、外部テレメトリー送信を行わない。Dockerfileでは既に無効化済み。 詳細は[INF-007検証記録](../docs/03_foundation/inf-007-verification.md)。
