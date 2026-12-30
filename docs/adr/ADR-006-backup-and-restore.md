# ADR-006: Backup & Restore と二系統バックアップ

## 1. ADR ID・タイトル

- ID: ADR-006
- タイトル: Backup & Restore と二系統バックアップ

## 2. ステータス

Accepted

2026-12-30、責任者が BD-022 STEP 9 の A を選択し、現行の承認済み設計との静的照合に基づき本 ADR を個別承認した。以前の Proposed は履歴。基本設計全体の正式承認、実装・実試験とは別。

## 3. 作成日

2026-12-29

## 4. 意思決定日

2026-12-30（ADR 個別Accepted日。従前の方式選択日・文書承認日とは別）

## 5. 関連タスク・Issue

- タスク: BD-018。後続は BD-019、BD-021、BD-022、BD-025
- Issue: BD-018（[#35](https://github.com/YuyaK0409/Inventory-Management--System/issues/35)）
- Pull Request: BD-018 設計書（[#72](https://github.com/YuyaK0409/Inventory-Management--System/pull/72)）
- 関連要件: NFR-REC-001〜006、NFR-AVL-005、NFR-OPS-001、NFR-OPS-007、NFR-OPS-011、NFR-SEC-002、NFR-SEC-005、NFR-CST-001
- 変更管理（当初記録）: 関連文書への本文反映は BD-CHANGE-007 候補。起票は未実施

## 6. 背景・課題

非機能要件 0.5 は RPO 24時間、保存 7日、停止前取得を求める。RTO 4時間は改善目標である。初期構成は単一サーバー、RDS Single-AZ、学習時のみ稼働、税込月額 5,000円以内である。バックアップ保存先の要件文書上の確定は NFR-TBD-015 のまま残る。

RDS の自動バックアップと手動スナップショットは AWS 管理の保管であり、利用者が `pg_dump` を置く S3 バケットとは別である。この二つを混同すると、復元手順と権限を誤る。

## 7. 意思決定の評価基準

- 承認済みの RPO、保存期間、停止前取得、予算、学習時のみ稼働を変えない
- MVP スコープを拡大しない
- RDS 管理バックアップと利用者管理 S3 を区別する
- 最後の復旧可能世代を、次の正常世代まで残す
- 既存の選定書 0.3、構成 0.3、DB 1.0、認証 1.0、BD-017 1.0 と矛盾させない

## 8. 検討した選択肢

1. Backup & Restore。RDS 管理バックアップと S3 論理バックアップを併用する
2. Backup & Restore。RDS 管理バックアップだけを使う
3. Pilot Light または Warm Standby
4. Multi-Site

保護世代の管理では、`daily/` と `protected/` のプレフィックス分離を採る。タグ方式は採らない。

## 9. 採用した方針

- Backup & Restore：RDS 自動バックアップ7日・PITR/手動スナップショットと、環境別 S3 の pg_dump Custom Format フル論理バックアップを区別する。daily/ と protected/、最後の正常保護世代を保持。
- RPO24時間は通常稼働中の必須条件、RTO4時間は改善目標。稼働中20時間ごとに自動取得を予定し、限定再試行、停止前・重要変更前の成功確認、独立監視を行う。猶予・監視遅延込みで RPO 上限前通知。
- 取得/保護/削除/復元権限を分離し、構築手順から DB ロール・GRANT を復元（pg_dumpall は補助）。復元後認証状態と権限を照合、全セッション失効、疑義があればアクセス保留、旧認証情報復活を防ぐ。
- メンテナンス中の新規業務更新は503 MAINTENANCE_MODE。バックアップ成功と実復元成功は別。具体ロール、版、猶予・復元切替、保存設定は BD-018/019/020 の期限で責任者が確定。実復元は Phase 2B/5、未実施。

## 10. 採用理由

Backup & Restore は、単一サーバー、学習時のみ稼働、税込 5,000円と両立する。RDS 管理バックアップは PITR とスナップショット復元に使う。S3 論理バックアップは、RDS インスタンスや RDS 管理バックアップが使えない場合の独立コピーとする。RDS Snapshot Export の Parquet は復元に使えないため採用しない。

## 11. 不採用案とその理由

| 案 | 理由 |
|---|---|
| RDS 管理バックアップのみ | 利用者側に独立した論理コピーが残らない |
| Pilot Light / Warm Standby | 待機資源の常時保持が停止前提と費用に合わない |
| Multi-Site | 冗長化は NFR-TBD-004、Phase 7 |
| Snapshot Export を復元用にする | 公式に S3 から RDS へ戻せない |
| タグだけで保護世代を分ける | 追加意思決定は `daily/` と `protected/` の分離である |

## 12. メリット

- 障害の種類に応じて、再構築、PITR、スナップショット、論理復元を選べる
- 保護世代を通常の 7日削除から分離できる
- 学習用の費用と運用負荷に収まる

## 13. デメリット・トレードオフ

- 復旧開始は担当者が作業を始める時刻に依存する
- 保護世代のコピーと一時重複で S3 料金が増える
- 手動 Runbook のため、訓練なしでは RTO 目標を守れないことがある
- 同一アカウント、同一リージョンの障害には弱い

## 14. リスクと対策

| リスク | 対策 |
|---|---|
| R-012 データ消失 | 24時間以内の取得、停止前取得、保護世代、復元試験 |
| R-011 単一サーバー | Backup & Restore。RTO は目標 |
| R-002 費用 | 停止中残存と保護世代の料金を確認する。最新世代を費用目的で消さない |
| 未検証世代だけを残す | 最後に実復元を確認した世代を、未検証世代だけを理由に消さない |
| 権限過剰 | 取得、保護更新、復元、削除を分ける |

## 15. 関連設計書

| 文書 | STEP 9 現行版・状態 |
|---|---|
| [backup-recovery-design.md](../02_basic_design/backup-recovery-design.md) | 1.1 Approved |
| [aws-service-selection.md](../02_basic_design/aws-service-selection.md) | 0.6 Approved |
| [compute-storage-design.md](../02_basic_design/compute-storage-design.md) | 0.7 Approved |
| [non-functional-requirements.md](../01_requirements/non-functional-requirements.md) | 1.0 Approved |
| [ADR-001](ADR-001-inventory-movement-history.md) | Accepted |
| [ADR-002](ADR-002-api-idempotency.md) | Accepted |
| [ADR-004](ADR-004-postgresql-session-authentication.md) | Accepted |

### 過去の参照版・関連性（当初の記録、最新の状態ではない）

| 文書 | Version | Status | 扱い |
|---|---|---|---|
| [backup-recovery-design.md](../02_basic_design/backup-recovery-design.md) | 0.2 | Draft | 本 ADR の関連設計書 |
| [aws-service-selection.md](../02_basic_design/aws-service-selection.md) | 0.3 | 承認済み | RDS と S3 の選定。保存先の要件確定は NFR-TBD-015 |
| [compute-storage-design.md](../02_basic_design/compute-storage-design.md) | 0.3 | Draft | 置き場と停止制約 |
| [non-functional-requirements.md](../01_requirements/non-functional-requirements.md) | 0.5 | 承認済み | RPO、保存、停止前取得 |
| [ADR-001](ADR-001-inventory-movement-history.md) | — | Proposed | 履歴保全 |
| [ADR-002](ADR-002-api-idempotency.md) | — | Proposed | 復元後の冪等性 |
| [ADR-004](ADR-004-postgresql-session-authentication.md) | — | Proposed | 復元後のセッション |


## 16. 後続タスクへの影響

| タスク | 影響 |
|---|---|
| BD-CHANGE-007 候補 | 関連文書へ反映する。起票は未実施 |
| BD-019 | 失敗通知と未実施通知 |
| BD-021 | 復旧テストの RTM。RPO 24時間は通常稼働中の必須合格条件。RTO 4時間は合格条件にしない |
| BD-022 | 設計と要件の突合 |
| BD-025 | 取得と復元の実施 |

## 17. 将来の見直し条件

次のいずれかが起きたら、本 ADR を見直し、必要なら新しい ADR で置き換える。

- Object Lock、クロスアカウント、クロスリージョンを採用する
- Multi-AZ など冗長化を採用する
- Backup & Restore 以外の DR 戦略へ変える
- 保存期間、RPO、予算の承認済み数値を変える

## 18. 変更履歴

| 日付 | 内容 |
|---|---|
| 2026-12-29 | 初版。Status は Proposed。関連設計書は BD-018 の backup-recovery-design.md 0.2 Draft |

## BD-022 STEP 7-C 現行文書との照合（2026-12-30）

バックアップ0.3・監視1.1-draft・CI/CD1.1-draft・RTM0.5を参照。7日保持と最後の正常保護世代、RPO24時間、独立監視20時間取得予定/1時間確認・停止前成功条件はBD-018/019の決定。#73/#75、実復元試験はPhase 2B/5。ADR個別採否は未実施。

既存Status Proposed、未記入承認日を維持する。今回の記録は文書の正式承認・ADR Acceptedを意味しない。

## BD-022 STEP 8-D 整合更新（2026-12-30）

メンテナンスの新規業務更新拒否は503 MAINTENANCE_MODE（再開既知ならRetry-After）。具体切替/ドレイン方式と復元試験は後続。ADRはProposed維持。

## BD-022 STEP 8-G（2026-12-30）

BD-018 1.0 Approved（STEP 8-G）を参照。稼働中20h自動取得・限定再試行、停止前/変更前成功確認、権限分離、構築手順からDBロール再構築、復元後認証状態照合。ADR個別採否は別枠のためProposedを維持。

## BD-022 STEP 9（2026-12-30）

二系統バックアップ、20h予定／RPO24h、権限分離、保護世代、復元後の全セッション失効・照合と503契約を採用。#73/#75。 現行の仕様と版は[レビュー記録](../02_basic_design/basic-design-review.md)・[RTM](../02_basic_design/requirements-traceability-matrix.md)を参照。既存の比較・旧版/Proposed/起票前の記録は履歴。担当・期限は設計指摘登録簿と各承認済み設計のTBDを維持する。実装、実試験、全体正式承認は未実施。
