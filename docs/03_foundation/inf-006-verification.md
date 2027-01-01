# INF-006 Docker・Docker Compose基盤 検証記録

- Version: 0.1 / Status: Draft（STEP 3）
- Date: 2027-01-01 JST
- 管理: Issue #94 / WBS 3.6 / F02・F04・F05
- 基準main: `ab8c6bf84ad7e6c9009f6b19cf1c1f94d2ce6d21`
- 対象HEADはPR/Issueに記録する。

## STEP 2 意思決定

責任者全6件A（2027-01-01 JST）。単一Composeの3サービス、承認済みバージョン/Digest/lock、frontendのみloopback公開、DB/APIホスト非公開・同一originパス保持、依存起動/health・明示migration、Git管理外のローカル秘密・Named Volume、専用Draft PRと実測/回帰検証。AWS・契約変更・CD・業務実装・mainマージ・Issue Close対象外。

## STEP 3 構成・範囲

- `compose.yaml`：frontend/backend/db、applicationと内部databaseネットワーク、DBはfrontendとネットワークを共有しない。ホスト公開は127.0.0.1:3000のみ。初回起動はdb/backendのhealthに従い、frontendの単独healthはDB正常を意味しない。
- backend/frontend Dockerfile：INF-001の公式Digestとlinux/amd64、uv 0.14.0/既存正式lock、npm ci、Next.js build。アプリコンテナ非root実行、allowlist型.dockerignore。Next.jsのビルド依存もローカル用に保持する（正式イメージ最小化・スキャン・SBOM/ProvenanceはINF-015）。コンテナ内でのみ0.0.0.0へbind。正式デプロイ構成ではない。
- ローカル専用環境変数INF006_DB_PASSWORD（ランダムhex 64文字限定、正式設定INF-007）、秘密はbuild argsやGitへ入れない。DB初期化と同一試験用ロールでのmigration/readinessのみ。実環境権限・TLS・秘密管理は後続。
- Next.jsの実行時BACKEND_INTERNAL_ORIGIN（Compose=http://backend:8000）。実装済みGET /api/v1/healthのみ同一パスへ転送し、200/503、空本文、no-store、UUID、Cookieなしを確認。未設定・接続失敗・契約不一致は503。業務API・一般プロキシ・認証ヘッダー転送・Cookie/CSRFは未実装（INF-007/011以降）。OpenAPI正本不変。
- `scripts/inf006_smoke.py`：承認済みWindows Desktop named pipeに限定、固有名・一時的な架空秘密、Compose config --quiet、3サービス起動、コンテナ内ランタイム版照合、ホストポートinspect、同一origin正常/DB停止/復帰、明示migration、down/up後のrevision確認、最終down。ユーザーの既存プロジェクトやボリュームを削除しない。試験専用volumeとimageは保持し、秘密は一時ファイル終了時に破棄する。再利用目的ではなく保持確認用のため削除は別承認。Docker応答不能などで停止確認できなければFail。

## STEP 4 Windows実測手順（責任者PC）

対象コミットをクリーンcloneし、Docker Desktop起動済み・Windows PowerShellでリポジトリルートから実施する。実在のDB/実顧客データは使わない。3000ポートを他プロセスが利用している場合は停止し、他者のプロセスを無断停止しない。既存.env不要。実行前にホストのDocker endpoint/Compose版とHEAD・固定lockを照合する。

```powershell
git rev-parse HEAD
git status --short
docker --context desktop-linux version
docker --context desktop-linux compose version
Get-FileHash backend/uv.lock
Get-FileHash frontend/package-lock.json
uv run --no-project --python 3.14.11 python scripts/inf006_smoke.py
if ($LASTEXITCODE -ne 0) { throw 'INF-006 Compose smoke failed' }
git status --short
```

最終PASS、終了0、3サービスのhealth、DB/APIホスト非公開、frontend loopbackのみ、DB異常時503と復旧200、migration保持、全HTTP応答5秒未満、今回のコンテナ停止/削除を確認。試験用volumeの名前は出力するが削除しない。失敗時は出力（秘密は含めない）を共有して停止。コンテナ残存時はproject名・labelを読み取り照合し、別途指示なしで無関係なデータやボリュームを削除しない。実Dockerの合格は必須、Linuxホストの合成proxyテストや静的YAML検査で代替不可。

## 通常の開発起動（ローカルのみ）

STEP 4実測・正式承認後に利用する。旧データを再利用する場合は同じプロジェクト名・同じ.envを維持する。新規ローカル開発用の例：

