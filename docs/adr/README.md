# ADR管理

- 文書名: Architecture Decision Record 管理ルール
- 保存先: `docs/adr/`
- 作成日: 2026-12-24
- Status: 運用ルール案（管理ルール自体の正式承認は別）。ADR 一覧は Phase 3 STEP 6 の責任者決定で更新済み

本書は、本プロジェクトで Architecture Decision Record（ADR）を継続管理するためのルールである。設計書の本文は置き換えない。

## 1. ADRの目的

ADR は、重要な技術的意思決定について、次を後から読めるように残す。

- 何が課題だったか
- どの選択肢を検討したか
- 何を採用したか
- なぜ採用したか
- 何を捨てたか
- 影響、トレードオフ、見直し条件

計画書 1.1 と AGENTS.md は、重要な技術判断を `docs/adr/` に記録する方針を既に示している。本書はその置き場の使い方を定める。

## 2. 設計書とADRの違い

| 文書 | 役割 | 正とするもの |
|---|---|---|
| 要件定義書・設計書 | 採用した仕様、制約、処理、データ定義 | 承認済みの仕様本文 |
| ADR | その仕様に至る判断の背景、選択肢、採用理由、影響 | 判断の経緯 |

設計書と ADR が食い違う場合は、独断で片方を書き換えない。差分を指摘し、責任者の判断を待つ。承認済み設計書の仕様変更は、変更管理の対象とする。

## 3. ADRを作成する判断基準

次のいずれかに当たる判断は、ADR の作成を検討する。

- 後続の設計、実装、テスト、運用を拘束する
- 複数の妥当な選択肢があり、採用理由を残す必要がある
- 要件の未決事項を、基本設計で解消する
- 在庫更新、履歴、トランザクション、権限、金額精度など、誤ると影響が大きい
- 既存の Accepted ADR を変更する

次は、原則として ADR にしない。

- 設計書に書けば足りる詳細手順
- 未決のまま後続タスクへ送る事項の仮置き
- MVP 範囲の拡大
- 実装の細かな命名やフォーマット

迷う場合は、作成前に責任者へ確認する。

## 4. ファイルの命名規則

ファイル名は次の形式とする。

```text
ADR-NNN-短い英語名.md
```

例: `ADR-001-inventory-movement-history.md`

- `NNN` は 3 桁の連番
- 英語名は小文字とハイフン
- 1 ファイルに 1 つの意思決定テーマを書く
- テンプレートは `template.md`
- 本ルールと一覧は `README.md`

## 5. 連番の採番規則

- 最初の ADR は `ADR-001` とする
- 新しい ADR は、既存の最大番号の次を使う
- 欠番は再利用しない
- Rejected、Deprecated、Superseded になっても番号は残す
- 採番前に本 README の一覧と `docs/adr/` を確認する

## 6. ADRのステータス管理

| Status | 意味 |
|---|---|
| Proposed | 提案中。責任者の正式なADR承認前（採用方針が決定済みでも関連設計差分の最終承認待ちを含む） |
| Accepted | 採用済み |
| Rejected | 不採用 |
| Deprecated | 廃止。置き換え先の ADR は無い |
| Superseded | 別の ADR によって置き換え済み |

運用上の扱い:

- 作成直後の既定は Proposed とする
- Accepted にするのは責任者だけとする
- AI レビューや設計書 Draft の存在だけでは Accepted にしない
- 関連設計書が Draft のあいだは、原則として Proposed のままとする
- 意思決定日は、責任者が採用した日が確認できる場合だけ書く。確認できない日付は書かない

## 7. レビュー・承認方法

1. 作成者は、対象 Issue、関連する承認済み要件・設計、既存 ADR を確認する
2. テンプレートに沿って Proposed の ADR を書く
3. 確認できない選択肢や理由は、推測で確定事項にしない
4. 責任者がレビューし、Accepted または Rejected を判断する
5. 承認後に Status、意思決定日、変更履歴、本 README の一覧を更新する
6. Issue の完了や PR のマージだけでは、ADR を Accepted にしない

