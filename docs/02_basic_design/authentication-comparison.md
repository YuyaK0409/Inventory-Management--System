# BD-013 認証方式比較書・決定案

- 文書ID: BD-DOC-013
- 文書名: 認証方式比較書
- Version: 1.1
- Status: Approved（既承認維持、2026-12-30 STEP 9 関連改訂：ADR/TBD/参照の整合のみ。実試験・基本設計全体承認は別）
- 作成日: 2026-12-26
- 対象: [BD-013 / Issue #30](https://github.com/YuyaK0409/Inventory-Management--System/issues/30) / WBS 2.13
- 後続: [BD-014 / Issue #31](https://github.com/YuyaK0409/Inventory-Management--System/issues/31)
- ADR: [ADR-004](../adr/ADR-004-postgresql-session-authentication.md)（Accepted）

本書は BD-013 の方式比較と承認済み結論である。WBS と Issue #30 の完了条件は、未決 NFR-TBD-010 への結論案があることである。責任者の方式変更と本書承認は完了。ADRのAcceptedは別管理。

## 1. 目的・範囲・完了条件

NFR-TBD-010（認証方式、計画書 TBD-004）への結論案を残す。FR-018（ログイン・ログアウト）、FR-019（Adminのみユーザー登録・変更）、FR-020（Admin/Staffの区分）、NFR-SEC-004（外部公開前の認証・認可）を維持する。Admin/StaffともMust業務操作を許可し、発注承認はShouldのまま。仕入先変更・無効化は既存APIの対象外。履歴の直接変更・削除を許さない。

BD-013は方式比較・基本方針・影響整理まで。初期Admin、最後のAdmin保護、権限マトリクス全件、API契約・DDL、設定値の最終確定、実装とクラウド構築は後続で扱う。未承認のSaaS・外部IdP連携や新機能は追加しない。

前提: Next.js/TypeScript、FastAPI、PostgreSQL、単一企業・単一倉庫、同時利用者10人。初期EC2/Docker Compose、将来ECS/Fargate。AWS Organizations全体で税込5,000円/月以内（通常計画4,500円、予備500円）。学習時のみ稼働、無承認起動禁止。Staging/Productionは分離し、CIはAWS停止中も実行できるようにする。

参照: [計画書](../00_project/project-plan.md) 1.1、[WBS](../00_project/wbs.md) 0.5、[機能要件](../01_requirements/functional-requirements.md) 0.5、[非機能要件](../01_requirements/non-functional-requirements.md) 0.5、[スコープ](../01_requirements/scope.md) 0.4、[構成](system-architecture.md) 0.3 承認済み、[選定](aws-service-selection.md) 0.3 承認済み、[DB](database-design.md) 1.0 承認済み、[API](api-design.md) 0.1 Draft、[環境設計](environment-design.md) 0.1 Draft、[ADR管理](../adr/README.md)。既存の承認済み文書と API Draft の本文は、本書では上書きしない。

文中の区分は次のとおりとする。

- 責任者方針: 2026-12-26 にプロジェクト責任者が示した方式変更。比較書 Draft への記録であり、当時の記録。STEP 8-Eで正式承認済み
- 提案: 詳細設計の候補。未承認
- 検討: 採否を後続で決める案
- 未決: 後続タスクまたは責任者が決める事項
- 公式制約: 公式資料で確認した動作。本書の承認事項とは分けて書く
- 履歴: 0.2 Draft までの Cognito + Redis 選択案。現行の結論案ではない

## 2. 比較と結論案

| 評価軸 | FastAPI＋PostgreSQLセッション（選択案） | 自前JWT＋Refresh Token | Cognito＋Redis |
|---|---|---|---|
| 認証基盤 | FastAPI が資格情報を検証 | 自前 | Managed Login / User Pool |
| パスワード運用 | Argon2id と利用者ごとの Salt | 同左 | Cognitoへ委任 |
| セッション管理 | PostgreSQL | トークン更新管理 | Redis |
| 失効 | 共有DBで即時拒否 | JWT単独では追加対策 | アプリセッション失効＋Cognito失効 |
| アプリ負荷 | 保護APIごとにDB照会 | JWT検証・更新管理 | Redis＋DB照会、外部認証依存 |
| 初期費用・運用 | 既存RDSを使う。追加AWSサービスは不要 | トークン管理が増える | User Pool、Redis資源・ネットワーク、ログ等の再見積もり |
| 学習 | セッション、ハッシュ、CSRF、試行制限 | JWT内部 | AWS認証、OIDC、キャッシュ/セッション運用 |
| 拡張 | 共有DB。将来の外部IdPは別判断 | 検証鍵共有 | Redis共有ストア、将来ElastiCache |
| リスク | 資格情報とハッシュの自前管理 | 再利用・失効・鍵管理 | サービス依存、プロバイダと業務DBの整合、複雑化 |

選択案は FastAPI によるセッション認証と、PostgreSQL によるセッション管理である。既存の承認済み構成に PostgreSQL があり、同時利用者 10 人の規模では共有 DB で失効と最新権限を確認できる。Cognito、Redis、JWT、ElastiCache は初期開発で採用しない。将来の拡張候補として残す。

採用理由:

- 承認済みの RDS PostgreSQL を使い、認証用の追加 AWS サービスを初期構成へ足さない
- ログアウト、無効化、権限変更のあと、サーバー側で直ちに拒否できる
- API 0.1 Draft の仮契約 `POST /auth/login`（`login_id`, `password`）および `POST /auth/logout` と整合しやすい
- 資格情報、セッション、試行制限、監査をアプリと DB の責務として学習できる

STEP 8-Bで要件上の認証方式を決定反映し、STEP 8-Eで本書の正式結論とする。

### 2.1 Cognito＋Redis を初期開発で採用しない理由

0.2 Draft では、AWS・インフラ学習を理由に Cognito + Redis を選択案としていた。責任者は 2026-12-26 に初期導入を取りやめた。不採用理由は次のとおり。

- User Pool、Managed Login、App Client、環境別秘密、外向き通信の追加が必要になる
- 業務 DB の `users` と Cognito 利用者の同期が必要になる
- Redis を同一 EC2 に置くと、メモリと単一障害点が増える。初期候補の `t3.small` は 2 GiB である
- Cognito の費用、残存 User Pool、Redis 同居を BD-008 で再見積しないと予算判定ができない
- MVP の規模に Redis が必須という根拠はない

Cognito と Redis の学習自体は将来候補として残す。初期開発の認証基盤にはしない。

### 2.2 JWT を初期開発で採用しない理由

自前 JWT + Refresh Token は、署名検証だけでは即時失効を保証しにくい。更新、再利用検知、鍵管理の運用が増える。初期開発ではサーバー側セッションを使う。

## 3. 責任者方針

2026-12-26 の方式変更を記録する。詳細値と検討事項は右列に分ける。

| ID | 責任者方針 | 候補値・未決・検討 |
|---|---|---|
| D01 | FastAPI によるセッション認証 | Cookie 名、Path は BD-014 |
| D02 | PostgreSQL でセッションを管理する | `sessions` の列定義は BD-014 と DB 変更管理 |
| D03 | HTTPS、HttpOnly、Secure、SameSite=Lax | Cookie 接頭辞は BD-014 |
| D04 | CSRF Token および Origin 検証 | Token の持ち方は BD-014 |
| D05 | Idle Timeout 30 分、Absolute Timeout 8 時間 | 両方をサーバー側で強制する。最大期限は延長しない |
| D06 | ログイン成功時に Session ID を再生成する | 権限変更時の再生成も BD-014 で確認する |
| D07 | Session ID は十分な乱数で生成する | DB にはハッシュ値を保存する方針を検討する。採否は未決 |
| D08 | ログアウト時にサーバー側で失効する | 全端末失効の要否は BD-014 |
| D09 | Argon2id と利用者ごとの Salt | パラメータ、pepper の採否は BD-014 |
| D10 | パスワードは最小 15 文字、最大 128 文字 | 文字種強制、定期変更は原則不要 |
| D11 | PostgreSQL でログイン試行を制限する | 回数、対象、解除は BD-014 |
| D12 | Admin / Staff の固定 RBAC。`users.role` | 権限細則、最後の Admin は BD-014 |
| D13 | 保護 API で最新の利用者状態と権限を確認する | 無効化・権限変更後のセッション扱いは BD-014 |
| D14 | 自己ユーザー登録は禁止する | FR-019 の維持。招待・初期パスワードは BD-014 |
| D15 | 認証および認可の監査ログを残す | 保存先、項目、保存期間は BD-014 / BD-019。NFR-TBD-009 は未決のまま |
| D16 | pytest、実 PostgreSQL 結合、Playwright | 詳細 CI・品質基準は BD-020/021 |
| D17 | AWS 管理者の MFA 必須を維持する | アプリ MFA、WAF、外部 IdP は段階導入のまま |
| D18 | Cognito、Redis、JWT、ElastiCache は初期開発で採用しない | 将来の拡張候補として記録する |

### 3.1 履歴: 0.2 Draft までの選択記録

0.1 / 0.2 Draft は、STEP 8 および追加回答として Cognito User Pool、Redis セッション、Managed Login、パスワードの Cognito 委任を記録していた。Issue #30 にその回答原本は確認できない。0.3 Draft では、これらを現行方針から外し、履歴として残す。

## 4. 論理構成・責務

次は選択案の論理図であり、物理配置・SG・ルートを承認するものではない。

```mermaid
flowchart TD
    U[ブラウザ] -->|HTTPS| A[ALB]
    A -->|画面| N[Next.js]
    A -->|API| F[FastAPI]
    F -->|内部ネットワーク| D[(PostgreSQL users・sessions・業務データ)]
    F --> L[監査・アプリログ]
```

- FastAPI: ログイン受付、パスワード検証、セッション発行・失効、CSRF 防御、毎回の認可、試行制限、業務操作。
- Next.js: 画面・ナビゲーション。権限 UI は補助のみ。PostgreSQL へ直接接続しない。
- PostgreSQL: `users` の `login_id`、`role`、`is_active`、`version`、および追加候補の `password_hash` とセッション。業務データの正本でもある。
- ブラウザ: Session ID を HttpOnly Cookie で保持する。JWT や Refresh Token は初期開発で使わない。
- Cognito、Redis、ElastiCache は初期構成に含めない。
- Staging / Production は別 DB・別秘密とする案。環境設計 0.1 Draft の 4 アカウント分離と合わせる。Local 及び CI に Production 資格情報を使わない。

## 5. 認証フロー（詳細案）

```mermaid
sequenceDiagram
    participant U as ブラウザ
    participant F as FastAPI
    participant D as PostgreSQL
    U->>F: POST login_id と password
    F->>D: IP試行制限を確認・計数
    F->>D: ログイン前CSRFを消費
    F->>D: アカウント試行制限とlogin_idを確認
    F->>F: Argon2id で password を検証
    F->>D: is_active と role を確認
    F->>F: Session ID を再生成
    F->>D: セッションを登録
    F-->>U: HttpOnly Cookie
    U->>F: 保護API と Cookie、CSRF Token
    F->>D: セッション期限・失効を確認
    F->>D: 最新の is_active と role を確認
    F-->>U: 権限内の応答
    U->>F: ログアウト
    F->>D: サーバー側でセッション失効
    F-->>U: Cookie 削除
```

- ログイン成功時に Session ID を再生成する。未認証時の ID を認証後に使い回さない。
- Session ID は暗号学的乱数で作る。OWASP は少なくとも 64 bit、自前生成なら 128 bit 以上を推奨している。具体長は BD-014。
- DB へ Session ID のハッシュを保存する案を検討する。OWASP は、セッション保管先の読み取り漏えいを脅威に含める場合、一方向の検証値保存を挙げている。現行はSHA-256ハッシュ保存で確定。生の Session ID はログに出さない。
- Cookie は Secure / HttpOnly / SameSite=Lax。CSRF Token と Origin 検証を組み合わせる。SameSite だけを CSRF 対策の代わりにしない。認証レスポンスはキャッシュしない。
- Idle 30 分と Absolute 8 時間を両方強制する。操作による Idle 延長は Absolute を延ばさない。
- 保護 API では、セッションの有効性と、DB 上の最新 `is_active` / `role` を確認する。
- ログアウトはサーバー側失効のあと Cookie を削除する。失効済み Cookie の再利用は拒否する。
- 利用者の無効化、Role 変更では、最新状態による拒否を必須とする。関連セッションの失効範囲は BD-014。
- DB が利用不能なら認証を迂回せず安全側に失敗する。503 等の契約は BD-014。バックアップ復元で旧セッションを復活させない方針は BD-014 / BD-018 で確認する。
- 秘密はログに出さない。Cookie、CSRF Token、仮パスワードは承認済みの専用応答のみ許可。ハッシュは応答しない。

## 6. PostgreSQL への追加・変更候補

以下は旧DB1.0に対する比較時の変更候補（履歴）。現行DB1.2は認証5表を含む17表である。

| 候補 | 内容 | 扱い |
|---|---|---|
| `users.password_hash` | Argon2id のハッシュ。平文は置かない | 追加候補。型と長さは BD-014 / DB 変更管理 |
| `sessions` | 利用者、作成時刻、最終操作時刻、Absolute 期限、失効。Session ID 本体ではなくハッシュ保存を検討 | 新規テーブル候補。11 テーブル構成の変更になる |
| ログイン試行制限 | 失敗回数、対象、解除時刻 | 専用テーブルか `users` の列かは未決 |
| 監査ログ | ログイン成否、ログアウト、利用者・権限変更、拒否。秘密は残さない | 専用テーブルかアプリログかは未決。NFR-TBD-009 と合わせる |

既存の `login_id`、`display_name`、`role`、`is_active`、`version` は維持する。利用者の物理削除禁止も維持する。Cognito の `iss` / `sub` 対応は、今回の選択案では不要である。

## 7. 管理・インフラ・コスト

初期開発では Cognito、Redis、ElastiCache を追加しない。AWS 予算方針は維持する。税込 5,000 円/月、通常計画 4,500 円、予備 500 円、学習時のみ稼働、無承認起動禁止。

Cognito プラン、MAU、Managed Login、Redis メモリ、ElastiCache は、本書の承認前再見積条件から外す。残す確認は次のとおり。金額は今回試算しない。

- 既存 RDS / EC2 でセッション参照が増えても、現行の費用前提を維持できるか
- 監査ログの保存先と保持によるログ費用
- Pepper不採用。環境別csrf_secretをSecrets Managerに保管。既存の参考2シークレットはBD-023で再見積
- 通常計画 4,500 円を超える場合は、構成・同時稼働時間を見直す

AWS 管理者 MFA、OIDC 短期資格情報、最小権限、DB 非公開は既存要件を維持する。アプリ利用者向けの Cognito 管理 API 権限は不要になる。

公式制約・推奨（2026-12-26 確認）:

- OWASP Password Storage: パスワードは平文保存しない。Argon2id を第一候補とし、利用者ごとに Salt を使う。pepper は追加防御であり、Salt の代わりにはならない
- OWASP の Argon2id 最小構成の一例は memory 19 MiB、iteration 2、parallelism 1。プロジェクトで使う値は BD-014 で決め、対象環境で測る
- OWASP Session Management: Session ID は CSPRNG。Cookie に Secure / HttpOnly。SameSite は CSRF Token の代替にしない。ログイン等の権限変化時に Session ID を再生成する。Idle と Absolute をサーバー側で強制する

## 8. 品質・テスト方針

| 仮テストID | 検証対象 | 期待結果 |
|---|---|---|
| BD-013-TV-01 | 正しい `login_id` / password、誤り、未知の `login_id` | 成功時のみセッション発行。失敗理由で利用者の有無を漏らさない |
| BD-013-TV-02 | Cookie、CSRF、Origin、未ログイン | 保護 API 拒否、業務 DB 変更なし |
| BD-013-TV-03 | Idle 30 分、最大 8 時間、期限直前/境界/直後 | 最大期限を延長しない |
| BD-013-TV-04 | ログアウト後の旧 Cookie 再利用、無効化・権限変更 | 拒否、データ不変 |
| BD-013-TV-05 | Staff のユーザー管理、自己登録 | 拒否、データ不変 |
| BD-013-TV-06 | ログイン成功時の Session ID 再生成 | 旧 ID では保護 API を使えない |
| BD-013-TV-07 | 試行制限の到達、解除前の再試行 | 拒否。制限値は BD-014 |
| BD-013-TV-08 | DB 停止、同時ログイン/失効競合 | 認証回避なし・状態整合 |
| BD-013-TV-09 | 監査ログ・応答 | パスワード、ハッシュ、Cookie、Session ID なし |
| BD-013-TV-10 | 最小 15 文字未満、最大 128 文字超 | 登録・変更を拒否 |

CI は pytest、実 PostgreSQL 結合、Playwright、契約・互換性とセキュリティ検査。必須失敗を隠蔽せずマージ/公開しない。RTM・品質ゲート具体値は BD-020/021。すべて未実施の設計項目。Redis 結合と Cognito Staging 検証は、初期開発の対象から外す。

## 9. 変更管理候補・未決事項・BD-014 引継ぎ（比較時の履歴）

承認済み本文と API Draft は、変更管理の承認まで更新しない。

| 対象 | 変更候補 | 管理先 |
|---|---|---|
| BD-003/004 | 認証方式の未決記述。Cognito / Redis を選定一覧へ足す必要はない | 変更管理 Issue 候補。影響は Cognito 追加時より小さい |
| BD-005/006/007 | Cognito 用外向き経路、User Pool、Redis 同居は初期構成から外す | 影響なし、または記述確認 |
| BD-008/009 | Cognito / Redis / ElastiCache の再見積条件を外す。セッションと監査の保存量は後で見る | 予算方針は維持 |
| BD-010 | `password_hash`、`sessions`、試行制限、監査の追加候補 | ER / マイグレーション変更候補 |
| BD-012 | 仮の login / logout は維持できる。Cookie、CSRF、401/403 の確定が必要 | OpenAPI 契約変更候補 |
| BD-014 | テーブル定義、Cookie 詳細、セッション失効、権限マトリクス、初期 Admin、試行制限値、監査ログ、テスト仕様 | Issue #31 |
| BD-019/020/021 | 監査の保存、CI、品質ゲート・RTM | 各後続 Issue |

変更管理 Issue の候補名: `BD-CHANGE-004：BD-013 PostgreSQL セッション認証に伴う関連設計書の更新`。番号は起票時に既存 Issue を照合する。旧候補名の「Cognito / Redis 採用」は使わない。今回は起票しない。

BD-014 で詳細化するもの:

- `users.password_hash`、`sessions`、試行制限、監査のテーブル定義
- Cookie 名、Path、CSRF Token の持ち方
- Idle / Absolute の実装、Session ID 再生成、ログアウトと無効化時の失効
- Session ID ハッシュ保存の採否
- Argon2id パラメータ、pepper の採否
- 権限マトリクス、初期 Admin、最後の Admin
- 試行制限の回数、対象、解除
- 監査ログの項目、保存先、保存期間
- パスワード再設定
- テスト仕様

| ID | 内容 | 担当 | 確定時期 |
|---|---|---|---|
| NFR-TBD-010 | 決定済み FastAPI＋PostgreSQL | プロジェクト責任者 | STEP 8-B/E、ADR-004 STEP 9 Accepted |
| BD-013-TBD-006 | 決定済み SHA-256ハッシュ保存 | プロジェクト責任者 | BD-014、実装・試験別 |
| BD-013-TBD-007 | 決定済み Argon2id 19 MiB、iteration 2、parallelism 1。実測別 | プロジェクト責任者 | BD-014、STEP 8-E、実装・試験 |
| BD-013-TBD-008 | 決定済み アカウント/IP固定窓、改名時の引継ぎは認証設計正本 | プロジェクト責任者 | BD-014、実装前境界値/否定試験 |
| BD-013-TBD-009 | 認証認可監査はPostgreSQL、90日保持 | プロジェクト責任者 | BD-014/019決定済み、その他監査はNFR-TBD-009 |
| BD-013-TBD-010 | 決定済み Adminリセット、初回変更、最後の有効Admin保護 | プロジェクト責任者 | BD-014、実装・試験別 |
| SCOPE-TBD-006 | 初期管理者の作成方法 | プロジェクト責任者 | BD-014 |
| OPEN-17 / NFR-TBD-011 | Admin / Staff の細かい許可 | プロジェクト責任者 | BD-014 |
| 最後の Admin | 最後の Admin を無効化できるか | プロジェクト責任者 | BD-014 |
| Cookie / CSRF 詳細 | 名前、Path、Token 方式 | プロジェクト責任者 | BD-014 |

0.2 Draft の Cognito プラン、`login_id` と Cognito の対応、Redis 最終承認、`t3.small` 上の Redis メモリは、今回の方針では対象外とする。

責任者が各変更の担当・予定工程・承認要否を確定する。現時点で Issue 作成、マージ、認証基盤の構築は行っていない。正式承認の際は NFR-TBD-010 の判断記録、ADR Accepted の可否、WBS / Issue 整合、残未決を確認する。

## 10. 参照した公式仕様

- [OWASP Session Management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
- [OWASP Password Storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)
- [OWASP CSRF Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)
- [NIST SP 800-63-4 FAQ](https://pages.nist.gov/800-63-4-Implementation-Resources/faqs/index.html)

公式仕様は 2026-12-26 時点の設計根拠。実装前に再確認する。Cognito 公式資料は、初期開発の採用根拠としては使わない。

## 11. 変更履歴

| 日付 | 版 | 内容 |
|---|---|---|
| 2026-12-26 | 0.1 Draft | STEP 8の12項目・追加3項目、比較、責務、影響と未決を記録 |
| 2026-12-26 | 0.2 Draft | レビュー指摘を反映した。採用表現、Cognito プラン未決、`login_id` 対応、自己登録、Redis 条件、費用未試算、公式リンク、未決一覧を更新した。選択案と承認済み仕様は区別したままとする |
| 2026-12-26 | 0.3 Draft | 責任者の方式変更を反映した。FastAPI + PostgreSQL セッションを選択案とし、Cognito / Redis / JWT / ElastiCache は初期開発で採用しない。比較、図、DB 変更候補、費用条件、BD-014 引継ぎを更新した。文書の正式承認と NFR-TBD-010 の解消は未実施 |

## BD-022 STEP 8-E（2026-12-30）

FastAPI＋PostgreSQLセッション、固定RBAC、SHA-256セッションIDハッシュ、Argon2id、Pepper不採用を正式承認。詳細値と試行制限・CLI・鍵・保存・品質ゲートは認証設計1.2を正とする。比較時の候補表・旧版参照は履歴であり現行の契約はDB1.2/API1.1/OpenAPI1.1.0、権限マトリクス1.3、テスト1.2。ADR-004は別管理。

## BD-022 STEP 9（2026-12-30）

既承認仕様の本文・要件ID・API契約・テスト実行状態は維持。ADR-001〜008は個別Accepted。過去のDraft/Proposedの記載、当初の版や起票前の記録は当時の履歴。現行参照は[基本設計レビュー記録](basic-design-review.md)、未決と実設定・実試験の区分は[設計指摘登録簿](design-issue-register.md)を正とする。