```powershell
# リポジトリルート。未作成の場合のみ作成し、既存.envを上書きしない。
if (Test-Path .env) { throw 'Existing .env: verify before reuse' }
$bytes = New-Object byte[] 32
$rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
try { $rng.GetBytes($bytes) } finally { $rng.Dispose() }
$hex = [BitConverter]::ToString($bytes).Replace('-', '').ToLowerInvariant()
Set-Content -LiteralPath .env -Value "INF006_DB_PASSWORD=$hex" -Encoding ASCII
Remove-Variable hex,bytes
# desktop-linuxがローカルnamed pipeであることを確認し、既存プロジェクトと競合しない名前を利用
$endpoint = docker context inspect desktop-linux --format '{{.Endpoints.docker.Host}}'
if ($LASTEXITCODE -ne 0 -or $endpoint -ne 'npipe:////./pipe/dockerDesktopLinuxEngine') { throw 'Local Docker required' }
if (Test-Path Env:DOCKER_HOST) { throw 'Unset DOCKER_HOST first' }
if (Test-Path Env:INF006_DB_PASSWORD) { throw 'Unset ambient INF006_DB_PASSWORD first' }
docker --context desktop-linux compose -p inventory-local --env-file .env config --quiet
if ($LASTEXITCODE -ne 0) { throw 'Invalid config' }
docker --context desktop-linux compose -p inventory-local --env-file .env up -d --build --wait
if ($LASTEXITCODE -ne 0) { throw 'Startup failed' }
docker --context desktop-linux compose -p inventory-local --env-file .env exec -T backend alembic upgrade head
if ($LASTEXITCODE -ne 0) { throw 'Migration failed' }
curl.exe --fail -i http://127.0.0.1:3000/health
if ($LASTEXITCODE -ne 0) { throw 'Frontend health failed' }
curl.exe --fail -i http://127.0.0.1:3000/api/v1/health
if ($LASTEXITCODE -ne 0) { throw 'Backend readiness failed' }
docker --context desktop-linux compose -p inventory-local --env-file .env down
if ($LASTEXITCODE -ne 0) { throw 'Stop failed' }
```

各native commandの終了コードを確認し、失敗時は次へ進まない。通常停止はdown（-vなし）。実.envやURL、Compose configの展開結果・inspect全体を貼付/コミット禁止。秘密漏えいの可能性があるログ出力は禁止。DB用パスワード更新・volume削除は別途承認。正式環境管理はINF-007。

## 検証結果（STEP 3）

| 対象 | Linux実結果 | 判定 |
|---|---|---|
| uv 0.14.0 / CPython 3.14.11 | uv sync --locked --offline 34 packages、uv lock --check 37 packages、既存lock SHA256一致 | Pass |
| Ruff / format / mypy | app tests migrations scripts ../scripts、20ファイル、全合格 | Pass |
| pytest | 33 passed、既知HTTPX/TestClient警告1、5.47秒 | Pass |
| npm ci / npm ls | 初回offline cache不足失敗、通常のnpm ciで29 packages同期、既存lock一致 | Pass |
| TypeScript / Next.js build | typecheck・production build成功、/ と /health、/api/v1/health | Pass |
| 合成proxy Node test | 1/1（正常200/503・不正本文/Cookie/redirect・設定拒否・パス保持） | Pass |
| 実Next.js単体Smoke | 3/3、正常画面/health、接続先未設定503、server停止 | Pass |
| pip-audit 2.10.1 --strict / npm audit --audit-level=high | 既知脆弱性0、終了0 | Pass |
| 静的Compose/YAML | 3サービス、内部網分離、port公開、依存health、固定Digest、volume、lock、Dockerfile非root宣言 | Pass（静的のみ） |
| smokeスクリプト | LinuxではWindowsローカル限定条件が拒否、終了1を確認 | Pass（拒否動作のみ） |
| Compose CLI config/build/実DB/実通信/停止/保持 | 作業環境にDockerなし。STEP 4必須 | Not Run |

初回offline npm ciのキャッシュ不足は通常同期で解消。ESM型指定なしの直接TS import警告1と作業環境のnpm http-proxy警告は記録する（依存/lockを変更しない）。Windows固有の実測は別途必要。正式承認前、製品RTMの合格・業務テスト・Phase 4承認ではない。

## 残存・引継ぎ

INF-007：設定/秘密/一般API経路、認証・Cookie/CSRF実証。INF-008：既存HTTPX/TestClient警告・品質。INF-010/011：実DB結合・契約。INF-015：イメージ脆弱性、最小化、SBOM/Provenance。INF-014/016：CI/品質ゲート。AWS実行・契約変更・CDは別承認。
