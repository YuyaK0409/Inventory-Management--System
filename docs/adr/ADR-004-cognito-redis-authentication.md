# ADR-004: Cognitoによる認証とRedisによるアプリセッション管理

## 1. ADR ID・タイトル

- ID: ADR-004
- タイトル: Cognitoによる認証とRedisによるアプリセッション管理

main の ADR 一覧は ADR-003 までである。ADR-004 は次の連番とする。

## 2. ステータス

Proposed

比較書は STEP 8 の選択記録を書いているが、Issue #30 に回答原本は確認できない。本書の正式承認、NFR-TBD-010 の解消、本 ADR の Accepted は未実施である。

## 3. 作成日

2026-12-26

## 4. 意思決定日

未記入。責任者による ADR 採用日は、本更新時点では確認できない。

## 5. 関連タスク・Issue

- タスク: BD-013。後続は BD-014
- Issue: BD-013（[#30](https://github.com/YuyaK0409/Inventory-Management--System/issues/30)）。BD-014（[#31](https://github.com/YuyaK0409/Inventory-Management--System/issues/31)）
- Pull Request: 未作成
- 関連要件: FR-018〜020、NFR-SEC-004、NFR-SEC-006、NFR-TBD-010、OPEN-17、SCOPE-TBD-006
- 変更管理: 承認済みの選定・構成・DB、および API Draft への反映は未実施。変更管理 Issue の起票は別承認。候補名は BD-CHANGE-004 だが、Issue としては存在しない

## 6. 背景・課題

単一企業の小規模在庫管理システムである。認証・認可は外部公開前の必須条件である。NFR-TBD-010 と計画書 TBD-004 は、認証方式を基本設計へ残していた。計画書 1.1 は「Cognito または適切な認証ライブラリ」を未決定としている。BD-003 の承認済み選定一覧に Cognito と Redis は無い。

AWS / DevOps を重点学習する。税込月 5,000 円、通常計画 4,500 円、学習時のみ稼働。業務データの正本は PostgreSQL である。

## 7. 意思決定の評価基準

- 安全な認証と、アプリ側の即時失効
- 認証基盤と業務認可の分離
- 既存の承認済み要件を維持できること
- 追加費用と、予算内判定ができるか
- 学習効果
- 開発・運用負担
- 将来の ECS 移行
- AWS 非稼働時の CI

## 8. 検討した選択肢

比較書 0.2 Draft が比較した案:

- PostgreSQL を使用する自前セッション認証
- 自前 JWT + Refresh Token
- Cognito User Pool + Redis によるアプリセッション

Cognito Identity Pool を使う案、初期から ElastiCache を入れる案も、比較書と本 ADR で不採用候補として扱っている。

## 9. 採用した方針

本 ADR の Status は Proposed である。以下は比較書が記録している区分であり、ADR の Accepted を意味しない。

### 9.1 比較書が選択記録として書いている事項

- Cognito User Pool を使う。Identity Pool は使わない
- Redis でアプリセッションを管理する
- HTTPS、HttpOnly、Secure、SameSite=Lax、CSRF 対策
- サーバー側失効。保護 API で最新の利用者状態と権限を確認する
- パスワード管理は Cognito へ委任する。`users` にハッシュを追加しない
- 固定 RBAC、`users.role`
- AWS 管理者 MFA は必須。アプリ MFA / WAF / 外部 IdP は段階導入
- Managed Login + Authorization Code Flow + PKCE。FastAPI のサーバー側セッション
- 初期 Redis は Docker Compose 上。ElastiCache は現時点で構築しない

### 9.2 未承認の詳細提案・未決

- Cognito プラン（Lite / Essentials / Plus）。Managed Login は公式制約として Essentials 以上
- Idle 30 分、最大 8 時間、Access 15 分などの期限候補
- Cookie 名、Path、CSRF 方式
- `login_id` と Cognito username / email の対応
- 自己登録禁止の確定
- Redis キー、TTL、認証、暗号化、メモリ上限
- トークン更新、Refresh Token rotation
- 初期 Admin、最後の Admin、権限マトリクス
- OpenAPI の login / logout 契約変更

## 10. 採用理由

比較書が記録している理由は次のとおり。正式な採用理由としては、責任者の ADR 承認後に確定する。

- AWS のマネージド認証、OIDC、共有セッションを同時に学習する
- 資格情報を業務 DB に持たず、アプリ側の認可・失効を管理できる
- Redis を選ぶ理由は学習上の判断であり、利用者 10 人規模で必須とする根拠ではない

## 11. 不採用案とその理由

| 案 | 比較書上の扱い |
|---|---|
| 自前セッション | MVP に十分な可能性が高いが、今回の比較では Cognito / Redis の学習目標を優先した、と記録している |
| 自前 JWT | 失効、署名鍵、再利用対策の運用負担が増す、と記録している |
| Cognito Identity Pool | アプリ利用者に AWS アクセスを付与しないため不要、と記録している |
| ElastiCache の初期導入 | 費用と複雑化を避けるため保留、と記録している |

## 12. メリット

- 資格情報運用を Cognito に委任できる
- 共有ストアでセッションを管理できる
- スケールアウトを学習できる
- 業務権限を認証基盤から独立させられる

## 13. デメリット・トレードオフ

- Cognito 接続、登録済みリダイレクト、鍵管理が必要
- DB と Cognito のユーザー同期が必要
- 同一 EC2 上の Redis は単一障害点になり、メモリを消費する
- セッション失効と外部トークンを別管理する
- 現時点で予算内とは判定できない
- BD-003 の承認済み選定一覧に無いサービスを足すため、変更管理が必要

## 14. リスクと対策

| リスク | 対策案 |
|---|---|
| 認証または Redis 障害で全保護 API が利用不能 | 安全側拒否、再ログイン、復旧検証 |
| SSO Cookie 残存、発行済み JWT | アプリ Session の失効を権限判定の必須条件にし、Cognito ログアウトと Token 失効を分離 |
| 旧 Role、ユーザー同期失敗 | DB の最新状態を確認し、未登録・無効ユーザーを拒否 |
| 自己登録による未招待ユーザー | 自己登録を許可しない案。確定は責任者承認後 |
| 認証情報流出 | state / nonce / PKCE、登録 URI、短期 Cookie、サーバー側秘密保護、Redis 非公開と認証、セキュリティテスト |
| 予算超過 | Cognito プラン、MAU、メール / SMS、ログ、EC2 容量、ネットワーク、残存費用を BD-008 で再試算。本書承認前の必須条件とする |
| 監査範囲 | アプリ側と Cognito 側を区別。Plus 等の費用は BD-019 で確認 |
| `t3.small` のメモリ不足 | 未検証。測定するまで増強を確定しない |

## 15. 関連設計書

| 資料 | Version / Status | 本 ADR での位置づけ |
|---|---|---|
| [認証方式比較書](../02_basic_design/authentication-comparison.md) | 0.2 Draft | 本 ADR の直接の根拠。選択案と未決を記録 |
| [システム構成設計書](../02_basic_design/system-architecture.md) | 0.3 承認済み | 認証方式は未決のまま。更新は変更管理 |
| [AWSサービス選定書](../02_basic_design/aws-service-selection.md) | 0.3 承認済み | Cognito / Redis は選定一覧に無い |
| [データベース基本設計書](../02_basic_design/database-design.md) | 1.0 承認済み | `users` にパスワード列は無い。`iss` / `sub` は未反映 |
| [API基本設計書](../02_basic_design/api-design.md) | 0.1 Draft | login / logout は仮契約。Redis は業務キャッシュとして導入しない |
| [環境設計書](../02_basic_design/environment-design.md) | 0.1 Draft | 4 アカウント分離。User Pool 分割は未記載 |
| [ADR-002](ADR-002-api-idempotency.md) | Proposed | 冪等性の正本は PostgreSQL。Redis を冪等性に使わない |
| [ADR-003](ADR-003-openapi-contract.md) | Proposed | 認証確定後の契約更新 |

## 16. 後続タスクへの影響

- BD-014: Cookie / CSRF、OIDC client 設定、Callback、トークン更新 / 失効、初期 Admin、最後の Admin 保護、`login_id` 対応、ユーザー同期、権限マトリクス
- BD-003〜009、BD-010、BD-012: 変更管理
- BD-008: 正式承認前の費用再見積
- BD-019〜021: 監査、CI/CD、RTM とテストの詳細化

既存の承認文書や ADR の状態は、本 ADR の更新だけでは変えない。

## 17. 将来の見直し条件

同時利用者増加、ECS 移行、SaaS 化、外部 IdP 連携、認証障害、コスト悪化、契約やサービスプラン改定時。ElastiCache、アプリ MFA、WAF の採用は別途費用とリスクの承認を要する。

## 18. 変更履歴

| 日付 | 内容 |
|---|---|
| 2026-12-26 | 初版 Proposed。STEP 8 と追加 3 項目の回答を記録 |
| 2026-12-26 | レビュー指摘を反映した。意思決定日を未記入にし、選択記録と Draft 詳細を分けた。Status は Proposed のまま |
