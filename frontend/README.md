# Frontend

INF-004で Next.js / App Router / TypeScript strict の初期開発基盤を構築します。業務画面・認証・API通信・実DB・Docker・正式CIは未構築です。

## 起動・停止

Windows PowerShell / Cursorで、対象ブランチを取得したリポジトリルートから実行します。既存の作業は上書きせず、必要なら一時cloneを利用してください。

INF-001採用版の Node.js 24.24.0 と npm 11.21.3 を使用し、対象SHAと版を確認します。コマンドが失敗した場合は後続を実行せず、原因を報告します。

```powershell
function Invoke-CheckedNative {
    param([string]$Program, [string[]]$CommandArgs)
    & $Program @CommandArgs
    if ($LASTEXITCODE -ne 0) { throw "$Program failed: $LASTEXITCODE" }
}

& {
    Invoke-CheckedNative 'git' @('rev-parse','HEAD')
    Set-Location -LiteralPath frontend -ErrorAction Stop
    Get-Item package.json, package-lock.json -ErrorAction Stop | Out-Null
    if ((node --version) -ne 'v24.24.0' -or $LASTEXITCODE -ne 0) { throw 'Node version mismatch' }
    if ((npm.cmd --version) -ne '11.21.3' -or $LASTEXITCODE -ne 0) { throw 'npm version mismatch' }
    $before = (Get-FileHash package-lock.json -Algorithm SHA256).Hash
    Invoke-CheckedNative 'npm.cmd' @('ci')
    Invoke-CheckedNative 'npm.cmd' @('run','typecheck')
    Invoke-CheckedNative 'npm.cmd' @('run','build')
    Invoke-CheckedNative 'npm.cmd' @('audit','--audit-level=high')
    if ($before -ne (Get-FileHash package-lock.json -Algorithm SHA256).Hash) { throw 'Lockfile changed' }
}
```

同じ frontend ディレクトリで `npm.cmd run dev` を実行し、ブラウザで http://127.0.0.1:3000/ を確認します（業務機能は未提供）。別PowerShellの同じ frontend で `npm.cmd run test:smoke` を実行してください。終了コード0を確認し、起動側で Ctrl+C、終了後にポート3000が当該プロセスで待受していないことを確認します。

開発サーバー停止後、`npm.cmd run build` が成功したことを確認して `npm.cmd run start` で本番ビルドのローカル起動を行い、同じ Smoke を再実行して停止します。ポート競合時は既存プロセスを勝手に停止せず、原因を確認してください。

## 構成・契約

- src/app/：App Router、最小トップ画面。
- src/app/health/route.ts：GET /health は Next.js プロセス単体の確認。HTTP 200、本文なし、no-store、認証不要。DB/FastAPIの正常性または業務利用可否は表さない。
- tests/smoke.test.mjs：Node標準テストランナーによる起動中のHTTP Smoke。正式テスト基盤はINF-009/012で導入。
- package.json と package-lock.json：正式な固定依存。依存の変更は互換性・監査・再試験を伴う変更管理に従う。next-env.d.ts と .next はNext.jsによる生成物。next-env.d.ts は環境に応じて再生成されるため frontend/.gitignore で除外し、typecheck は next typegen で型を生成してから実行する。ビルド生成物も除外する。
- Next.jsによる追加AGENTS.md生成・エージェント向け更新案内は無効化し、リポジトリルートの承認済みAGENTS.mdと依存変更管理を維持する。npm auditは無効化しない。
- ブラウザAPIは同一オリジンの相対パス /api/v1/* を維持する。ルーティング/実行時内部通信・環境変数・Cookie/CSRF実検証はINF-006/007。初期基盤ではAPIを偽装せず /api/v1/health は404。FastAPIのDB readiness契約は変更しない。

正式Lint・コンポーネントテストはINF-009、API契約/型生成はINF-011、E2EはINF-012、CI・正式セキュリティ検査はINF-014/015/016。未実施はNot Runとし、製品品質やAWSデプロイの承認とはしません。

[開発ルール](../docs/03_foundation/development-rules.md) / [INF-004検証記録](../docs/03_foundation/inf-004-verification.md)
