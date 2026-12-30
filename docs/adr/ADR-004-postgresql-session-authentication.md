# ADR-004: FastAPI と PostgreSQL によるセッション認証

## 1. ADR ID・タイトル

- ID: ADR-004
- タイトル: FastAPI と PostgreSQL によるセッション認証

番号は ADR-004 のままとする。旧ファイル名は `ADR-004-cognito-redis-authentication.md` である。

## 2. ステータス

Proposed

責任者は 2026-12-26 に、Cognito および Redis の初期導入を取りやめ、FastAPI + PostgreSQL によるセッション認証を採用する方針を示した。本 ADR の正式承認、NFR-TBD-010 の解消、Accepted は未実施である。

## 3. 作成日

2026-12-26

## 4. 意思決定日

未記入。責任者による ADR 採用日は、本更新時点では確認できない。方式変更の指示日と、ADR の Accepted 日は別である。

## 5. 関連タスク・Issue

- タスク: BD-013。後続は BD-014
- Issue: BD-013（[#30](https://github.com/YuyaK0409/Inventory-Management--System/issues/30)）。BD-014（[#31](https://github.com/YuyaK0409/Inventory-Management--System/issues/31)）
- Pull Request: [#64](https://github.com/YuyaK0409/Inventory-Management--System/pull/64)
- 関連要件: FR-018〜020、NFR-SEC-004、NFR-SEC-006、NFR-TBD-010、OPEN-17、SCOPE-TBD-006
- 変更管理: 承認済みの選定・構成・DB、および API Draft への反映は未実施。変更管理 Issue の起票は別承認。候補名は BD-CHANGE-004 だが、Issue としては存在しない

## 6. 背景・課題

単一企業の小規模在庫管理システムである。認証・認可は外部公開前の必須条件である。NFR-TBD-010 と計画書 TBD-004 は、認証方式を基本設計へ残していた。計画書 1.1 は「Cognito または適切な認証ライブラリ」を未決定としている。

0.2 Draft の比較書と本 ADR の初版は、Cognito User Pool と Redis セッションを選択案としていた。責任者は初期導入を取りやめ、既存の FastAPI と PostgreSQL でセッション認証する方針へ変更した。

AWS / DevOps 学習は継続する。税込月 5,000 円、通常計画 4,500 円、学習時のみ稼働。業務データの正本は PostgreSQL である。

## 7. 意思決定の評価基準

- 安全な認証と、アプリ側の即時失効
- 認証と業務認可の分離
- 既存の承認済み要件を維持できること
- 追加費用と、予算内判定ができるか
- 学習効果
- 開発・運用負担
- 既存の FastAPI / PostgreSQL 構成との整合
- AWS 非稼働時の CI

## 8. 検討した選択肢

比較書 0.3 Draft が比較した案:

- FastAPI と PostgreSQL によるセッション認証
- 自前 JWT + Refresh Token
- Cognito User Pool + Redis によるアプリセッション

Cognito Identity Pool、初期からの ElastiCache も、初期開発では使わない。

## 9. 採用した方針

本 ADR の Status は Proposed である。以下は責任者方針の記録であり、ADR の Accepted を意味しない。

### 9.1 責任者方針

- FastAPI によるセッション認証
- PostgreSQL によるセッション管理
- Argon2id と利用者ごとの Salt
- パスワードは最小 15 文字、最大 128 文字。文字種強制と定期変更は原則不要
- HttpOnly、Secure、SameSite=Lax
- CSRF Token および Origin 検証
- Idle Timeout 30 分、Absolute Timeout 8 時間
- ログイン成功時の Session ID 再生成
- ログアウト時のサーバー側失効
- PostgreSQL によるログイン試行制限
- Admin / Staff の固定 RBAC
- 保護 API で最新の利用者状態と権限を確認する
- 自己ユーザー登録は禁止する
- 認証および認可の監査ログを残す
- pytest、実 PostgreSQL 結合テスト、Playwright
- AWS 管理者の MFA 必須を維持する
- Cognito、Redis、JWT、ElastiCache は初期開発で採用しない。将来の拡張候補とする

### 9.2 未承認の詳細提案・未決・検討

- Session ID を十分な乱数で生成し、DB にはハッシュ値を保存する方針の採否
- Argon2id パラメータ、pepper の採否
- Cookie 名、Path、CSRF Token の持ち方
- `sessions`、試行制限、監査のテーブル定義
- 試行制限の回数、対象、解除
- 初期 Admin、最後の Admin、権限マトリクス
- パスワード再設定
- OpenAPI の Cookie / CSRF / 401 / 403 の確定

## 10. 採用理由

正式な採用理由は、責任者の ADR 承認後に確定する。現時点で記録する理由は次のとおり。

- 承認済み構成の PostgreSQL を使い、初期開発で Cognito と Redis を足さない
- ログアウト、無効化、権限変更のあと、サーバー側で直ちに拒否できる
- API Draft の仮ログイン契約と整合しやすい
- 同時利用者 10 人の規模で、共有 DB によるセッション管理を学習できる

## 11. 不採用案とその理由

| 案 | 理由 |
|---|---|
| Cognito User Pool + Redis | 初期費用、外部依存、利用者同期、Redis 運用が増える。責任者が初期導入を取りやめた |
| 自前 JWT + Refresh Token | 即時失効と鍵管理の負担が増す |
| Cognito Identity Pool | アプリ利用者に AWS アクセスを付与しない |
| ElastiCache の初期導入 | 初期開発で Redis を使わないため不要 |

## 12. メリット

- 追加の認証 AWS サービスなしで、外部公開前の認証・認可条件を設計できる
- セッション失効を PostgreSQL で一元管理できる
- 業務権限を `users.role` で扱える
- CI を実 PostgreSQL で完結しやすい

## 13. デメリット・トレードオフ

- パスワードハッシュ、再設定、試行制限を自前で設計・運用する
- 保護 API ごとにセッションと利用者状態を DB 参照する
- DB 1.0 の 11 テーブル構成に、セッション等の追加が必要になる
- Cognito / Redis の学習は初期開発から外れる

## 14. リスクと対策

| リスク | 対策案 |
|---|---|
| パスワード漏えい | 平文を保存しない。Argon2id と利用者ごとの Salt。ログへ出さない |
| Session ID の推測・固定化 | CSPRNG、ログイン成功時の再生成、HttpOnly / Secure / SameSite=Lax |
| セッション保管先の読み取り漏えい | Session ID ハッシュ保存を検討する。採否は BD-014 |
| CSRF | CSRF Token と Origin 検証。SameSite だけに依存しない |
| 総当たり | PostgreSQL による試行制限。値は BD-014 |
| 旧 Role、無効利用者 | 保護 API で最新の `is_active` と `role` を確認する |
| 自己登録 | 禁止する。FR-019 を維持する |
| DB 障害 | 認証を迂回しない |
| 予算超過 | 既存予算方針を維持する。セッションと監査の保存量は後で確認する |

## 15. 関連設計書

| 資料 | Version / Status | 本 ADR での位置づけ |
|---|---|---|
| [認証方式比較書](../02_basic_design/authentication-comparison.md) | 0.3 Draft | 本 ADR の直接の根拠。選択案と未決を記録 |
| [システム構成設計書](../02_basic_design/system-architecture.md) | 0.3 承認済み | 認証方式は未決のまま。更新は変更管理 |
| [AWSサービス選定書](../02_basic_design/aws-service-selection.md) | 0.3 承認済み | Cognito / Redis は選定一覧に無い。初期開発では追加しない |
| [データベース基本設計書](../02_basic_design/database-design.md) | 1.0 承認済み | `users` にパスワード列は無い。`password_hash` と `sessions` は変更候補 |
| [API基本設計書](../02_basic_design/api-design.md) | 0.1 Draft | login / logout は仮契約。Cookie と CSRF は未確定 |
| [環境設計書](../02_basic_design/environment-design.md) | 0.1 Draft | 4 アカウント分離 |
| [ADR-002](ADR-002-api-idempotency.md) | Proposed | 冪等性の正本は PostgreSQL。Redis を冪等性に使わない |
| [ADR-003](ADR-003-openapi-contract.md) | Proposed | 認証確定後の契約更新 |

## 16. 後続タスクへの影響

- BD-014: テーブル定義、Cookie 詳細、セッション失効、権限マトリクス、初期 Admin、試行制限値、監査ログ、テスト仕様
- BD-010、BD-012: 変更管理
- BD-003 / BD-004: 認証方式の未決記述の更新要否を変更管理で判断する
- BD-008: Cognito / Redis 前提の再見積条件は外す。予算方針は維持する
- BD-019〜021: 監査、CI/CD、RTM とテストの詳細化

既存の承認文書や ADR の状態は、本 ADR の更新だけでは変えない。

## 17. 将来の見直し条件

同時利用者増加、ECS 移行、SaaS 化、外部 IdP 連携、認証障害、コスト悪化時。Cognito、Redis、JWT、ElastiCache、アプリ MFA、WAF の採用は別途費用とリスクの承認を要する。

## 18. 変更履歴

| 日付 | 内容 |
|---|---|
| 2026-12-26 | 初版 Proposed。Cognito による認証と Redis によるアプリセッション管理を記録した。ファイル名は `ADR-004-cognito-redis-authentication.md` |
| 2026-12-26 | レビュー指摘を反映した。意思決定日を未記入にし、選択記録と Draft 詳細を分けた。Status は Proposed のまま |
| 2026-12-26 | 責任者の方式変更により、FastAPI と PostgreSQL によるセッション認証へ更新した。ファイル名を `ADR-004-postgresql-session-authentication.md` に変更した。番号は ADR-004 のまま。Status は Proposed のまま |

## BD-022 STEP 7-C 現行文書との照合（2026-12-30）

FastAPI + PostgreSQL セッション、Cognito/Redis初期不採用はNFR-TBD-010、BD-014で決定済み。認証設計1.1-draft・権限1.2-draft・DB1.1-draft.3・OpenAPI0.2.2、認証テスト1.1-draftを参照（#66）。旧版の未反映記述は当時の状態。ADRの個別Accepted判定は別。

既存Status Proposed、未記入承認日を維持する。今回の記録は文書の正式承認・ADR Acceptedを意味しない。

## BD-022 STEP 8-D 整合更新（2026-12-30）

Cookieセッションを維持し401独自Session challenge、ログインID変更時の全セッション失効・試行制限引継ぎ・監査を決定。認証文書の個別承認とADR Acceptedは別。

## STEP 8-E（2026-12-30）

比較書1.0・認証設計1.2・権限マトリクス1.3・認証テスト1.2を個別承認。Pepper不採用、鍵・保存・試行制限・CLI等の決定は認証設計参照。ADR自体のProposedは維持し、基本設計全体承認とは区別する。

## STEP 8-F（2026-12-30）

失効Cookie確認時のgetCsrf 401＋削除Set-Cookie、匿名CSRF一回再取得を採用。DB障害時は削除しない。本人変更時の画面遷移は画面設計1.0。ADR Proposed維持。