最終承認は学習者本人が行う。AI レビューだけで品質保証が完了したとは判断しない。

## 8. 意思決定が変更された場合の対応方法

採用済みの意思決定を変える場合は、原則として既存 ADR の決定本文を上書きしない。

1. 新しい ADR を Proposed で作る
2. 新しい ADR に、変更理由、旧 ADR との差分、影響を書く
3. 責任者が新しい ADR を Accepted にしたあと、旧 ADR の Status を Superseded にする
4. 旧 ADR に、置き換えた ADR の ID を追記する
5. 関連設計書の更新が必要なら、変更管理で扱う

誤記の修正など、決定内容を変えない更新は、同じ ADR の変更履歴に残してよい。決定内容を変える更新は、新しい ADR で行う。

## 9. GitHub Issue・Pull Request・関連設計書との紐付け方法

各 ADR には、確認できる範囲で次を書く。存在しない Issue 番号は作らない。

- 関連タスク ID（例: BD-011）
- 関連 Issue 番号と URL
- 関連 Pull Request。未作成なら「未作成」と書く
- 関連する要件 ID と設計書パス
- 後続タスク ID

README の一覧にも、ID、タイトル、Status、関連タスクを載せる。進捗の正本は GitHub Issues / Projects のままとする。ADR は進捗管理の代わりにはしない。

## 10. ADR一覧

| ID | タイトル | Status | 関連タスク | ファイル |
|---|---|---|---|---|
| ADR-001 | 在庫変更履歴の記録単位、関連付け、保護、トランザクション | Accepted | BD-011 | [ADR-001-inventory-movement-history.md](ADR-001-inventory-movement-history.md) |
| ADR-002 | PostgreSQLによるAPI冪等性管理 | Accepted | BD-012 | [ADR-002-api-idempotency.md](ADR-002-api-idempotency.md) |
| ADR-003 | OpenAPI契約・型定義生成・CI品質ゲート | Accepted | BD-012 | [ADR-003-openapi-contract.md](ADR-003-openapi-contract.md) |
| ADR-004 | FastAPI と PostgreSQL によるセッション認証 | Accepted | BD-013 | [ADR-004-postgresql-session-authentication.md](ADR-004-postgresql-session-authentication.md) |
| ADR-005 | 超過入庫の拒否と納品完了判定 | Accepted | BD-017 | [ADR-005-over-receipt-rejection.md](ADR-005-over-receipt-rejection.md) |
| ADR-006 | Backup & Restore と二系統バックアップ | Accepted | BD-018 | [ADR-006-backup-and-restore.md](ADR-006-backup-and-restore.md) |
| ADR-007 | EC2 から独立したバックアップ監視 | Accepted | BD-019 | [ADR-007-independent-backup-monitoring.md](ADR-007-independent-backup-monitoring.md) |
| ADR-008 | CI/CD 戦略 | Accepted | BD-020 | [ADR-008-ci-cd-strategy.md](ADR-008-ci-cd-strategy.md) |
| ADR-009 | Organizationsメンバーrootの集中管理 | Accepted（2026-12-31 責任者最終A） | BD-024 | [ADR-009](ADR-009-centralized-member-root-access.md) |
| ADR-010 | 開発・品質基盤の技術選定 | Accepted（2026-12-31 STEP 6 A） | #87 | [ADR-010](ADR-010-development-quality-foundation.md) |

## 11. 変更履歴

