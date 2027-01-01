# INF-006 Docker・Docker Compose基盤 検証記録

- Version: 1.0 / Status: Approved（STEP 6最終再検証合格・正式承認済み）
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

STEP 6最終再検証・正式承認済みのローカル専用手順。専用スクリプトで各実行時にWindowsのローカルnamed pipe、Docker/Compose環境変数による上書き、秘密ファイルの単一キー・64桁hexを検査する。新規cloneでは初回のみinitを実行し、既存.envは上書きしない。同じclone・同じ.envを維持する（cloneの絶対パス由来の固有project名）。旧手順の汎用inventory-local projectと既存Volumeは採用・削除しない。

```powershell
# 新規cloneの初回のみ
uv run --no-project --python 3.14.11 python scripts/inf006_smoke.py --local init
if ($LASTEXITCODE -ne 0) { throw 'Init failed' }
uv run --no-project --python 3.14.11 python scripts/inf006_smoke.py --local up
if ($LASTEXITCODE -ne 0) { throw 'Startup failed' }
uv run --no-project --python 3.14.11 python scripts/inf006_smoke.py --local migrate
if ($LASTEXITCODE -ne 0) { throw 'Migration failed' }
curl.exe --fail -i http://127.0.0.1:3000/health
if ($LASTEXITCODE -ne 0) { throw 'Frontend health failed' }
curl.exe --fail -i http://127.0.0.1:3000/api/v1/health
if ($LASTEXITCODE -ne 0) { throw 'Backend readiness failed' }
uv run --no-project --python 3.14.11 python scripts/inf006_smoke.py --local down
if ($LASTEXITCODE -ne 0) { throw 'Stop failed' }
```

既存.envがある場合はinitを省略し、上書き/再生成しない。失敗時は次の通常操作へ進まない。自身のprojectを確認してからguarded downで停止する。通常停止はdown（-vなし）。実.envやURL、Compose configの展開結果・inspect全体を貼付/コミット禁止。DBパスワード更新・volume削除は別途承認。正式環境管理はINF-007。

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

## STEP 4 Windows実測（修正前の証跡）

責任者PC、2027-01-01 JST、HEAD `e50c3097c22a9c61f256f06bb4b47917f31aaa27`。Docker Desktop 4.103.0 / Engine 29.10.2 / Compose 5.8.1、uv 0.14.0。両lock SHA256一致・作業ツリー変更なし。実Compose smokeの15項目すべてPASS、終了0。3サービスbuild/health・runtime・ポート・明示migration・down/up後のrevision保持・試験project停止削除・volume保持を確認。HTTP 6回の実測は順に0.072、0.079、0.005、3.983（DB停止503）、0.047、0.033秒。試験専用volumeは保持（削除未承認）。この結果は修正前HEADに限る。

## STEP 5 最終レビュー・決定事項（全6件A）

2027-01-01 JST、責任者承認。PR #111のレビュー指摘R01〜R06を反映する。

| ID | 決定・対応 |
|---|---|
| R01 | local engine、環境変数override、単一hex秘密の検査。guarded init/up/migrate/down、上書き禁止 |
| R02 | 直接FastAPIの200/503/復旧とproxy upstream/fallbackのUUID相関、backend停止・回復、接続拒否とtimeoutの回帰検証 |
| R03 | 実network membership・internal属性・projectラベル・非root UID、host公開ポートを検査 |
| R04 | cleanup失敗で主例外を隠さず、down失敗時もcontainer/networkを独立確認。volume保持・削除禁止。強制終了やDocker不応答時の残存はproject名/labelで確認し別途対応 |
| R05 | README・検証記録・PR/Issueを整合、修正前と修正後の証跡を分離し、残存事項を引継ぎ |
| R06 | 変更後の静的・回帰・実Compose再検証がすべて合格後に正式承認。STEP 5時点はDraft（STEP 6で正式承認） |

