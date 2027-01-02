# INF-007 環境変数・秘密情報・ローカル通信設定

- Status: Approved（2027-01-02 JST・責任者STEP 5全6件A・必須再検証合格）
- Date: 2027-01-02 JST
- 管理: Issue #95 / WBS 3.7 / F05、後続 INF-010/012
- 基準main: `a91d084996a84c9b826396c7e83be9e5e2c6eab7`。STEP 4対象HEAD: `4d975ff4224d65676361046f811048a0bd1487b7`。STEP 5最終検証対象HEAD: `6fcda8b8bb7d6b9509ecc21bf9af233defb9dbb3`。承認コミットは記録のみ更新。
- 正本: 承認済み環境設計書、認証・認可基本設計書、ADR-004/010、Phase 3開発基盤構築計画。既承認契約は変更しない。

## 1. STEP 2 意思決定

2027-01-02 JST、責任者が全6件Aを選択。環境変数の統一・必須設定検査、ローカル秘密ファイルと将来AWSの分離、相対APIパスとサーバー内部URL、Cookie/CSRFの設計確認、正常/異常/秘密非登録/DB非公開の検証、Issue専用ブランチ・PR管理。AWS操作・契約変更・業務/API認証実装・CD・mainマージ・Issue Closeは対象外。Pushは別承認。

## 2. 設定一覧・利用境界

| 設定名 | 設定場所・利用者 | 必須・検査 |
|---|---|---|
| INF006_DB_PASSWORD | ローカルルート .env のみ、Compose補間 | 64桁hex、単一キー。既存名を維持して既存Volume/資格情報との互換を守る |
| POSTGRES_USER / POSTGRES_DB | dbのみ、Compose固定 | inventory、ローカル専用 |
| POSTGRES_PASSWORD | dbのみ、Compose補間 | .envの値と一致 |
| DATABASE_URL | backend実行時のみ | PostgreSQL明示URL、Composeはdb:5432/inventory、空・不正はreadiness 503 |
| MIGRATION_DATABASE_URL | backendの明示Alembic操作のみ | 同じ形式の独立設定、未設定・不正時はmigration失敗。自動migrationなし |
| BACKEND_INTERNAL_ORIGIN | Next.jsサーバー実行時のみ | Composeは http://backend:8000。単独試験は http://127.0.0.1:1〜65535（正規10進数、明示ポート）のみ |
| NEXT_TELEMETRY_DISABLED | Next.js build/runtimeの非秘密設定 | Dockerfileは1。単独検証時も1としテレメトリーを送らない |

- `.env.example` は空値の非秘密テンプレート。実.envはguarded initで生成しGit管理外。上書き禁止。秘密値、展開済みCompose config、Docker inspect全体、実URLをログ/Issue/PR/AI入力に出さない。
- Guarded up/migrate/down と専用smokeは同一の検査を実施。環境の上書き（Docker/Compose、上記アプリ設定、NEXT_PUBLIC_*）を拒否。Composeが展開したJSONはプロセス内だけで検証し、DB/API未公開・frontend 127.0.0.1:3000のみ・内部ネットワーク・サービス別環境変数の完全一致を要求。applicationは非internal、databaseはinternal、外部ネットワークや追加ネットワークは拒否し、スモークのpreflight不合格時にはup/downを実行しない。不正時は固定エラーで停止。平常停止は既存のguarded down、Volumeは残す。設定破損時はまず元の設定を復元し、復元不能なら責任者が対象projectだけを確認する。
- 単独開発サーバーはDB/内部origin未設定でも起動し、readiness 503を返す。Composeは起動前検証＋依存healthで不備を遮断する。NEXT_PUBLIC_*に環境差分・秘密値を置かない。ローカルのenv値をDocker buildへ渡さない。両サービスの .dockerignore はソースの許可リスト後に秘密ファイル・秘密ディレクトリ・認証情報の明示除外を適用する。秘密をソースへ置くこと自体は禁止。
- 将来AWSは設計に従いSecrets Managerと実行時の注入、最小権限・TLS・ロール分離を採用する。AWSアカウントID・ARN・実秘密・鍵は記載しない。実資格情報の登録/ローテーションや運用・環境別の最終検証は対象外。

