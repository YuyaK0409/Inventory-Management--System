# INF-007 環境変数・秘密情報・ローカル通信設定

- Status: Draft（STEP 3、責任者最終承認前）
- Date: 2027-01-02 JST
- 管理: Issue #95 / WBS 3.7 / F05、後続 INF-010/012
- 基準main: `a91d084996a84c9b826396c7e83be9e5e2c6eab7`。検証対象HEADはPush後に記録する。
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
- Guarded up/migrate/down と専用smokeは同一の検査を実施。環境の上書き（Docker/Compose、上記アプリ設定、NEXT_PUBLIC_*）を拒否。Composeが展開したJSONはプロセス内だけで検証し、DB/API未公開・frontend 127.0.0.1:3000のみ・内部ネットワーク・サービス別環境変数の完全一致を要求。不正時は固定エラーで停止。平常停止は既存のguarded down、Volumeは残す。設定破損時はまず元の設定を復元し、復元不能なら責任者が対象projectだけを確認する。
- 単独開発サーバーはDB/内部origin未設定でも起動し、readiness 503を返す。Composeは起動前検証＋依存healthで不備を遮断する。NEXT_PUBLIC_*に環境差分・秘密値を置かない。ローカルのenv値をDocker buildへ渡さない。
- 将来AWSは設計に従いSecrets Managerと実行時の注入、最小権限・TLS・ロール分離を採用する。AWSアカウントID・ARN・実秘密・鍵は記載しない。実資格情報の登録/ローテーションや運用・環境別の最終検証は対象外。

## 3. 通信・Cookie/CSRF境界

- ブラウザ: 同一origin、相対 `/api/v1/*`。ローカルfrontendのみloopback公開。ComposeのGET /api/v1/healthは固定同一パスでbackendへ転送。AWSではALB /api/*をパス書換えなしで転送する設計。Next.jsサーバーからは内部URLを実行時に使用する。未実装の業務パスは汎用転送しない。
- 健全性: frontend /healthは独立200、API readinessは実DB状態を反映する200/503、空本文・no-store・UUIDのRequest ID・Cookieなし。不正origin、redirect、契約違反、接続拒否、timeoutでは安全な503。接続先や秘密はログ出力しない。
- 将来の認証付き通信: 設計正本のCookie（__Host-session、Secure、HttpOnly、SameSite=Lax、Path=/、Domainなし）・CSRFトークン・Origin/Referer検証、必要なCookie/Set-Cookie・認証/CSRFヘッダ・Request ID・no-storeの保持を対象とする。任意ヘッダ一括転送、秘密のログ/キャッシュ、CSRF検査の迂回は禁止。CookieのSecure属性をローカルHTTPのために弱めない。TLS・Cookie/CSRF実通信、認証・認可はINF-010/012及びPhase 4の該当工程で確認する。本タスクでは設計確認のみ。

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

## 5. STEP 4 必須検証（未実施）

責任者PCの新規clone・対象HEAD・両lock SHAを照合し、Python 3.14.11 / uv 0.14.0、Node/npm既承認版、Docker Desktop local named pipeで検証。各コマンドは終了0が必須、失敗時は後続停止。Node単独build前にテレメトリーを明示的に無効化する。

- ルートの設定ガード（backendのlocked pytestを使用し、scripts/test_inf006_smoke.pyを対象に実行）、Ruff/型、backend既存回帰、frontend型/build/health-proxy/本番smoke。
- ルートから `uv run --no-project --python 3.14.11 python scripts/inf006_smoke.py`。設定チェック、三サービス、実DB/API正常・異常・復帰、DB/API非公開・相関ID・停止/Volume保持を確認。試験プロジェクト以外を変更しない。削除は別承認。
- 証跡は対象HEAD、コマンド、終了コード、秘密を除いたPASS/FAIL、ハッシュ、未実施理由。既存環境・AWSは変更しない。必須検証が揃うまで正式承認・完了判定不可。