実Docker再検証はSTEP 4と同じスクリプトで、直接FastAPI readiness、proxy source相関、backend停止/回復、実network/UID、最終残存検査も追加で確認する。タイムアウトを含むHTTPは5秒未満とし、合格が揃うまでは正式承認しない。

## STEP 5 修正後の再検証（Linux）

- uv 0.14.0 / CPython 3.14.11 locked同期、ruff/format/mypy 21ファイル合格、pytest 47/47（既存33 + guard/cleanup14）、既知HTTPX/TestClient警告1。uv lock --check 37 packages。
- Node 24.24.0/npm 11.21.3、npm ci、typecheck、production build成功。proxy回帰3/3（upstream/fallback UUID相関、接続拒否、実loopback timeout約4.51秒）。Next単体本番起動後Smoke 3/3、終了確認。起動前の単体Smokeは接続拒否で失敗したため、正しい起動手順で再実施して合格。
- pip-audit 2.10.1 strict、npm audit high、既知脆弱性0。既知のESM直接TS importとnpm環境警告は継続管理。
- backend/uv.lock、frontend/package-lock.jsonのSHA256はSTEP 3と同一。Compose構成・Dockerfile・OpenAPI正本は変更しない。
- 実Dockerは作業環境にCLI/Engineなし。STEP 5時点では修正後のWindows実Compose再検証は未実施（必須）。STEP 6の責任者PC証跡で解消。

## STEP 6 Windows最終再検証・正式承認

責任者提供PowerShell出力（2027-01-01 JST）。検証対象HEAD `463ae8af3e7a1ab9a903bbb3fc5d87cbfe3ee8b2`。専用branchのfast-forward更新、両lock SHA256一致、実行前後の作業ツリーに変更なし、最終PASS、終了コード0を確認。実装はこの検証対象から変更しない。

| 検証 | 実測結果 | 判定 |
|---|---|---|
| ローカル設定・Compose構成・3サービス起動 | guard/config/build/health・runtime版一致 | Pass |
| 実ネットワーク・非root・公開範囲 | network分離、UID、DB/API非公開、frontend loopbackのみ（再起動後も確認） | Pass |
| 正常時 | 直接FastAPI 200: 0.020s、frontend 200: 0.014s、proxy upstream 200: 0.035s | Pass |
| DB停止 | 直接FastAPI 503: 3.995s、frontend 200: 0.005s、proxy upstream 503: 3.864s | Pass |
| DB復旧 | 直接FastAPI 200: 0.019s、proxy upstream 200: 0.015s | Pass |
| backend停止 | frontend 200: 0.005s、proxy fallback 503: 3.994s | Pass |
| backend復旧・down/up | proxy upstream 200: 0.015s、再起動後200: 0.030s | Pass |
| Migration・終了 | 明示migration、revision保持、試験projectのcontainer/network削除、volume保持、使い捨て秘密破棄 | Pass |

HTTP全12回が5秒未満（最大3.995秒）。proxyのsource相関・応答契約検査を含む全スモーク項目合格。試験専用volumeは削除せず保持（修正前の試験volumeも別途承認なしに削除しない）。

### 正式承認

STEP 5の責任者意思決定6件Aに基づき、Linuxの静的・回帰検査および責任者PCでの修正後実Docker必須再検証合格をもって、INF-006対象（F02/F04/F05のローカルCompose基盤範囲）を2027-01-01 JSTに正式承認する。実装・依存lock・設計正本は変更せず、承認コミットはREADME3件と本記録だけを更新する。製品RTM合格・業務実装・AWS稼働・Phase 4移行の承認ではない。PR #111のmainマージ、Issue #94 Close、Projects完了・実績工数入力、AWS操作および契約変更は別途指示まで行わない。

## 残存・引継ぎ

INF-007：設定/秘密/一般API経路、認証・Cookie/CSRF実証。INF-008：既存HTTPX/TestClient警告・品質。INF-010/011：実DB結合・契約。INF-015：イメージ脆弱性、最小化、SBOM/Provenance。INF-014/016：CI/品質ゲート。AWS実行・契約変更・CDは別承認。
