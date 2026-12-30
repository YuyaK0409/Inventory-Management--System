# 基本設計レビュー記録

- 文書ID: BD-DOC-022
- 文書名: 基本設計レビュー記録
- Version: 0.1
- Status: Draft（責任者による基本設計全体の正式承認前。Version 1.0 / Approved にはしない）
- タスクID: BD-022 / WBS 2.22 / [Issue #39](https://github.com/YuyaK0409/Inventory-Management--System/issues/39)
- 作成日: 2026-12-30
- レビュー対象 SHA: `48cfcd69b8a9202617b4657c805f5c486b74309f`
- 関連成果物: [設計指摘登録簿](design-issue-register.md)
- 正本として再利用する文書: [RTM](requirements-traceability-matrix.md)、[リスク登録簿](../00_project/risk-register.md)、[ADR](../adr/README.md)、既存の変更管理 Issue

本書は BD-022 の基本設計全体レビュー記録である。Issue #39 の完了条件は、未決が残る場合は担当と決定時期があることである。成果物は承認記録である。

本記録の作成だけでは、既存設計書の本文、承認状態、Issue を変更しない。Issue の Close や PR の Merge だけを理由に、設計書を承認済みと判断しない。実行していないテスト、AWS 構築、復元試験、CI 実装は成功扱いにしない。

文中の区分は次のとおりとする。

- 承認済み: 文書 Status が承認済みまたは Approved であるもの
- Draft: 文書 Status が Draft であるもの。Issue CLOSED でも承認済みとしない
- 提案: 本レビューの修正案。責任者の判断前
- 未決: 担当と決定予定工程がある事項
- 変更管理: 既存文書の本文更新。本記録の作成だけでは本文を変えない

## 1. 文書管理情報・変更履歴

| Version | 日付 | 変更内容 |
|---|---|---|
| 0.1 | 2026-12-30 | BD-022 の初版 Draft。レビュー対象 SHA、成果物一覧、指摘、TBD・ADR・リスクの整理、判定案、承認記録欄を記載した。基本設計全体の正式承認は未実施 |

## 2. 目的・対象範囲・対象外

| 項目 | 内容 |
|---|---|
| 目的 | 基本設計と要件の整合性を確認し、責任者の正式承認に向けて準備する |
| 対象範囲 | 要件、基本設計、ADR、OpenAPI、Mermaid / ER、ワイヤーフレーム、関連 Issue / PR |
| 対象外 | 既存設計書の本文変更、承認状態の変更、Issue の新規作成・Close、Merge、AWS 操作、テスト実行 |
| 学習メモ | `docs/02_basic_design/learning/` とヒアリング記録は正式設計成果物と区別する |
| 承認 | 本書は Draft である。最終承認はプロジェクト責任者が行う |

## 3. レビュー対象とコミット SHA

| 項目 | 値 |
|---|---|
| ブランチ | `docs/bd-022-basic-design-review` |
| レビュー対象 SHA | `48cfcd69b8a9202617b4657c805f5c486b74309f` |
| SHA の内容 | `Merge pull request #79`（BD-021） |
| 確認日 | 2026-12-30 |
| Issue #39 | OPEN。完了条件は未決の担当と決定時期 |

対象ディレクトリは `docs/00_project/`、`docs/01_requirements/`、`docs/02_basic_design/`、`docs/adr/`、`AGENTS.md` である。

## 4. 成果物の Version・Status 一覧

### 4.1 プロジェクト管理

| ファイル | Version | Status | 関連 Issue / PR | 備考 |
|---|---|---|---|---|
| `AGENTS.md` | — | 作業ルール | — | 正式設計成果物ではない |
| `README.md` | — | 短い説明のみ | — | プロジェクト説明としては不足。Observation |
| `docs/00_project/project-plan.md` | 1.1 | 承認済み | — | 初回構成候補にリバースプロキシがある |
| `docs/00_project/wbs.md` | 0.5 | 承認済み | — | REQ-008 を In Progress と書く |
| `docs/00_project/risk-register.md` | 0.4 | 承認済み | — | 次回確認 2026-12-30 |

### 4.2 要件

| ファイル | Version | Status | 関連 Issue | 備考 |
|---|---|---|---|---|
| `scope.md` | 0.4 | 承認済み | #10 CLOSED | SCOPE-TBD-007 / 008 は本文未更新 |
| `functional-requirements.md` | 0.5 | 承認済み | #8 CLOSED | FR-005、FR-010、EX-04 に未決が残る |
| `non-functional-requirements.md` | 0.5 | 承認済み | #9 CLOSED | NFR-TBD-001〜018 の行が残る |
| `requirements-review.md` | 0.4 | 承認済み | #11 CLOSED | — |
| `to-be.md` | 0.4 | Draft | #7 CLOSED | 正式要件を上書きしない |
| `as-is.md` | 0.3 | Draft | #6 CLOSED | 学習・分析記録 |
| `interview-plan.md` | 0.1 | Draft | #4 CLOSED | 学習記録 |
| `interview-records/01-first-interview.md` | 0.4 | 模擬結果 | #5 CLOSED | 模擬結果 |
| `interview-records/02-follow-up-interview.md` | 0.2 | 模擬結果 | #7 CLOSED | 模擬結果 |
| `mock-interview-results.md` | 0.1 | Draft | — | 原本。正式要件を上書きしない |

### 4.3 基本設計（承認済み）

| ファイル | Version | Status | Issue / PR |
|---|---|---|---|
| `aws-service-selection.md` | 0.3 | 承認済み | #20 CLOSED / PR #49 MERGED |
| `system-architecture.md` | 0.3 | 承認済み | #21 CLOSED / PR #50 MERGED |
| `database-design.md` | 1.0 | 承認済み | #27 CLOSED / PR #58 MERGED |
| `authentication-authorization-design.md` | 1.0 | Approved | #31 CLOSED / PR #65 MERGED |
| `permission-matrix.md` | 1.0 | Approved | #31 |
| `authentication-test-cases.md` | 1.0 | Approved。テスト未実施 | #31 |
| `purchase-order-boundary.md` | 1.0 | Approved | #33 CLOSED / PR #69 MERGED |
| `delivery-receipt-design.md` | 1.0 | Approved | #34 CLOSED / PR #70 MERGED |
| `monitoring-logging-design.md` | 1.0 | Approved | #36 CLOSED / PR #74 MERGED |
| `ci-cd-design.md` | 1.0 | Approved | #37 CLOSED / PR #76、#78 MERGED |
| `ci-cd-runbook.md` | 1.0 | Approved | #37 |

### 4.4 基本設計（Draft）

Issue が CLOSED でも、Status が Draft の文書は承認済みとしない。

| ファイル | Version | Status | Issue / PR |
|---|---|---|---|
| `network-design.md` | 0.2 | Draft | #22 CLOSED / PR #51 MERGED |
| `iam-security-design.md` | 0.3 | Draft | #23 CLOSED / PR #52 MERGED |
| `compute-storage-design.md` | 0.3 | Draft | #24 CLOSED / PR #53 MERGED |
| `aws-cost-design.md` | 0.1 | Draft | #25 CLOSED / PR #55 MERGED |
| `environment-design.md` | 0.1 | Draft | #26 CLOSED / PR #56 MERGED |
| `inventory-design.md` | 0.2 | Draft。最終レビュー待ち | #28 CLOSED / PR #59 MERGED |
| `api-design.md` | 0.1 | Draft | #29 CLOSED / PR #62 MERGED |
| `openapi.yaml` | 0.1.0 | Draft | #29 |
| `authentication-comparison.md` | 0.3 | Draft | #30 CLOSED / PR #64 MERGED |
| `screen-design.md` | 0.2 | Draft | #32 CLOSED / PR #67、#68 MERGED |
| `screen-list.md` | 0.2 | Draft | #32 |
| `screen-transition.md` | 0.2 | Draft | #32 |
| `backup-recovery-design.md` | 0.2 | Draft。最終レビュー前 | #35 CLOSED / PR #72 MERGED |
| `test-strategy.md` | 0.2 | Draft | #38 CLOSED / PR #79 MERGED |
| `requirements-traceability-matrix.md` | 0.2 | Draft | #38 |
| `test-management-rules.md` | 0.2 | Draft | #38 |

### 4.5 ADR

| ファイル | Status | 関連設計 |
|---|---|---|
| `ADR-001-inventory-movement-history.md` | Proposed | 在庫 0.2 Draft |
| `ADR-002-api-idempotency.md` | Proposed | API 0.1 Draft |
| `ADR-003-openapi-contract.md` | Proposed | API 0.1 Draft |
| `ADR-004-postgresql-session-authentication.md` | Proposed | BD-014 1.0 Approved と不一致 |
| `ADR-005-over-receipt-rejection.md` | Accepted | BD-017 1.0 |
| `ADR-006-backup-and-restore.md` | Proposed | バックアップ 0.2 Draft |
| `ADR-007-independent-backup-monitoring.md` | Accepted | 監視 1.0 |
| `ADR-008-ci-cd-strategy.md` | Accepted | CI/CD 1.0 |
| `docs/adr/README.md` | 運用ルール案 | 確定運用前 |
| `docs/adr/template.md` | 雛形 | — |

### 4.6 学習メモ・ワイヤーフレーム

| ファイル | Version | Status | 扱い |
|---|---|---|---|
| `learning/aws-fundamentals.md` | 0.1 | Draft | 学習メモ。正式設計ではない |
| `learning/network-fundamentals.md` | 0.2 | Draft | 学習メモ。正式設計ではない |
| `wireframes/SCR-AUTH-001_Login.png` | — | 画像 | 画面 3 枚のみ |
| `wireframes/SCR-INV-001_InventoryList.png` | — | 画像 | 検索欄は 1 つ |
| `wireframes/SCR-INV-002_InventoryDetail.png` | — | 画像 | 操作者見本は表示名 |

Figma URL はリポジトリに無い。推測で補完しない。

## 5. 文書管理レビュー

確認した観点は、ファイル名、WBS ID、Version、Status、承認記録、変更履歴、関連 Issue / PR、参照要件、未決事項である。

| 観点 | 結果 |
|---|---|
| Issue Close と文書 Status | BD-005〜009、011、012、013、015、018、021 は Issue CLOSED / PR MERGED だが文書は Draft |
| Draft のまま残る文書 | 第4.4節 |
| Proposed の ADR | ADR-001、002、003、004、006 |
| 承認済みと Draft の依存 | 監視 1.0 と CI/CD 1.0 は Approved。前提のネットワーク、IAM、計算、コスト、環境、バックアップは Draft |
| バックアップ設計の記載 | `backup-recovery-design.md` 802行は「Issue の Close は行っていない」。#35 は 2026-12-29T02:47:13Z に CLOSED |
| BD-021 | #38 は 2026-12-29T23:10:01Z に CLOSED。成果物は 0.2 Draft のまま |

必要な対応は、Draft 文書を承認済みとみなさないこと、本文反映を既存 Change Issue で管理すること、基本設計全体の承認は責任者が別途行うことである。

## 6. 要件・スコープのレビュー

要件本文と RTM 0.2 を再照合した。NFR-TBD-* は要件 ID の件数に含めない。

| 確認 | 結果 |
|---|---|
| FR-001〜020 | 要件本文に存在 |
| EX-01〜05 | 要件本文に存在 |
| AC-01〜02 | 要件本文に存在 |
| NFR 本体 | 57 件 |
| RTM 行数 | 84 件。重複なし。要件側の欠落なし。RTM 側の余剰なし |
| 実行結果 | Pass なし。実行対象は Not Run |
| MVP 漏れ | Must 機能に対応する画面・API・テスト観点がある |
| MVP への無断追加 | FR-003、FR-011、FR-012、EX-02、EX-03、AC-02 は OpenAPI と画面一覧に無い |
| EX-04 / EX-05 | 機能追加なし。品質条件は NFR-REL-003 / NFR-REL-002 |
| 取消再実行と冪等性 | EX-01 と NFR-REL-003 を分離している |
| 必須と改善目標 | PER-002〜005、SLO 99.5%、RTO 4時間、カバレッジ 80% は改善目標 |
| Forward / Backward | RTM が要件 ID から設計・画面・API・テスト観点へ辿れる。Draft 設計への参照が残る |
| Orphan Requirement | 要件本文の 84 ID は RTM にある |
| Orphan Design | 認証 API 4 件は権限マトリクスにあるが OpenAPI に無い。ヘルスチェックは監視・CI/CD にあるが OpenAPI に無い |

要件本文の未更新は、決定済み事項の反映待ちと、本当の未決を分けて扱う。SCOPE-TBD-007 は BD-017 で拒否と決定済みだが、スコープ 0.4 と機能要件 0.5 は未更新である。反映先は #71。

## 7. 業務・DB・API・画面設計のレビュー

### 7.1 設計意図として揃っている点

次は設計意図として揃っている。在庫、API、画面は Draft である。

- SKU 一意。実在庫と引当を保存し、販売可能は算出する
- 全明細一括引当。不足時は全体拒否
- 出庫で実在庫と引当が減り、販売可能は不変
- 未出庫取消。出庫済み取消は拒否
- 発注明細単位の入庫。全明細達成で納品済み。一部納品状態は作らない
- 超過入庫は BD-017 で全体拒否
- 履歴 Append-only の方針
- 取消再実行は EX-01。NFR-REL-003 の同一条件は BD-021-D01

### 7.2 正本間の差

| 項目 | 承認済みまたは後続設計 | 差分 |
|---|---|---|
| テーブル数 | DB 1.0 は 11 テーブル | API 0.1 は `idempotency_keys` 追加案。BD-017 は DB 1.0 未反映と書く |
| 履歴カラム | DB 1.0 の採用カラムに `operation_id` / `order_id` / `receipt_id` が無い | 在庫 0.2 と OpenAPI はこれらを使う |
| 記録単位 | スコープと FR-010 は SCOPE-TBD-008 | 在庫 0.2 は数量区分ごとに 1 行。文書は Draft |
| 再取消 | 在庫 0.2 は ROLLBACK | API / OpenAPI は 200 とし、冪等性情報のみ COMMIT する案 |
| ロック順序 | DB 1.0 は受注/発注のあと在庫 | BD-017 は users 行ロック、冪等性、発注ヘッダー |
| 超過入庫 | BD-017 は拒否で決定済み | 要件本文と OpenAPI の文言が未更新 |
| 認証 API | 権限マトリクス 1.0 にある | OpenAPI に `getCsrf`、`getMe`、`changeOwnPassword`、`resetUserPassword` が無い |

受注キャンセルの再実行は EX-01 である。Idempotency Key による重複実行防止は NFR-REL-003 である。両者を混同しない。

## 8. AWS・インフラ設計のレビュー

| 方針 | 確認結果 |
|---|---|
| 初期 EC2 + Docker Compose | BD-004 0.3 承認済み。計画書はリバースプロキシ候補のまま |
| 将来 ECS + Fargate | 一次開発では実装しない方針が各設計にある |
| AWS Organizations のマルチアカウント | 環境設計 0.1 Draft は 4 アカウントを確定事項とする。IAM 0.3 Draft はマルチアカウントを一次の必須にしない。承認済み選定書に Organizations の記載は見当たらない |
| IAM Identity Center | 環境設計 Draft は採用。IAM Draft は構築前確認 |
| 環境別 VPC / SG / IAM Role | ネットワーク、IAM、環境は Draft |
| Staging と Production の分離 | 環境設計 Draft と CI/CD 1.0 にある |
| DB のインターネット非公開 | ネットワーク 0.2 Draft にある |
| S3 Gateway Endpoint / ECR / SSM | 計算・ストレージ 0.3 は Gateway Endpoint 経路。BD-005 / 006 は NAT 経由のまま。反映は #54 |
| Secrets Manager | 環境設計 Draft と IAM Draft にある |
| 学習時のみ稼働 | 承認済み方針。実環境は未構築 |
| 停止中の残存課金 | コスト設計 0.1 Draft。実測は未実施 |
| 月額税込 5,000円、予備費 500円、通常計画 4,500円 | 監視 1.0、CI/CD 1.0、環境 Draft にある。NFR-CST-001 と計画書は「5,000円以内」。コスト設計は税込判定未決 |
| AWS Budgets | 計画書と NFR-CST-002。通知は課金停止を保証しない |

実際の AWS 構築前に必要な確認は、アカウント構成、Draft インフラ文書の承認、#54 の経路反映、ヘルスチェック、MFA 詳細、ACM / DNS、バケット名、費用の税込判定、接続確認である。本レビューでは AWS を操作していない。

## 9. 認証・認可のレビュー

BD-014 1.0 には、次が書かれている。

- FastAPI + PostgreSQL によるセッション認証
- 初期構成で Cognito / Redis を使用しない
- Admin / Staff の固定 RBAC
- アプリケーション権限と AWS 権限の分離
- Cookie / CSRF
- 無操作 30 分、最大 8 時間
- Argon2id
- 初期 Admin / 緊急復旧 CLI
- 最後の有効 Admin の保護
- ログイン試行制限
- アカウント無効化とセッション失効
- 認証・認可監査ログ

同時ログインでは、認証設計 1.0 第3.4節が旧セッションを失効し、新しい `sessions` 行を INSERT する。1 利用者につき有効なログインセッションは 1 つとする方針である。認証テストケース 1.0 は Approved だが、テストは未実施である。

残る差は次のとおりである。

- NFR-TBD-010 は要件本文で未決のまま
- ADR-004 は Proposed
- 比較書 0.3 は Draft
- OpenAPI に認証 API 4 件が無い。反映は #66
- DB 1.0 への認証テーブル反映は #66

## 10. バックアップ・監視・運用のレビュー

| 項目 | 設計上の確認 | 実環境 |
|---|---|---|
| Backup & Restore | バックアップ 0.2 Draft にある | 未実施 |
| RPO 24時間 | 通常稼働中は必須。BR-T13 | 未実施 |
| RTO 4時間 | 改善目標。必須の復旧手順は別 | 未実施 |
| 7日間保持 | Draft に記載 | 未実施 |
| 最後の復旧可能世代の保護 | Draft に記載 | 未実施 |
| 停止前バックアップ | Draft に記載 | 未実施 |
| EventBridge Scheduler + Lambda | 監視 1.0 Approved。ADR-007 Accepted | 未実施 |
| 未取得・失敗・監視処理障害の検知 | 監視 1.0 | 未実施 |
| CloudWatch / SNS / CloudTrail | 監視 1.0 | 未実施 |
| 計画停止時の通知制御 | 監視 1.0 | 未実施 |
| 予定稼働時間を母数とする SLO 99.5% | 改善目標。NFR-TBD-001 は本文未更新 | 未計測 |
| 復旧テスト / Runbook | 設計にある | 未実施 |

設計上の確認と実環境での未検証を区別する。バックアップ成功は復元成功を意味しない。

## 11. CI/CD・テスト品質のレビュー

CI/CD 1.0 と Runbook 1.0 は Approved である。方針は次のとおりである。

- GitHub Flow
- main ブランチ保護
- PR の必須品質ゲート。`ci-gate`
- GitHub-hosted Runner
- Unit / Integration / Contract / E2E
- 実 PostgreSQL による結合・同時実行テスト
- OpenAPI 型生成と互換性検査
- Digest による Build Once, Deploy Many
- OIDC と環境別 IAM Role
- AWS 停止中のデプロイ保留
- Staging 自動、Production 手動判断
- DB Migration と Rollback
- DevSecOps
- 同時利用者 10 人の初回リリース前性能検証
- カバレッジ 80% は改善目標
- 要件単位の合格条件
- テスト結果、改善目標の達成状況、リリース影響の分離

既存の承認済み品質条件は緩和していない。新たな必須条件も本レビューでは追加していない。Workflow、型生成、k6、BD-014-TV-* は未実施である。

リポジトリは 2026-12-30 時点で Public である。IAM 0.3 は Private と書く。差は #77 の対象である。

## 12. TBD・ADR・リスク

詳細な分類案は [設計指摘登録簿](design-issue-register.md) にある。担当はいずれもプロジェクト責任者とする。本レビューでは TBD を解消済みに変更しない。

ADR-001 / 002 / 003 / 004 / 006 は Proposed のままである。ADR-004 は BD-014 Approved とずれている。ADR-006 はバックアップ Draft と整合している。ADR-005 / 007 / 008 は Accepted である。

リスク登録簿 0.4 の R-001〜R-015 は承認済みである。R-002 の発生基準は「5,000円」で、税込と通常計画 4,500円は未記載である。R-014 は BD-022 での突合を予防策にしている。新規リスクは候補として登録簿を更新せず、登録簿を正本のまま残す。

## 13. 既存の変更管理 Issue

確認日 2026-12-30。状態は GitHub で確認した。

| Issue | 状態 | 既存範囲 | 今回指摘との関係 |
|---|---|---|---|
| #54 BD-CHANGE-001 | OPEN | S3 Gateway Endpoint | BD022-M-006 |
| #66 BD-CHANGE-004 | OPEN | 認証 API と DB | BD022-M-004、BD022-M-005 |
| #71 BD-CHANGE-006 | OPEN | 超過入庫 | BD022-M-001 |
| #73 BD-CHANGE-007 | OPEN | バックアップ関連、予備費 | BD022-M-007 の一部 |
| #75 BD-CHANGE-008 | OPEN | 監視、監査ログ範囲 | NFR-SEC-010 本文 |
| #77 BD-CHANGE-009 | OPEN | CI/CD、NFR-TBD-013 / 017、公開状態 | BD022-M-010 |
| #80 BD-CHANGE-010 | OPEN | NFR-REL-003 同一条件、NFR-TBD-008 | 正式な BD-CHANGE-010 |
| #81 | CLOSED。Duplicate of #80 | #80 へ統合 | 正式管理先は #80 |

新しい Change Issue は候補として提示する。本作業では起票しない。

- BD-CHANGE-011 案: DB 1.0 へ履歴カラム、`idempotency_keys`、ロック順序を反映する
- BD-CHANGE-012 案: マルチアカウント / Identity Center を選定・構成・IAM へ反映し、Draft インフラを承認する

## 14. 指摘事項

Severity と対応優先度は区別する。Critical は AWS 先行構築または実装着手を止める。BD-022 の文書承認は Conditional Go の案である。

### 14.1 件数

| Severity | 件数 |
|---|---:|
| Critical | 2 |
| Major | 10 |
| Minor | 6 |
| Observation | 4 |
| 合計 | 22 |

### 14.2 Critical

#### BD022-C-001

| 項目 | 内容 |
|---|---|
| Severity | Critical |
| 対象 | `database-design.md` 95行、330-353行。`api-design.md` 193行。`openapi.yaml` 2351-2364行。`inventory-design.md` 89-93行。`delivery-receipt-design.md` 277-278行 |
| 現在の記載 | 承認済み DB 1.0 は 11 テーブル。履歴の `order_id` は検討中。`idempotency_keys` は無い。OpenAPI は `operation_id` / `order_id` / `receipt_id` を必須とする |
| 比較対象 | BD-011-D02 / D03、BD-012、BD-017、NFR-REL-003 |
| 問題点 | 承認済み DB 正本と、後続の在庫・API・納品設計が一致していない |
| 影響範囲 | 実装が DB 1.0 だけを正本にすると、冪等性と履歴関連付けが欠ける |
| 修正案 | DB 1.0 を変更管理で更新する。それまで「実装正本は DB 1.0 + 承認済み差分」と明示する案 |
| 対応先 Issue 候補 | BD-CHANGE-011 案。#66 は認証 DB / API |
| 対応期限 | 実装前。BD-022 承認前に処置方針が必要 |
| 責任者判断 | 必要 |
| 工程阻害 | Phase 4 実装を阻害する。AWS 先行構築は直接阻害しない |
| 対応優先度 | 高。実装前必須 |

#### BD022-C-002

| 項目 | 内容 |
|---|---|
| Severity | Critical |
| 対象 | `environment-design.md` 55-56行、70行、75行。`iam-security-design.md` 831行。`aws-service-selection.md` |
| 現在の記載 | 環境設計 Draft は 4 アカウントと Identity Center を確定事項とする。IAM Draft は「マルチアカウントは一次の必須にしない」。承認済み選定書に Organizations の記載は見当たらない |
| 比較対象 | レビュー前提の Organizations マルチアカウント、IAM Identity Center |
| 問題点 | AWS 構成の正本が文書間で割れている。環境設計は未承認 Draft |
| 影響範囲 | 先行構築のアカウント分割、費用、権限境界 |
| 修正案 | 責任者が 4 アカウント採用を確認し、BD-003 / 004 / 006 / 009 の承認状態を揃える案 |
| 対応先 Issue 候補 | BD-CHANGE-012 案 |
| 対応期限 | BD-023 / BD-024 の前 |
| 責任者判断 | 必要 |
| 工程阻害 | AWS 先行構築を阻害する |
| 対応優先度 | 高。AWS 先行構築前必須 |

### 14.3 Major

#### BD022-M-001 超過入庫の要件本文未反映

| 項目 | 内容 |
|---|---|
| 対象 | `scope.md` 267行、334行。`functional-requirements.md` 51行。`delivery-receipt-design.md` 83-94行。`openapi.yaml` 1336行 |
| 現在の記載 | スコープと FR-005 は SCOPE-TBD-007。BD-017 は拒否で決定済み。OpenAPI は「超過は暫定拒否、BD-017で確定」 |
| 比較対象 | ADR-005 Accepted、BD-017 1.0 |
| 問題点 | 決定済み事項が要件本文と契約文言に未反映 |
| 影響範囲 | 入庫の合格条件、契約テスト |
| 修正案 | #71 で本文と OpenAPI を拒否に揃える |
| 対応先 | #71 |
| 期限 | 実装前 |
| 責任者判断 | 本文反映の実施判断 |
| 工程阻害 | 基本設計承認前に処置方針が必要。決定自体は承認済みのため Critical にしない |

#### BD022-M-002 再取消の COMMIT / ROLLBACK

| 項目 | 内容 |
|---|---|
| 対象 | `inventory-design.md` 209行、289行。`api-design.md` 120行、233行。`openapi.yaml` 1045行 |
| 現在の記載 | 在庫は再取消を ROLLBACK。API / OpenAPI は 200 とし、冪等性情報だけ COMMIT する案 |
| 比較対象 | EX-01、NFR-REL-003、BD-012-TBD-006 |
| 問題点 | HTTP とトランザクション終了が未合意 |
| 影響範囲 | 取消 API、冪等性、結合テスト |
| 修正案 | 責任者が ROLLBACK か、冪等性情報のみ COMMIT かを決める。取消再実行を NFR-REL-003 に混ぜない |
| 対応先 | BD-CHANGE-011 案、または API 承認時の判断 |
| 期限 | API / 在庫の承認前 |
| 責任者判断 | 必要 |
| 工程阻害 | 実装前に必要。BD-022 では未決として担当と期限を残せる |

#### BD022-M-003 ロック順序

| 項目 | 内容 |
|---|---|
| 対象 | `database-design.md` 644-665行。`delivery-receipt-design.md` 290-303行 |
| 現在の記載 | DB 1.0 は受注/発注 → 在庫。BD-017 は users 行ロック → 冪等性 → 発注 |
| 比較対象 | BD-014-P18、BD-017-D03 |
| 問題点 | 後続の承認済み手順が DB 正本に未反映 |
| 影響範囲 | 同時実行、デッドロック、認可の再確認 |
| 修正案 | DB 1.0 を変更管理で更新する |
| 対応先 | BD-CHANGE-011 案 |
| 期限 | 実装前 |
| 責任者判断 | 必要 |
| 工程阻害 | 実装前 |

#### BD022-M-004 認証契約の欠落

| 項目 | 内容 |
|---|---|
| 対象 | `screen-list.md` 69-72行。`permission-matrix.md` 34-39行。`openapi.yaml` |
| 現在の記載 | `getCsrf`、`getMe`、`changeOwnPassword`、`resetUserPassword` は権限マトリクスにあるが OpenAPI に無い |
| 比較対象 | BD-014 1.0、画面一覧 0.2 |
| 問題点 | 画面が必要とする契約が OpenAPI に無い |
| 影響範囲 | ログイン、パスワード変更、ユーザー管理 |
| 修正案 | #66 で OpenAPI へ反映する |
| 対応先 | #66 |
| 期限 | 実装前 |
| 責任者判断 | 反映実施 |
| 工程阻害 | 実装前 |

#### BD022-M-005 NFR-TBD-010 と ADR-004

| 項目 | 内容 |
|---|---|
| 対象 | `authentication-authorization-design.md` 49行。`non-functional-requirements.md` 259行。`ADR-004-postgresql-session-authentication.md` 10-14行 |
| 現在の記載 | BD-014 1.0 はセッション認証を Approved。NFR-TBD-010 は未決。ADR-004 は Proposed |
| 比較対象 | BD-014 Status、NFR 本文 |
| 問題点 | 承認済み設計と要件 TBD、ADR Status が揃っていない |
| 影響範囲 | 認証方式の正本、後続実装 |
| 修正案 | #66 で要件本文と ADR を揃える判断をする |
| 対応先 | #66 |
| 期限 | BD-022 承認前後 |
| 責任者判断 | 必要 |
| 工程阻害 | 基本設計承認前に処置方針が必要 |

#### BD022-M-006 S3 Gateway 経路

| 項目 | 内容 |
|---|---|
| 対象 | `compute-storage-design.md` 350-356行。`network-design.md` 333行 |
| 現在の記載 | 計算・ストレージは Gateway Endpoint 採用後の経路。ネットワークは NAT 経由のまま |
| 比較対象 | #54、バックアップ 0.2 |
| 問題点 | S3 と ECR レイヤーの通信経路が文書間で割れている |
| 影響範囲 | VPC、費用、バックアップ経路 |
| 修正案 | #54 で BD-005 / 006 を更新する |
| 対応先 | #54 |
| 期限 | AWS 先行構築前 |
| 責任者判断 | 反映実施 |
| 工程阻害 | AWS 先行構築前 |

#### BD022-M-007 予算の正本

| 項目 | 内容 |
|---|---|
| 対象 | `environment-design.md` 75行。`monitoring-logging-design.md` 57行。`ci-cd-design.md` 1115行。`aws-cost-design.md` 75行、84行。`non-functional-requirements.md` 229行 |
| 現在の記載 | 後続設計は税込 5,000円、予備費 500円、通常計画 4,500円。NFR と計画書は「5,000円以内」。コスト設計は税込判定未決 |
| 比較対象 | NFR-CST-001、R-002 |
| 問題点 | 予算判定の正本が文書間で揃っていない |
| 影響範囲 | 費用試算、超過判定 |
| 修正案 | 税込判定を BD-022 で未決に戻すかは責任者判断。反映は #73 と要件本文 |
| 対応先 | #73 |
| 期限 | AWS 先行構築前 |
| 責任者判断 | 必要 |
| 工程阻害 | AWS 先行構築前 |

#### BD022-M-008 Draft のまま Issue が閉じている

| 項目 | 内容 |
|---|---|
| 対象 | 第4.4節の Draft 文書。`backup-recovery-design.md` 802行 |
| 現在の記載 | 複数の Phase 2 Issue が CLOSED。文書は Draft |
| 比較対象 | 各文書 Status、Issue 状態 |
| 問題点 | Issue Close を承認済みと誤読しうる |
| 影響範囲 | 基本設計の承認判断 |
| 修正案 | Draft を承認済みとみなさない。1.0 化は責任者判断 |
| 対応先 | 各設計 Issue の再オープンはしない。BD-022 で状態を記録する |
| 期限 | BD-022 承認前 |
| 責任者判断 | 必要 |
| 工程阻害 | 基本設計全体の承認前 |

#### BD022-M-009 承認済み運用設計が Draft インフラに依存

| 項目 | 内容 |
|---|---|
| 対象 | 監視 1.0、CI/CD 1.0、ネットワーク / IAM / 計算 / コスト / 環境 / バックアップ |
| 現在の記載 | 運用設計は Approved。前提インフラは Draft |
| 比較対象 | 各文書 Status |
| 問題点 | 実装前提の承認状態が逆転している |
| 影響範囲 | AWS 構築、CD、監視 |
| 修正案 | Draft インフラの承認または明示的な保留 |
| 対応先 | BD-CHANGE-012 案 |
| 期限 | AWS 先行構築前 |
| 責任者判断 | 必要 |
| 工程阻害 | AWS 先行構築 |

#### BD022-M-010 GitHub 公開状態

| 項目 | 内容 |
|---|---|
| 対象 | `iam-security-design.md` 79行。`ci-cd-design.md` 688行 |
| 現在の記載 | IAM は Private。CI/CD は 2026-12-29 時点で Public |
| 比較対象 | 2026-12-30 の `gh repo view`。visibility は PUBLIC |
| 問題点 | OIDC と Environment の前提が食い違う |
| 影響範囲 | CI/CD、承認機能 |
| 修正案 | #77 で IAM 本文を更新する |
| 対応先 | #77 |
| 期限 | CI 実装前 |
| 責任者判断 | 反映実施 |
| 工程阻害 | Phase 3 の前 |

### 14.4 Minor

| ID | 対象 | 内容 | 対応先案 |
|---|---|---|---|
| BD022-m-001 | CI/CD 957行、監視 621行、OpenAPI | ヘルスチェックのパスと成功条件が未決。OpenAPI に無い | 構築前。BD-005-TBD-003 |
| BD022-m-002 | `screen-design.md` 555-566行 | ワイヤーは 3 画面。在庫一覧画像は検索欄 1 つ、方針は 2 欄 | 画面承認時 |
| BD022-m-003 | `scope.md` 117行、DB 332行、在庫 89行 | SCOPE-TBD-008 が本文未更新。在庫 Draft は数量区分ごと 1 行 | 在庫承認と要件反映 |
| BD022-m-004 | 計画書 245行 | リバースプロキシ候補。BD-004 以降は Nginx 不採用 | 計画書の必要最小限更新 |
| BD022-m-005 | `wbs.md` 48行 | REQ-008 を In Progress と書く。Issue #11 は CLOSED | WBS 見直し時 |
| BD022-m-006 | `risk-register.md` 8行、62行 | 次回確認日が 2026-12-30 | 本日の見直し |

### 14.5 Observation

| ID | 内容 |
|---|---|
| BD022-O-001 | README がプロジェクト説明になっていない |
| BD022-O-002 | ADR 管理 README が運用ルール案のまま |
| BD022-O-003 | 画面の Figma URL 未提供 |
| BD022-O-004 | BD-022 見積 2.0h に対し、Draft 承認と変更管理の残作業が大きい |

## 15. 責任者による追加意思決定事項

本記録では次を確定しない。

1. BD-022 を Conditional Go とするか。Draft 文書を承認対象に含めるか、承認前に 1.0 化するか
2. DB 1.0 を実装正本とするか、履歴・冪等性の変更管理を先に閉じるか
3. 再取消は ROLLBACK か、冪等性情報のみ COMMIT か
4. 4 アカウント + Identity Center を正式採用するか
5. 税込 5,000円 / 予備費 500円 / 通常計画 4,500円を BD-022 の判定基準にするか
6. ADR-001 / 002 / 003 / 004 / 006 を Accepted にする条件
7. #38 を閉じたことと BD-021 が 0.2 Draft であることの扱い
8. 新規 Change Issue を起票するか。本作業では起票していない

## 16. 修正対象ファイル一覧

本作業では未実施である。承認後の案である。

- 要件: `scope.md`、`functional-requirements.md`、`non-functional-requirements.md`
- DB / 業務: `database-design.md`、`inventory-design.md`
- API: `api-design.md`、`openapi.yaml`
- 画面: `screen-design.md`、ワイヤー 1 枚
- AWS: `aws-service-selection.md`、`system-architecture.md`、`network-design.md`、`iam-security-design.md`、`compute-storage-design.md`、`aws-cost-design.md`、`environment-design.md`、`backup-recovery-design.md`
- 品質: BD-021 3 文書の 1.0 化判断
- ADR-001〜004、006、README
- 計画書、WBS、リスク登録簿は必要最小限

## 17. 対応順序と暫定工数

見積は提案である。WBS の BD-022 2.0h には収まらない。

| 順 | 作業 | 暫定 |
|---|---|---|
| 1 | 責任者が C-001 / C-002 と第15節を判断する | 1.0h |
| 2 | 本記録と指摘登録簿をレビューする | 1.5h |
| 3 | 既存 Change Issue #54 / #66 / #71 / #73 / #75 / #77 / #80 の本文反映方針を確定する | 1.0h |
| 4 | Draft 文書の承認または 1.0 化計画 | 2.0h |
| 5 | DB / API / 要件の本文更新 | 3.0h |
| 6 | ADR Status 更新 | 1.0h |
| 合計 | | 9.5h。予備の範囲で扱うかは責任者判断 |

## 18. AWS 先行構築への阻害要因

- BD-005〜009 が Draft
- アカウント構成の矛盾（BD022-C-002）
- S3 / ECR レイヤー経路の未反映（#54）
- ヘルスチェック、MFA 詳細、ACM、バケット名が構築前未決
- コスト設計が税込判定未決のまま
- バックアップ設計が Draft、ADR-006 が Proposed
- 実環境の起動・停止・復元は未実施。BD-023〜025 は OPEN

## 19. 推奨判定

| 対象 | 推奨 |
|---|---|
| BD-022 のレビュー記録 | Conditional Go |
| 基本設計全体の正式承認 | 保留。Draft と Critical / Major の処置方針が必要 |
| AWS 先行構築 | No-Go |
| 実装着手 | No-Go |

理由: MVP 範囲の設計漏れは見当たらず、必須と改善目標も区別されている。一方で、承認済み正本と Draft 詳細の差、Issue Close と文書 Status の差、AWS 構成の正本割れが残っている。未決に担当と期限を付ければ Issue #39 の完了条件には近づけられる。本レビューだけで基本設計全体を承認済みにはできない。

## 20. 実施した検証と未確認事項

実施:

- AGENTS.md、README、計画書、WBS、Issue #39 の確認
- 成果物一覧、Version、Status、Issue / PR 状態
- 要件 ID と RTM 84 件の再照合
- OpenAPI operationId、画面 ID、主要業務ルールの突合
- 変更管理 Issue #54 / #66 / #71 / #73 / #75 / #77 / #80 / #81 の状態確認
- リポジトリ公開状態の確認

未実施・未確認:

- テスト、性能、復元、CI、AWS 構築
- Mermaid 全図の再 parse
- GitHub 承認コメントの全 Issue 精査
- ワイヤー画像の画素単位確認
- コスト試算の再計算

## 21. 承認記録

| 項目 | 記入 |
|---|---|
| レビュー記録の確認 | 未記入 |
| 基本設計全体の正式承認 | 未実施。本書は Draft |
| 日付 | 未記入 |
| 承認者 | 未記入 |
| 残す未決 | 第15節。担当はプロジェクト責任者 |

## 22. 関連文書

- [設計指摘登録簿](design-issue-register.md)
- [基本RTM](requirements-traceability-matrix.md)
- [リスク登録簿](../00_project/risk-register.md)
- [スコープ](../01_requirements/scope.md)
- [機能要件](../01_requirements/functional-requirements.md)
- [非機能要件](../01_requirements/non-functional-requirements.md)
