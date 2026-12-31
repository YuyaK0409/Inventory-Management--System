# ADR-008: CI/CD 戦略

## 1. ADR ID・タイトル

- ID: ADR-008
- タイトル: CI/CD 戦略

## 2. ステータス

Accepted

2026-12-29の責任者承認・意思決定日を維持する。2026-12-30 STEP 9 A で現行関連文書との照合・参照改訂を行った。実装・実試験は未実施。

## 3. 作成日

2026-12-29

## 4. 意思決定日

2026-12-29。プロジェクト責任者が BD-020 の意思決定 D1〜D18 と追加意思決定 A1〜A9 として採用し、同日の最終レビュー後に本 ADR を Accepted とした。

## 5. 関連タスク・Issue

- タスク: BD-020。後続は BD-021、BD-022、BD-023、BD-024、BD-025、Phase 3
- Issue: BD-020（[#37](https://github.com/YuyaK0409/Inventory-Management--System/issues/37)）
- Pull Request: BD-020 設計書（[#76](https://github.com/YuyaK0409/Inventory-Management--System/pull/76)）
- 関連要件: NFR-CICD-001〜008、NFR-SEC-005、007〜009、NFR-REC-007、008、NFR-REL-001〜003
- 変更管理（当初記録）: 関連文書への本文反映は BD-CHANGE-009（[#77](https://github.com/YuyaK0409/Inventory-Management--System/issues/77)）。反映は未実施

## 6. 背景・課題

要件は、AWS 停止中の CI、Staging の自動デプロイ、Production の手動承認、承認なしに課金リソースを起動しないことを求める。環境は学習時だけ稼働し、停止中は ALB と NAT Gateway を削除する。税込月額 5,000円以内を守る必要がある。

## 7. 意思決定の評価基準

- 承認済みの要件と予算を変えない
- 検証済みの成果物だけを Production へ配る
- 環境別アカウントと最小権限を守る
- 学習時のみ稼働と両立する

## 8. 検討した選択肢

| 案 | 内容 |
|---|---|
| A | GitHub Flow、GitHub Actions、OIDC、共有 ECR、Digest による配布 |
| B | Git Flow と長期ブランチ |
| C | 長期アクセスキーによる AWS 認証 |
| D | 環境ごとにイメージをビルド |

## 9. 採用した方針

A を採用する。

- GitHub Flow と Squash and Merge
- CI、Build、Staging、Production、再開、Rollback の Workflow 分離
- Build Once, Deploy Many と Digest の組み合わせ管理
- OIDC と環境別 Role
- 停止中のデプロイ保留と、手動起動後の再検証
- リリース記録は Shared S3 に追記方式で保存し、書き込み権限を処理ごとに分ける
- マイグレーションは専用 DB Role と SSM 経由の専用処理で行い、重要変更直前のバックアップ成功を確認する
- 稼働中、ロールバック用、有効な保留候補のイメージを ECR の削除から保護する
- Critical と High の脆弱性は原則ブロックする

## 10. 採用理由

GitHub Flow は個人学習の短い作業単位に合う。OIDC は長期キーを不要にする。共有 ECR と Digest により、Staging で検証した同じ成果物を Production へ配れる。停止中の保留により、無断で課金リソースを起動しない。

## 11. 不採用案とその理由

| 案 | 理由 |
|---|---|
| B. Git Flow | 個人学習では長期ブランチの管理負荷が大きい |
| C. 長期アクセスキー | NFR-SEC-008 に反する |
| D. 環境ごとのビルド | Staging で検証した成果物と Production の成果物が一致しない |

## 12. メリット

- 検証済みの組み合わせだけを Production へ配れる
- 停止中も CI とビルドを続けられる
- 権限を環境ごとに分けられる

## 13. デメリット・トレードオフ

- Recreate Deployment では切り替え時に短い停止がある
- リリース記録と保留状態の管理が必要になる
- 個人開発のため、第三者による独立承認はない

## 14. リスクと対策

| リスク | 対策 |
|---|---|
| R-006 セキュリティ | OIDC 条件、Role 分離、SHA 固定、秘密情報検査 |
| R-002 費用 | CI/CD は課金リソースを起動しない。保存量を確認する |
| R-012 データ消失 | マイグレーション前のバックアップ確認 |
| R-008 仕様変更 | 構築前に公式資料を再確認する |

## 15. 関連設計書

| 文書 | STEP 9 現行版・状態 |
|---|---|
| [ci-cd-design.md](../02_basic_design/ci-cd-design.md) | 1.6 Approved |
| [ci-cd-runbook.md](../02_basic_design/ci-cd-runbook.md) | 1.5 Approved |
| [environment-design.md](../02_basic_design/environment-design.md) | 0.7 Approved |
| [iam-security-design.md](../02_basic_design/iam-security-design.md) | 0.10 Approved |
| [monitoring-logging-design.md](../02_basic_design/monitoring-logging-design.md) | 1.6 Approved |
| [ADR-003](ADR-003-openapi-contract.md) | Accepted |
| [ADR-006](ADR-006-backup-and-restore.md) | Accepted |

### 過去の参照版・関連性（当初の記録、最新の状態ではない）

| 文書 | Version | Status | 扱い |
|---|---|---|---|
| [ci-cd-design.md](../02_basic_design/ci-cd-design.md) | 1.0 | Approved | 本 ADR の関連設計書 |
| [ci-cd-runbook.md](../02_basic_design/ci-cd-runbook.md) | 1.0 | Approved | 運用手順 |
| [environment-design.md](../02_basic_design/environment-design.md) | 0.1 | Draft | アカウントと ECR |
| [iam-security-design.md](../02_basic_design/iam-security-design.md) | 0.3 | Draft | OIDC と Role |
| [monitoring-logging-design.md](../02_basic_design/monitoring-logging-design.md) | 1.0 | Approved | 監視テスト |
| [ADR-003](ADR-003-openapi-contract.md) | — | Proposed | 契約テスト |
| [ADR-006](ADR-006-backup-and-restore.md) | — | Proposed | マイグレーション前バックアップ |


## 16. 後続タスクへの影響

| タスク | 影響 |
|---|---|
| BD-CHANGE-009（#77） | 関連文書へ反映する。反映は未実施 |
| BD-021 | テストケースと RTM |
| BD-022 | 設計と要件の突合 |
| BD-023〜BD-025 | 完了条件は変えない。CI/CD 関連費用の見込みだけを BD-023 へ渡す |
| Phase 3、Phase 5 | CI、OIDC、保留、再開、ロールバックの実装と検証 |
| Phase 3 | Workflow と保護設定の実装 |

## 17. 将来の見直し条件

- ECS などへ移行する
- IaC を導入する
- 第三者による承認を導入する
- リポジトリの公開状態や契約プランが変わる

## 18. 変更履歴

| 日付 | 内容 |
|---|---|
| 2026-12-29 | 初版。Status は Proposed。関連設計書は BD-020 の ci-cd-design.md 0.1 Draft |
| 2026-12-29 | 追加意思決定 A1〜A9 と PR #76 を反映した。Status は Proposed のまま。関連設計書は ci-cd-design.md 0.2 Draft |
| 2026-12-29 | 責任者承認により Accepted に更新。関連設計書は ci-cd-design.md 1.0 Approved。BD-CHANGE-009（#77）へのリンクを追加 |

## 19. BD-022 STEP 7-B 追加決定（2026-12-30）

責任者承認: A/A/A。既存 Accepted 方針は維持。関連CI/CD設計の1.1-draft差分は文書レビュー待ち。

- GitHub Environment が利用不可なら該当デプロイを保留。main の同一subや長期キーによる代替は不採用（環境分離の安全性を優先）。利用回復後に再検証、Production は再判断し A4 の6条件を維持。利用不能中は配布できないというトレードオフを受容する。
- Health Check: Next.js GET /health、FastAPI GET /api/v1/health（短い読取専用DB接続確認）。成功200のみ、60秒間隔、タイムアウト5秒、3回失敗/2回復帰。プロセスのみのFastAPIチェックはDB障害を見逃すため不採用。DB障害でunhealthyとなり、ALBのfail-openがあり得るため業務側保護を維持。OpenAPIのGET /health と監視・ネットワーク設計を参照。
- BD-023 の最新料金再計算後に組織全体予算とアカウント別補助予算を判断。旧試算の採用や先行計算は行わない。税込5,000円、通常4,500円、予備500円は維持。

関連 #39/#75/#77、BD-023。設定・実装・実環境試験は未実施。

## BD-022 STEP 8-G（2026-12-30）

BD-020 1.4・Runbook 1.3 Approvedを参照。両イメージ検査・Go/No-Go全該当条件・中断時再検証・安全停止と記録を反映。Accepted維持、実装/実試験は後続。

## BD-022 STEP 9（2026-12-30）

既承認2026-12-29の判断・日付を維持。OIDC/Environment利用不可時の保留、同一Digest・両イメージ検査、責任者Go/No-Go、Migration中断再開・証跡再利用と永続保存を確認。#77/#80。 現行の仕様と版は[レビュー記録](../02_basic_design/basic-design-review.md)・[RTM](../02_basic_design/requirements-traceability-matrix.md)を参照。既存の比較・旧版/Proposed/起票前の記録は履歴。担当・期限は設計指摘登録簿と各承認済み設計のTBDを維持する。実装、実試験、全体正式承認は未実施。