## 3. 通信・Cookie/CSRF境界

- ブラウザ: 同一origin、相対 `/api/v1/*`。ローカルfrontendのみloopback公開。ComposeのGET /api/v1/healthは固定同一パスでbackendへ転送。AWSではALB /api/*をパス書換えなしで転送する設計。Next.jsサーバーからは内部URLを実行時に使用する。未実装の業務パスは汎用転送しない。
- 健全性: frontend /healthは独立200、API readinessは実DB状態を反映する200/503、空本文・no-store・UUIDのRequest ID・Cookieなし。不正origin、redirect、契約違反、接続拒否、timeoutでは安全な503。接続先や秘密はログ出力しない。応答本文を全量バッファせず、最初の非空チャンクや契約外ヘッダーを検出して安全な503を返し、未読のupstreamストリームを中断する。
- 将来の認証付き通信: 設計正本のCookie（`__Host-session`、`__Host-login-csrf`、ともにSecure、HttpOnly、SameSite=Lax、Path=/、Domainなし）・CSRFトークン・Origin/Referer検証、必要なCookie/Set-Cookie・認証/CSRFヘッダ・Request ID・no-storeの保持を対象とする。任意ヘッダ一括転送、秘密のログ/キャッシュ、CSRF検査の迂回は禁止。CookieのSecure属性をローカルHTTPのために弱めない。Local/CIの認証・Cookie/CSRF試験もHTTPS必須（HTTP health基盤試験を認証合格にしない）。CSRF鍵は環境ごとに独立し、backendのみが利用する（Next.jsへ渡さない）。状態変更時のX-CSRF-TokenとOrigin、Originなしの場合のみReferer検証を維持し、両方なし/不一致は403。TLS・Cookie/CSRF実通信、認証・認可はINF-010/012及びPhase 4の該当工程で確認する。本タスクでは設計確認のみ。

## 4. STEP 3 作業環境検証

作業用52ファイルを基準mainのGit blob SHAと照合して一致。変更はローカルのDraftのみ。実行結果は以下の範囲に限定する。

| 検査 | 期待・実結果 | 判定 |
|---|---|---|
| Ruff check / format --check（scripts2件） | 成功・整形済み | Pass |
| Python設定・cleanup回帰 | 32 passed。作業環境のPython 3.12.16と既存のpytest 9.2.0を利用。正式3.14.11は未実施 | 参考Pass |
| Node health proxy | 3 passed（不正origin時fetch 0件、正常/異常契約・拒否・timeout） | Pass |
| TypeScript型チェック | 成功 | Pass |
| Git除外 | 合成パスでroot/frontend/backendの実.envとsecrets/の除外、sampleの追跡可能性を確認 | Pass |
| Next.js本番build | テレメトリー外部送信リスクにより作業環境の検証中断。合格扱いにしない | Not Run/Blocked |
| lock SHA256 | backend 2e7b709584cb2d5d71802430f8b57ef39e1aabbdafed8ca339484270329c9dc0 / frontend 842907ecda00909ae353239306516586868e2b6c0d4aac79656ae477d8f40fd3（基準値一致） | Pass |
| Windows Docker Compose・実DB/実通信・正常停止 | 作業環境にDockerなし。責任者PCで修正HEADを検証 | Not Run |
| 認証Cookie/CSRF・AWS/CD | 設計確認のみ。実装/実環境検証は後続 | 対象外 |

Node v24.24.0 / npm 11.21.3。モジュール種別警告は抑制せず、技術/依存関係は変更しない。

## 5. STEP 4 必須検証（修正前HEAD・実施済み）

責任者PCの新規clone・対象HEAD・両lock SHAを照合し、Python 3.14.11 / uv 0.14.0、Node/npm既承認版、Docker Desktop local named pipeで検証。各コマンドは終了0が必須、失敗時は後続停止。Node単独build前にテレメトリーを明示的に無効化する。

- ルートの設定ガード（backendのlocked pytestを使用し、scripts/test_inf006_smoke.pyを対象に実行）、Ruff/型、backend既存回帰、frontend型/build/health-proxy/本番smoke。
- ルートから `uv run --no-project --python 3.14.11 python scripts/inf006_smoke.py`。設定チェック、三サービス、実DB/API正常・異常・復帰、DB/API非公開・相関ID・停止/Volume保持を確認。試験プロジェクト以外を変更しない。削除は別承認。
- 証跡は対象HEAD、コマンド、終了コード、秘密を除いたPASS/FAIL、ハッシュ、未実施理由。既存環境・AWSは変更しない。必須検証が揃うまで正式承認・完了判定不可。


### STEP 4 実測結果（2027-01-02 JST）

責任者PCのWindows、uv 0.14.0、Node 24.24.0/npm 11.21.3、Docker Desktop 4.103.0 / Engine 29.10.2 / Compose 5.8.1、対象HEAD `4d975ff4224d65676361046f811048a0bd1487b7`。作業ツリー変更なし。INF-006旧HEADの実行結果は対象外。

| 検証 | 期待結果・実結果 | 判定 |
|---|---|---|
| locked sync / pytest 設定 | Python 3.14.11指定で32 passed | Pass |
| backend回帰 | 33 passed、既知のTestClient非推奨警告1件 | Pass |
| npm ci、型、build | テレメトリー無効、固定lock、成功 | Pass |
| health-proxy | 3 passed、Nodeモジュール種別警告1件 | Pass |
| npm audit --audit-level=high | 0 vulnerabilities、終了0 | Pass |
| 本番単独Smoke | 3件合格・サーバー停止を責任者が確認（ログ未提示） | 本人確認Pass |
| 実Docker統合 | 全PASS、終了0。実設定・3サービス、DB/API非公開、ネットワーク・UID、直接/転送正常・異常・復旧、明示migration、down/up後revision維持、試験コンテナ/ネットワーク削除、Volume保持・一時秘密破棄 | Pass |
| 実応答時間（異常） | 直接DB異常4.015s、転送DB異常3.906s、API停止fallback4.509s、すべて5秒未満 | Pass |

STEP 4の証跡は修正前の対象HEADに限定。backend lockの表示は省略されているため修正後に両lockの全桁照合を行う。Python型検査は修正後の必須検査に含める。製品RTMのPassには変更しない。

## 6. STEP 5 最終レビュー意思決定（2027-01-02 JST）

責任者全6件A。PR #112へ反映し、必須再検証合格を正式承認の条件とする。修正前検証結果を修正後の合格に流用しない。

| 指摘 | 決定・修正 |
|---|---|
| R01 Compose事前検査 | 定義ネットワーク集合、application非internal/database internal、external禁止、preflight失敗でup/downを実行しない。異常系・順序回帰を追加 |
| R02 応答処理 | 全量読み込みの代わりに空本文をストリームで判定し、異常ヘッダー/非空チャンクで503、未読streamをabortする。未完結の不正streamで早期reject・切断を検証 |
| R03 秘密情報 | 両 .dockerignore の許可リスト後に秘密ファイル・ディレクトリを除外。合成ルール検査を追加（実秘密を作らない） |
| R04 Cookie/CSRF | 設計正本の2種類のCookie・HTTPS必須・CSRF鍵のbackend境界・Origin/Refererを追記、業務認証は実装しない |
| R05 記録・残存事項 | 実測をHEAD別に記録、警告及び後続確認を明示、実測・型の最終ゲートを維持 |
| R06 正式承認 | 適用必須再試験すべて合格後のみ; Draft/In Progress維持 |

### 修正後 検証・正式承認条件

- 作業環境：Ruff check/format、Python設定・cleanup・秘密除外ルール40件合格（Python 3.12.16参考、pytest 9.2.0）。Node proxy 4件合格（未完結・不正stream早期中断含む）。Next.js typecheck/build（テレメトリー無効）合格、本番単独Smoke 3件合格・server停止確認。両lock SHA256変更なし。
- 秘密除外テストは合成ルールと順序の静的確認で、実資格情報や全秘密パターンの検査ではない。正式なGitleaks/イメージ検査はINF-015。
- 作業環境に正式Python 3.14.11・Dockerなし。mypyは3.14用依存が現Pythonで実行できず未合格。責任者PCで最終HEADのlocked sync、Ruff、mypy、pytest（設定40件・backend33件）、pip-audit、npm ci/型/build（テレメトリー無効）/proxy4件/audit、本番Smoke3件・停止、実Docker統合、両lock全値・clean確認を実施。失敗時は未完。
- 警告：HTTPX/TestClientはINF-008、Node module typeはINF-009。DB分離INF-010、API契約INF-011、HTTPS/E2E INF-012、認証業務実装Phase 4、Secrets Manager/TLS/権限分離・環境別設定はAWS工程へ。試験Volumeの削除は別承認。NFR-SEC-003/007等の製品RTMはNot Run維持、F05基盤証跡と区別する。
- AWS操作・契約変更・CD・mainマージ・Issue Closeは対象外。正式承認・後続タスク着手は必須再検証・承認後に判断する。


## 7. STEP 5 最終実環境再検証・正式承認（2027-01-02 JST）

責任者PCのWindows Docker Desktop環境で修正後HEAD `6fcda8b8bb7d6b9509ecc21bf9af233defb9dbb3` を検証。前工程の証跡と区別する。以下は責任者提示のPowerShellログに基づく（AIがWindows実環境を直接操作した結果ではない）。

| 検証 | 実結果 | 判定 |
|---|---|---|
| 対象HEAD/作業ツリー/lock | 指定HEAD一致、両lock SHA256全値事前一致、変更なし・lock検査成功 | Pass |
| Python locked sync, Ruff, mypy | Python 3.14.11指定、Ruff成功、mypy backend19ファイル・設定2ファイル成功 | Pass |
| 設定・異常系回帰 | 40 passed（0.24s） | Pass |
| backend回帰 | 33 passed（5.52s）、既知TestClient警告1件 | Pass |
| pip-audit 2.10.1 strict | No known vulnerabilities found | Pass |
| npm ci・型・build | 固定lock、テレメトリー無効、Next.js本番ビルド成功 | Pass |
| API転送 | 4 passed（4696.569ms）、不正stream早期切断7.1601ms、既知module種別警告1件 | Pass |
| npm audit --audit-level=high | 0 vulnerabilities | Pass |
| 本番単独Smoke | 3 passed（215.0036ms）、health 200・初期画面・backend未接続503。起動ログあり、実Compose前の3000待受なし検査で停止確認 | Pass |
| 実Docker Compose | 最終PASS・終了0、設定、3サービス、runtime、DB/API非公開、ネットワーク・UID、正常/異常・復旧、明示migration、down/up後revision維持、試験コンテナ/ネットワーク削除、Volume保持・一時秘密破棄 | Pass |
| 異常時応答実測 | 直接DB異常3.985s、転送DB異常3.867s、API停止fallback3.987s（全件5秒未満） | Pass |

### 承認

責任者のSTEP 5全6件A（再検証合格時に正式承認する明示指示）に基づき、適用必須再検証合格を確認したため、INF-007のF05対象成果物（ローカル設定・秘密情報除外・通信基盤・設計境界・検証記録）を正式承認する。修正後実装・依存・lock・Compose構成・基本設計/ADR正本は承認コミットで変更しない。承認コミットはREADME3件・.env.exampleの状態コメント・本記録のみ更新し、秘密値は設定しない。

既知警告・未実装業務/HTTPS認証・実AWS/CD・正式Gitleaks/イメージ検査などの引継ぎは第6節のとおり。製品RTMはNot Run維持。実績工数/終了日、Issue #95 Close、Projectsの完了処理、PR #112のmainマージ、AWS操作/契約変更、後続タスク着手は別指示まで行わない。
