# BD-013 認証方式比較書・決定案

- 文書ID: BD-DOC-013
- 文書名: 認証方式比較書
- Version: 0.2
- Status: Draft（レビュー指摘を反映。文書の正式承認と NFR-TBD-010 の解消は未実施）
- 作成日: 2026-12-26
- 対象: [BD-013 / Issue #30](https://github.com/YuyaK0409/Inventory-Management--System/issues/30) / WBS 2.13
- 後続: [BD-014 / Issue #31](https://github.com/YuyaK0409/Inventory-Management--System/issues/31)
- ADR: [ADR-004](../adr/ADR-004-cognito-redis-authentication.md)（Proposed）

本書は BD-013 の方式比較と結論案である。WBS と Issue #30 の完了条件は、未決 NFR-TBD-010 への結論案があることである。STEP 8 の選択記録、本書の承認、ADR の Accepted は別である。

## 1. 目的・範囲・完了条件

NFR-TBD-010（認証方式、計画書 TBD-004）への結論案を残す。FR-018（ログイン・ログアウト）、FR-019（Adminのみユーザー登録・変更）、FR-020（Admin/Staffの区分）、NFR-SEC-004（外部公開前の認証・認可）を維持する。Admin/StaffともMust業務操作を許可し、発注承認はShouldのまま。仕入先変更・無効化は既存APIの対象外。履歴の直接変更・削除を許さない。

BD-013は方式比較・基本方針・影響整理まで。初期Admin、最後のAdmin保護、権限マトリクス全件、API契約・DDL、設定値の最終確定、実装とクラウド構築は後続で扱う。Cognito採用で未承認のSaaS・外部IdP連携や新機能を追加しない。

前提: Next.js/TypeScript、FastAPI、PostgreSQL、単一企業・単一倉庫、同時利用者10人。初期EC2/Docker Compose、将来ECS/Fargate。AWS Organizations全体で税込5,000円/月以内（通常計画4,500円、予備500円）。学習時のみ稼働、無承認起動禁止。Staging/Productionは分離し、CIはAWS停止中も実行できるようにする。

参照: [計画書](../00_project/project-plan.md) 1.1、[WBS](../00_project/wbs.md) 0.5、[機能要件](../01_requirements/functional-requirements.md) 0.5、[非機能要件](../01_requirements/non-functional-requirements.md) 0.5、[スコープ](../01_requirements/scope.md) 0.4、[構成](system-architecture.md) 0.3 承認済み、[選定](aws-service-selection.md) 0.3 承認済み、[DB](database-design.md) 1.0 承認済み、[API](api-design.md) 0.1 Draft、[環境設計](environment-design.md) 0.1 Draft、[ADR管理](../adr/README.md)。既存の承認済み文書と API Draft の本文は、本書では上書きしない。

文中の区分は次のとおりとする。

- 選択記録: 比較書が STEP 8 および追加回答として記録した方針。Issue #30 に回答原本は無い
- 提案: 詳細設計の候補。未承認
- 未決: 後続タスクまたは責任者が決める事項
- 公式制約: 公式資料で確認した Cognito 等の動作。本書の承認事項とは分けて書く

## 2. 比較と結論案

| 評価軸 | 自前セッション＋PostgreSQL | 自前JWT＋Refresh Token | Cognito＋Redis（選択案） |
|---|---|---|---|
| 認証基盤 | 自前 | 自前 | Managed Login / User Pool |
| パスワード運用 | 自前ハッシュ・再設定 | 同左 | Cognitoへ委任 |
| 失効 | 共有DBで即時拒否 | JWT単独では追加対策 | アプリセッション失効＋Cognito失効 |
| アプリ負荷 | DB照会 | JWT検証・更新管理 | Redis＋DB照会、外部認証依存 |
| 初期費用・運用 | 比較的少ない | トークン管理が増える | User Pool、Redis資源・ネットワーク、ログ等の再見積もり |
| 学習 | セッション内部 | JWT内部 | AWS認証、OIDC、キャッシュ/セッション運用 |
| 拡張 | 共有DB | 検証鍵共有 | Redis共有ストア、将来ElastiCache |
| リスク | 資格情報管理 | 再利用・失効・鍵管理 | サービス依存、プロバイダと業務DBの整合、複雑化 |

単純さでは自前セッションに利点がある。比較書は、AWS・インフラを重点学習する方針のもと、Cognito＋Redis を選択案として記録する。MVP の規模に Redis が必須という判断ではない。Cognito Identity Pool は使わない案とする。利用者へ AWS 資格情報を発行しないためである。DB は業務データの正本とし、Redis を在庫や冪等性の正本にしない。

この選択案は、BD-003 の承認済み選定一覧、BD-004 の承認済み構成、NFR-TBD-010 をまだ解消しない。正式な結論は、責任者の文書承認と変更管理の後とする。

## 3. 選択記録

D01〜D12 は比較書が STEP 8 の回答として記録した項目、D13〜D15 は追加回答として記録した項目である。Issue #30 に回答原本は確認できない。選択記録と、詳細設計の候補値・未決を区別する。

| ID | 選択記録として書いた方針 | 候補値・未決 |
|---|---|---|
| D01 | Amazon Cognito User Pool | Identity Poolなし。プランは未決 |
| D02 | Redisでアプリセッション管理 | トークン保持・暗号化・キー設計はBD-014 |
| D03 | HTTPS、HttpOnly、Secure、SameSite=Lax、CSRF対策 | Cookie名、Path、CSRFトークン方式はBD-014 |
| D04 | Idle 30分、最大8時間を候補 | Access 15分、ID 15分、Refresh 8時間は詳細案。CognitoのSSO期限と区別 |
| D05 | サーバー側失効、保護APIで最新の利用者状態・権限を確認 | Redis削除とDB状態反映、競合・障害時整合性はBD-014 |
| D06 | 当初Argon2id＋Salt、追加回答でパスワード管理はCognitoへ委任 | usersにハッシュを追加しない。自前ハッシュは代替案 |
| D07 | 最小15文字、文字種強制・定期変更なしを基本 | 最大128文字を強制する標準ポリシーは採用しない。サービス上限と検証仕様をBD-014で確定 |
| D08 | Redisで試行制限 | Cognito直接のパスワード試行はCognitoの制限。Redisはアプリ側のみ |
| D09 | 固定RBAC、users.role | 権限細則・最後のAdminはBD-014 |
| D10 | AWS管理者MFA必須、アプリMFA/WAF/外部IdPは段階導入 | Cognito 本体の採否は本書の結論案であり、一次開発の承認済み選定ではない |
| D11 | ログイン成否、ログアウト、ユーザー/権限変更、拒否の監査、秘密非記録 | 自前側とCognito側の取得可能なログ・保持・費用をBD-019で照合 |
| D12 | pytest、実PostgreSQL結合、Playwright、検査、必須テスト成功をマージ条件 | Redis実結合も提案。詳細CI・品質基準はBD-020/021 |
| D13 | ローカル/初期EC2はDocker Compose上のRedis、ECS移行時ElastiCache検討 | ElastiCacheは現時点で構築しない |
| D14 | Managed Login＋Authorization Code Flow＋PKCE、FastAPIサーバー側セッション | confidential client、S256、state、nonceの具体設計はBD-014。Managed Login は Essentials 以上 |
| D15 | パスワード設定・試行制限・監査ログをサービス仕様に合わせる | 仕様で満たせない項目は差分として責任者へ提示 |

## 4. 論理構成・責務

次は選択案の論理図であり、物理配置・SG・ルートを承認するものではない。

```mermaid
flowchart TD
    U[ブラウザ] -->|HTTPS| A[ALB]
    A -->|画面| N[Next.js]
    A -->|API| F[FastAPI]
    U <-->|Managed Loginとリダイレクト| C[Amazon Cognito User Pool]
    F <-->|HTTPS OIDCコード交換・失効| C
    F <-->|内部ネットワーク| R[(Redis セッション・試行制限)]
    F <-->|内部ネットワーク| D[(PostgreSQL users・業務データ)]
    F --> L[監査・アプリログ]
```

- Cognito: 資格情報、ログイン、JWT発行、再設定、サービス側ロックアウト。
- FastAPI: OIDCクライアント、認証コールバック、アプリセッション、CSRF防御、毎回の認可、業務操作。
- Next.js: 画面・ナビゲーション。権限UIは補助のみ。Redis へ直接接続しない案とする。
- Redis: 一時セッション/ログイン処理中のstate等/アプリ側制限。永続的業務データやパスワードを置かない。
- PostgreSQL: `users.id` と Cognito `iss` / `sub` の一意な関連付け、`role`、`is_active`、`version`。未登録IDを自動で利用可能にしない。Admin/StaffはAWS IAM権限と別。
- 既存 DB 1.0 の `users.login_id` と、Cognito の username / email の対応は未決。BD-014 と DB 変更管理で決める。
- Cognito の自己登録は許可しない案とする。確定は責任者承認後。Managed Login から第三者が利用者を作れないことを方式条件の候補にする。
- Cognito接続はAWS環境の既存外向き通信経路で可能か検証する。プライベートEC2の外部HTTPS通信、コールバックのHTTPS公開URL、登録済みURI、DNS/TLSを変更管理する。ブラウザの Managed Login は ALB を経由せず Cognito ドメインへ向かう。
- Staging/Productionは別User Pool・App Client・Redis・DB・秘密とする案。環境設計 0.1 Draft の4アカウント分離と合わせる。Local及びCIにProduction資格情報を使わない。

## 5. 認証フロー（詳細案）

```mermaid
sequenceDiagram
    participant U as ブラウザ
    participant F as FastAPI
    participant C as Cognito
    participant R as Redis
    participant D as PostgreSQL
    U->>F: ログイン開始
    F->>R: 一時的state・nonce・PKCE verifier保存
    F-->>U: Cognitoへのリダイレクト
    U->>C: Managed Loginで認証
    C-->>U: 登録済みCallbackにcode・stateを返す
    U->>F: Callback
    F->>R: state照合・一回限り消費
    F->>C: code・verifier・クライアント認証
    C-->>F: ID / Access / Refresh Token
    F->>F: トークン検証
    F->>D: iss/sub で利用者検索、is_active確認
    F->>R: 新規アプリセッション登録
    F-->>U: HttpOnly Cookie・画面へリダイレクト
    U->>F: 保護API + Cookie
    F->>R: セッション期限・失効確認
    F->>D: 最新のユーザー状態・権限確認
    F-->>U: 権限内の応答
```

- 認可コードのみ、PKCE S256。stateは元のブラウザと束縛・短期・単回使用、nonceもID Tokenで照合。Redirect URIの完全一致、外部URLへの任意リダイレクト禁止。
- CognitoのJWKS/許可アルゴリズム・署名・iss・exp・token_useを検証。ID Tokenはaud、Access Tokenはclient_idと必要なscope、audがリソース用に付く場合はそのaudを確認する。鍵ローテーション、時刻ずれ、エラー処理は詳細設計。ID Tokenを業務APIのBearer認証に流用しない。
- ブラウザに生JWTやRefresh Tokenを渡す構成にしない。推測困難なランダムなアプリSession IDをCookieで扱い、サーバー側でセッション参照する。CookieのSecure/HttpOnly/SameSite=Lax、CSRFトークン・Origin検証等を組み合わせる。認証レスポンスはキャッシュしない。
- 30分idleと8時間absoluteを両方強制する案。TTL更新で最大8時間を延長しない。CognitoのManaged Login SSO Cookieの有効期間は別であり、自動再ログインで最大期限が形骸化しないよう、明示ログイン時の再認証要求（prompt=login等）の適用と確認をBD-014で決める。
- Access/Refresh Tokenをサーバー側で利用する必要性、更新方法・Rotationの採否・多重更新防止をBD-014で確定。保持する秘密は暗号化・アクセス制限・ログ非出力。生Session IDもログに出さない。
- ログアウトは先にアプリセッションを失効、Cookie削除。必要なCognito Refresh Token失効とブラウザでのCognito logoutを別に行う。外部失効失敗でもアプリセッションを復活させず、再試行/運用確認を定義する。JWT署名検証だけでは即時失効を保証しない。
- ユーザー無効化・Role変更ではDB最新状態による拒否を必須とし、関連セッション失効、Cognitoアカウント同期、失敗時の復旧、最後のAdmin保護を設計する。
- Redis/DBが利用不能なら認証を迂回せず安全側に失敗（サービス障害503等の契約はBD-014）。再起動・データ消失時は再ログイン。バックアップ復元で旧セッションを復活させない。

## 6. 管理・インフラ・コスト

初期RedisはEC2内Docker Composeで動作させる案とする。方式条件の候補は次のとおり。確定は責任者承認後。

- ホストポートをインターネットへ公開しない
- FastAPI 専用とし、Next.js から到達させない
- Redis 認証を必須とする
- メモリ上限を置く
- 専用内部ネットワーク、必要な暗号化、TTL、eviction、永続化方針、停止時の再認証は BD-014 で詳細化する

Redis障害は業務データを破壊しないが、ログイン・全保護APIの停止につながる。初期候補の EC2 は BD-007 0.3 Draft の `t3.small`（2 GiB）である。Redis 追加後にメモリが足りるかは未検証であり、CPU/メモリの競合を測定する。ECS移行時に共有ElastiCache（Redis OSS互換方式、サービス選択は未決）を検討する。

費用は再見積もり前であり予算内とは断定しない。本書の正式承認前に、BD-008 の再見積を必須条件とする。確認対象は次のとおり。

- Cognito のプラン。新しい User Pool の既定は Essentials。Lite / Essentials は、直接サインインまたはソーシャル IdP の利用者について、アカウントまたは AWS 組織あたり月 10,000 MAU の無料枠がある。Plus に無料枠は無い
- Managed Login を使う場合は Essentials 以上が必要、という公式制約
- MAU、メール / SMS、ログ
- 既存EC2の増強必要性
- Secrets Manager の追加。BD-008 0.1 Draft の参考値は 2 シークレットで、認証方式決定後に見直すとしている
- NAT 経由の通信
- EC2 / RDS 停止後も残り得る User Pool
- 税・為替と4アカウント合算

ElastiCache/WAFは導入前に別途試算・承認する。通常計画4,500円を超える場合は構成・同時稼働時間を見直す。AWS管理者MFA、OIDC短期資格情報、最小権限は既存要件を維持する。東京リージョンの単価と、現行構成での加算額は未確認である。

Cognitoの管理APIを使うユーザー登録・変更では、必要なUser Pool操作のみをEC2用Role等へ付与する候補。Secrets ManagerにApp Client Secret等を環境別管理し、Frontendの公開環境変数には入れない。監査はアプリで観測可能なイベントとCognito内イベントを区別し、CloudTrailが全ログイン失敗を収集するとは仮定しない。Plus等のログ機能と費用はBD-019で確認する。

公式制約:

- Cognito のパスワード最小長は最大 99 まで設定できる。利用者が設定できるパスワード上限は 256 文字
- Access Token の有効期間は App Client ごとに 5 分から 1 日まで設定できる
- Managed Login 利用時、短い Access / ID Token 期限だけではサインイン継続時間を制限しない。SSO Cookie の扱いは BD-014 で確認する

## 7. 品質・テスト方針

| 仮テストID | 検証対象 | 期待結果 |
|---|---|---|
| BD-013-TV-01 | state/nonce/PKCE、Callback不正、異環境Token | 拒否・セッション発行なし |
| BD-013-TV-02 | Cookie、CSRF、未ログイン | 保護API拒否、業務DB変更なし |
| BD-013-TV-03 | Idle 30分、最大8時間、期限直前/境界/直後 | 最大期限を延長しない |
| BD-013-TV-04 | ログアウト後の旧Cookie再利用、無効化・権限変更 | 拒否、データ不変 |
| BD-013-TV-05 | Staffのユーザー管理、未登録Cognitoユーザー、自己登録 | 拒否、データ不変 |
| BD-013-TV-06 | Redis/DB停止、同時更新/失効競合 | 認証回避なし・状態整合 |
| BD-013-TV-07 | 監査ログ・応答 | 秘密情報なし、拒否理由を安全に記録 |
| BD-013-TV-08 | Managed Login実環境、SSOとアプリ期限、ログアウト | Stagingの隔離済み架空アカウントで検証 |
| BD-013-TV-09 | Redis 認証なし接続、Next.js からの到達 | 拒否 |

CIはpytest、実PostgreSQL・実Redis結合、Playwright、契約・互換性とセキュリティ検査。外部OIDCはCI用fake IdP/検証用鍵等で決定的にテストする案（署名確認を単なるMockで全部省略しない）。Cognito固有の動作は稼働・費用承認済みStagingで検証し、CI成功だけで実環境も検証済みとしない。必須失敗を隠蔽せずマージ/公開しない。RTM・品質ゲート具体値はBD-020/021。すべて未実施の設計項目。

## 8. 変更管理候補・未決事項

承認済み本文と API Draft は、変更管理の承認まで更新しない。

| 対象 | 変更候補 | 管理先 |
|---|---|---|
| BD-003/004/005/006/007 | Cognito・Redis・外向き経路・IAM/秘密管理・EC2容量と障害点 | 変更管理Issue候補 |
| BD-008/009 | Cognito/Redis費用・環境別構成、停止時残存、予算判定 | 変更管理Issue候補。本書の正式承認前に BD-008 再見積 |
| BD-010 | usersのiss/sub一意性、`login_id` 対応、Cognitoとの同期、ハッシュ非保持 | ER/マイグレーション変更候補 |
| BD-012 | login/logoutの既存仮契約をOIDC開始/Callbackに変更、Cookie securitySchemes、401/403、303等 | OpenAPI契約変更候補 |
| BD-012 | Redisを業務キャッシュに導入しない方針を保持し、認証専用に限定することを明文化 | 既存API方針との整合 |
| BD-014 | 初期Admin、安全な招待・再設定、自己登録禁止の確定、最後のAdmin保護、認可細則 | Issue #31 |
| BD-014 | Cookie/CSRF、ログイン/ログアウト契約、全端末失効、Redisキー詳細、試行制限値、トークン更新、秘密管理、Cognitoプラン | Issue #31 |
| BD-019/020/021 | ログ依存・監視、CI・Redis/IdP環境、品質ゲート・RTM | 各後続Issue |

変更管理 Issue の候補名: `BD-CHANGE-004：BD-013 Cognito / Redis 採用に伴う関連設計書の更新`。番号は起票時に既存 Issue を照合する。既存の OPEN な変更管理 Issue は #54 BD-CHANGE-001 だけである。履歴用・冪等性用の変更管理 Issue は未作成であり、まとめるかは責任者が決める。今回は起票しない。

| ID | 内容 | 担当 | 確定時期 |
|---|---|---|---|
| NFR-TBD-010 | 認証方式の正式結論 | プロジェクト責任者 | 本書の承認時 |
| BD-013-TBD-001 | Cognito プラン（Lite / Essentials / Plus） | プロジェクト責任者 | 本書の承認前、または BD-014 |
| BD-013-TBD-002 | `login_id` と Cognito username / email の対応 | プロジェクト責任者 | BD-014、DB 変更管理 |
| BD-013-TBD-003 | 自己登録禁止の確定 | プロジェクト責任者 | 本書の承認時、詳細は BD-014 |
| BD-013-TBD-004 | Redis を初期構成に含める最終承認 | プロジェクト責任者 | 本書の承認時 |
| BD-013-TBD-005 | `t3.small` 上の Redis メモリ | プロジェクト責任者 | 負荷試験または BD-007 見直し |
| SCOPE-TBD-006 | 初期管理者の作成方法 | プロジェクト責任者 | BD-014 |
| OPEN-17 / NFR-TBD-011 | Admin / Staff の細かい許可 | プロジェクト責任者 | BD-014 |
| 最後の Admin | 最後の Admin を無効化できるか | プロジェクト責任者 | BD-014 |

責任者が各変更の担当・予定工程・承認要否を確定する。現時点でIssue作成、マージ、Cognito/Redis構築は行っていない。正式承認の際はNFR-TBD-010の判断記録、ADR Accepted の可否、WBS/Issue整合、残未決、BD-008 再見積を確認する。

## 9. 参照した公式仕様

- AWS Cognito: [Authorization endpoint](https://docs.aws.amazon.com/cognito/latest/developerguide/authorization-endpoint.html)
- [JWT検証](https://docs.aws.amazon.com/cognito/latest/developerguide/amazon-cognito-user-pools-using-tokens-verifying-a-jwt.html)
- [Access Token](https://docs.aws.amazon.com/cognito/latest/developerguide/amazon-cognito-user-pools-using-the-access-token.html)
- [Refresh TokenとManaged Loginセッション](https://docs.aws.amazon.com/cognito/latest/developerguide/amazon-cognito-user-pools-using-the-refresh-token.html)
- [Token revocation](https://docs.aws.amazon.com/cognito/latest/developerguide/token-revocation.html) / [Logout endpoint](https://docs.aws.amazon.com/cognito/latest/developerguide/logout-endpoint.html)
- [パスワードポリシー](https://docs.aws.amazon.com/cognito/latest/developerguide/managing-users-passwords.html) / [認証試行制限](https://docs.aws.amazon.com/cognito/latest/developerguide/authentication-flow-things-to-know.html)
- [User Pool の機能プラン](https://docs.aws.amazon.com/cognito/latest/developerguide/cognito-sign-in-feature-plans.html)
- [Managed Login](https://docs.aws.amazon.com/cognito/latest/developerguide/cognito-user-pools-managed-login.html)
- [Cognito 料金](https://aws.amazon.com/cognito/pricing/)
- [Cognitoログ出力](https://docs.aws.amazon.com/cognito/latest/developerguide/exporting-quotas-and-usage.html)
- [OWASP Session Management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
- [NIST SP 800-63-4 FAQ](https://pages.nist.gov/800-63-4-Implementation-Resources/faqs/index.html)

公式仕様は 2026-12-26 時点の設計根拠。実際のサービス設定・プラン・価格は実装/構築前に再確認する。東京リージョン単価は本書では未確認。

## 10. 変更履歴

| 日付 | 版 | 内容 |
|---|---|---|
| 2026-12-26 | 0.1 Draft | STEP 8の12項目・追加3項目、比較、責務、影響と未決を記録 |
| 2026-12-26 | 0.2 Draft | レビュー指摘を反映した。採用表現、Cognito プラン未決、`login_id` 対応、自己登録、Redis 条件、費用未試算、公式リンク、未決一覧を更新した。選択案と承認済み仕様は区別したままとする |