| 日付 | 内容 |
|---|---|
| 2026-12-24 | ADR 管理ルール案と ADR-001 を追加した。責任者レビュー前 |
| 2026-12-25 | BD-012のADR-002、003（Proposed）を追記。 |
| 2026-12-25 | ADR-002、ADR-003 に PR #62 を追記し、STEP 8 方針と Draft 詳細を分けた。Status は Proposed のまま |
| 2026-12-26 | ADR-004 を Proposed で追加した。責任者レビュー前 |
| 2026-12-26 | ADR-004 を FastAPI と PostgreSQL によるセッション認証へ更新し、ファイル名を変更した。Status は Proposed のまま |
| 2026-12-29 | ADR-005 を Accepted で追加した。関連設計書は BD-017 の delivery-receipt-design.md 1.0 Approved。関連文書への本文反映は BD-CHANGE-006（#71）で未完了 |
| 2026-12-29 | ADR-006 を Proposed で追加した。関連設計書は BD-018 の backup-recovery-design.md 0.2 Draft。Accepted にはしていない |
| 2026-12-29 | ADR-007 を Proposed で追加した。関連設計書は BD-019 の monitoring-logging-design.md 0.2 Draft。Accepted にはしていない |
| 2026-12-29 | ADR-007 を Accepted に更新した。関連設計書は BD-019 の monitoring-logging-design.md 1.0 Approved。関連文書への本文反映は BD-CHANGE-008（#75）で未完了 |
| 2026-12-29 | ADR-008 を Proposed で追加した。関連設計書は BD-020 の ci-cd-design.md 0.1 Draft。Accepted にはしていない |
| 2026-12-29 | ADR-008 に追加意思決定 A1〜A9 と PR #76 を反映した。Status は Proposed のまま。関連設計書は ci-cd-design.md 0.2 Draft |
| 2026-12-29 | ADR-008 を Accepted に更新した。関連設計書は BD-020 の ci-cd-design.md 1.0 Approved。関連文書への本文反映は BD-CHANGE-009（#77）で未完了 |

## BD-022 STEP 7-C 承認状況（2026-12-30）

ADR-001/002/003/004/006 は Proposed のまま、関連設計書の現行版を各ADR末尾で照合した。ADR-005/007/008 の Accepted と旧版の承認履歴は維持する。監視・CI/CDの1.1-draftは改訂差分の承認待ちで、旧ADRのAcceptedを自動的に取り消したり、新しい差分の正式承認とみなしたりしない。各ADRの採否は責任者が個別に判断する。

## BD-022 STEP 9（2026-12-30）

責任者A（S9-D01〜06）：ADR-001/002/003/004/006を2026-12-30 Accepted、005/007/008の2026-12-29 Acceptedを維持。全8件Accepted。旧ステータスや参照版は承認履歴。個別ADRの採否は管理ルール案の正式承認や設計全体承認を意味しない。

## BD-024（2026-12-31）

ADR-009をProposedとして追加。責任者のroot管理方式Aを記録し、ADR文書の個別承認は別。ADR-001〜008のAccepted・歴史的承認記録を保持。

PR #86のF06・決定7 A：関連設計差分Draft・ADR-009 Proposedを維持し、再検証後の責任者の明示最終承認時のみADR-009をAcceptedへ更新する。ADR-001〜008のAcceptedは維持。管理ルール案自体の承認、AWS実行承認、PRマージ、Issue Closeとは独立。

### BD-024 最終承認（2026-12-31 JST）

責任者最終AによりADR-009をAcceptedへ更新（対象HEAD `73834987b481c25be53722e957f6e475149d945b`、PR #86）。ADR-001〜008のAcceptedと旧履歴を維持、合計9件Accepted。関連文書11件の正式承認は[正式承認記録](../02_basic_design/basic-design-review.md)参照。管理ルール案自体の正式承認・AWS実行・契約変更・マージ・Issue Closeは別。上記Proposedの記録は承認前の履歴。

## Phase 3 STEP 1〜5 改訂差分（2026-12-31 JST、STEP 6でApproved）

ADR-010をProposedとして追加したSTEP 5の履歴。STEP 6責任者Aによる正式承認記録は末尾を参照。既存9件Accepted、管理ルール本体の状態は維持。

## Phase 3 STEP 6 最終レビュー修正（2026-12-31 JST）

F07：責任者STEP 6 A・静的再検証通過によりADR-010 Accepted（計10件Accepted、既存9件維持）。管理ルール本文自体の承認とは別。
