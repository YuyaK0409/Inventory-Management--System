# ADR-007: EC2 から独立したバックアップ監視

## 1. ADR ID・タイトル

- ID: ADR-007
- タイトル: EC2 から独立したバックアップ監視

## 2. ステータス

Accepted

2026-12-29の責任者承認・意思決定日を維持する。2026-12-30 STEP 9 A で現行関連文書との照合・参照改訂を行った。実装・実試験は未実施。

## 3. 作成日

2026-12-29

## 4. 意思決定日

2026-12-29。プロジェクト責任者が BD-019 の追加意思決定 D1 として採用し、同日の最終レビュー後に本 ADR を Accepted とした。

## 5. 関連タスク・Issue

- タスク: BD-019。後続は BD-020、BD-021、BD-022、BD-023、BD-024、BD-025
- Issue: BD-019（[#36](https://github.com/YuyaK0409/Inventory-Management--System/issues/36)）
- Pull Request: BD-019 設計書（[#74](https://github.com/YuyaK0409/Inventory-Management--System/pull/74)）
- 関連要件: NFR-OPS-001、NFR-OPS-007、NFR-OPS-010、NFR-OPS-011、NFR-REC-001〜005、NFR-SEC-005、NFR-CST-001
- 変更管理（当初記録）: 関連文書への本文反映は BD-CHANGE-008（[#75](https://github.com/YuyaK0409/Inventory-Management--System/issues/75)）。反映は未実施

## 6. 背景・課題

NFR-OPS-011 は、予定していたバックアップが未実施のときに通知することを求める。NFR-REC-001 は RPO 24時間を MVP必須としている。

バックアップは EC2 上で取得する。EC2 が停止したり、取得処理が起動しなかったりすると、EC2 自身からは未実施を通知できない。また、学習終了後は EC2 と RDS を停止し、ALB と NAT Gateway を削除する。計画停止中の未取得と、稼働中の未実施を区別する必要がある。

## 7. 意思決定の評価基準

- 監視対象の EC2 と NAT Gateway に依存しない
- 計画停止と稼働中を区別できる
- バックアップの存在と取得データ時点を確認できる
- 承認済みの RPO、予算、学習時のみ稼働を変えない
- 最小権限で運用できる

## 8. 検討した選択肢

| 案 | 内容 |
|---|---|
| A | EventBridge Scheduler と VPC 外 Lambda |
| B | CloudWatch の成功信号のみ。成功時にカスタムメトリクスを送り、欠落で通知する |
| C | GitHub Actions の定期実行で外部から AWS を確認する |

## 9. 採用した方針

A を採用する。

- EventBridge Scheduler が 1時間ごとに VPC 外の Lambda を起動する
- Lambda は SSM Parameter Store の記録状態、AWS リソースの実状態、S3 の保護世代と取得記録を確認する
- 予定未実施、RPO 超過、情報取得不能、状態不一致を分けて SNS へ通知する
- 監視処理自体は、正常完了 Heartbeat、実行失敗、配信失敗で監視する

## 10. 採用理由

Lambda を VPC の外に置けば、EC2 と NAT Gateway が無い状態でも AWS API で状態を確認できる。判定処理をコードで書けるため、計画停止、遷移状態、保護世代の Version ID、取得データ時点を扱える。環境別アカウントの中で完結し、外部サービスへ権限を渡さずに済む。

## 11. 不採用案とその理由

| 案 | 理由 |
|---|---|
| B. CloudWatch の成功信号のみ | 成功信号の送信が EC2 に依存する。計画停止の区別や保護世代の存在確認が難しい |
| C. GitHub Actions の定期実行 | 定期実行に遅延があり得る。外部から AWS を読む権限が必要になる |

## 12. メリット

- EC2 の障害時にも未実施を検知できる
- 予定超過と RPO 超過を別々に判定できる
- 計画停止中も実リソース状態を確認し、停止失敗や RDS の自動再起動を検知できる
- 実行回数に応じた課金で、常時稼働のサーバーが要らない

## 13. デメリット・トレードオフ

- Lambda と EventBridge Scheduler を新たに導入し、監視コードを保守する必要がある
- 監視処理自体の監視が必要になる
- 1時間ごとの実行のため、検知に最大約 1時間の遅れがある
- 非同期呼び出しのため、重複実行を考慮する必要がある

## 14. セキュリティ・コストへの影響

- 監視 Lambda は状態とバックアップを読み取るだけとし、変更・削除の権限を持たない
- Scheduler の実行 Role は対象 Lambda の呼び出しに限る
- 環境別アカウントと環境別 SNS Topic で分離する
- Lambda と Scheduler の実行費用は少額である
- 自己監視は Heartbeat のカスタムメトリクスと Alarm により、2環境で税別月約 180〜240円の見込みである。導入前に費用を評価する
- 無料枠に依存して予算内とは判断しない

## 15. リスクと対策

| リスク | 対策 |
|---|---|
| R-012 データ消失 | 予定超過の早期検知、保護世代の存在確認、自己監視 |
| R-002 費用 | 状態不一致と停止忘れの検知。自己監視の費用評価 |
| R-006 セキュリティ | 読取専用の監視 Role |
| R-014 要件と設計の不整合 | BD-CHANGE-008 で関連文書へ反映する |
| SNS Topic 自体の障害 | 学習開始時に購読状態と Alarm 状態を確認する |
| サービス選定書との差 | Lambda は BD-003 0.3 で将来候補。BD-CHANGE-008 で反映する |

## 16. 関連設計書

| 文書 | STEP 9 現行版・状態 |
|---|---|
| [monitoring-logging-design.md](../02_basic_design/monitoring-logging-design.md) | 1.6 Approved |
| [backup-recovery-design.md](../02_basic_design/backup-recovery-design.md) | 1.1 Approved |
| [aws-service-selection.md](../02_basic_design/aws-service-selection.md) | 0.6 Approved |
| [iam-security-design.md](../02_basic_design/iam-security-design.md) | 0.10 Approved |
| [aws-cost-design.md](../02_basic_design/aws-cost-design.md) | 0.6 Approved |
| [non-functional-requirements.md](../01_requirements/non-functional-requirements.md) | 1.0 Approved |
| [ADR-006](ADR-006-backup-and-restore.md) | Accepted |

### 過去の参照版・関連性（当初の記録、最新の状態ではない）

| 文書 | Version | Status | 扱い |
|---|---|---|---|
| [monitoring-logging-design.md](../02_basic_design/monitoring-logging-design.md) | 1.0 | Approved | 本 ADR の関連設計書 |
| [backup-recovery-design.md](../02_basic_design/backup-recovery-design.md) | 0.2 | Draft | 取得記録と保護世代 |
| [aws-service-selection.md](../02_basic_design/aws-service-selection.md) | 0.3 | 承認済み | サービス選定の反映先 |
| [iam-security-design.md](../02_basic_design/iam-security-design.md) | 0.3 | Draft | 監視権限の反映先 |
| [aws-cost-design.md](../02_basic_design/aws-cost-design.md) | 0.1 | Draft | 費用の反映先 |
| [non-functional-requirements.md](../01_requirements/non-functional-requirements.md) | 0.5 | 承認済み | 通知と RPO |
| [ADR-006](ADR-006-backup-and-restore.md) | — | Proposed | バックアップ方式 |


## 17. 後続タスクへの影響

| タスク | 影響 |
|---|---|
| BD-CHANGE-008（#75） | BD-022 までに関連文書へ反映する |
| BD-020 | 判定ロジックの CI テスト |
| BD-021 | 監視テストの RTM |
| BD-022 | 設計と要件の突合 |
| BD-023 | 監視費用の上限確認 |
| BD-024、BD-025 | 状態突合と通知の確認 |

## 18. 将来の自動化・拡張方針と見直し条件

- 計画停止と再開の状態記録を自動化する
- 定期バックアップの実行と再試行を自動化する
- 必要に応じて DLQ や失敗時 Destination を導入する

次のいずれかが起きたら、本 ADR を見直し、必要なら新しい ADR で置き換える。

- 常時稼働や冗長化へ移行する
- バックアップ方式や RPO を変える
- 監視費用が予算に収まらない

## 19. 変更履歴

| 日付 | 内容 |
|---|---|
| 2026-12-29 | 初版。Status は Proposed。関連設計書は BD-019 の monitoring-logging-design.md 0.2 Draft |
| 2026-12-29 | 責任者承認により Accepted に更新。関連設計書は monitoring-logging-design.md 1.0 Approved。BD-CHANGE-008（#75）へのリンクを追加 |

## BD-022 STEP 8-G（2026-12-30）

BD-019 1.5 Approvedを参照。独立監視1h・20h予定・24h上限の区別、猶予/遅延込みの事前通知、UTC定期集計保存、5xx分類。Accepted維持、具体値と実試験は後続。

## BD-022 STEP 9（2026-12-30）

既承認2026-12-29の判断・日付を維持。独立監視1h、20h予定、RPO24h、猶予と監視遅延、原因分類・UTC集計保存を確認。#75。 現行の仕様と版は[レビュー記録](../02_basic_design/basic-design-review.md)・[RTM](../02_basic_design/requirements-traceability-matrix.md)を参照。既存の比較・旧版/Proposed/起票前の記録は履歴。担当・期限は設計指摘登録簿と各承認済み設計のTBDを維持する。実装、実試験、全体正式承認は未実施。
