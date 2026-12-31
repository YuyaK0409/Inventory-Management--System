# BD-014 認証・認可基本設計書

- 文書ID: BD-DOC-014
- 文書名: 認証・認可基本設計書
- Version: 1.4
- Status: Approved（既承認維持、2026-12-30 STEP 9 関連改訂：ADR/TBD/参照の整合のみ。実試験・基本設計全体承認は別）
- 作成日: 2026-12-26
- 対象: [BD-014 / Issue #31](https://github.com/YuyaK0409/Inventory-Management--System/issues/31) / WBS 2.14
- 依存: BD-013。比較書1.0 Approved、ADR-004はAccepted
- 関連成果物: [権限マトリクス](permission-matrix.md)、[認証テストケース](authentication-test-cases.md)
- ADR: [ADR-004](../adr/ADR-004-postgresql-session-authentication.md)（Accepted）

本書は BD-014 の基本設計である。WBS と Issue #31 の完了条件は、Staff が利用者管理できないことが書いてあることである。本書はその条件を含む。要件上の決定はSTEP 8-B、比較書・本書の承認はSTEP 8-E。ADR-004の承認は別管理。

## 1. 目的・範囲・参照

Admin と Staff の固定 RBAC、サーバー側セッション、初期 Admin、最後の Admin 保護、試行制限、監査を、実装・自動テスト・AWS 運用に使える粒度で書く。アプリケーション実装、DDL 適用、AWS 構築は対象外である。

維持する要件: FR-018、FR-019、FR-020、NFR-SEC-001、NFR-SEC-003、NFR-SEC-004、NFR-SEC-006、NFR-SEC-007、NFR-SEC-009、NFR-CICD-001、NFR-CICD-006。Admin も Staff も Must の業務操作はできる。発注のシステム内承認は Admin 権限にしない。履歴の直接変更・削除は許さない。Should / Could を MVP に追加しない。

参照:

- [計画書](../00_project/project-plan.md) 1.1 承認済み
- [WBS](../00_project/wbs.md) 0.5 承認済み
- [リスク登録簿](../00_project/risk-register.md) 0.3 承認済み
- [機能要件](../01_requirements/functional-requirements.md) 0.5 承認済み
- [非機能要件](../01_requirements/non-functional-requirements.md) 0.5 承認済み
- [スコープ](../01_requirements/scope.md) 0.4 承認済み
- [認証方式比較書](authentication-comparison.md) 1.0 Approved
- [DB](database-design.md) 1.0 承認済み
- [履歴](inventory-design.md) 0.2 Draft
- [API](api-design.md) 1.2 Approved、[openapi.yaml](openapi.yaml) 1.2.0
- [環境設計](environment-design.md) 0.7 Approved
- [IAM](iam-security-design.md) 0.9 Approved
- [費用](aws-cost-design.md) 0.6 Approved
- [ADR-004](../adr/ADR-004-postgresql-session-authentication.md) Accepted

承認済み本文と API Draft 本文は、本書では上書きしない。

文中の区分:

- 確定方針: 2026-12-26 の BD-014 意思決定 14 項目
- 追加意思決定: 同日の最終レビューで責任者が承認した 5 項目
- 追加提案: 設計案承認で採用した BD-014-P01〜P14。P13 は追加意思決定 3 により廃止し、P15 に置き換える。P16 は追加意思決定 5。P17 と P18 は 0.3 の設計案であり、1.0 で本文の確定内容とした
- 最終修正: 2026-12-26 の Version 0.3 最終レビュー対応。試行制限のロック保持、CLI の本パスワード、ログイン前 CSRF の再発行を確定した
- 未決: 後続または責任者が決める事項
- 公式制約: 公式資料で確認した動作

Issue #30 は CLOSED（既存状態）。比較書1.0はSTEP 8-Eで承認、NFR-TBD-010はSTEP 8-Bで決定反映済み。ADR-004の状態は別管理。

### 1.1 追加提案と追加意思決定の一覧

| ID | 内容 | 承認根拠 |
|---|---|---|
| BD-014-P01 | Last Login Wins | 2026-12-26 の設計案承認 |
| BD-014-P02 | 追加 API の URI | 同上 |
| BD-014-P03 | ログイン後 CSRF はセッションに結ぶ | 同上。再発行方法は P12 で具体化 |
| BD-014-P04 | ログイン前 CSRF | 同上。期限は P11 |
| BD-014-P05 | Argon2id 初期パラメータ | 同上 |
| BD-014-P06 | 弱いパスワード拒否 | 同上 |
| BD-014-P07 | ALB の `X-Forwarded-For` 右端 | 同上 |
| BD-014-P08 | ローカルと CI も HTTPS | 同上 |
| BD-014-P09 | 期限切れセッションは `revoked_at` で失効 | 同上 |
| BD-014-P10 | 401 / 403 / 409 の使い分け | 同上 |
| BD-014-P11 | ログイン前 CSRF の期限は 10 分 | 2026-12-26 のレビュー対応承認。同日の追加意思決定 1 で再確認 |
| BD-014-P12 | ログイン後 CSRF は再発行せず HMAC-SHA256 でセッション単位に導出 | 同上。追加意思決定 2 で再確認 |
| BD-014-P13 | CLI の仮パスワードは権限 600 の一時ファイル | 廃止。追加意思決定 3 と矛盾するため使わない |
| BD-014-P14 | 初期化済み判定は `auth_bootstrap` | 2026-12-26 のレビュー対応承認。追加意思決定 4 で再確認 |
| BD-014-P15 | CLI のパスワードは `getpass` 等の非表示対話入力 | 追加意思決定 3 |
| BD-014-P16 | 緊急復旧は権限を持つ運用者の明示判断、理由記録、監査 | 追加意思決定 5 |
| BD-014-P17 | ログイン前 CSRF の消費はログイン本体と別トランザクションで COMMIT する | 0.3 の設計案。1.0 本文で確定 |
| BD-014-P18 | 業務更新は操作者 `users` 行を先にロックし、COMMIT まで保持する | 0.3 の設計案。1.0 本文で確定 |
| BD-014-P19 | アカウント試行制限は判定から検証・カウンタ確定まで行ロックを保持する | 2026-12-26 の最終修正指示 |
| BD-014-P20 | CLI で設定するパスワードは本パスワード。復旧後は変更必須にしない | 同上。BD-014-TBD-007 を解消 |
| BD-014-P21 | ログイン前 CSRF は同一ブラウザ 1 行を再発行時に原子的更新する | 同上 |

過去に承認根拠を確認できない事項は、承認済みとして扱わない。P01〜P12、P14〜P16 の根拠は上表のとおりである。

### 1.2 追加意思決定 5 項目

| # | 内容 |
|---|---|
| 1 | ログイン前 CSRF Token の有効期限は 10 分 |
| 2 | ログイン後 CSRF Token は HMAC-SHA256 でセッション単位に生成し、同じ Token を使う |
| 3 | 初期 Admin・緊急復旧 CLI のパスワード設定は非表示の対話入力とする |
| 4 | 初期化済みの状態管理には `auth_bootstrap` テーブルを使う |
| 5 | 緊急復旧は、権限を持つ運用者の明示的な判断、実行理由の記録、監査に基づいて実施する |

## 2. 認証・認可方針

- FastAPI と PostgreSQL によるサーバー側セッション認証
- Cognito、Redis、JWT、ElastiCache は初期開発で不採用
- Admin / Staff の固定 RBAC
- Deny by Default。許可を書いていない操作は拒否する
- 保護 API では、セッション有効性と、DB 上の最新 `is_active` / `role` / `must_change_password` を確認する
- Admin 以外の利用者管理は禁止する
- Admin も業務ルール、数量制約、履歴保護を迂回できない
- 認可は FastAPI で行う。Next.js の表示制御は補助である

```mermaid
flowchart TD
    U[ブラウザ] -->|HTTPS 同一Origin| A[ALB]
    A -->|画面| N[Next.js]
    A -->|/api/v1| F[FastAPI]
    F -->|セッション・利用者・試行・監査| D[(PostgreSQL)]
    F --> L[アプリログ]
    F --> C[監査ログ audit_logs]
```

Next.js と FastAPI は、ブラウザから同一 Origin で使う。Staging / Production の公開経路は HTTPS とする。

## 3. セッション管理

### 3.1 発行と保存

- Session ID は `secrets.token_urlsafe(32)` 相当で作る。Python 公式は 32 バイトを典型用途の十分な乱数としている
- DB には Session ID そのものではなく、SHA-256 ハッシュを保存する
- 照合はハッシュ同士を定数時間比較する
- ログイン成功時は、未認証時の識別子を使わず、新しい Session ID を発行する
- 生の Session ID、Cookie 値はログと監査に出さない

### 3.2 期限と失効

- Idle Timeout は 30 分。`last_seen_at` からの経過が 30 分以上なら失効とする
- Absolute Timeout は 8 時間。`created_at` からの経過が 8 時間以上なら失効とする。操作で延長しない
- 失効は `revoked_at` で管理する
- 1 ユーザーにつき、`revoked_at IS NULL` のセッションは最大 1 件
- Last Login Wins。新しいログインを許可し、旧セッションを失効する
- 期限切れでも `revoked_at` が空の行は、ログイン時と定期処理で失効させる。部分ユニーク索引の述語に現在時刻は使わない
- 期限判定は、ロック取得後の実時刻で行う。PostgreSQL の `now()` と `transaction_timestamp()` はトランザクション開始時刻を返すため、ロック待機後の判定には使わない。`clock_timestamp()` を使う
- `last_seen_at` の更新は、`revoked_at IS NULL` かつ Idle / Absolute 未期限の行だけに行う。更新件数 0 なら 401。失効行や期限切れ行を復活させない

### 3.3 ロック順序

共通規則。先に取る資源から書く。

認証関連のロックは、次の順以外を使わない。短い独立トランザクションは、次の資源を取る前に COMMIT して解放する。

1. IP の `login_attempts` 行。ログイン要求の短い独立トランザクションだけで取る
2. ログイン前 CSRF 行。消費または再発行の短い独立トランザクションだけで取る
3. アカウントの `login_attempts` 行。制限判定からパスワード検証、結果に応じたカウンタ確定まで保持する。ID変更では旧・新行を同じ決定的順序で取得しusersより先に確保（STEP 8-D節）
4. 最後の Admin 判定、初期化 CLI、緊急復旧 CLI は、共通の transaction advisory lock
5. 関係する `users` 行は ID 昇順で `FOR UPDATE` する。操作者と対象が異なる場合も ID 昇順を守る
6. その後、対象の `sessions` 行を更新する
7. 業務更新では、続けて BD-010 / BD-012 の業務ロックへ進む。受注系は冪等性キー、受注ヘッダ、在庫を `product_id` 昇順。入庫系は冪等性キー、発注ヘッダ、対象明細と在庫
8. 認証・利用者管理だけのトランザクションでは、受注行と在庫行をロックしない
9. 業務更新のトランザクションでは、認証系ロックを業務ロックより先に取る。逆順は使わない

この順序により、ログアウトや無効化が `users` を先に取り、業務更新が在庫を先に取ってから `users` を待つ、という交差を避ける。デッドロックの完全防止は保証しない。発生時は PostgreSQL が一方を中止し、アプリは安全側に失敗を返す。

ログイン処理:

1. IP 要求回数を短い独立トランザクションで一度だけ加算し、COMMIT する。CSRF 検証で拒否する要求も含める
2. ログイン前 CSRF を別トランザクションで消費し、COMMIT する
3. アカウント試行制限行を `FOR UPDATE` し、制限中なら 429。このロックは解放しない
4. FastAPI が Argon2id で検証する。この間もアカウント行ロックを保持する。`users` 行はまだロックしない
5. 失敗なら同じトランザクションで失敗カウンタを更新し、COMMIT してから 401 または 429 を返す。画面へのエラー応答で ROLLBACK しない。失敗監査は別トランザクション
6. パスワード検証に成功しても、ログイン完了前に失敗カウンタを消さない
7. 対象 `users` 行を `FOR UPDATE` する
8. `login_id`、`password_hash`、`password_changed_at`、`is_active`、`role`、`must_change_password`、仮パスワード期限を、ロック後の `clock_timestamp()` で再検証する
9. 不一致ならセッションを作らず失敗にする。失敗カウンタは消さない
10. 期限切れ未失効セッションを失効し、Last Login Wins で旧セッションを失効する
11. アカウント行ロックを保持したまま、新セッションを INSERT し、当該アカウントの失敗カウンタを消し、成功監査をして COMMIT する

ログアウト、無効化、Role 変更、パスワード変更・リセットでも、対象 `users` をロックしてからセッションを失効する。パスワード変更は、ロック後に現行ハッシュを再検証する。ロックは更新と必要な監査の COMMIT または ROLLBACK まで保持する。

### 3.4 同時ログイン

```mermaid
flowchart TD
    A[Argon2id 検証成功] --> B[対象 users 行を FOR UPDATE]
    B --> C[ロック後の clock_timestamp で認証情報と状態を再検証]
    C --> D{再検証成功?}
    D -->|いいえ| E[ROLLBACK]
    D -->|はい| F[期限切れと旧セッションを失効]
    F --> G[新しい sessions 行を INSERT]
    G --> H{部分ユニーク違反?}
    H -->|なし| I[成功監査して COMMIT]
    H -->|あり| J[ROLLBACK して再試行または 409]
```

`UNIQUE (user_id) WHERE revoked_at IS NULL` とユーザー行ロックを両方使う。

### 3.5 ログイン・ログアウト

```mermaid
sequenceDiagram
    participant U as ブラウザ
    participant F as FastAPI
    participant D as PostgreSQL
    U->>F: GET /auth/csrf
    F->>D: ログイン CSRF を 1 行で保存または再発行して COMMIT
    F-->>U: Token と __Host-login-csrf
    U->>F: POST /auth/login と CSRF、Origin
    F->>D: IP 要求回数を一度だけ加算して COMMIT
    alt IP 制限中
        F-->>U: 429
    else IP 制限なし
        F->>D: CSRF を原子的に消費して COMMIT
        alt CSRF 消費失敗
            F-->>U: 403。新しい Token の取得が必要。IP 回数は残る
        else CSRF 消費成功
            F->>D: アカウント試行行を FOR UPDATE
            alt アカウント制限中
                F->>D: 制限判定の結果を COMMIT
                F-->>U: 429。パスワード検証へ進まない
            else 制限なし
                F->>F: Argon2id で検証。アカウント行ロックは保持
                alt 検証失敗
                    F->>D: 失敗カウンタを更新して COMMIT
                    F->>D: 失敗監査を別トランザクションで COMMIT
                    F-->>U: 401。消費済み CSRF は再利用不可
                else 検証成功
                    F->>D: users 行ロックと再検証
                    alt 再検証失敗
                        F->>D: セッションは作らず COMMIT。失敗カウンタは消さない
                        F->>D: 失敗監査を別トランザクションで COMMIT
                        F-->>U: 401
                    else 再検証成功
                        F->>D: 旧セッション失効、新セッション、失敗カウンタ消去、成功監査
                        F->>D: COMMIT
                        F-->>U: __Host-session を発行し login-csrf を破棄
                    end
                end
            end
        end
    end
    U->>F: 保護 API の業務更新
    F->>D: users 行ロック、セッションと最新状態を再確認
    F->>D: 業務更新と成功監査を同一トランザクションで COMMIT
    F-->>U: 権限内の応答
    U->>F: POST /auth/logout
    F->>D: users 行ロック、revoked_at 更新と監査
    F->>D: COMMIT
    F-->>U: Cookie 削除
```

ログイン本体が失敗しても、先に COMMIT した IP 要求回数、CSRF 消費、失敗カウンタは残る。エラー応答処理でこれらを ROLLBACK しない。

### 3.6 実行中の業務操作と失効

- 業務更新を伴うトランザクションでは、操作者の `users` 行を `FOR UPDATE` する
- ロック後に、最新のセッション状態、`is_active`、`role`、`must_change_password` を再確認する
- 再確認時点で失効、無効、権限不足なら、業務更新を ROLLBACK して 401 または 403 を返す
- ロックは業務更新と必要な監査の COMMIT または ROLLBACK まで保持する
- 参照だけの API は開始時確認で足りる。更新の直前確認は、行ロック後の再確認に含める
- ログインと無効化、業務更新とログアウト、業務更新とパスワード変更は、`users` 行ロックで直列化する
- 無効化が先に COMMIT したら、後続ログインは失敗する
- ログインが先に COMMIT しても、無効化が全セッションを失効する
- ログアウトまたはパスワード変更が先に COMMIT したら、待機していた業務更新は再確認で拒否する
- 業務更新が先に COMMIT したら、その更新は残る。その後の失効は以後の要求を拒否する

## 4. Cookie と CSRF

### 4.1 Cookie

| 項目 | 値 |
|---|---|
| セッション | `__Host-session` |
| ログイン前識別子 | `__Host-login-csrf` |
| 属性 | HttpOnly、Secure、SameSite=Lax |
| Path | `/` |
| Domain | 指定しない |

`__Host-` 接頭辞は、Secure、Path=/、Domain なしを要求する。認証応答、CSRF 応答、仮パスワード応答には `Cache-Control: no-store` を付ける。

### 4.2 ログイン前 CSRF

- `GET /auth/csrf` は未ログインでも呼べる
- 応答で Token を返し、`__Host-login-csrf` にブラウザ識別子を入れる
- `login_csrf_tokens` に識別子ハッシュ、Token ハッシュ、期限、`consumed_at` を保存する
- Cookie のブラウザ識別子と、リクエストの CSRF Token の両方を検証する。片方だけではログインできない
- 有効期限は発行から 10 分。ロック後の `clock_timestamp() >= expires_at` で期限切れ
- ログイン時は `consumed_at IS NULL` かつ未期限の行だけを `UPDATE ... SET consumed_at = clock_timestamp()` する
- 更新件数 1 のときだけログイン処理へ進む。使用済み Token の再利用は拒否する
- 消費はログイン本体と別トランザクションで COMMIT する。ログイン失敗や本体の ROLLBACK でも、消費済み Token は再利用できない
- ログイン失敗後は、新しい Token を `GET /auth/csrf` で取り直す
- ログイン成功時に `__Host-login-csrf` を破棄する
- 期限切れ行は定期削除する
- 同一ブラウザ識別子につき `login_csrf_tokens` は 1 行とする。`browser_id_hash` の UNIQUE と一致させる
- 再発行時は、既存行の Token ハッシュ、有効期限、`consumed_at` を同一 UPDATE で原子的に置き換える。`consumed_at` は NULL に戻す
- 旧 Token ハッシュは行から消えるため、旧 Token ではログインできない
- 複数タブで再発行が競合した場合は、行ロックで直列化する。最後に COMMIT した Token だけが有効である
- `GET /auth/csrf` の発行制限は必要である。匿名IP別60回/5分とし、STEP 8-Eの詳細に従う

### 4.3 ログイン後 CSRF

- 状態変更 API は CSRF Token と Origin を検証する。Origin が無い場合だけ Referer を見る。両方無い、または不一致なら 403
- GET / HEAD は CSRF Token を要求しない。認証と認可は行う
- Token は再発行しない。複数タブは同じ Token を使う
- Token は `HMAC-SHA256(csrf_secret, session_id)` で導出する。照合は `hmac.compare_digest` 相当の定数時間比較とする
- `csrf_secret` は環境別に分ける。Development、Staging、Production、CI で同じ値を使わない。Git に置かない
- 環境別Secrets Managerに保管する（STEP 8-E）
- キーローテーション時は、現行キーで新しいセッションの Token を導出する。旧キーは切替後最大8時間、既存セッションの有効期限内に限り検証する。漏えい時は即時失効（STEP 8-E）
- DB には Token の SHA-256 ハッシュを保存し、照合に使う
- `GET /auth/csrf` はログイン後、同じ Token を返す
- クライアントは状態変更時に `X-CSRF-Token` を付ける
- セッション失効後の Token は使えない
- SameSite=Lax だけを CSRF 対策の代わりにしない

### 4.4 ローカル開発と CI

ローカルと CI でも HTTPS を必須とする。Secure Cookie と `__Host-` の検証は HTTPS で行う。HTTP での動作確認を、認証試験の合格条件にしない。

## 5. パスワード

- Argon2id とパスワードごとの Salt。平文は保存しない
- 最小 15 文字、最大 128 文字
- 文字種強制と定期変更は原則しない
- よくある弱い値、および `login_id` を含む値を拒否する。版管理されたローカルリストを用いる（STEP 8-E）
- 初期パラメータは OWASP の memory 19 MiB、iteration 2、parallelism 1。対象環境でハッシュ計算が 1 秒未満に収まるかを測る
- pepper はMVP不採用
- ハッシュは API 応答とログに含めない
- 存在しない `login_id` とパスワード誤りは、同じ 401 と近い応答時間にする。存在確認用のダミーハッシュ検証を FastAPI が行う

仮パスワード:

- Admin 登録時とリセット時に、個別のランダム仮パスワードを発行する
- DB には Argon2id ハッシュだけを保存する
- 期限は発行時刻 + 24 時間。ロック後の `clock_timestamp() >= temporary_password_expires_at` で期限切れ
- 期限前にログインしても、`POST /auth/password` の時点で期限切れなら拒否する。Admin の再発行が必要
- 初回パスワード変更を必須にする
- 平文を返してよいのは、`POST /users` と `POST /users/{id}/password-reset` の成功応答だけ
- これらの応答も `Cache-Control: no-store` とする
- 画面での受け渡し方法は BD-015
- CLI はこの仮パスワード発行方式を使わない。初期 Admin と緊急復旧で設定するパスワードは、非表示入力による本パスワードとする

秘密を応答に含めてよい操作:

| 操作 | 含めてよいもの |
|---|---|
| 未ログインの `GET /auth/csrf` | CSRF Token と `__Host-login-csrf` Cookie |
| ログイン後の `GET /auth/csrf` | CSRF Token |
| `POST /auth/login` | Session Cookie。JSON に Session ID は出さない |
| `POST /users` | 仮パスワード。一度だけ |
| `POST /users/{id}/password-reset` | 仮パスワード。一度だけ |

ログ、監査、上記以外の応答には、パスワード、ハッシュ、Cookie、Session ID、CSRF Token、ブラウザ識別子を含めない。CLI はパスワードを応答にも標準出力にも出さない。

## 6. 初期 Admin と緊急復旧

SCOPE-TBD-006 への設計結論である。要件定義書本文への記録は変更管理で行う。

初期化済み判定は `auth_bootstrap` の単一行で行う。`initialized_at` が入っていれば初期化済みとする。

共通:

- 管理用 Python CLI
- AWS では SSM Session Manager 経由。SSH 22 番は開けない
- DB マイグレーションとは分ける
- パスワードは Python の `getpass.getpass` など、端末でエコーしない対話入力とする
- 確認のため 2 回入力し、一致した場合だけ進む
- 対象 Admin、実行理由、対象環境、パスワードなどの操作者入力は、トランザクション開始前に終える。入力待ちで DB ロックを保持しない
- 平文の標準出力、コマンドライン引数、環境変数への事前設定、一時ファイル保存、SSM セッションログへの出力を禁止する
- AWS 公式は、Session Manager が入力コマンドと出力を記録し得ること、秘密入力時はエコーを止めることを案内している。`getpass` がエコーなし入力を使えない場合は `GetPassWarning` となり、その実行は失敗扱いにする
- パスワード方針は第 5 節と同じ
- 同じ advisory lock を使う
- Session Manager へ接続できることと、CLI を実行できることは別権限とする。SSM 接続権限だけでは復旧操作を許可しない
- 対象環境のInventory-InfraAdminに限定する。OS/DB権限の強制設定は構築前の必須確認事項（STEP 8-E）

初期化 CLI:

- 実行条件: `initialized_at IS NULL` かつ有効 Admin が 0 人
- 共通 advisory lock のあと判定する
- 成功時に Admin 行、`initialized_at`、成功監査を同一トランザクションで COMMIT する
- 途中失敗は ROLLBACK する。`initialized_at` も Admin 行も残さない
- 固定パスワードは禁止する
- 初期化済みなら再実行を拒否する
- 初期化で設定したパスワードは本パスワードとする。`must_change_password = false`、`temporary_password_expires_at = NULL`、`password_changed_at` を更新する。画面登録の仮パスワードとは分ける

緊急復旧 CLI:

- 初期化 CLI とは別コマンド
- システムがパスワード忘れを自動判定しない
- 実行できるのは、CLI 実行権限を持つ運用者だけである。Session Manager の接続権限だけでは実行できない
- IAM設計の承認済みRole分離に従う。この接続可否と CLI 実行可否は同一視しない
- 運用者が必要性を明示判断し、対象 Admin、実行理由、対象環境を入力する。理由が空なら実行しない
- 復旧対象は、既存の正当な Admin である。Staff や存在しない利用者は対象にしない
- 実行条件: 初期化済み、かつ操作可能な有効 Admin が 0 人
- 操作可能とは、有効かつパスワードを知っている Admin が画面から操作できる状態を指す。この判定は運用者の申告と DB 上の有効 Admin 状態を組み合わせ、アプリが忘れを推定しない
- 通常の利用者登録 API の代わりにはしない
- 成功時は対象を `role = admin`、`is_active = true`、`must_change_password = false`、`temporary_password_expires_at = NULL` とし、パスワードハッシュと `password_changed_at` を更新し、既存セッションをすべて失効し、監査を同一トランザクションで COMMIT する
- 監査項目: 操作者、対象 Admin、対象環境、実行理由、結果
- 失敗時は ROLLBACK し、失敗監査を別トランザクションで残す
- 最後の Admin 保護と矛盾させない。復旧は有効 Admin を 0 人のまま残す操作ではない
- 詳細な運用手順は BD-018 と BD-019 へ渡す

```mermaid
flowchart TD
    A[CLI 実行権限を持つ運用者が操作する] --> B{初期化か緊急復旧か}
    B -->|初期化| C[対象環境と本パスワードを非表示入力]
    B -->|緊急復旧| R[対象 Admin、理由、環境、本パスワードを入力]
    C --> D[入力完了後にトランザクション開始]
    R --> D
    D --> E[共通 advisory lock]
    E --> F{実行条件を満たすか}
    F -->|いいえ| G[拒否監査を COMMIT]
    F -->|はい| H[本パスワードのハッシュを保存]
    H --> I[緊急復旧なら Admin 状態を戻し既存セッションを全失効]
    I --> J[成功監査を同一トランザクションで COMMIT。初期化なら initialized_at も入れる]
    J --> K{COMMIT 成功?}
    K -->|いいえ| L[ROLLBACK]
    K -->|はい| M[平文を出力せず終了]
```

## 7. ユーザー管理

- 自己登録は禁止する。登録できるのは Admin だけ
- 物理削除はしない。無効化は `is_active = false`
- 再有効化しても、旧セッションは復活させない
- パスワード変更必須の利用者は、`GET /auth/me`、`GET /auth/csrf`、`POST /auth/password`、`POST /auth/logout` だけを使える
- パスワード変更後は全セッションを失効し、再ログインさせる
- 既存の `PATCH /users/{id}` は、ログインID、表示名、Role、有効状態の変更に使う（Adminのみ）。パスワードリセットは別 API にする

```mermaid
stateDiagram-v2
    [*] --> pending_password: Admin が登録。仮パスワード
    pending_password --> active: 本人が期限内にパスワード変更
    pending_password --> pending_password: 期限切れ。Admin が再発行
    active --> disabled: Admin が無効化
    disabled --> pending_password: Adminが再有効化・変更必須TRUE。旧セッションは戻さない
    disabled --> active: Adminが再有効化・変更必須FALSE。旧セッションは戻さない
    active --> pending_password: Admin がパスワードリセット
    disabled --> active: 緊急復旧 CLI。本パスワード。旧セッションは戻さない
    active --> active: 緊急復旧 CLI。本パスワード。既存セッションは失効
    pending_password --> active: 緊急復旧 CLI。本パスワード
```

`pending_password` は `must_change_password = true` で表す。独立した status 列は置かない案とする。初期化 CLI で作る最初の Admin は `active` から開始する。緊急復旧後は `role = admin`、`is_active = true`、`must_change_password = false` とする。

## 8. 最後の Admin 保護

- 最後の有効 Admin の無効化、Staff への降格、管理者による仮パスワードリセットは禁止する
- 判定と更新は同一トランザクションで行う
- `pg_advisory_xact_lock` を使う。トランザクション終了で解放される
- ロックキーは、無効化、降格、管理者リセット、初期化 CLI、緊急復旧 CLI で共通にする
- ロック後に、有効 Admin 数、操作者の最新権限、対象の最新状態を再確認する
- 緊急復旧は、操作可能な有効 Admin が 0 人のときだけ許可する。最後の有効 Admin を無効化する操作ではない

ロック順序:

1. 共通 advisory lock
2. 対象 `users` 行を ID 昇順で `FOR UPDATE`
3. 操作者が対象と異なる場合も、ID 昇順を守る
4. 関連セッション失効
5. 成功監査
6. COMMIT

在庫系のロック順序とは、業務更新時だけ資源が重なる。その場合は第 3.3 節のとおり、`users` を在庫より先に取る。

```mermaid
flowchart TD
    A[無効化または降格要求] --> B[共通 advisory lock]
    B --> C[対象 users を ID 昇順でロック]
    C --> D[操作者が有効 Admin か再確認]
    D --> E{対象が最後の有効 Admin か}
    E -->|はい| F[409 LAST_ADMIN_PROTECTED]
    E -->|いいえ| G[更新と全セッション失効]
    G --> H[監査して COMMIT]
```

## 9. セッション失効

- ログアウトは、サーバー側失効のあと Cookie を削除する
- 無効化、Role 変更、パスワード変更、パスワードリセット、緊急復旧では、対象ユーザーの全セッションを失効する
- DB 復元時は旧セッションを復活させない。復元後に `sessions` を失効または削除する手順を BD-018 へ渡す
- 失効済み・期限切れセッションは定期削除する。実効失効から7日保持する（STEP 8-E）
- DB 障害時は認証を迂回せず 503 で拒否する
- 失効処理は `revoked_at IS NULL` の行だけを更新する

## 10. ログイン試行制限

PostgreSQL で管理する。永久ロックはしない。アカウント制限と IP 制限は別行にする。アカウントは失敗回数、IP はログイン要求回数であり、同じカウンタにしない。

| 単位 | 条件 | 制限 |
|---|---|---|
| アカウント | 固定窓 15 分以内に 5 回失敗 | 15 分 |
| IP | 固定窓 5 分間に 60 回のログイン要求 | 窓が終わるまで |

処理。IP 側は短い独立トランザクション、アカウント側は検証完了までロックを保持する。

IP:

1. `POST /auth/login` を受けたら、CSRF 検証より前に IP 行を確保する
2. IP 行を `INSERT ... ON CONFLICT DO NOTHING` し、`SELECT ... FOR UPDATE` する
3. `locked_until` が `clock_timestamp()` より未来なら、窓の初期化をせず、要求回数を一度加算して COMMIT し、429
4. IP の窓が 5 分以上なら、要求回数だけを初期化する。有効な `locked_until` は消さない
5. 要求回数を一度だけ加算する。CSRF 拒否、認証失敗、成功のいずれでも加算は 1 回だけ
6. 加算後に上限を超えていれば制限を設定し、COMMIT して 429
7. 制限内なら COMMIT して次へ進む

アカウント:

1. CSRF 消費に成功したあと、アカウント行を同様に確保する。未登録 `login_id` でも作る
2. アカウントの `locked_until` が未来なら 429。窓初期化でロックを早期解除しない。パスワード検証へ進まない
3. アカウントの窓が 15 分以上なら、失敗回数だけを初期化する
4. 行ロックを保持したまま FastAPI がパスワードを検証する
5. 失敗なら失敗回数を増やす。5 回到達で `locked_until = clock_timestamp() + 15 分`。COMMIT してから 401 または 429 を返す
6. 5 回目の失敗が COMMIT されたあと、待機していた次の要求はロック取得後に 429 となり、パスワード検証へ進まない
7. 失敗カウンタのリセットは、セッション発行まで含めてログインが成功した場合に限る
8. 成功しても IP の要求回数は消さない

- 制限時は 429 `RATE_LIMITED` とし、`Retry-After` に解除までの秒数を付ける
- カウンタ更新は認証失敗時にも COMMIT する。エラー応答で ROLLBACK しない
- ロック待機のタイムアウト、トランザクションタイムアウト、DB 障害では認証を続けず、安全側に失敗させる。503 または制限時の 429 とし、検証成功扱いにしない
- 期限切れ行は定期削除する
- クライアント IP は、ALB が `append` した `X-Forwarded-For` の右端を使う。信頼されたALB経由のみとし、STEP 8-Eの検証条件に従う

## 11. 監査ログ

PostgreSQL の `audit_logs` で管理する。

- Append-only
- 通常のアプリ Role は INSERT と SELECT のみ。UPDATE / DELETE は禁止する。これは DB Role の設計条件であり、NFR-SEC-005 の AWS IAM 最小権限とは別である
- 期限切れ削除は専用の運用 Role で行う
- 保存期間は 90 日。認証認可監査は決定済み。他の監査範囲はNFR-TBD-009で残す
- NFR-SEC-010の認証・認可監査はMVP必須。その他の監査範囲はNFR-TBD-009
- 記録対象: ログイン成否、ログアウト、認可拒否、ユーザー登録、初期 Admin 作成、緊急復旧、無効化、再有効化、Role 変更、パスワード変更・リセット、試行制限、セッション失効
- 項目: 操作者、対象、日時、結果、Request ID。必要なら IP。緊急復旧では実行者、理由、対象環境を `detail` に残す。秘密は入れない
- 成功監査と業務更新は同一トランザクション
- 失敗監査は、業務トランザクションの ROLLBACK で消えないよう、別トランザクションで残す
- パスワード、ハッシュ、Cookie、Session ID、CSRF Token は記録しない

在庫変更履歴 `inventory_movements` とは別物である。認証監査を履歴テーブルへ混ぜない。

## 12. AWS・運用

- AWS 管理者 MFA 必須を維持する
- アプリログは CloudWatch Logs の構造化ログ。保存期間 14 日。環境設計の承認済み方針と揃える
- NFR-OPS-002 の 30 日は暫定目標のまま。要件本文は更新しない。差は BD-019 で揃える
- AWS 操作監査は CloudTrail
- Session Manager のログ保存は BD-006-TBD-007 のまま未決。CLI はログへパスワードを出さない前提で設計する
- アプリ MFA と AWS WAF は、リスクと費用の評価後に導入する
- AWS 月額税込 5,000 円以内を維持する
- Development、Staging、Production を分離する
- 学習時のみ AWS を稼働する
- CI は AWS 停止中も実行できる構成とする

## 13. API 設計案

既存 OpenAPI 0.1.0 に存在する認証・ユーザー操作は次のとおり。

- `POST /api/v1/auth/login`
- `POST /api/v1/auth/logout`
- `GET /api/v1/users`
- `POST /api/v1/users`
- `GET /api/v1/users/{id}`
- `PATCH /api/v1/users/{id}`

追加 API:

| 操作 | URI | 成功 |
|---|---|---|
| 自分の情報 | `GET /api/v1/auth/me` | 200 |
| CSRF Token | `GET /api/v1/auth/csrf` | 200 |
| 自分のパスワード変更 | `POST /api/v1/auth/password` | 204。その後再ログイン |
| Admin によるリセット | `POST /api/v1/users/{id}/password-reset` | 200。仮パスワードを一度だけ返す |

全端末ログアウト API は将来拡張とし、初期契約に入れない。

OpenAPI の securitySchemes 案:

- `cookieAuth`: apiKey、in: cookie、name: `__Host-session`
- 状態変更は加えて `X-CSRF-Token` ヘッダー
- `login` と未ログインの `GET /auth/csrf` はセッション不要。ログインはログイン CSRF が必要。非業務の `GET /api/v1/health` はBD-022 STEP 7-B Aにより別の認証不要運用確認。セッション・Cookie・CSRF・業務データ更新なし。保護APIの認可は緩和しない。

| Status | 使う場面 | code 案 |
|---|---|---|
| 401 | 未ログイン、セッション失効、期限切れ、ログイン失敗、仮パスワード期限切れ | `AUTHENTICATION_REQUIRED` |
| 403 | 認証済みだが権限不足、CSRF / Origin 不一致、パスワード変更必須で業務 API | `FORBIDDEN`、`CSRF_REJECTED`、`PASSWORD_CHANGE_REQUIRED` |
| 409 | 最後の Admin 保護、`version` 競合、同時ログインの一意制約 | `LAST_ADMIN_PROTECTED`、`VERSION_CONFLICT` |
| 422 | 文字数、弱いパスワード、入力形式 | `VALIDATION_ERROR` |
| 429 | 試行制限、CSRF 発行制限 | `RATE_LIMITED` |
| 503 | DB 障害など、認証を継続できない | `TEMPORARILY_UNAVAILABLE` |

ログイン失敗は 401 とし、利用者の有無を分けない。Staff のユーザー管理は 403。存在しないユーザー ID の参照は、Admin でも 404 とする。既存 API の 404 / 409 方針は維持する。

権限の全件は [権限マトリクス](permission-matrix.md) を正とする。

## 14. データモデル変更候補

DB1.2の現行認証表定義と整合する。認証用の表と、在庫・受発注の業務表を混同しない。冪等性キー表は API Draft の候補であり、セッション保管には使わない。

変更候補のテーブル数:

| 由来 | テーブル | 件数 |
|---|---|---|
| BD-010 1.0 | `users`、`products`、`suppliers`、`inventories`、`inventory_movements`、`orders`、`order_items`、`shipments`、`purchase_orders`、`purchase_order_items`、`receipts` | 11 |
| BD-012 Draft | `idempotency_keys` | 1 |
| BD-014 | `sessions`、`login_attempts`、`audit_logs`、`login_csrf_tokens`、`auth_bootstrap` | 5 |
| 合計 | 変更管理後の候補 | 17 |

`users` への列追加はテーブル数に含めない。

```mermaid
erDiagram
    users ||--o{ sessions : has
    audit_logs }o--o| users : actor
    users ||--o{ inventory_movements : changes
    login_attempts {
        bigint id PK
        string scope_type
        string scope_key
    }
    login_csrf_tokens {
        bigint id PK
        string browser_id_hash
        string token_hash
        timestamptz expires_at
        timestamptz consumed_at
    }
    auth_bootstrap {
        int id PK
        timestamptz initialized_at
    }
    users {
        bigint id PK
        string login_id UK
        string password_hash
        boolean must_change_password
        boolean is_active
        string role
        int version
    }
    sessions {
        bigint id PK
        bigint user_id FK
        string session_token_hash UK
        timestamptz revoked_at
    }
    audit_logs {
        bigint id PK
        bigint actor_user_id FK
        string action
        uuid request_id
    }
```

`audit_logs.actor_user_id` は NULL 可である。失敗ログインでは操作者行が無いことがある。`login_csrf_tokens.consumed_at` と `sessions.revoked_at` も NULL 可である。`auth_bootstrap.initialized_at` は初期化前 NULL 可である。

### 14.1 users への追加候補

既存列は維持する。login_id・display_nameはVARCHAR(255)、空文字/空白のみ拒否。login_idの比較・正規化はSTEP 8-Eの規則で統一。その他一般入力の詳細は別。

| 論理名 | 物理名 | 型 | NULL | 制約 | 役割 |
|---|---|---|---|---|---|
| パスワードハッシュ | `password_hash` | VARCHAR | 不可 | なし | Argon2id の PHC 文字列 |
| パスワード変更必須 | `must_change_password` | BOOLEAN | 不可 | なし | 画面登録時 TRUE。CLI の本パスワードでは FALSE |
| 仮パスワード期限 | `temporary_password_expires_at` | TIMESTAMPTZ | 可 | なし | 発行 + 24 時間 |
| パスワード更新日時 | `password_changed_at` | TIMESTAMPTZ | 可 | なし | 再検証用 |

### 14.2 sessions

| 論理名 | 物理名 | 型 | NULL | 制約 |
|---|---|---|---|---|
| セッションID | `id` | BIGINT IDENTITY | 不可 | PK |
| 利用者 | `user_id` | BIGINT | 不可 | FK `users.id` |
| Session ハッシュ | `session_token_hash` | CHAR(64) | 不可 | UNIQUE |
| CSRF ハッシュ | `csrf_token_hash` | CHAR(64) | 不可 | なし |
| 作成日時 | `created_at` | TIMESTAMPTZ | 不可 | なし |
| 最終操作 | `last_seen_at` | TIMESTAMPTZ | 不可 | なし |
| 絶対期限 | `absolute_expires_at` | TIMESTAMPTZ | 不可 | `absolute_expires_at > created_at` |
| 失効日時 | `revoked_at` | TIMESTAMPTZ | 可 | なし |
| 失効理由 | `revoke_reason` | VARCHAR | 可 | なし |

索引:

- `UNIQUE (session_token_hash)`
- `UNIQUE (user_id) WHERE revoked_at IS NULL`
- `(user_id, revoked_at)`
- 述語に `now()` や `last_seen_at` との比較は使わない

### 14.3 login_attempts

| 論理名 | 物理名 | 型 | NULL | 制約 |
|---|---|---|---|---|
| ID | `id` | BIGINT IDENTITY | 不可 | PK |
| 単位 | `scope_type` | VARCHAR | 不可 | CHECK (`account`, `ip`, `csrf_ip`) |
| 対象 | `scope_key` | VARCHAR | 不可 | `login_id` または IP |
| 窓開始 | `window_started_at` | TIMESTAMPTZ | 不可 | なし |
| 回数 | `attempt_count` | INTEGER | 不可 | `attempt_count >= 0` |
| 制限解除 | `locked_until` | TIMESTAMPTZ | 可 | なし |
| 更新日時 | `updated_at` | TIMESTAMPTZ | 不可 | なし |

`UNIQUE (scope_type, scope_key)`。アカウント行の `attempt_count` は失敗回数、ip 行の `attempt_count` はログイン要求回数、csrf_ip 行は匿名CSRF発行要求回数である。

### 14.4 login_csrf_tokens

| 物理名 | 型 | 制約 |
|---|---|---|
| `id` | BIGINT IDENTITY | PK |
| `browser_id_hash` | CHAR(64) | UNIQUE。同一ブラウザは 1 行 |
| `token_hash` | CHAR(64) | UNIQUE。再発行時に置き換える |
| `expires_at` | TIMESTAMPTZ | NOT NULL。再発行時に更新する |
| `consumed_at` | TIMESTAMPTZ | NULL 可。再発行時は NULL に戻す |

### 14.5 audit_logs

| 物理名 | 型 | NULL | 制約 |
|---|---|---|---|
| `id` | BIGINT IDENTITY | 不可 | PK |
| `occurred_at` | TIMESTAMPTZ | 不可 | なし |
| `actor_user_id` | BIGINT | 可 | FK `users.id` |
| `actor_login_id` | VARCHAR | 可 | 失敗ログイン用 |
| `action` | VARCHAR | 不可 | なし |
| `target_type` | VARCHAR | 可 | なし |
| `target_id` | VARCHAR | 可 | なし |
| `result` | VARCHAR | 不可 | CHECK (`success`, `failure`, `denied`) |
| `request_id` | UUID | 不可 | なし |
| `client_ip` | VARCHAR | 可 | なし |
| `detail` | JSONB | 可 | 秘密を入れない |

索引: `(occurred_at)`、`(actor_user_id, occurred_at)`、`(request_id)`。

### 14.6 auth_bootstrap

| 物理名 | 型 | 制約 |
|---|---|---|
| `id` | INTEGER | PK。値は 1 のみ |
| `initialized_at` | TIMESTAMPTZ | NULL 可 |
| `updated_at` | TIMESTAMPTZ | NOT NULL |

## 15. 旧版の変更管理・TBD 対応（履歴）

| 対象 | 影響 | 扱い |
|---|---|---|
| BD-010 | `users` 列追加、認証 5 テーブル。11 から 17 テーブル候補 | 変更管理。本文は未更新 |
| BD-012 / OpenAPI | securitySchemes、追加 API、エラー、Cookie、CSRF、no-store。業務ロックの前に `users` 行ロックを足す案 | 変更管理。Draft 本文は未更新 |
| BD-013 / ADR-004 | 方式は同じ。詳細は本書が具体化 | 参照のみ。Status は変えない |
| BD-015 | ログイン、初回変更、仮パスワード表示、CSRF 取り直し | 引継ぎ |
| BD-018 | 復元後セッション、CLI の非表示入力、緊急復旧手順 | 引継ぎ。一時ファイル手順は渡さない |
| BD-019 | 監査 90 日、ログ 14 日、SSM ログ、NFR 30 日暫定 | 引継ぎ |
| BD-020 / BD-021 | PostgreSQL Service Container、品質ゲート、秘密スキャン、RTM | 方針のみ。正式 RTM は BD-021 |
| NFR 0.5 | 監査 90 日、アプリログ 14 日、暫定 30 日の差 | 要件本文は更新しない |
| WBS 0.5 | 完了条件は変えない | 更新しない |

| 要件・未決 | 本書での扱い | 正式解消 |
|---|---|---|
| NFR-TBD-010 | PostgreSQL セッションを前提にする | 要件定義書への記録は変更管理。比較書承認と ADR Accepted は別 |
| NFR-TBD-011 / OPEN-17 | 権限マトリクス 1.0 を置く | 要件定義書への記録は変更管理 |
| SCOPE-TBD-006 | CLI による初期 Admin を本書で確定 | 要件定義書への記録は変更管理 |
| NFR-TBD-009 | 監査 90 日は設計方針 | BD-019 と要件判断 |
| NFR-OPS-002 | 30 日は暫定。設計はアプリログ 14 日 | BD-019 |
| NFR-TBD-013 | 脆弱性検査の合格基準 | Phase 3 |
| Issue #30 CLOSED と Draft 文書 | 差を記録する | BD-022 まで |

変更管理 Issue の候補:

- ID: BD-CHANGE-004
- タイトル: `BD-013・BD-014 認証・認可設計に伴う関連設計書の更新`
- BD-013 と BD-014 の反映を同一 Issue にまとめ、重複起票を防ぐ

確認結果:

- GitHub 上の変更管理 Issue は #54 `BD-CHANGE-001` だけが OPEN。対象は S3 Gateway Endpoint であり、本候補と重複しない
- 文書上の候補として BD-CHANGE-002 が BD-011 にある。Issue としては存在しない
- BD-CHANGE-003 は文書上も Issue 上も未使用
- 比較書 0.3 Draft は同じ BD-CHANGE-004 番号で別名を使っている。起票時は本タイトルへ揃える
- 今回は起票しない

対象:

- DB: 17 テーブル構成候補。`users` 列追加、認証 5 テーブル、冪等性 1 テーブル
- API 契約: securitySchemes、追加 API、Cookie、CSRF、エラー、no-store
- ADR-004: 方式の詳細参照。Status 更新は別承認
- 関連要件: NFR-TBD-010 / 011、OPEN-17、SCOPE-TBD-006 の要件本文への記録
- ロック順序: 業務更新の前に認証系ロックを取る順序

## 16. 旧版の未決事項（履歴。現行結論はSTEP 8-E節）

| ID | 内容 | 担当 | 決定時期 | 完了条件 |
|---|---|---|---|---|
| NFR-TBD-010 | 認証方式の要件上の正式結論 | プロジェクト責任者 | 変更管理 / BD-022 | 公開前。要件本文へ結論を残す |
| NFR-TBD-011 / OPEN-17 | 権限細目の要件上の記録 | プロジェクト責任者 | 変更管理 / BD-022 | 公開前。権限マトリクス 1.0 と矛盾しない |
| SCOPE-TBD-006 | 初期 Admin 方法の要件上の記録 | プロジェクト責任者 | 変更管理 / BD-022 | 公開前。本書第 6 節と矛盾しない |
| NFR-TBD-009 | 監査範囲と保存期間 | プロジェクト責任者 | BD-019 | 公開前。監査 90 日方針との差を解消または保留記録 |
| NFR-TBD-013 | 脆弱性検査の失敗条件 | プロジェクト責任者 | Phase 3 | 実装開始前ではなく、CI 本運用前 |
| BD-014-TBD-001 | pepper の採否 | プロジェクト責任者 | 実装前 | 実装開始前 |
| BD-014-TBD-002 | 失効セッションの保持日数 | プロジェクト責任者 | BD-018 / BD-019 | 公開前 |
| BD-014-TBD-003 | 弱いパスワード拒否リストの正本 | プロジェクト責任者 | 実装前 | 実装開始前 |
| BD-014-TBD-004 | `csrf_secret` の保管場所 | プロジェクト責任者 | 実装前。Secrets Manager 候補 | 実装開始前 |
| BD-014-TBD-005 | ログイン前 CSRF 発行の回数と窓 | プロジェクト責任者 | 実装前 | 実装開始前 |
| BD-014-TBD-006 | HMAC キーローテーション時に旧キーを残す時間 | プロジェクト責任者 | 実装前。案は 8 時間 | 実装開始前 |
| BD-014-TBD-008 | CLI 実行権限と SSM 接続権限の強制方法 | プロジェクト責任者 | インフラ構築前 | 公開前。SSM 接続だけでは CLI を実行できない |
| BD-010-TBD-001 | login_id最大255文字決定済み。文字比較/正規化詳細 | プロジェクト責任者 | DB/API統一 | 実装開始前 |
| BD-006-TBD-007 | Session Manager のログ保存 | プロジェクト責任者 | BD-019 または構築前 | 公開前 |
| Issue #30 | Close 済みだが比較書は Draft | プロジェクト責任者 | BD-022 | 基本設計承認時 |
| ADR-004 | STEP 9 Accepted | プロジェクト責任者 | 個別承認済み | 全体承認は別 |
| BD-CHANGE-004 | 関連設計書への反映 | プロジェクト責任者 | 起票承認後 | 実装開始前 |

BD-014-TBD-007 は、CLI パスワードを本パスワードとする決定により解消した。

## 17. 参照した公式仕様

- [Python secrets](https://docs.python.org/3/library/secrets.html)
- [Python getpass](https://docs.python.org/3/library/getpass.html)
- [Python hmac](https://docs.python.org/3/library/hmac.html)
- [OWASP Session Management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
- [OWASP Password Storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)
- [OWASP CSRF Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)
- [MDN Set-Cookie](https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Set-Cookie)
- [PostgreSQL Explicit Locking](https://www.postgresql.org/docs/current/explicit-locking.html)
- [PostgreSQL Partial Indexes](https://www.postgresql.org/docs/current/indexes-partial.html)
- [PostgreSQL Date/Time Functions](https://www.postgresql.org/docs/current/functions-datetime.html)
- [ALB X-Forwarded headers](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/x-forwarded-headers.html)
- [Session Manager logging](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-logging.html)

公式仕様は 2026-12-26 時点の設計根拠。実装前に再確認する。`now()` がトランザクション開始時刻を返すこと、`getpass` がエコーなし入力を提供すること、Session Manager が入力と出力を記録し得ることは、上記公式資料で確認した。

## 18. 変更履歴

| 日付 | 版 | 内容 |
|---|---|---|
| 2026-12-26 | 0.1 Draft | 意思決定 14 項目と追加提案 P01〜P10 に基づき、認証・認可の基本設計案を作成した。承認済み文書は更新していない |
| 2026-12-26 | 0.2 Draft | 初回レビューの M-01〜M-06 と Minor を反映した。同時実行、CSRF、試行制限、仮パスワード、初期 Admin、監査の多重度、P01〜P14 の一覧を更新した。正式承認は未実施 |
| 2026-12-26 | 0.3 Draft | 最終レビューの M-01〜M-04 と Minor、追加意思決定 5 項目を反映した。業務更新の行ロック、CSRF 消費の独立 COMMIT、試行回数の保持、CLI の非表示入力、P13 廃止、17 テーブル候補を書いた。正式承認は未実施 |
| 2026-12-26 | 1.0 Approved | 0.3 最終レビューの残指摘を反映した。アカウント試行制限のロック保持、IP 要求回数の独立加算、CLI 本パスワードと復旧後状態、CSRF 再発行、BD-CHANGE-004 の統合案を確定した。テストは未実施。要件定義書と ADR-004 の状態は更新していない |

## BD-022 STEP 8-D 整合更新（2026-12-30）

AdminのログインID変更はversionとUNIQUE確認、対象の全セッション失効、アカウント試行制限引継ぎ、監査（旧/新ID、操作者、対象、結果。秘密なし）を同一トランザクションとする。旧IDは未登録IDと同じ401。ロック前に現ID候補を読み、旧/新のアカウント試行行を必要なら作成し同一比較規則の決定的な順でFOR UPDATE（同一IDは一度）。必要な最後のAdmin共通advisory lock→関係users ID昇順→sessions→監査。users取得後に現IDとversion・権限・制限候補を再検証し、不一致はROLLBACK/409。usersを保持して試行行を取り直さない。新IDに既存の試行状態があれば旧/新の有効制限・失敗回数を弱めず引き継ぎ、旧ID側の制限を消さない。IP試行行は変更しない。窓の境界、競合時集約式、行の比較はSTEP 8-Eで決定し、期限削除との同期を実装前に具体化して境界値・同時実行試験で確認。ログインはアカウント試行行→usersの既決順序を維持し、ロック後にlogin_idも再検証、変更済みならセッション発行せず失敗。異なるIDの同時変更・ログイン、重複ID、途中障害の原子性を検証する。

FastAPIの全応答X-Request-ID、401は独自 `WWW-Authenticate: Session realm="inventory"`（Bearer/Basicなし）。認証/CSRF/仮パスワード応答はno-store。OpenAPI 1.0.0 Approved。認証文書自体はDraftのまま次回文書別レビュー。

## BD-022 STEP 8-E（2026-12-30）

- Pepper は MVP では採用しない。Argon2id（19 MiB、iteration 2、parallelism 1）と個別 Salt を使用し、実環境で負荷を測定する。パスワードは NFC 正規化後 15〜128 文字（新規設定時）、文字種強制・定期変更なし。版管理されたローカルの弱パスワードリストと login_id を含む値を拒否する。外部APIへ送信しない。リストの出典・ライセンス・更新・テストfixtureは実装前に確定する。
- 失効セッションは実効失効時刻から7日、ログイン前CSRF行は期限切れから24時間、試行行は全適用窓・ロックの終了から24時間保持する。日次の有界削除、行ロック後の実時刻再確認、分離した保守権限を使い、有効行は削除しない。認証認可監査90日、アプリログ14日（30日化は改善候補）。復元時は既存の全セッション失効方針を維持する。
- csrf_secret は環境別Secrets Manager、FastAPI用Roleに対象secretの読取のみ付与。Local/CIは独立したテスト鍵。Next.js・Git・ログへ渡さない。通常ローテーションは現行/直前の2鍵のみ、旧鍵は切替後最大8時間。現在有効なセッションに限り保存済みcsrf_token_hashと各鍵のHMAC由来ハッシュを定数時間比較して該当鍵を選ぶ。新セッションは現行鍵のみ。期限延長なし。旧鍵の猶予中に再切替する場合は猶予満了を待つか影響セッションを失効する。漏えい時は旧鍵を即時拒否し影響セッション（識別不能なら全件）を失効。複数実行環境の鍵切替不整合は安全側に失敗させる。
- 匿名 GET /auth/csrf はIP単位60回/5分固定窓、61回目以降429 RATE_LIMITED、Retry-After必須（残秒切上げ）。発行・再発行前に独立トランザクションで一度だけ計数し、拒否時Tokenを更新しない。login_attempts に scope_type=csrf_ip を追加（account/ipとは独立）。認証済み取得は同一Tokenを返し匿名発行枠を消費しない。失効Cookieは401。
- CLI は対象環境の Inventory-InfraAdmin のみ。通常OperatorのSSM接続はCLI実行・sudo・Docker操作・秘密取得を許さない。AWS実行主体と操作者を監査に対応付け、OS実行権限・DB権限を分離する。非表示入力・秘密非出力を維持。強制設定・実証は構築前/公開前の条件。
- login_id はNFC、大小文字を区別、trimしない。前後のUnicode空白を拒否、正規化後1〜255文字。DB UNIQUE・検索・試行キーとAPIを同一規則（決定的なバイト比較/C相当）にする。改名時は旧新の正規化済み試行行を決定的な順でロックし、現行固定窓の件数を加算（上限5）、有効窓のうち終了が遅いもの、ロック期限の遅いものを新IDへ継承する。合算5で現行ロックがなければ15分ロック。旧行は保持しIP行は変更しない。期限境界は now >= deadline、ロック後の実時刻。登録と改名も同一キー順を守る。必要なら共通Admin advisory lock→関係users ID昇順→ユーザー行再検証→sessions→監査の既決順序を守る。
- 再有効化は must_change_password、既存ハッシュ、仮パスワード有効期限を保つ。変更必須なら pending_password、そうでなければ active。旧セッション復活や仮パスワード自動発行なし。期限切れ仮パスワードは別の管理リセットが必要。
- 最後の有効Adminへの管理者パスワードリセットは409 LAST_ADMIN_PROTECTED。無効化・降格・初期化・復旧と同じadvisory lock下で判定し、失敗時は状態・セッション・成功監査を変えない。Staffは403、未知対象404。本人の通常パスワード変更・既決の緊急復旧は別。
- AWSではALB appendの右端IPのみを信頼し、ALB経由がSG等で保証される通信に限定する。IPv4/IPv6を検証し、欠落・不正・未信頼経路の発行/ログインは安全側に拒否。直接公開禁止、左端の任意入力は信頼しない。Local/CIは信頼されたテスト経路のpeer IPを使い、外部から任意指定させない。

現行契約：DB1.2、API1.1、OpenAPI1.1.0、権限マトリクス1.3、認証テスト1.2。BD-014-TBD-001〜006、008の設計方針は決定反映済み、具体的実装・試験条件は上記。旧TBD表は履歴。NFR-TBD-013等の残条件はレビュー記録参照。

## BD-022 STEP 8-F（2026-12-30）

GET /api/v1/auth/csrf が提示された __Host-session を失効・期限切れ・無効とサーバで確定した場合、401 AUTHENTICATION_REQUIRED、Session challenge、no-store、X-Request-ID、Set-Cookie: __Host-session=; Max-Age=0; Path=/; Secure; HttpOnly; SameSite=Lax（Domainなし）を返し、CSRF Tokenは発行しない。Cookie削除後、画面は保護データ・CSRF・未解決キーを破棄してログイン画面で匿名CSRFを1回だけ再取得する。再取得が401/429/503等なら自動ループせず利用者に再操作を求める（429はRetry-Afterを尊重）。DB障害・検証不能・不明な結果は503等の安全側応答としCookieを無条件に削除せず認証を迂回しない。保護APIの401は従来のchallenge・拒否を維持し、失効Cookie削除契約はgetCsrfだけに限定。複数タブの競合で新Cookieを失った場合も再認証し、旧セッションを復活させない。

本人のログインID変更・降格・無効化成功で自身のセッションが失効する場合は保護データ・CSRF・操作中キーを消去し、詳細への遷移をせずログインへ。本人の管理リセット成功が許可された場合だけ、通常の保護画面を破棄して成功応答の仮パスワードを一時メモリの独立ダイアログに一度表示し、閉じる/離脱で消去してログインへ。再取得・再表示・永続保存なし。結果不明のリセットは自動再送せず、他の有効Adminによる確認・再発行へ。最後の有効Adminへの管理リセットは409のまま。他人の変更/リセットは既存詳細遷移。本人の表示名のみ変更でセッションが有効なら詳細へ。
通常の本人パスワード変更は既存changeOwnPasswordを使用。画面のデータ破棄はサーバ失効の代替ではない。API1.2/OpenAPI1.2.0。

## BD-022 STEP 9（2026-12-30）

既承認仕様の本文・要件ID・API契約・テスト実行状態は維持。ADR-001〜008は個別Accepted。過去のDraft/Proposedの記載、当初の版や起票前の記録は当時の履歴。現行参照は[基本設計レビュー記録](basic-design-review.md)、未決と実設定・実試験の区分は[設計指摘登録簿](design-issue-register.md)を正とする。
