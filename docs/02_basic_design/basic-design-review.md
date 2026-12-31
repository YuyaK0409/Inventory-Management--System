# 基本設計レビュー記録

- 文書ID: BD-DOC-022
- 文書名: 基本設計レビュー記録
- Version: 0.21
- Status: Approved（BD-024変更文書、2026-12-31 JST・責任者最終意思決定A、従前版 0.20 Approved の履歴・判断を維持。AWS実行承認ではない）
- タスクID: BD-022 / WBS 2.22 / [Issue #39](https://github.com/YuyaK0409/Inventory-Management--System/issues/39)
- 作成日: 2026-12-30
- レビュー対象 SHA: `48cfcd69b8a9202617b4657c805f5c486b74309f`
- 関連成果物: [設計指摘登録簿](design-issue-register.md)
- 正本として再利用する文書: [RTM](requirements-traceability-matrix.md)、[リスク登録簿](../00_project/risk-register.md)、[ADR](../adr/README.md)、既存の変更管理 Issue

本書は BD-022 の基本設計全体レビュー記録である。Issue #39 の完了条件は、未決が残る場合は担当と決定時期があることである。成果物は承認記録である。

本記録の更新だけでは、既存設計書の本文、承認状態を変更しない。Issue の Close や PR の Merge だけを理由に、設計書を承認済みと判断しない。実行していないテスト、AWS 構築、復元試験、CI 実装は成功扱いにしない。承認済みの意思決定は未決に戻さない。未確認事項は推測で確定しない。

文中の区分は次のとおりとする。

- 承認済み: 文書 Status が承認済みまたは Approved であるもの
- Draft: 文書 Status が Draft であるもの。Issue CLOSED でも承認済みとしない
- 決定済み・文書反映待ち: 責任者が決定した事項。記載元の本文は未更新
- 未決: 担当と決定予定工程がある事項
- 未確認: 根拠文書で確認できない事項。推測で確定しない
- 変更管理: 既存文書の本文更新。本記録の更新だけでは本文を変えない

**注記（0.4）:** 以下のレビュー所見は修正前の基準コミットに対する履歴。現在の修正状況と残作業は末尾「横断整合修正の進捗」を参照する。

## 1. 文書管理情報・変更履歴

| Version | 日付 | 変更内容 |
|---|---|---|
| 0.19 | 2026-12-31 | 責任者の最終意思決定Aを正式承認記録に反映。残条件・後続ゲート維持。mainマージ・Issue Close・AWS作成なし |
| 0.18 | 2026-12-30 | STEP 10の6決定・専用検証・指摘5件・残条件と工程移行を記録。全体正式承認は未実施 |
| 0.1 | 2026-12-30 | BD-022 の初版 Draft。レビュー対象 SHA、成果物一覧、指摘、TBD・ADR・リスクの整理、判定案、承認記録欄を記載した。基本設計全体の正式承認は未実施 |
| 0.2 | 2026-12-30 | 責任者の最終意思決定と二次レビュー RV-001〜RV-008 を反映した。再キャンセル、予算、アカウント構成は決定済み・文書反映待ちとした。RTM の網羅性を4指標に分けた。工程別品質ゲート、WBS 再見積案、BD-CHANGE-011（#83）と BD-CHANGE-012（#84）を記載した。基本設計全体の正式承認は未実施 |
| 0.3 | 2026-12-30 | 再レビュー指摘 1〜7 を反映した。Identity Center 内蔵ディレクトリと SCOPE-TBD-008 を意思決定済み・文書反映待ちとした。Orphan Design の用語をやめ、API 契約の欠落と設計間の不整合として書いた。設計漏れがないとは断定しない。基本設計の正式承認、BD-023、BD-024 以降の開始条件を分けた。計上漏れの工数と管理先を追加した。基本設計全体の正式承認は未実施 |
| 0.8 | 2026-12-30 | STEP 7-Cの指摘と責任者の4件のA決定を反映。正式承認は未実施 |
| 0.9 | 2026-12-30 | STEP 8-Aの管理文書3件の個別承認を記録。基本設計全体の正式承認は未実施 |
| 0.10 | 2026-12-30 | STEP 8-B要件3文書の個別承認およびNFR-TBD-007の決定を記録。全体承認は未実施 |
| 0.12 | 2026-12-30 | STEP 8-D 13項目A、4文書個別承認 |

## 2. 目的・対象範囲・対象外

| 項目 | 内容 |
|---|---|
| 目的 | 基本設計と要件の整合性を確認し、責任者の正式承認に向けて準備する |
| 対象範囲 | 要件、基本設計、ADR、OpenAPI、Mermaid / ER、ワイヤーフレーム、関連 Issue / PR |
| 対象外 | 既存設計書の本文変更、承認状態の変更、Draft の一括 1.0 化、Issue の Close、Merge、AWS 操作、テスト実行 |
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
| PR | [#82](https://github.com/YuyaK0409/Inventory-Management--System/pull/82) |

対象ディレクトリは `docs/00_project/`、`docs/01_requirements/`、`docs/02_basic_design/`、`docs/adr/`、`AGENTS.md` である。

## 4. 成果物の Version・Status 一覧（初回レビュー時点の履歴：最新版は末尾の文書一覧）

### 4.1 プロジェクト管理

| ファイル | Version | Status | 関連 Issue / PR | 備考 |
|---|---|---|---|---|
| `AGENTS.md` | — | 作業ルール | — | 正式設計成果物ではない |
| `README.md` | — | 短い説明のみ | — | プロジェクト説明としては不足。Observation |
| `docs/00_project/project-plan.md` | 1.1 | 承認済み | — | 初回構成候補にリバースプロキシがある。予算は「5,000円以内」 |
| `docs/00_project/wbs.md` | 0.5 | 承認済み | — | REQ-008 を In Progress と書く。BD-022 は 2.0h |
| `docs/00_project/risk-register.md` | 0.4 | 承認済み | — | 次回確認 2026-12-30。スコアは本作業で変えない |

### 4.2 要件

| ファイル | Version | Status | 関連 Issue | 備考 |
|---|---|---|---|---|
| `scope.md` | 0.4 | 承認済み | #10 CLOSED | SCOPE-TBD-007 / 008 は決定済み・本文未更新 |
| `functional-requirements.md` | 0.5 | 承認済み | #8 CLOSED | FR-005、FR-010 は決定済み・本文未更新。EX-04 の同一条件は #80 |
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

Issue が CLOSED でも、Status が Draft の文書は承認済みとしない。Draft は文書単位で修正・レビュー・承認する。一括承認しない。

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

Close 済み BD タスクの残作業は、BD-022 と変更管理 Issue で管理する。Reopen は必要な場合のみとする。本作業では Reopen していない。

### 4.5 ADR

ADR は、承認済み意思決定との一致を確認したものだけ Accepted とする。本作業では Status を変えない。

| ファイル | Status | 関連設計 |
|---|---|---|
| `ADR-001-inventory-movement-history.md` | Proposed | 在庫 0.2 Draft |
| `ADR-002-api-idempotency.md` | Proposed | API 0.1 Draft |
| `ADR-003-openapi-contract.md` | Proposed | API 0.1 Draft |
| `ADR-004-postgresql-session-authentication.md` | Proposed | BD-014 1.0 Approved。一致確認後に Accepted 候補 |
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
| Draft のまま残る文書 | 第4.4節。文書単位で承認する |
| Proposed の ADR | ADR-001、002、003、004、006 |
| 承認済みと Draft の依存 | 監視 1.0 と CI/CD 1.0 は Approved。前提のネットワーク、IAM、計算、コスト、環境、バックアップは Draft |
| バックアップ設計の記載 | `backup-recovery-design.md` 802行は「Issue の Close は行っていない」。#35 は 2026-12-29T02:47:13Z に CLOSED |
| BD-021 | #38 は 2026-12-29T23:10:01Z に CLOSED。成果物は 0.2 Draft のまま |

必要な対応は、Draft 文書を承認済みとみなさないこと、本文反映を Change Issue で管理すること、基本設計全体の承認は修正後に責任者が行うことである。

## 6. 要件・スコープのレビュー

要件本文と RTM 0.2 を再照合した。NFR-TBD-* は要件 ID の件数に含めない。84 件の要件 ID が RTM に存在することだけを根拠に、設計完了やテスト合格と判断しない。

| 指標 | 結果 | 判定に使わないこと |
|---|---|---|
| 要件 ID 網羅率 | 84 / 84。FR 20、EX 5、AC 2、NFR 本体 57。重複なし | 設計完了 |
| 設計網羅率 | 確認済みの設計観点と、残存する設計不足を分けて書く。84 / 84 だけでは設計完了としない | 要件 ID の存在 |
| テスト設計網羅率 | RTM 上は観点あり・未実装が中心。未設計行もある | 実行合格 |
| テスト実行・合格率 | 実行対象は Not Run。Pass なし | 未実施を合格にしない |

確認済みの設計観点:

- Must 機能に、画面・API・テスト観点の対応がある
- FR-003、FR-011、FR-012、EX-02、EX-03、AC-02 は OpenAPI と画面一覧に無い。MVP への無断追加は見当たらない
- EX-04 / EX-05 は機能追加なし。品質条件は NFR-REL-003 / NFR-REL-002
- 取消再実行は EX-01。NFR-REL-003 とは分離している
- PER-002〜005、SLO 99.5%、RTO 4時間、カバレッジ 80% は改善目標
- RTM が要件 ID から設計・画面・API・テスト観点へ辿れる。Draft 設計への参照が残る
- 要件本文の 84 ID は RTM にある

残存する設計不足。設計漏れがないとは断定しない。

- 認証 API 4 件は権限マトリクスにあるが OpenAPI に無い。API 契約の欠落・設計間の不整合。変更管理先は #66
- ヘルスチェック API は監視・CI/CD にあるが OpenAPI に無い。API 契約の欠落・設計間の不整合。変更管理先は #77。ALB 側は #75
- DB 1.0 は後続の履歴、冪等性、認証テーブルを未反映
- 第4.4節の Draft 文書は文書単位の承認前

要件本文の未更新は、決定済み事項の反映待ちと、本当の未決を分けて扱う。SCOPE-TBD-007 は BD-017 で拒否と決定済みだが、スコープ 0.4 と機能要件 0.5 は未更新である。反映先は #71。SCOPE-TBD-008 は BD-011 で数量区分ごとに 1 レコードと決定済みだが、本文は未更新である。反映先は #83。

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

### 7.2 責任者が決定した再キャンセル

2026-12-30 の決定は次のとおりである。未決に戻さない。

- 再キャンセルは HTTP 200 を返す
- 在庫・業務データ・在庫変更履歴を変更しない
- 新規の有効な冪等性キーの場合は、成功結果の冪等性情報のみ COMMIT する
- 同一キーの再送や異なるリクエスト内容は、既存の冪等性方針に従う

受注キャンセルの再実行は EX-01 である。Idempotency Key による重複実行防止は NFR-REL-003 である。両者を混同しない。本文反映は #83 である。

### 7.3 正本間の差

| 項目 | 承認済みまたは後続設計 | 差分 | 反映先 |
|---|---|---|---|
| テーブル数 | DB 1.0 は 11 テーブル | BD-014 は 17 テーブル候補。認証 5 テーブルと冪等性 1 テーブルを含む | #66 |
| 履歴カラム | DB 1.0 の採用カラムに `operation_id` / `order_id` / `receipt_id` が無い | 在庫 0.2 と OpenAPI はこれらを使う | #83 |
| 記録単位 | BD-011 意思決定 01 で、変更された数量区分ごとに 1 レコードと決定済み | スコープ、FR-010、DB 1.0 は未更新。在庫 0.2 は方針を書くが Draft | #83 |
| 再取消 | 決定済み。HTTP 200、業務データ不変、冪等性情報のみ COMMIT | 在庫 0.2 は ROLLBACK。API / OpenAPI は案のまま | #83 |
| ロック順序 | DB 1.0 は受注/発注のあと在庫 | BD-017 は users 行ロック、冪等性、発注ヘッダー | 認証系は #66。業務系は #83 |
| 超過入庫 | BD-017 は拒否で決定済み | 要件本文と OpenAPI の文言が未更新 | #71 |
| 認証 API | 権限マトリクス 1.0 にある | OpenAPI に `getCsrf`、`getMe`、`changeOwnPassword`、`resetUserPassword` が無い | #66 |

承認済みの後続設計を DB 設計書に反映してから実装する。

## 8. AWS・インフラ設計のレビュー

| 方針 | 確認結果 |
|---|---|
| 初期 EC2 + Docker Compose | BD-004 0.3 承認済み。計画書はリバースプロキシ候補のまま |
| 将来 ECS + Fargate | 一次開発では実装しない方針が各設計にある |
| AWS Organizations の 4 アカウント | BD-009 で決定済み。Management、Shared Services、Staging、Production。環境設計 0.1 に記載。Status は Draft。選定書 0.3 と構成設計 0.3 には記載が見当たらない。反映は #84 |
| 3 OU | Infrastructure、NonProduction、Production。決定済み・文書反映待ち。#84 |
| IAM Identity Center と Permission Set | 決定済み・文書反映待ち。#84 |
| Identity Center 内蔵ディレクトリ | BD-009 の責任者最終意思決定で採用済み。決定済み・文書反映待ち。環境設計書本文には記載が無い。同書 224行と TBD 表 862行、IAM 0.3 の BD-006-TBD-002 は未決と書く。反映は #84 |
| SCP の段階導入 | 決定済み・文書反映待ち。#84 |
| 環境別 VPC / SG / IAM Role | ネットワーク、IAM、環境は Draft |
| Staging と Production の分離 | 環境設計 Draft と CI/CD 1.0 にある |
| DB のインターネット非公開 | ネットワーク 0.2 Draft にある |
| S3 Gateway Endpoint / ECR / SSM | 計算・ストレージ 0.3 は Gateway Endpoint 経路。BD-005 / 006 は NAT 経由のまま。反映は #54 |
| Secrets Manager | 環境設計 Draft と IAM Draft にある |
| 学習時のみ稼働 | 承認済み方針。実環境は未構築 |
| 停止中の残存課金 | コスト設計 0.1 Draft。実測は未実施 |
| 月額税込 5,000円、予備費 500円、通常計画 4,500円 | 決定済み。再度の意思決定は求めない。NFR、計画書、コスト設計、リスク登録簿への反映は #73。最新構成による費用の再見積もりは別作業 |
| AWS Budgets | 計画書と NFR-CST-002。通知は課金停止を保証しない |

### 8.1 BD-009 の確定事項の照合

環境設計 0.1 の第3.1節にある確定事項を照合した。文書 Status は Draft である。確定事項の記載と、文書承認は分ける。

| 確定事項 | 環境設計 0.1 | 他文書 | 反映先 |
|---|---|---|---|
| Organizations の 4 アカウント | 記載あり | 選定書 0.3、構成設計 0.3 に記載が見当たらない。IAM 0.3 は一次の必須にしない | #84 |
| 3 OU | 記載あり | 選定・構成・IAM は未反映 | #84 |
| Management にワークロードを置かない | 記載あり | 他文書は未反映 | #84 |
| 環境別 VPC / IAM / Secrets / ログ | 記載あり | ネットワーク、IAM は Draft | 文書単位承認、#84 |
| ECR 共有、学習時のみ稼働、Secrets Manager | 記載あり | 計算・IAM は Draft | 文書単位承認 |
| CI 自動、Staging 自動、Production 手動、停止中保留 | 記載あり | CI/CD 1.0 と整合 | — |
| Build Once, Deploy Many、OIDC と Digest | 記載あり | CI/CD 1.0 と整合 | — |
| Identity Center と Permission Set | 記載あり | IAM 0.3 は構築前確認 | #84 |
| Identity Center 内蔵ディレクトリ | 本文に記載なし。TBD 表は未決 | IAM 0.3 も未決 | #84 |
| SCP の段階導入 | 記載あり | 他文書は未反映 | #84 |
| 税込 5,000円、予備費 500円、通常計画 4,500円 | 記載あり | NFR、計画書、コストは未更新 | #73 |
| 東京リージョン、単一サーバー、手動構築後の IaC | 記載あり | 計画書・選定書と概ね整合 | — |

AWS 実リソース構築前に必要な確認は第18節にある。本レビューでは AWS を操作していない。後続工程で実施する AWS 実環境の構築・復元テストは、基本設計承認の前提条件にしない。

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

残る差は次のとおりである。認証方式は決定済みであり、未決に戻さない。

- NFR-TBD-010 は要件本文で未決のまま。反映は #66
- ADR-004 は Proposed。一致確認後に Accepted 候補。#66
- 比較書 0.3 は Draft。文書単位で承認する
- OpenAPI に認証 API 4 件が無い。反映は #66
- DB 1.0 への 17 テーブル反映は #66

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

設計上の確認と実環境での未検証を区別する。バックアップ成功は復元成功を意味しない。復元試験は基本設計承認の前提条件にしない。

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

リポジトリは 2026-12-30 時点で Public である。IAM 0.3 は Private と書く。差は #77 の対象である。ヘルスチェック用エンドポイントの OpenAPI 追加は #77 の作業内容にある。

## 12. TBD・ADR・リスク

詳細な分類は [設計指摘登録簿](design-issue-register.md) にある。担当はいずれもプロジェクト責任者とする。本レビューでは TBD 行を削除しない。決定済み事項は未決に戻さない。

分類は次の5つと、対応済み・対象外である。

1. AWS 構築前に解消する未決事項
2. 開発基盤・実装前に解消する未決事項
3. 後続工程で確定可能な事項
4. 意思決定済み・文書反映待ち
5. 将来拡張事項

ADR-001 / 002 / 003 / 006 は関連設計が Draft のため Proposed のままである。ADR-004 は BD-014 との一致確認後に Accepted 候補とする。ADR-005 / 007 / 008 は Accepted を維持する。

リスク登録簿 0.4 の R-001〜R-015 は承認済みである。スコアは本作業で変えない。見直し案は登録簿側に書く。WBS 本文とリスク登録簿本文は、本作業では更新しない。

## 13. 既存の変更管理 Issue

確認日 2026-12-30。状態は GitHub で確認した。既存 Issue の対応期限は変更していない。

| Issue | 状態 | 期限 | 担当する残作業 |
|---|---|---|---|
| #54 BD-CHANGE-001 | OPEN | AWSリソースの構築開始前 | S3 / ECR レイヤー経路、Endpoint Policy |
| #66 BD-CHANGE-004 | OPEN | Issue 本文に期限記載なし | 17 テーブル、認証 API、認証系ロック、ADR-004、NFR-TBD-010 |
| #71 BD-CHANGE-006 | OPEN | BD-022まで | 超過入庫の要件・設計・OpenAPI |
| #73 BD-CHANGE-007 | OPEN | BD-022まで | バックアップ本文、予算・予備費 |
| #75 BD-CHANGE-008 | OPEN | BD-022まで | 監視、監査ログ範囲、ALB ヘルスチェック |
| #77 BD-CHANGE-009 | OPEN | BD-022 完了まで | CI/CD、公開状態、ヘルスチェック API |
| #80 BD-CHANGE-010 | OPEN | BD-022 完了まで | NFR-REL-003 同一条件、NFR-TBD-008 |
| #81 | CLOSED。Duplicate of #80 | — | 正式管理先は #80。新たな管理先としない |
| #83 BD-CHANGE-011 | OPEN | アプリケーション実装の開始前 | 履歴、記録単位、再キャンセル、業務系排他 |
| #84 BD-CHANGE-012 | OPEN | AWS 先行構築の開始前 | 4 アカウント、Identity Center、内蔵ディレクトリ、選定・構成・IAM・環境の整合 |

#66 の 17 テーブル構成は、BD-014 では `users` 列追加、認証 5 テーブル、冪等性 1 テーブルを含む。冪等性テーブルと認証系ロック順序は #66 に残し、#83 では扱わない。

## 14. 指摘事項

Severity と対応優先度は区別する。Critical は実装着手を止める。AWS 先行構築を止める文書不整合は、決定済みでも開始条件として残す。

### 14.1 件数

| Severity | 件数 |
|---|---:|
| Critical | 1 |
| Major | 11 |
| Minor | 6 |
| Observation | 4 |
| 合計 | 22 |

BD022-C-002 は、0.1 では Critical かつ未決扱いだった。0.2 では決定済み・文書反映待ちとし、Severity を Major に見直した。Review ID は追跡のため維持する。

### 14.2 Critical

#### BD022-C-001

| 項目 | 内容 |
|---|---|
| Severity | Critical |
| 対象 | `database-design.md` 95行、330-353行。`api-design.md` 193行。`openapi.yaml` 2351-2364行。`inventory-design.md` 89-93行。`delivery-receipt-design.md` 277-278行 |
| 現在の記載 | 承認済み DB 1.0 は 11 テーブル。履歴の `order_id` は検討中。`idempotency_keys` は無い。OpenAPI は `operation_id` / `order_id` / `receipt_id` を必須とする |
| 比較対象 | BD-011-D02 / D03、BD-012、BD-014、BD-017、NFR-REL-003 |
| 問題点 | 承認済み DB 正本と、後続の在庫・API・納品・認証設計が一致していない |
| 影響範囲 | 実装が DB 1.0 だけを正本にすると、冪等性と履歴関連付けが欠ける |
| 修正案 | 承認済み後続設計を DB 設計書へ反映してから実装する |
| 対応先 | 履歴と業務系排他は #83。17 テーブルと冪等性テーブルは #66 |
| 対応期限 | 実装前。#83 の期限はアプリケーション実装の開始前 |
| 責任者判断 | 反映実施。実装前に DB を更新する方針は決定済み |
| 工程阻害 | アプリケーション実装の開始を阻害する |
| 対応優先度 | 高。実装前必須 |

### 14.3 Major

#### BD022-C-002 アカウント構成の文書差

| 項目 | 内容 |
|---|---|
| Severity | Major。0.1 の Critical から見直した |
| 対象 | `environment-design.md` 55-57行、70-71行、224行、862行。`iam-security-design.md` 831行。`aws-service-selection.md`。`system-architecture.md` |
| 現在の記載 | 環境設計 Draft は 4 アカウント、3 OU、Identity Center、SCP を確定事項とする。本文に「内蔵ディレクトリ」の記載は無い。同書 224行と TBD 表 862行、IAM 0.3 の BD-006-TBD-002 は ID ソースを未決と書く。IAM Draft は「マルチアカウントは一次の必須にしない」。選定書と構成設計に Organizations の記載は見当たらない |
| 比較対象 | 責任者決定。BD-009 で決定済み。内蔵ディレクトリも採用済み |
| 問題点 | 決定済み事項が選定・構成・IAM に未反映。内蔵ディレクトリは決定済みだが本文未反映。環境設計は Draft |
| 影響範囲 | 先行構築のアカウント分割、費用、権限境界 |
| 修正案 | 未決に戻さない。#84 で文書を揃える。環境設計は文書単位で承認する |
| 対応先 | #84 |
| 対応期限 | AWS 先行構築の開始前 |
| 責任者判断 | 反映実施。内蔵ディレクトリは決定済み・文書反映待ち |
| 工程阻害 | AWS 先行構築の開始を阻害する |
| 対応優先度 | 高。AWS 先行構築前必須 |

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
| 期限 | Issue 記載どおり BD-022まで |
| 責任者判断 | 本文反映の実施 |
| 工程阻害 | 基本設計承認前に処置方針が必要。決定自体は承認済み |

#### BD022-M-002 再取消の文書未反映

| 項目 | 内容 |
|---|---|
| 対象 | `inventory-design.md` 209行、289行。`api-design.md` 120行、233行。`openapi.yaml` 1045行 |
| 現在の記載 | 在庫は再取消を ROLLBACK。API / OpenAPI は 200 とし、冪等性情報だけ COMMIT する案 |
| 比較対象 | 2026-12-30 の責任者決定。EX-01、NFR-REL-003 |
| 問題点 | 決定済み方針が在庫・API・OpenAPI に未反映 |
| 影響範囲 | 取消 API、冪等性、結合テスト |
| 修正案 | HTTP 200、業務データ不変、新規の有効キーでは冪等性情報のみ COMMIT。取消再実行を NFR-REL-003 に混ぜない |
| 対応先 | #83 |
| 期限 | アプリケーション実装の開始前 |
| 責任者判断 | 決定済み。反映実施 |
| 工程阻害 | 実装前 |

#### BD022-M-003 ロック順序

| 項目 | 内容 |
|---|---|
| 対象 | `database-design.md` 644-665行。`delivery-receipt-design.md` 290-303行 |
| 現在の記載 | DB 1.0 は受注/発注 → 在庫。BD-017 は users 行ロック → 冪等性 → 発注 |
| 比較対象 | BD-014-P18、BD-017-D03 |
| 問題点 | 後続の承認済み手順が DB 正本に未反映 |
| 影響範囲 | 同時実行、デッドロック、認可の再確認 |
| 修正案 | 認証系は #66。業務系は #83。二重管理しない |
| 対応先 | #66、#83 |
| 期限 | 実装前 |
| 責任者判断 | 反映実施 |
| 工程阻害 | 実装前 |

#### BD022-M-004 認証契約の欠落

| 項目 | 内容 |
|---|---|
| 対象 | `screen-list.md` 69-72行。`permission-matrix.md` 34-39行。`openapi.yaml` |
| 現在の記載 | `getCsrf`、`getMe`、`changeOwnPassword`、`resetUserPassword` は権限マトリクスにあるが OpenAPI に無い |
| 比較対象 | BD-014 1.0、画面一覧 0.2 |
| 問題点 | API 契約の欠落・設計間の不整合。画面が必要とする契約が OpenAPI に無い |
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
| 修正案 | 方式は決定済み。#66 で要件本文を揃える。ADR-004 は一致確認後に Accepted 候補 |
| 対応先 | #66 |
| 期限 | BD-022 承認前後 |
| 責任者判断 | 反映実施。ADR Status は一致確認後 |
| 工程阻害 | 基本設計承認前に処置方針が必要 |

#### BD022-M-006 S3 Gateway 経路

| 項目 | 内容 |
|---|---|
| 対象 | `compute-storage-design.md` 350-356行。`network-design.md` 333行 |
| 現在の記載 | 計算・ストレージは Gateway Endpoint 採用後の経路。ネットワークは NAT 経由のまま |
| 比較対象 | #54、バックアップ 0.2 |
| 問題点 | S3 と ECR レイヤーの通信経路が文書間で割れている |
| 影響範囲 | VPC、費用、バックアップ経路 |
| 修正案 | #54 で BD-005 / 006 を更新する。#84 には含めない |
| 対応先 | #54 |
| 期限 | AWSリソースの構築開始前 |
| 責任者判断 | 反映実施 |
| 工程阻害 | AWS 先行構築前 |

#### BD022-M-007 予算の本文未反映

| 項目 | 内容 |
|---|---|
| 対象 | `environment-design.md` 75行。`monitoring-logging-design.md` 57行。`ci-cd-design.md` 1115行。`aws-cost-design.md` 75行、84行。`non-functional-requirements.md` 229行 |
| 現在の記載 | 後続設計は税込 5,000円、予備費 500円、通常計画 4,500円。NFR と計画書は「5,000円以内」。コスト設計は税込判定未決 |
| 比較対象 | 責任者決定。NFR-CST-001、R-002 |
| 問題点 | 決定済みの予算判定が要件・計画・コスト・リスクの本文に未反映 |
| 影響範囲 | 費用試算、超過判定 |
| 修正案 | 再決定しない。反映は #73。費用の再見積もりは別作業 |
| 対応先 | #73 |
| 期限 | Issue 記載どおり BD-022まで |
| 責任者判断 | 反映実施 |
| 工程阻害 | AWS 先行構築前の判定基準として文書を揃える |

#### BD022-M-008 Draft のまま Issue が閉じている

| 項目 | 内容 |
|---|---|
| 対象 | 第4.4節の Draft 文書。`backup-recovery-design.md` 802行 |
| 現在の記載 | 複数の Phase 2 Issue が CLOSED。文書は Draft |
| 比較対象 | 各文書 Status、Issue 状態 |
| 問題点 | Issue Close を承認済みと誤読しうる |
| 影響範囲 | 基本設計の承認判断 |
| 修正案 | Draft を承認済みとみなさない。文書単位で修正・レビュー・承認する。Reopen は必要な場合のみ |
| 対応先 | BD-022 と各 Change Issue |
| 期限 | 基本設計全体の正式承認前 |
| 責任者判断 | 文書単位の承認 |
| 工程阻害 | 基本設計全体の承認前 |

#### BD022-M-009 承認済み運用設計が Draft インフラに依存

| 項目 | 内容 |
|---|---|
| 対象 | 監視 1.0、CI/CD 1.0、ネットワーク / IAM / 計算 / コスト / 環境 / バックアップ |
| 現在の記載 | 運用設計は Approved。前提インフラは Draft |
| 比較対象 | 各文書 Status |
| 問題点 | 実装前提の承認状態が逆転している |
| 影響範囲 | AWS 構築、CD、監視 |
| 修正案 | Draft インフラを文書単位で承認する。一括承認しない。#84 はアカウント構成の整合に限る |
| 対応先 | 各 Draft 文書の承認。アカウント構成は #84 |
| 期限 | AWS 先行構築前 |
| 責任者判断 | 文書単位の承認 |
| 工程阻害 | AWS 先行構築 |

#### BD022-M-010 GitHub 公開状態

| 項目 | 内容 |
|---|---|
| 対象 | `iam-security-design.md` 79行。`ci-cd-design.md` 688行 |
| 現在の記載 | IAM は Private。CI/CD は 2026-12-29 時点で Public |
| 比較対象 | 2026-12-30 の `gh repo view`。visibility は PUBLIC |
| 問題点 | OIDC と Environment の前提が食い違う |
| 影響範囲 | CI/CD、承認機能 |
| 修正案 | #77 で IAM 本文を更新する。#84 には含めない |
| 対応先 | #77 |
| 期限 | Issue 記載どおり BD-022 完了まで |
| 責任者判断 | 反映実施 |
| 工程阻害 | Phase 3 の前 |

### 14.4 Minor

| ID | 対象 | 内容 | 対応先案 |
|---|---|---|---|
| BD022-m-001 | CI/CD 957行、監視 621行、OpenAPI | ヘルスチェックのパスと成功条件が未決。OpenAPI に無い。API 契約の欠落・設計間の不整合 | パスと成功条件は構築前。OpenAPI 追加は #77。ALB 側は #75 |
| BD022-m-002 | `screen-design.md` 555-566行 | ワイヤーは 3 画面。在庫一覧画像は検索欄 1 つ、方針は 2 欄 | 画面承認時 |
| BD022-m-003 | `scope.md` 117行、DB 332行、在庫 89行 | SCOPE-TBD-008 は決定済み・本文未更新。記録単位は数量区分ごとに 1 レコード | #83 |
| BD022-m-004 | 計画書 245行 | リバースプロキシ候補。BD-004 以降は Nginx 不採用 | 計画書の必要最小限更新 |
| BD022-m-005 | `wbs.md` 48行 | REQ-008 を In Progress と書く。Issue #11 は CLOSED | WBS 見直し時 |
| BD022-m-006 | `risk-register.md` 8行、62行 | 次回確認日が 2026-12-30 | 本日の見直し。スコアは変えない |

### 14.5 Observation

| ID | 内容 |
|---|---|
| BD022-O-001 | README がプロジェクト説明になっていない |
| BD022-O-002 | ADR 管理 README が運用ルール案のまま |
| BD022-O-003 | 画面の Figma URL 未提供 |
| BD022-O-004 | BD-022 見積 2.0h に対し、残作業は本体、変更管理、未計上作業に分かれる。第17節 |

## 15. 責任者の最終意思決定

2026-12-30 に責任者が決定した。未決に戻さない。

| ID | 決定 |
|---|---|
| BD-022-D01 | レビュー記録は Conditional Go とする。基本設計全体の正式承認は修正後に行う |
| BD-022-D02 | 承認済みの後続設計を DB 設計書に反映してから実装する |
| BD-022-D03 | 再キャンセルは HTTP 200。在庫・業務データ・履歴は変えない。新規の有効な冪等性キーでは成功結果の冪等性情報のみ COMMIT する。同一キー再送と内容違いは既存の冪等性方針に従う |
| BD-022-D04 | Draft 設計書は文書単位で修正・レビュー・承認する。一括承認しない |
| BD-022-D05 | ADR は承認済み意思決定との一致を確認したものだけ Accepted とする |
| BD-022-D06 | Close 済み BD タスクの残作業は BD-022 と変更管理 Issue で管理する。Reopen は必要な場合のみ |
| BD-022-D07 | 既存 Issue との重複を除いた残作業として BD-CHANGE-011（#83）と BD-CHANGE-012（#84）を起票する |
| BD-022-D08 | AWS 構築を阻害する設計不整合から優先的に対応する |
| BD-022-D09 | 工数はボトムアップ、三点見積、予備 20% で再評価する。WBS 本文の更新は別作業 |
| BD-022-D10 | リスク登録簿を見直す。スコア変更は承認後。TBD の担当、期限、工程別移行条件を明確にする |
| BD-022-D11 | 4 アカウント、3 OU、Identity Center、Permission Set、SCP の段階導入は BD-009 で決定済み・文書反映待ち |
| BD-022-D12 | 税込 5,000円、予備費 500円、通常計画上限 4,500円は決定済み。費用の再見積もりは別作業 |
| BD-022-D13 | Identity Center 内蔵ディレクトリは BD-009 で採用済み。決定済み・文書反映待ち。反映先は #84 |
| BD-022-D14 | 履歴の記録単位は、変更された数量区分ごとに 1 レコード。SCOPE-TBD-008 は決定済み・文書反映待ち。反映先は #83 |
| BD-022-D15 | 今回確定するのはレビュー記録と設計指摘登録簿の内容である。基本設計全体の正式承認とは区別する |

## 16. 修正対象ファイル一覧

本作業で更新したのは次の2文書だけである。

- `docs/02_basic_design/basic-design-review.md`
- `docs/02_basic_design/design-issue-register.md`

本文反映の対象。今回は未実施である。

- 要件: `scope.md`、`functional-requirements.md`、`non-functional-requirements.md`
- DB / 業務: `database-design.md`、`inventory-design.md`
- API: `api-design.md`、`openapi.yaml`
- 画面: `screen-design.md`、ワイヤー 1 枚
- AWS: `aws-service-selection.md`、`system-architecture.md`、`network-design.md`、`iam-security-design.md`、`compute-storage-design.md`、`aws-cost-design.md`、`environment-design.md`、`backup-recovery-design.md`
- 品質: BD-021 3 文書の文書単位承認
- ADR-001〜004、006、README
- 計画書、WBS、リスク登録簿は必要最小限。本作業では更新しない

## 17. 対応順序と再見積（当時の案：採用済み残作業計画は WBS 0.8）

粒度は 1〜3 時間とする。PERT 期待値は `(楽観 + 4×最頻 + 悲観) / 6` である。予備 20% は工程単位に掛け、タスク見積には重ねない。BD-022 本体、変更管理 Issue、未計上作業の工数は分ける。実施済みと残作業も分ける。WBS 本文はまだ変えない。週 5 時間未満を前提とする。

### 17.1 実施済み工数

実績の正本は GitHub Issues / Projects である。本節の値は作業記録であり、WBS の実績欄は更新しない。

| 作業 | 扱い |
|---|---|
| 初回レビューと 0.1 作成 | 実施済み |
| 0.2 への意思決定反映 | 実施済み |
| 0.3 への再レビュー反映 | 本更新で実施 |

### 17.2 BD-022 本体の残作業

0.2 の三点見積は維持する。

| 作業 | 楽観 | 最頻 | 悲観 | 期待 |
|---|---:|---:|---:|---:|
| レビュー記録と登録簿の修正 | 1.0 | 1.5 | 2.5 | 1.6 |
| 責任者レビューと承認記録の準備 | 0.5 | 1.0 | 1.5 | 1.0 |
| 合計 | | | | 2.6 |
| 予備 20% | | | | 0.5 |
| BD-022 本体の残作業合計 | | | | 3.1 |

現行 WBS の BD-022 は 2.0h である。差分は計画変更案である。0.3 反映後は、上表の「修正」行は残作業から外れる。

### 17.3 変更管理の残作業

BD-022 本体には含めない。0.2 の三点見積は維持する。

| Issue | 楽観 | 最頻 | 悲観 | 期待 |
|---|---:|---:|---:|---:|
| #54 | 1.0 | 2.0 | 3.0 | 2.0 |
| #66 | 2.0 | 3.0 | 4.0 | 3.0 |
| #71 | 1.0 | 2.0 | 3.0 | 2.0 |
| #73 | 1.5 | 2.5 | 3.5 | 2.5 |
| #75 | 1.5 | 2.5 | 3.5 | 2.5 |
| #77 | 1.5 | 2.0 | 3.0 | 2.1 |
| #80 | 1.0 | 2.0 | 3.0 | 2.0 |
| #83 | 1.5 | 2.5 | 3.5 | 2.5 |
| #84 | 1.5 | 2.5 | 3.5 | 2.5 |
| 合計 | | | | 21.1 |
| 予備 20% | | | | 4.2 |
| 変更管理合計 | | | | 25.3 |

#73 の見積に、最新構成による費用の再見積もりは含めない。#83 の見積に、SCOPE-TBD-008 の本文反映を含める。#84 の見積に、内蔵ディレクトリの本文反映を含める。

### 17.4 未計上だった作業

既存 Issue の本文更新時間とは重ねない。

| 作業 | 管理先 | 楽観 | 最頻 | 悲観 | 期待 | 二重計上の回避 |
|---|---|---:|---:|---:|---:|---|
| 最新 AWS 構成の費用再見積もり | 別作業。BD-008 の後続 | 1.0 | 1.5 | 2.5 | 1.6 | #73 は予算文言の反映だけ |
| 文書単位の修正・レビュー・承認 | 各 Draft 文書 | 1.0 | 2.0 | 3.0 | 2.0 / 文書 | Change Issue の本文更新時間は含めない |
| ADR の確認・確定 | ADR-001〜004、006 | 0.5 | 1.0 | 1.5 | 1.0 | 設計本文の更新は各 Issue |
| WBS 更新 | 計画変更。BD-022 本体外 | 0.5 | 1.0 | 1.5 | 1.0 | 再見積の記録は本レビュー文書 |
| リスク登録簿更新 | 登録簿 0.4 の見直し | 0.5 | 1.0 | 1.5 | 1.0 | スコア変更は承認後 |
| 基本設計全体の正式承認 | BD-022 | 0.5 | 1.0 | 1.5 | 1.0 | レビュー記録の承認とは別 |
| 最終整合性レビュー | BD-022 | 1.0 | 1.5 | 2.5 | 1.6 | Change Issue の個別レビューとは別 |

文書単位承認の対象は第4.4節である。文書数分の合計は、各文書の差分確認後に見直す。ここでは 1 文書あたりの目安だけを置く。

### 17.5 実施順序

1. レビュー記録と登録簿の 0.3 を責任者が確認する
2. AWS 先行構築を阻害する文書差から着手する。#84、#54、構築前 TBD
3. 実装前の DB / API 整合。#66、#83、#71
4. 要件本文の反映。#73、#75、#77、#80
5. Draft 文書を文書単位でレビュー・承認する
6. ADR の一致確認、WBS 更新、リスク登録簿更新を行う
7. 最終整合性レビューのあと、基本設計全体の正式承認を判断する
8. BD-023 の構築計画を作成する
9. BD-024 以降の実環境構築・検証は、第18節の開始条件を満たしてからにする

固定納期にはしない。既存 Issue の期限を延ばす場合は、責任者の変更承認事項とする。

## 18. 工程別品質ゲート

後続工程で実施する AWS 実環境の構築・復元テストは、基本設計承認の前提条件にしない。基本設計の正式承認、BD-023 の構築計画作成、BD-024 以降の実環境構築・検証の開始条件は区別する。

| ゲート | 開始または承認の条件 | 前提にしないこと |
|---|---|---|
| BD-022 レビュー成果物の承認 | 2文書が再レビュー指摘を反映している。未決に担当と期限がある | 既存設計書の本文更新完了、AWS 実環境試験 |
| 基本設計全体の正式承認 | 対象 Draft を文書単位で承認している。Critical / Major の処置方針がある。決定済み事項が未決に戻っていない | AWS 構築、復元試験、性能試験の実施 |
| BD-023 の構築計画作成 | 費用上限、停止・削除条件、対象構成の設計参照が書ける | BD-024 の実起動 |
| BD-024 以降の実環境構築・検証 | 第18.1節の構築前確認を満たす | アプリ実装完了、Production 試験 |
| 開発基盤構築の開始 | CI/CD と品質方針の反映方針がある。#77 の実装前提が読める | Staging の実デプロイ成功 |
| アプリケーション実装の開始 | DB に承認済み後続設計が反映されている。再キャンセル、冪等性、ロック順序が矛盾しない。認証 API が契約にある | AWS 先行検証の完了そのもの |
| Production リリースの開始 | 必須テストの実行と証跡、Staging 検証、手動 Go/No-Go。改善目標の未達だけでは止めない | カバレッジ 80% の達成 |

### 18.1 AWS 実リソース構築前の確認

- 対象構成に必要な設計書の承認
- マルチアカウント、IAM、ネットワーク設計の整合
- 構築対象に関係する TBD の解消
- 最新構成の費用見積もり
- 予算超過時の停止・削除条件
- 必要なバックアップ・監視方針

既存変更管理 Issue の対応期限は維持する。延期が必要な場合は、責任者への変更承認事項とする。

## 19. AWS 先行構築への阻害要因

- BD-005〜009 が Draft。文書単位の承認が必要
- アカウント構成と内蔵ディレクトリの文書差（BD022-C-002）。決定済みだが未反映
- S3 / ECR レイヤー経路の未反映（#54）
- ヘルスチェック、MFA 詳細、ACM、バケット名が構築前未決
- 予算は決定済み。本文反映は #73。費用再見積は別作業
- バックアップ設計が Draft、ADR-006 が Proposed
- BD-023 は構築計画。BD-024 以降の実起動とは分ける
- 実環境試験は基本設計承認の前提にしない

## 20. 判定（初回レビューの履歴、現行判定はSTEP 9）

| 対象 | 判定 |
|---|---|
| BD-022 のレビュー記録 | Conditional Go。責任者決定 BD-022-D01。0.3 で内容を確定する |
| 基本設計全体の正式承認 | 修正後に行う。未実施。レビュー記録の確定とは区別する |
| BD-023 の構築計画作成 | 基本設計承認後。実起動は含まない |
| BD-024 以降の実環境構築・検証 | 開始条件未充足 |
| 実装着手 | 開始条件未充足 |

理由: 必須と改善目標は区別されている。確認済みの設計観点はある。一方で、API 契約の欠落、承認済み正本と Draft 詳細の差、Issue Close と文書 Status の差、決定済み事項の本文未反映が残っている。設計漏れがないとは断定しない。未決に担当と期限を付ければ Issue #39 の完了条件には近づけられる。本レビューだけで基本設計全体を承認済みにはできない。

## 21. 実施した検証と未確認事項

実施:

- AGENTS.md、README、計画書、WBS、Issue #39 の確認
- 成果物一覧、Version、Status、Issue / PR 状態
- 要件 ID と RTM 84 件の再照合
- OpenAPI operationId、画面 ID、主要業務ルールの突合
- 変更管理 Issue #54 / #66 / #71 / #73 / #75 / #77 / #80 / #81 / #83 / #84 の状態確認
- リポジトリ公開状態の確認
- 環境設計書における 4 アカウント、OU、Identity Center、SCP の記載確認
- Identity Center 内蔵ディレクトリの記載有無の確認。本文では見当たらない。決定自体は BD-022-D13
- BD-009 第3.1節の確定事項の照合
- BD-011 意思決定 01 の記録単位

未実施・未確認:

- テスト、性能、復元、CI、AWS 構築
- Mermaid 全図の再 parse
- GitHub 承認コメントの全 Issue 精査
- ワイヤー画像の画素単位確認
- コスト試算の再計算

## 22. 承認記録（初回履歴、最新は末尾の正式承認記録）

| 項目 | 記入 |
|---|---|
| レビュー記録の確認 | 未記入。判定は Conditional Go。0.3 の内容確定と、基本設計全体の正式承認は区別する |
| 基本設計全体の正式承認 | 未実施。修正後に行う |
| 日付 | 未記入 |
| 承認者 | 未記入 |
| 残す未決 | 登録簿の TBD 表。担当はプロジェクト責任者。決定済み事項は未決に戻さない |

## 23. 関連文書

- [設計指摘登録簿](design-issue-register.md)
- [基本RTM](requirements-traceability-matrix.md)
- [リスク登録簿](../00_project/risk-register.md)
- [スコープ](../01_requirements/scope.md)
- [機能要件](../01_requirements/functional-requirements.md)
- [非機能要件](../01_requirements/non-functional-requirements.md)

## 横断整合修正の進捗（2026-12-30、PR #82）

責任者の指示により、レビュー記録0.3の調査対象コミットに対する指摘を維持したまま、同一PRで関連文書の本文差分も修正した。第4節の一覧・第14節の指摘件数・元の行番号は **修正前のベースラインを評価した履歴** であり、現在のファイル状態ではない。変更後の正式承認と指摘のCloseは未実施。全体は Draft / Conditional Go、AWS構築・実装は保留。

| 管理先 | 今回の反映 | 残作業・品質ゲート |
|---|---|---|
| #54 | S3 Gateway Endpoint、ECR API/レイヤー経路、ネットワーク・IAM | SG・経路・ポリシー全件照合、構築前レビュー |
| #66 | DB17テーブル統合、認証API4件、Cookie/CSRF契約案、権限マトリクス | 全スキーマ、既存login/logout/user API、認証テスト、権限・Migration詳細、ADRの整合レビュー |
| #71 | 超過入庫拒否を要件・APIに反映 | 要件と納品設計・テストの全条項照合 |
| #73 | 税込予算、予備費、RDS停止対策、コスト・リスク本文 | バックアップ保護世代、IAM、メンテナンス契約の全体確認、最新構成再見積 |
| #75 | 独立監視方針、認証監査MVP、ログ保管、ヘルス間隔 | 閾値・パス・成功条件、監視権限・監視テストの照合 |
| #77 | Public、環境別Role、Shared ECR、保留再開 | 全Role信頼条件、CI/CD・リリース記録・Migration・ヘルス契約確認 |
| #80 | 同一キー再送、カバレッジ分母、性能試験時期、RTM追記 | 全84要件・テストの再照合、BD-021各文書承認 |
| #83 | 履歴カラム、FK、再キャンセル、DBロック順序 | ER図・制約・履歴テスト・全シーケンスの検証 |
| #84 | 4アカウント/3OU、Identity Center内蔵ディレクトリ、CIDR、同時稼働条件、補助予算 | 全構成図・環境設定・権限の照合、費用再見積、文書別承認 |
| #39 | WBS、リスク、計画書、レビュー記録更新 | 残工数・実績再評価、文書別承認、ADR、設計全体正式承認 |

変更後も未解消の事項は対応先IssueをOpenのまま保持する。既存の対応期限を変更しない。過去の承認済み版はGit履歴で保持し、今回の改訂版をDraftとする。OpenAPI 0.2.0のフィールド名はレビュー候補であり、YAMLの完全な契約検証、Mermaidレンダリング、AWS料金の最新再計算、DB・CI・復元・実装テストは未実施。

変更ファイル（本記録・登録簿以外）:
- `docs/02_basic_design/aws-service-selection.md`
- `docs/02_basic_design/system-architecture.md`
- `docs/02_basic_design/iam-security-design.md`
- `docs/02_basic_design/environment-design.md`
- `docs/02_basic_design/aws-cost-design.md`
- `docs/01_requirements/scope.md`
- `docs/01_requirements/functional-requirements.md`
- `docs/02_basic_design/inventory-design.md`
- `docs/02_basic_design/api-design.md`
- `docs/02_basic_design/openapi.yaml`
- `docs/01_requirements/non-functional-requirements.md`
- `docs/02_basic_design/compute-storage-design.md`
- `docs/02_basic_design/network-design.md`
- `docs/00_project/risk-register.md`
- `docs/00_project/wbs.md`
- `docs/02_basic_design/database-design.md`
- `docs/00_project/project-plan.md`
- `docs/02_basic_design/permission-matrix.md`
- `docs/02_basic_design/requirements-traceability-matrix.md`



## BD-022 STEP 7-A：DB・在庫・API・認証認可の再レビュー（2026-12-30）

調査対象: PR #82 の修正前 HEAD `f82a52ddfd842264a36e6daa878c1a4cacf3d3d5`。22件の初回指摘は履歴のまま維持し、この追加レビューの8件とは合算して解消件数としない。責任者の修正・PRブランチ反映指示に基づく。設計全体と文書単位の最終承認は未実施。

| 指摘 | 対応 | 管理先 | 状況 |
|---|---|---|---|
| S7-RV-01 | DB/API/在庫の本文・業務図に操作者 users 行ロック、再確認、冪等性キー先後、終了まで保持を反映 | #66, #83 | 本文反映・静的確認、競合テスト未実施 |
| S7-RV-02 | ログイン前CookieとCSRFヘッダーをOpenAPIでAND条件化、Origin/Referer方針を明記 | #66 | 契約候補反映 |
| S7-RV-03 | 登録201に一度だけ返す仮パスワードの専用レスポンス案 | #66 | 契約候補反映 |
| S7-RV-04 | User に must_change_password を契約案として追加 | #66 | 契約候補反映 |
| S7-RV-05 | 認証等8操作の成功・失敗レスポンスに no-store、対象成功に Set-Cookie、ログイン429に Retry-After | #66 | 契約候補反映 |
| S7-RV-06 | users の4認証列を第10.1節に統合、矛盾する旧表記・二重定義を解消 | #66 | 本文反映 |
| S7-RV-07 | 計画書・スコープ・既存4 API の認証方式未決表記を既承認方針と契約レビュー待ちに区別 | #66 | 本文反映 |
| S7-RV-08 | DB第8節の17件を単一のMarkdown表へ | #66 | 本文反映 |

静的検証（Python/PyYAML・jsonschema、変更候補）：重複YAMLキーなし、36操作・operationId重複なし、465内部参照解決、全36操作のパス・メソッド・権限マトリクス整合、51コンポーネントスキーマのJSON Schema 2020-12メタスキーマ検証、84要件ID/RTM一致、17テーブル一覧、認証対象8操作のno-storeヘッダー、Cookie＆CSRF・仮パスワード専用応答・変更必須状態の定義を確認した。静的検査であり、OpenAPI仕様全体の専用バリデータ、Mermaidパース・描画、実DB、認証・CSRFの実行、回帰・AWS・復元試験は未実施。

OpenAPI 0.2.1 の具体的JSON形状・ヘッダー契約は Draft（変更候補）。実装・公開前に #66 で責任者の契約レビューと認証テストケース照合、#83 で各業務ロック・競合・冪等性を確認する。既存Issueの状態・期限・正式承認は維持し、mainマージ・Issue Close・AWS操作を行わない。次工程は STEP 7-B AWS関連設計レビュー。


## BD-022 STEP 7-B：AWS関連設計の再レビュー（2026-12-30）

対象: PR #82 HEAD `c4eedf88861d76cdbd5b0ffcfb11dbc2ab3e799e`。既承認の BD-005/007/008/018/019/020 を根拠に本文を整合させる。実装、AWS操作、正式承認は含まない。

| ID | 指摘・既決反映 | 未確認・残事項 |
|---|---|---|
| AWS-RV-01 | S3・ECRレイヤーは Gateway Endpoint、他のAWS APIは NAT。図・表・SG説明を整合 | Endpoint Policy ARN・到達性検証（#54、Phase 5） |
| AWS-RV-02 | OIDCのEnvironment・main制限、A4ゲート。旧同一sub代替案は分離できず不採用、利用不可時は保留 | 代替を作るかの判断、実claimと否定テスト（#77、構築前） |
| AWS-RV-03 | ALB 60秒・3回連続失敗を本文へ | パス・成功条件・タイムアウト・正常復帰・DB依存性（BD-005-TBD-003、#77、構築前） |
| AWS-RV-04 | RDS停止日時記録・6日以内の予定確認・自動再起動後に業務書込閉鎖 | 短時間稼働・運用手順の実証（#73、構築前後） |
| AWS-RV-05 | 組織税込5,000円、通常4,500円、予備500円。旧4,580円は80円超過 | BD-023の正式再見積もり（#84、構築前） |
| AWS-RV-06 | EC2 CPU 5分平均近似、アプリログ14日・監査90日、独立監視、再試行方針 | Alarm等の実設定・費用・試験（#75、構築前後） |
| AWS-RV-07 | 再見積もり対象と予算判定を明記 | 東京リージョン最新単価、税・為替、実利用条件、補助予算は未決（BD-023、構築前） |

### 新規意思決定候補（未承認・未実装）

1. OIDC: Environment 利用不可時は代替を設計せず保留する案（推奨）、または環境を分離できる代替を別途設計し承認・否定試験後に採用する案。
2. ALB: Next.js `/health`、FastAPI `/api/v1/health`、HTTP 200 のみ成功、timeout 5秒、2回連続成功で復帰する案。FastAPIは短い読取専用DB接続確認を含む readiness とするか、プロセスのみとするか別途判断。応答に秘密情報を出さない。OpenAPI変更は承認後。
3. 費用: BD-023の最新試算を確認した後にアカウント別補助予算・超過時の縮小案を判断。通常は一環境ずつ稼働する既決方針を維持する。
4. 構築前残条件: Endpoint Policy ARN/アクセス試験、独立監視の猶予時間・Heartbeat/Alarm構成、RDS長期停止後の詳細運用等は既存TBDとIssueで管理し、推測で確定しない。

参照: [AWS IAM OIDC条件キー](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_iam-condition-keys.html)、[GitHub OIDC](https://docs.github.com/en/actions/concepts/security/openid-connect)、[ALBターゲットヘルスチェック](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html)。

静的再検証: 2 VPC・12サブネットの包含/非重複、S3経路とNATの分離（構成図テキスト）、IAM OIDC例のJSON構文・環境/main条件、ヘルスチェック・RDS・費用の決定値、要件IDとRTMの維持を確認。Mermaid描画、実OIDC/ALB/RDS/AWS試験、最新単価再計算は未実施。正式承認・Issue Close・mainマージ・AWSリソース作成は行わない。

## BD-022 STEP 7-B 意思決定結果（2026-12-30）

責任者は3件すべてAを承認。対象 PR #82 HEAD `5536f19d099139b48d38bcafdc14594f1f1943b1`。上の意思決定候補は当時の履歴。

| ID | 決定・対応 | 残作業 |
|---|---|---|
| AWS-RV-02 | Environment 利用不可時はデプロイ保留、代替方式不採用。A4・再開条件を維持 | #77、責任者、Phase 3/5 実claim・否定テスト |
| AWS-RV-03 | Next.js GET /health、FastAPI GET /api/v1/health（DB接続確認）、HTTP 200のみ成功、60秒間隔・5秒timeout・失敗3回/復帰2回。BD-005-TBD-003、BD-019-TBD-010、NFR-TBD-006 の設定値は決定済み | #75/#77、責任者、詳細設計でDB接続・クエリのtimeout配分、Phase 5実設定・異常復帰検証 |
| AWS-RV-05/07 | BD-023で最新料金を再見積もり、その後に補助予算・縮小案を判断。通常4,500円、税込上限5,000円・予備500円維持 | 責任者、BD-023、構築前。最新試算・金額未決 |

API契約0.2.2はFastAPIの認証不要・読み取り専用ヘルスチェックを追加（200/503本文なし、no-storeは具体契約案）。既存36操作・認可を変更しない。Next.js側はAPI契約の対象外。ALBのfail-openによりアプリ側保護を維持する。ADR-008に決定追記。テスト観点 BD-012-TV-017、CD-T40/41、ML-T12 と RTMを整合。変更差分の文書単位の正式承認、実装・実環境試験は未実施。

静的再検証: OpenAPI YAML重複キーなし、37操作（既存36操作とcomponentsの内容は変更なし）、465内部参照、51 JSON Schemaメタスキーマ、権限マトリクス一致、84要件ID/RTM一致、17テーブル一覧、認証契約の回帰静的確認。新規healthの認証不要・200/503・本文なし・no-storeとALB設定、OIDC保留条件を照合した。専用OpenAPIバリデータ未導入、AWS実環境や実装テストは未実施。

## BD-022 STEP 7-C：品質・プロジェクト管理の再レビューと意思決定（2026-12-30）

対象: PR #82 HEAD `76abb1bcd1204530ac82884e070795816734fc53`。責任者は RTM、WBS、リスク登録簿、対応ブラウザの4件すべてAを承認した。設計全体の承認ではない。

| 指摘 | 決定・処置 | 残条件・管理先 |
|---|---|---|
| RV-C01 | RTM A：既存認証・API・監視・CI/CDテストIDを要件に紐付け、適用対象必須全件＋証跡で要件Pass。認証監査TV-061/063は既決MVP必須。任意ケースは区分維持 | #80/#66/#75、詳細手順・実行未確認 |
| RV-C02 | WBS A：残作業再見積もりを本文に反映、承認済み基準・旧案・現行案を分離 | #39、最新Actualと本人レビューで再基準化 |
| RV-C03 | リスク登録簿 A：既承認15件の評価値を維持し、予防・対応・次回レビューを更新（2027-01-13、トリガー時随時） | #39、責任者、再評価が必要な場合は別承認 |
| RV-C04 | 対応ブラウザ A：PC/タブレット、Chrome/Edgeを優先してMVP検証、他ブラウザの扱いを詳細設計で確定 | NFR-TBD-012、#80、責任者、実装前に対象バージョン・OS・端末を確定 |
| RV-C05 | Proposed ADR 5件の参照と既決事項を照合。Accepted 3件は維持 | #39、個別採否は本人判断 |
| RV-C06 | 計画書・品質ゲートを既決の10人、改善目標80%、重大度、同一キー条件、A2/A3に整合 | #39/#80、文書承認・実行試験は別 |
| RV-C07 | 最新版・Statusを下表へ整理。旧一覧はレビュー履歴 | #39、文書31件を個別承認、全体正式承認は別 |

STEP 7-C時点の残作業案（STEP 8-Aで採用）は [WBS 0.8](../00_project/wbs.md) STEP 7-C/8-A。変更管理9件11.4h、文書31件15.5h、ADR1.5h、最終レビュー・承認2.6h、計31.0h、予備20%6.2h、計37.2h。レビューのみ平均0.5h/文書とする提案で、最新実績未確認・正式再基準化前。BD-023の費用再見積（期待3.0h案）はPhase 2Bに分け、重複計上しない。既存期限・Actual・Projectsの値は変更しない。

静的再検証：84要件ID維持、73件のテスト参照・Not Run、11件N/A、既存認証92件（適用対象必須80件、その他12件の区分維持）・関連テストID213件の参照、37 API操作・465内部参照、51スキーマのJSON Schema 2020-12メタスキーマ、権限マトリクス、17 DB表を照合。スコアとWBSの式を確認。専用OpenAPIバリデータ、Mermaid描画、実テスト・ブラウザ実機・AWS・復元・料金再計算は未実施。

### 文書一覧（正式承認時点更新）

STEP 7-CではDraft31件が個別承認対象だった。STEP 8-Aで管理3件、STEP 8-Bで要件3件、STEP 8-CでAWS7文書を承認し、STEP 8-DでDB/API4文書を承認、STEP 8-Eで認証4文書を追加承認し、STEP 8-Fで画面3文書を追加承認し、STEP 8-Gで運用4文書を追加承認し、STEP 8-Hで品質3文書を追加承認し、対象31件中31件個別承認済み・0件Draft。既承認の3件、レビュー記録2件は別枠。以下は正式承認時点の状態。計画書1.2・WBS0.8・リスク0.7の参照はSTEP 8-A承認時点の記録であり、現行版の状態は本一覧を正とする。学習・分析・ヒアリング原本は第4節を参照し、要件の正本と混同しない。過去版の承認履歴は維持する。旧版の根拠を記した箇所は歴史的参照であり、この一覧が現行Statusの確認先となる。

| 区分 | 文書 | Version | Status |
|---|---|---|---|
| 管理 | [project-plan.md](../00_project/project-plan.md) | 1.4 | Approved（正式承認の管理記録更新・既承認維持） |
| 管理 | [wbs.md](../00_project/wbs.md) | 0.9 | Approved（STEP 9 関連改訂・既承認維持） |
| 管理 | [risk-register.md](../00_project/risk-register.md) | 0.7 | Approved（STEP 8-A） |
| 要件 | [functional-requirements.md](../01_requirements/functional-requirements.md) | 0.7 | Approved（STEP 8-B） |
| 要件 | [non-functional-requirements.md](../01_requirements/non-functional-requirements.md) | 1.0 | Approved（STEP 8-B） |
| 要件 | [scope.md](../01_requirements/scope.md) | 0.5 | Approved（STEP 8-B） |
| AWS | [aws-service-selection.md](aws-service-selection.md) | 0.6 | Approved（STEP 8-C） |
| AWS | [system-architecture.md](system-architecture.md) | 0.7 | Approved（STEP 10関連改訂・既承認維持） |
| AWS | [network-design.md](network-design.md) | 0.7 | Approved（STEP 8-E） |
| AWS | [iam-security-design.md](iam-security-design.md) | 0.11 | Approved（STEP 10関連改訂・既承認維持） |
| AWS | [compute-storage-design.md](compute-storage-design.md) | 0.8 | Approved（STEP 10関連改訂・既承認維持） |
| AWS | [aws-cost-design.md](aws-cost-design.md) | 0.6 | Approved（STEP 8-E） |
| AWS | [environment-design.md](environment-design.md) | 0.8 | Approved（STEP 10関連改訂・既承認維持） |
| DB/API | [database-design.md](database-design.md) | 1.2 | Approved（STEP 8-E） |
| DB/API | [inventory-design.md](inventory-design.md) | 1.0 | Approved（STEP 8-D） |
| DB/API | [api-design.md](api-design.md) | 1.3 | Approved（STEP 9 関連改訂・既承認維持） |
| DB/API | [openapi.yaml](openapi.yaml) | 1.2.0 | Approved（STEP 8-F） |
| 認証 | [authentication-comparison.md](authentication-comparison.md) | 1.1 | Approved（STEP 9 関連改訂・既承認維持） |
| 認証 | [authentication-authorization-design.md](authentication-authorization-design.md) | 1.4 | Approved（STEP 9 関連改訂・既承認維持） |
| 認証 | [permission-matrix.md](permission-matrix.md) | 1.4 | Approved（STEP 8-F） |
| 認証 | [authentication-test-cases.md](authentication-test-cases.md) | 1.3 | Approved（STEP 8-F） |
| 画面 | [screen-design.md](screen-design.md) | 1.1 | Approved（STEP 9 関連改訂・既承認維持） |
| 画面 | [screen-list.md](screen-list.md) | 1.0 | Approved（STEP 8-F） |
| 画面 | [screen-transition.md](screen-transition.md) | 1.0 | Approved（STEP 8-F） |
| 運用 | [backup-recovery-design.md](backup-recovery-design.md) | 1.2 | Approved（STEP 10関連改訂・既承認維持） |
| 運用 | [monitoring-logging-design.md](monitoring-logging-design.md) | 1.6 | Approved（STEP 9 関連改訂・既承認維持） |
| 運用 | [ci-cd-design.md](ci-cd-design.md) | 1.6 | Approved（STEP 9 関連改訂・既承認維持） |
| 運用 | [ci-cd-runbook.md](ci-cd-runbook.md) | 1.5 | Approved（STEP 9 関連改訂・既承認維持） |
| 品質 | [test-strategy.md](test-strategy.md) | 1.1 | Approved（STEP 9 関連改訂・既承認維持） |
| 品質 | [requirements-traceability-matrix.md](requirements-traceability-matrix.md) | 1.1 | Approved（STEP 9 関連改訂・既承認維持） |
| 品質 | [test-management-rules.md](test-management-rules.md) | 1.1 | Approved（STEP 9 関連改訂・既承認維持） |
| 承認済み維持 | [requirements-review.md](../01_requirements/requirements-review.md) | 0.4 | 承認済み |
| 承認済み維持 | [purchase-order-boundary.md](purchase-order-boundary.md) | 1.1 | Approved（STEP 9 関連改訂・既承認維持） |
| 承認済み維持 | [delivery-receipt-design.md](delivery-receipt-design.md) | 1.1 | Approved（STEP 9 関連改訂・既承認維持） |
| レビュー記録 | [basic-design-review.md](basic-design-review.md) | 0.19 | Approved（正式承認記録） |
| レビュー記録 | [design-issue-register.md](design-issue-register.md) | 0.19 | Approved（正式承認記録） |

ADR-001〜008は個別Accepted（STEP 9、005/007/008の従前承認維持）。決定の採用とADR文書の承認は分ける。既存Issueの状態・期限は維持し、mainマージ、Issue Close、AWSリソース作成は行わない。

## BD-022 STEP 8-A：管理文書の個別最終承認（2026-12-30）

対象：PR #82 HEAD `04d53fe970450fc3ef75799fc3e8751d4b4460fb`。責任者は3件すべてAを明示承認し、修正・再検証後に問題がなければ個別承認するよう指示した。

| ID | 文書 | 修正・確認 | 承認後版・判定 |
|---|---|---|---|
| S8A-01 | プロジェクト計画書 | 旧版参照、BD-001 Closed、BD-022/023 Open、Phase 2B 6.2h、通常4,500円/税込上限5,000円/予備500円、次回確認日を整合。既承認要件と改訂案を区別 | 1.2 Approved |
| S8A-02 | WBS | STEP 7-C時点の37.2hを残作業計画として採用、当初値・最新Actual未確認・BD-023別計上を維持。基本設計22件、残作業21行、予備・合計の式を再計算 | 0.8 Approved |
| S8A-03 | リスク登録簿 | 15件のスコア・優先度維持、高6/中9/低0。対策と定期確認2027-01-13・随時確認を整理 | 0.7 Approved |

個別承認対象31件のうち3件完了、28件残。テスト方針0.5の参照版のみ整合し、Draftを維持した。STEP 7-C時点の37.2hは採用済み計画値であり、STEP 8-A実施後の最新残工数ではない。全体再基準化・実績工数の記録は最新Projects確認後、責任者判断とする。BD-023の期待3.0hは別の見積案として維持。既存Issue期限・状態は変更しない。未決事項、他文書・ADRの承認状態は維持する。基本設計全体の正式承認、実装試験、AWS操作、mainマージ、Issue Closeは未実施。次はSTEP 8-B（要件3文書）。

## BD-022 STEP 8-B：要件文書の個別最終承認（2026-12-30）
対象：PR #82 HEAD `33dd7d57189cceadd3f72f682ffd8cade363f2ab`。責任者は機能要件、非機能要件、スコープ、HTTP 5xx許容条件のすべてAを承認し、修正・再検証後に問題がなければ前三件を個別承認するよう指示。
| 指摘 | 反映した内容 | 管理先 |
|---|---|---|
| S8B-01 | FR-004/005：明細別納品完了、超過全体拒否、納品済み新規入庫禁止・成功済み再送規則 | #71 |
| S8B-02 | FR-010：変化した数量区分に1レコード、Operation ID関連付け | #83 |
| S8B-03 | EX-01：再取消は業務・在庫・履歴不変 | #83 |
| S8B-04 | EX-04：同一利用者・操作・キー再送の品質条件 | #80 |
| S8B-05 | OPEN-17：認証・固定RBAC・CLIの既決事項と契約残条件 | #66 |
| S8B-06 | NFR-PER-001：10人・10分・1〜3秒必須、正常負荷で不整合0、予期しないHTTP 5xx 0件 | #80 |
| S8B-07 | 予定稼働時間の月次SLO・障害発生起算RTO | #73/#75 |
| S8B-08 | 停止前成功、5分間隔最大2回再試行・以降運用者対応 | #73/#75 |
| S8B-09 | 20時間取得予定・独立監視1時間・RPO24時間を分離 | #73/#75 |
| S8B-10 | 認証・認可監査MVP、High/Critical原則ブロック、暗号化/MFA方式の残条件を分離 | #66/#75/#77 |
| S8B-11 | Line Coverage 80%改善目標、Branch計測・分母決定済み | #80 |
| S8B-12 | 監視・CD・通常4,500円/上限5,000円/予備500円の既決条件 | #73/#75/#77/#84 |
| S8B-13 | スコープ：超過入庫の未決表記修正 | #71 |
| S8B-14 | 入庫の実在庫・販売可能在庫履歴と操作ID | #83 |
| S8B-15 | 認証・認可監査MVP・90日 | #75 |
| S8B-16 | 脆弱性検査合格基準の本文反映 | #77 |
| S8B-17 | 独立監視維持、停止中/Environment不可のCD保留・再開方針 | #75/#77 |
| S8B-18 | 要件の合格は適用対象必須テスト全合格・証跡、改善目標と影響分離 | #80 |

正式個別承認：機能要件0.7、非機能要件1.0、スコープ0.5。新規決定 NFR-TBD-007 A は正常動作の必須負荷試験で予期しないHTTP 5xx 0件、1件以上はFail/Block。意図的障害注入は別試験。5xx監視通知（後半、5件/5分）と混同しない。RTM0.6、API0.6、在庫0.5、監視1.2-draft、CI/CD1.2-draft、テスト方針0.6、テスト管理0.4は参照・判定の整合のみでDraft維持。

検証：機能20・例外5・候補2＋非機能57=84要件ID一致・重複なし、Must18/Should6/未採用・未分類3を維持、Scopeの57 NFR ID一致、既存テストID213件参照、Not Run73/N/A11、37 API操作・465内部参照・51スキーマ・権限マトリクス・17DB表を静的確認。実装・性能試験・実環境・復元・専用OpenAPIバリデータは未実施。残TBD（予定稼働時間、ブラウザ詳細、他監査範囲、移行、冗長化、返品）は維持し責任者と期日を明記。関係IssueはOpenのまま、既存期限を変更しない。基本設計全体の正式承認は別。対象31件中6件承認済み、25件Draft。次はSTEP 8-C（AWS・インフラ7文書）。

## BD-022 STEP 8-C：AWS・インフラ個別正式承認（2026-12-30）

対象 PR #82、開始HEAD `ef7424bd10ed97d587bc9f6c688417fb239af714`。責任者12項目すべてA。

| 対象 | 決定・反映内容 | 残検証 |
|---|---|---|
| S8C-01 | A：AWSサービス選定0.6：S3経路、4アカウント、監視・復旧・費用 | 責任者、構築/実装前具体化・実設定試験（費用はBD-023、公開条件は公開前） |
| S8C-02 | A：構成0.6：認証、入庫全体拒否、履歴、環境・監視図 | 責任者、構築/実装前具体化・実設定試験（費用はBD-023、公開条件は公開前） |
| S8C-03 | A：ネットワーク0.6：CIDR、Private App経路、SSM、DNS | 責任者、構築/実装前具体化・実設定試験（費用はBD-023、公開条件は公開前） |
| S8C-04 | A：IAM0.8：Role分離、IMDS、Run As、既決RBAC/認証 | 責任者、構築/実装前具体化・実設定試験（費用はBD-023、公開条件は公開前） |
| S8C-05 | A：計算0.7：k6、5xxゼロ、保護世代、既定スペック | 責任者、構築/実装前具体化・実設定試験（費用はBD-023、公開条件は公開前） |
| S8C-06 | A：コスト0.5：旧試算と最新構成の正式判定分離 | 責任者、構築/実装前具体化・実設定試験（費用はBD-023、公開条件は公開前） |
| S8C-07 | A：環境0.6：4アカウント・監視/証跡・ログ保持・実行時設定 | 責任者、構築/実装前具体化・実設定試験（費用はBD-023、公開条件は公開前） |
| S8C-08 | A：APIルート：/api/*振り分け、変換なし、相対パス・Docker内部、実行時設定 | 責任者、構築/実装前具体化・実設定試験（費用はBD-023、公開条件は公開前） |
| S8C-09 | A：DNS：Route 53 Alias、ACM DNS検証、ALB再作成後再確認 | 責任者、構築/実装前具体化・実設定試験（費用はBD-023、公開条件は公開前） |
| S8C-10 | A：IMDSv2：hop limit 2、不要主体遮断と否定試験 | 責任者、構築/実装前具体化・実設定試験（費用はBD-023、公開条件は公開前） |
| S8C-11 | A：Session Manager：Run As限定ユーザー、管理者は構築/緊急復旧のみ | 責任者、構築/実装前具体化・実設定試験（費用はBD-023、公開条件は公開前） |
| S8C-12 | A：Flow Logs/Reachability Analyzer：必要時のみ検討・費用確認、常時は改善工程 | 責任者、構築/実装前具体化・実設定試験（費用はBD-023、公開条件は公開前） |

正式個別承認7件。基本設計全体は未承認。費用管理のみ承認、BD-023で最新見積・補助予算・縮小案・構築可否を判断。残事項は具体ARN・AZ・ドメイン/登録先・料金・PostgreSQL版・MFA/Permission Setセッション時間・秘密ローテーション・SSMログ/KMS・SCP・実装詳細（責任者、既存期限を維持）。関連 #54/#73/#75/#77/#84/#39。

静的照合：84要件・57 NFR・213既存テストID、Not Run73/N/A11、API37操作・内部参照465・51スキーマ・17DB表を維持。構築・実装・実試験・料金再計算・Mermaid描画・専用OpenAPIバリデータは未実施。対象31件中13件承認済み、18件Draft。次は STEP 8-D（DB/API 4文書）。Issue状態・期限・mainは変更しない。

## BD-022 STEP 8-D 整合更新（2026-12-30）

対象PR #82、開始HEAD `b5b191e2c37917ab92f0f454e0e316b4ece18067`。責任者13項目すべてA。
| ID | 承認内容・反映 | 管理 |
|---|---|---|
| S8D-01 | DB 1.1：17表、履歴理由/数量/符号CHECK、FK、暗号化/TLS、専用番号なし、TBD整理 | #66/#83 |
| S8D-02 | 在庫1.0：記録単位、ロック、再取消と入庫拒否、数量三区分 | #71/#83 |
| S8D-03 | API 1.0：Docker内部経路、既決業務・認証・統一エラー | #66/#83 |
| S8D-04 | OpenAPI1.0.0：37操作、全応答Request ID、401、画面契約、境界 | #66/#39 |
| S8D-05 | BIGINT ID文字列、一般入力255・空白拒否・SKU不変、名称色サイズ必須、認証専用ルール | DB/API、正規化・照合順序は責任者/実装前 |
| S8D-06 | 同名仕入先許容、ID識別 | DB/API |
| S8D-07 | 販売可能在庫SQL都度算出、専用VIEWなし | DB/API |
| S8D-08 | 6操作キー必須、24h/最大3回・再取消新規キー結果のみCOMMIT | #66/#80/#83 |
| S8D-09 | 503 MAINTENANCE_MODE・新規業務更新拒否、Retry-After既知時、解除前自動再送なし | #73、切替/ドレインは実装前 |
| S8D-10 | Admin改名、全セッション失効、旧/新試行制限継承、監査、ロック順 | #66/#39、集約/境界/同期の詳細は責任者/実装前 |
| S8D-11 | 401独自Session challenge（Bearer/Basicなし） | #66 |
| S8D-12 | 入庫発注ID・現在の操作者名、ID保持、Staff管理API不可、全Request ID・no-store | #39/画面変更管理 |
| S8D-13 | 一覧page1/20/100、受注・発注明細1〜100、超過422全体拒否 | #39 |
4文書の個別承認。認証・画面・運用・RTMは参照/差分のみ更新しDraftを維持。ADRは個別承認対象外。納品設計の既承認仕様を維持。残TBDは責任者が既存期限までに詳細化：文字比較と正規化、DB型/DDL/GRANT/Migration、キー期限削除・復元照合、認証競合詳細、メンテナンス切替、APIタイムアウト・過大offset、CI契約検査、実証試験。#39/#66/#71/#73/#80/#83をOpenのまま維持、既存期限変更なし。基本設計全体未承認、次はSTEP 8-E（認証関連4文書）。

静的再検証：YAML重複キーなし、37操作・475内部参照・51 JSON Schemaメタスキーマ、311レスポンス（36件の401 challenge、認証系60件no-store）・すべてX-Request-ID、権限マトリクス、6操作キー必須、1/100/101明細と255/256文字・空白のSchema境界、84要件ID・Not Run73/N/A11、DB17表・承認版を確認。専用OpenAPI validator、Pydanticの実検証、DB実DDL/Migration・同時実行・負荷・復元・AWS・実アプリテストは未実施。BIGINT数値上限と1.0の拒否はサーバ実装試験条件として残す。

## BD-022 STEP 8-E（2026-12-30）

STEP 8-E 責任者A全16件：比較書1.0、認証設計1.2、権限マトリクス1.3、認証テスト1.2の4文書を個別承認。Pepperなし、失効7日、弱リスト、環境別Secrets Manager、鍵最大8h、匿名CSRF60/5分、InfraAdmin限定CLI、NFCログインIDと試行引継ぎ、再有効化状態維持、最後の有効Adminリセット409、ALB信頼IP、全92認証ケース必須を横断反映。BD-014-TBD-001〜006/008の設計決定は反映済み。出典/ライセンス、鍵切替手順、OS/DB強制権限、DDL/Migration、負荷・実環境試験は責任者が実装/構築/公開前に確認。#39/#66/#73/#75/#77/#80の既存状態・期限を維持。ADR-004 Proposed維持。31件中21件承認済み・10件Draft。基本設計全体未承認、mainマージ・Issue Close・AWS作成なし。

静的再検証PASS：37操作・477内部参照・51 JSON Schemaメタスキーマ・312応答（401 challenge 36、認証no-store 61、全X-Request-ID）、必須冪等性6操作、17DBテーブル、84要件（73 Not Run/11 N/A）、認証92必須IDとRTM参照、CSRF429 Retry-After、reset409、4文書承認版。専用OpenAPI validator、Mermaid描画、実装・DB・ブラウザ・負荷・AWS・復元実試験は未実施。

## BD-022 STEP 8-F（2026-12-30）

責任者A全12件：画面基本設計・画面一覧・画面遷移図各1.0個別承認。S8F-M01〜08、S8F-m01〜07を反映。Markdown正本・現行PNG3件補助（在庫検索2欄確認済、ログインラベル・履歴ID等は本文で補足、Figma URLは入手後/詳細設計時に画像更新確認）、失効Cookie削除、本人失効遷移、一覧復帰メモリ、未保存離脱確認、冪等性キー等メモリ、本人通常変更リンク、明細100・getProduct重複排除・履歴ID、主要画面必須品質ゲートを決定。API1.2/OpenAPI1.2.0・認証設計1.3・マトリクス1.4・認証テスト1.3は既承認の関連改訂。MVP範囲・DB17表・API37操作・認証92必須ID維持。実装前の責任者確認：ブラウザ版/実機/ブレークポイント、Figma URL入手後、通信数/性能、Cookie競合実証、具体E2E fixture。全体承認なし、既存Issue状態・期限維持。31件中24件承認済み・7件Draft。

| STEP 8-F ID | 責任者選択 | 反映先 |
|---|---|---|
| S8F-D01 | A | 画面基本設計書1.0 |
| S8F-D02 | A | 画面一覧1.0 |
| S8F-D03 | A | 画面遷移図1.0 |
| S8F-D04 | A | Markdown正本・PNG差分補足 |
| S8F-D05 | A | getCsrf 401 Cookie削除契約 |
| S8F-D06 | A | 本人変更・管理リセット遷移 |
| S8F-D07 | A | 一覧検索状態メモリ |
| S8F-D08 | A | 未保存離脱確認 |
| S8F-D09 | A | 冪等性メモリ/再送制限 |
| S8F-D10 | A | 本人変更導線 |
| S8F-D11 | A | 明細最大100・ID/表示名・履歴 |
| S8F-D12 | A | 主要画面必須・RTM |

静的再検証PASS（Python/PyYAML重複キー検査・jsonschemaメタスキーマ・横断照合）：37操作/RBAC・既存getCsrf以外のoperation不変、478参照、51スキーマ、312応答（401 challenge 36、認証no-store 61、全X-Request-ID）、getCsrf個別401削除Cookie/429/503、キー必須6操作、17DB表、26画面項目/25URL/3ダイアログ、正常71/異常32遷移ID、36画面API・18MVP要件/例外、84RTM（73 Not Run/11 N/A）、92認証必須IDとRTM、3画面承認版。専用OpenAPI validator・Mermaid描画・Figma Prototype・実装/実DB/実ブラウザ/性能/AWS/復元試験は未実施。PNGは正本本文の補足指示で整合、画像の再作成なし。

## BD-022 STEP 8-G（2026-12-30）

責任者A全14件。運用4文書個別Approved。G-01〜19の設計指摘を反映（Critical 0/Major 14/Minor 5）。31件中28件承認済み・3件Draft。品質3文書はSTEP 8-H対象。要件/既存テストID・MVP範囲・既存Issue状態/期限維持。基本設計全体の承認、mainマージ、Issue Close、AWS作成なし。ADR個別採否は別（006 Proposed維持）。具体的な実行主体、猶予、復元照合・GRANT、ログ/SLO保存期間・費用、検査ツール、排他、SSM、実設定は責任者が既存期限までに確定。

| 決定ID | 責任者選択 | 反映内容 |
|---|---|---|
| S8G-D01 | A | バックアップ・復旧1.0個別承認 |
| S8G-D02 | A | 監視・ログ1.5個別承認 |
| S8G-D03 | A | CI/CD設計1.4個別承認 |
| S8G-D04 | A | CI/CD Runbook1.3個別承認 |
| S8G-D05 | A | 自動定期取得・再試行・権限分離、停止前/重要変更前の運用者成功確認 |
| S8G-D06 | A | 20h+猶予+監視/通知遅延が24h未満、実測 |
| S8G-D07 | A | 構築手順からDBロール/GRANT復元、pg_dumpall補助 |
| S8G-D08 | A | 旧認証情報・権限復活防止・全セッション失効・疑義アクセス保留 |
| S8G-D09 | A | 全5xx件数維持・503原因分類 |
| S8G-D10 | A | UTC定期SLO集計とS3永続保存 |
| S8G-D11 | A | 両イメージ脆弱性検査必須・Digest照合 |
| S8G-D12 | A | 認証92件・画面・負荷・Go/No-Go該当必須 |
| S8G-D13 | A | 再開時環境/Release ID/Digest/Revision/drain/backup/SSM/排他再確認 |
| S8G-D14 | A | 安全停止・復旧再開承認・共通障害記録 |

| 指摘ID | 重要度 | 設計反映内容 | 状態 |
|---|---|---|---|
| G-01 | Major | 20h取得予定の本文整合 | 設計反映済・実試験別 |
| G-02 | Major | 自動取得・再試行/権限分離 | 設計反映済・実試験別 |
| G-03 | Major | DBロール再構築 | 設計反映済・実試験別 |
| G-04 | Major | 復元後認証状態照合 | 設計反映済・実試験別 |
| G-05 | Minor | 失効7日/503契約・TBD整合 | 設計反映済・実試験別 |
| G-06 | Major | 猶予とRPO上限前通知 | 設計反映済・実試験別 |
| G-07 | Major | 503原因分類 | 設計反映済・実試験別 |
| G-08 | Major | 定期SLO集計保存 | 設計反映済・実試験別 |
| G-09 | Minor | 既決TBD整理 | 設計反映済・実試験別 |
| G-10 | Major | MVP初回負荷必須 | 設計反映済・実試験別 |
| G-11 | Major | 認証92件と画面ゲート | 設計反映済・実試験別 |
| G-12 | Major | 両イメージ検査必須 | 設計反映済・実試験別 |
| G-13 | Major | Go/No-Go全該当条件 | 設計反映済・実試験別 |
| G-14 | Major | 中断後状態再確認 | 設計反映済・実試験別 |
| G-15 | Minor | 旧版と現行承認区別 | 設計反映済・実試験別 |
| G-16 | Major | 費用超過時安全停止 | 設計反映済・実試験別 |
| G-17 | Major | 復旧/rollback再開承認 | 設計反映済・実試験別 |
| G-18 | Minor | 共通障害記録 | 設計反映済・実試験別 |
| G-19 | Minor | 旧版と現行承認区別 | 設計反映済・実試験別 |

静的再検証：運用4文書版/Status、意思決定14・指摘19、品質3文書Draft、RTM要件ID/結果/既存テストID、OpenAPI・DB・認証・画面の前版からの不変、既存制約を照合。実Workflow/アプリ/DB/負荷/AWS/復元試験・Mermaid描画は未実施。

## BD-022 STEP 8-H（2026-12-30）

責任者A全11件。品質3文書各1.0個別Approved。H-01〜17設計反映（Critical 0/Major 12/Minor 5）。31件中31件個別承認済み・0件Draft（既承認3・レビュー記録2は別枠）。CI/CD1.5・Runbook1.4は既承認の関連改訂。84要件、214既存観点ID（BD-017番号観点別）、73 Not Run/11 N/A維持、実試験なし。MVP範囲、改善目標、Issue状態/期限維持。#38 Closed/#39 Open確認、状態操作なし。ADR個別採否は別、基本設計全体未承認、最終横断レビュー待ち。mainマージ・Issue Close・AWS作成なし。

| 決定ID | 責任者選択 | 反映内容 |
|---|---|---|
| S8H-D01 | A | テスト方針1.0個別承認 |
| S8H-D02 | A | RTM1.0個別承認 |
| S8H-D03 | A | テスト管理ルール1.0個別承認 |
| S8H-D04 | A | 既存観点IDに詳細子ID追加、既存ID保持 |
| S8H-D05 | A | 検証方針→詳細設計→必須実行→要件合格を分離 |
| S8H-D06 | A | CI適用可能な認証/画面/実DB、Staging/E2E/負荷・実環境、Build両イメージ検査 |
| S8H-D07 | A | 変更影響/候補一致に応じた再検証と証跡再利用 |
| S8H-D08 | A | Artifact14日候補、必須合格根拠はShared S3に永続保存 |
| S8H-D09 | A | Severityにかかわらず必須条件Block、期限付き脆弱性例外のみ既決維持 |
| S8H-D10 | A | ケース/要件/候補ごと集計、再実行履歴保存、分母0未計測 |
| S8H-D11 | A | Phase 2B先行検証と完成品受入・Phase 5判定を分離 |

| 指摘ID | 重要度 | 設計反映内容 | 状態 |
|---|---|---|---|
| H-01 | Minor | 現行版参照 | 設計反映済・実試験別 |
| H-02 | Major | CI適用可能認証・画面とStaging E2E | 設計反映済・実試験別 |
| H-03 | Major | 両イメージ脆弱性検査 | 設計反映済・実試験別 |
| H-04 | Major | Migration必須と後半失敗演習区別 | 設計反映済・実試験別 |
| H-05 | Major | 影響範囲・再利用条件 | 設計反映済・実試験別 |
| H-06 | Major | Phase 2Bと完成品検証分離 | 設計反映済・実試験別 |
| H-07 | Minor | RTM旧版参照更新 | 設計反映済・実試験別 |
| H-08 | Major | 詳細ケース・実施環境・必須条件 | 設計反映済・実試験別 |
| H-09 | Major | 観点割当と詳細設計完了区別 | 設計反映済・実試験別 |
| H-10 | Major | 必須/改善/後半の分母分離 | 設計反映済・実試験別 |
| H-11 | Minor | 11件N/A対象明記 | 設計反映済・実試験別 |
| H-12 | Major | 子ID採番 | 設計反映済・実試験別 |
| H-13 | Major | Fail/Not Run/Blocked/N/Aと集計 | 設計反映済・実試験別 |
| H-14 | Major | 永続証跡/期限切れ対策 | 設計反映済・実試験別 |
| H-15 | Major | Severityと必須条件によるNo-Go | 設計反映済・実試験別 |
| H-16 | Minor | 旧TBD・予算・ブラウザ整理 | 設計反映済・実試験別 |
| H-17 | Minor | Issue #38実状態・承認履歴 | 設計反映済・実試験別 |

静的再検証：品質3文書1.0、31件個別Approved、決定11件/指摘17件、84要件・既存214観点参照・実行結果不変、OpenAPI/DB/認証/画面契約不変、CI/CD関連差分を確認。実Workflow/アプリ/DB/負荷/AWS/復元試験・Mermaid描画は未実施。

## BD-022 STEP 9 最終横断レビュー（2026-12-30）

対象HEAD：`af6e2b9665373370ceec0bd343989ecac2bf7639`、PR #82。責任者10件すべてA。31/31個別承認維持、既承認3文書別枠。ADR8/8 Accepted（5件新規個別Accepted、既承認3件の日付維持）。レビュー記録/登録簿0.17はDraft、基本設計全体の正式承認は未実施。設計仕様、MVP範囲、要件・観点IDと試験結果、Issue状態・期限は維持。mainへのマージ、Issue Close、AWS作成なし。

| 決定ID | 選択 | 処置 |
|---|---|---|
| S9-D01 | A | ADR-001 Accepted：履歴・操作ID・制約・排他 |
| S9-D02 | A | ADR-002 Accepted：6操作・24h・再取消 |
| S9-D03 | A | ADR-003 Accepted：OpenAPI契約・型生成・CI |
| S9-D04 | A | ADR-004 Accepted：FastAPI/PostgreSQLセッション・RBAC |
| S9-D05 | A | ADR-006 Accepted：二系統バックアップ・復元 |
| S9-D06 | A | ADR-005/007/008 Accepted維持、現行参照更新 |
| S9-D07 | A | 変更管理9件の完了条件照合・記録、Open維持 |
| S9-D08 | A | TBDの決定/未決/実設定/実試験区分と引継ぎ |
| S9-D09 | A | WBS当初基準を維持、Actual確認後に残工数見直し |
| S9-D10 | A | 最終横断レビュー記録統合、全体正式承認は別 |

| 指摘ID | 重要度 | 処置・現時点の状態 |
|---|---|---|
| I-01 | Major | 5 ADRを個別Accepted。解消（意思決定記録） |
| I-02 | Minor | ADR一覧・現行参照・関連文書承認情報を更新。旧版は履歴に区分 |
| I-03 | Major | 9変更管理Issueの完了条件に設計根拠と残条件を対応付け。IssueはOpen、全条項の実設定/実試験は未実施 |
| I-04 | Major | 既決TBD訂正、残存TBDを工程ゲートへ引継ぎ。具体設定/実試験は未実施 |
| I-05 | Major | WBS0.9で当初値・当時の残計画・最新実績未確認を分離。Actual取得・見直しは残る |
| I-06 | Major | レビュー0.17/登録簿0.17の現行判定と未検証事項を統合。最終承認欄は未記入 |

### 変更管理 Issue 9件：受入条件と設計根拠の照合

2026-12-30、Issue本文と状態をGitHubで再取得。#39と以下9件はOpen。完了条件・期限・Issue本文・チェックボックスは更新せず、設計段階の根拠と実設定/試験の残条件を記録する。設計静的照合はIssue Closeや実環境合格とは別。

| Issue | 完了条件に対する承認済み設計の根拠 | 残条件（担当：責任者） |
|---|---|---|
| #54（BD-CHANGE-001） | network/IAM/compute：Private App経路、S3 Gateway Endpoint・ECRレイヤー、NATでECR API/CloudWatch、カスタムポリシーとログ権限分離 | AWS構築開始前：実ARN/ルート/SG/Endpoint Policy・Agent権限に対する許可/拒否確認、構成図構文/描画。構築後の疎通試験は別 |
| #66（BD-CHANGE-004） | DB17表・認証関連5表＋冪等性、Cookie/CSRF・401/403、操作者ロック、固定窓と初期Admin・権限、ADR-004 Accepted | 実装開始前DDL/権限/固定窓境界値・Migration・92件の詳細手順、CI/Staging実試験は別 |
| #71（BD-CHANGE-006） | FR-005/スコープ/DB/在庫/API/OpenAPI/画面/BD-016/017/ADR-005：許容0%、超過要求全体409、納品済新規拒否、履歴・在庫・状態不変、後半の機能追加なし、R-005とRTM | 既存期限BD-022までの設計方針照合。409業務コード（OVER_RECEIPT/INVALID_ORDER_STATE）はAPI設計・BD-017を正とし詳細契約試験で確認（OpenAPIは共通409スキーマ）。実試験別 |
| #73（BD-CHANGE-007） | NFR/backup/IAM/cost/API/RTM：RPO24h、RTO4h改善目標、RDS7日・S3、daily/protected、権限分離、保護世代、503、税込5000/4500+500、復元後照合 | 既存期限BD-022までの設計整合確認。構築前権限/保護・削除条件、BD-023費用再計算、Phase 2B/5実復元 |
| #75（BD-CHANGE-008） | NFR/Scope・AWS選定/構成/IAM・ネットワーク/監視/バックアップ/API/RTM：CPU5分平均・計画停止抑制、認証監査90日、独立Lambda/Scheduler/SNS/Parameter Store、20h予定・1h監視、ヘルスチェック、タグ・監視費用 | 既存期限BD-022までの設計整合、構築前名称/権限/猶予・費用、実監視/通知・実ALB別 |
| #77（BD-CHANGE-009） | NFR/IAM/環境/CI/CD/Runbook/DB/API/監視/バックアップ/コスト/WBS：Public、環境別OIDC、Role分離、Shared ECR/S3、停止時保留、Migration専用Role、両イメージ検査、証跡/品質ゲート | 既存期限BD-022完了までの設計照合。Phase 3/5でEnvironment利用可否・OIDC実設定/否定試験・CIゲート・費用 |
| #80（BD-CHANGE-010） | FR/NFR/計画/スコープ・品質3書・RTM：NFR-REL-003同一利用者操作キー、異なるキーは排他、10人/10分/1〜3秒・正常5xxゼロ、Coverage80%改善目標、必須全Pass＋証跡 | 既存期限BD-022完了までの設計整合。実装前子ID/詳細ケース、CI/Stage/負荷試験は別 |
| #83（BD-CHANGE-011） | DB/在庫/API/OpenAPI/FR/Scope：数量区分別・Operation ID/FK・8組合せ、再取消200/在庫履歴不変/新規キー成功記録のみCOMMIT、操作者→キー→業務→在庫product_id昇順、#66/#71/#80分担 | アプリ実装開始前DDL・制約・排他・詳細ケース確認、実DB競合/再送試験別 |
| #84（BD-CHANGE-012） | 選定/構成/IAM/環境：Organizations 4アカウント、3OU、Identity Center内蔵ディレクトリ、Permission Set、SCP段階導入、環境文書Approved | AWS先行構築開始前：実アカウント/VPC/Permission Set/MFA/SCP/構成図検証。費用はBD-023、#54/#73/#75/#77と分担維持 |

旧Issueの記録は修正前の状態を含む。設計根拠に照合した範囲で記録し、残る実設定・詳細・実試験を完了と扱わない。既存期限以前の設計照合と後続検証を区別し、期限を延長しない。

### 現行TBD・工程別引継ぎ（STEP 9 正本）

要件ID・既存TBD行・旧時点の履歴を削除しない。各設計書の個別ID、既存Issue完了条件・期限が詳細の正本。本表は主要TBDをまとめ、未決の具体値を新規に決めない。以下全件の担当はプロジェクト責任者、既存期限がより早ければそちらを優先する。

| ID / 管理先 | 状態・決定根拠 | 残作業・期限（工程ゲート） |
|---|---|---|
| BD-005-TBD-003 / NFR-TBD-006 / #75/#77 | 決定・反映済み：ALB Next GET /health:3000、API GET /api/v1/health:8000、200のみ、60s/5s/3失敗/2復帰、DB readiness | 実設定・試験待ち：Phase 2B先行構成に該当する分とPhase 5完成品 |
| BD-006-TBD-001/002、BD-009-TBD-005 / #84 | 決定・反映済み：4アカウント/3OU、Identity Center内蔵ディレクトリ | 実設定待ち：AWS先行構築前に権限・割当設計、実環境検証別 |
| BD-006-TBD-008 / BD-013-TBD-009 / #75 | 決定済み：CloudTrail初期イベント履歴、認証認可監査PostgreSQL90日 | 構築/実装前設定、追加監査範囲は NFR-TBD-009 |
| BD-006-TBD-009 / BD-009-TBD-007/009 / NFR-TBD-017 / #77 | 決定済み：Environment不可なら保留、Staging再検証・Production手動再承認 | Phase 3/5 実設定と否定試験。利用不可なら保留 |
| BD-005-TBD-001/002、BD-006-TBD-003〜007/010〜014、BD-007-TBD-003/004/007/008 / #54/#73/#84 | 方針決定部分（MFA必須、IMDSv2・Run As・aws/rds・S3 Endpoint、権限分離）と未決値を区別 | AWS利用/構築前：AZ、MFA、名称/ARN、最小権限、ログ/KMS、鍵/版、タグ、経路、ポリシー、否定確認。Local秘密管理はPhase 3。Flow Logs/Reachability Analyzerは必要時のみ費用承認 |
| BD-009-TBD-004/012 / #77 | 決定済み：Route 53/ACM DNS検証、相対APIと内部通信/実行時設定 | 構築/公開前DNS・証明書、実装前具体設定、実試験別 |
| BD-019-TBD-001〜（監視22.2）、BD-018残TBD / #73/#75 | 定期自動20h、1h独立監視、RPO24h、停止前成功、猶予＋遅延上限、保護世代/RTOは決定 | 構築前の実行主体・排他・猶予・保存/通知/監視費、構築時実測、Phase 2B/5実復元・監視 |
| NFR-TBD-001/003/005/007/008/010/011/013/015/016/018 | NFR1.0を正本：SLO予定稼働、RTO改善、監視・認証・品質、5xx0、分母・バックアップ・範囲・5分集計 | 実設定/実試験待ち、各NFR・関連設計書の期限、負荷試験前に手順、実装前に詳細 |
| SCOPE-TBD-006/007/008、BD-022-D03、BD-012-TBD-009 / #66/#71/#83 | 決定・反映済み：初期Admin CLI、超過拒否、履歴数量区分、再取消200、ADR-001 Accepted | 実装前DDL/権限/テスト詳細、CI/実DB別 |
| BD-012-TBD-002/005/006/008、BD-010未決、BD-013/014残TBD / #66/#83 | 主要契約17表・37API、認証/冪等性採用済み。ハッシュ正規化、ロック待ち、削除、型生成ツール、実装値は残 | 詳細設計/実装開始前、Phase 3ツール版、初回公開前ゲート |
| BD-014-TBD-002、BD-013-TBD-006/009 | 決定済み：失効後7日、セッションハッシュ、監査DB | 実装/公開前試験、復元後認証照合 |
| NFR-TBD-012、画面設計残TBD、品質3文書残TBD | 重点Chrome/Edge・PC/タブレット、既決画面ゲートと証跡ルール | 実装開始前に具体版/OS・実機・ブレークポイント/fixture/詳細子ケース、実ブラウザ・CI/Staging試験。Artifact14日候補、必須根拠保存の具体期間/権限/費用は構築/実装前 |
| BD-020-TBD-001〜009、BD-009-TBD-013 / #77/#80 | CI/CD採用済み、重大変更BD-021-D03決定済み、Migration中断時再確認・証跡再利用決定済み | Phase 3/5既存期限のWorkflow/Role/SSM/例外/保持/保護/復旧値、初回候補の実検証 |
| NFR-TBD-002/009/014/004 | 稼働曜日時刻未決、認証認可以外の監査範囲未決、移行採否未決、冗長化時期未決 | 順に運用開始前、一次開発後半計画時、Release1.0前、Phase 7 |
| BD-023 / #40、#73/#84 | 予算税込5000円・通常4500円・予備500円固定、最新費用未計測 | 基本設計全体承認後、構築前に最新価格・停止中残存課金・復元並行費用・証跡保管を再計算、補助予算/縮小案とPhase2B工数再配分を責任者判断 |
| 将来拡張 NFR-CICD-008、ECS/Fargate、Object Lock、Should等 | 当初範囲維持、MVPに追加しない | 既定後続工程・必要時変更要求 |

上記は主要項目の集約であり、個々のTBD全件の設定・値を確定したものではない。Phase 2B/3/5の開始前には対象環境・機能の各設計書のTBD欄を個別に再確認し、未解消の必須開始条件があれば開始を保留する。

### 工程別ゲート・現行判定

| 工程 | 判定・開始条件 |
|---|---|
| STEP 9 設計横断レビュー | Conditional Go：責任者10件Aと関連差分照合を記録。未検証・残条件を明示。基本設計全体は未承認 |
| 基本設計全体の正式承認 | 未実施。責任者が残存TBD/期限/ゲート、未検証範囲、変更管理・最新Actualの扱いを確認して別判断 |
| PR #82/Issue #39・関連Issue | PR Open/未Merge、9件Open。完了処理は別承認 |
| BD-023 (#40) | 全体正式承認後、費用・最小構成・手順・停止削除・残工数再配分を確定。AWS作成なし |
| BD-024/025 (#41/#42) | BD-023及び構築前条件、予算・権限・実行承認後。先行検証は完成品試験と別 |
| Phase 3/4 | 先行検証引継ぎ、実装前TBD、CI/契約・詳細テストケース設計 |
| Phase 5 初回リリース | 全該当必須ゲートのPassと有効証跡、実環境試験、予算・権限・手動承認。改善目標は別。未実施・証跡不足はNo-Go |

WBS0.9：当初257.9h、Phase2 46.6h＋予備9.3h、Phase2B 6.2h。STEP7-C/8-A時点残計画37.2hを保存、現在のActual/残工数/消化率は未確認。BD-023旧2.0h、期待3.0h案は別枠、開始前に責任者判断。リスク15件の評価値/予算・MVPは維持、次回定期見直し2027-01-13。

未検証：Mermaid全図の専用parser・描画、専用OpenAPI validator、GitHub Actionsワークフロー、実装・DDL/実DB・UI実機・負荷・復元・AWS・最新費用、Projectsの最新Actual。既存ID/試験結果に対する静的確認とは別。

### 正式承認記録（STEP 9時点の履歴）

| 項目 | 状態 |
|---|---|
| STEP 9 意思決定 | 責任者A 10/10、設計反映 |
| ADR個別承認 | 8/8 Accepted |
| 最終レビュー記録 | Draft / Conditional Go |
| 基本設計全体の正式承認 | 未実施 |
| 承認者・承認日 | 未記入 |

### 静的再検証結果

31文書の現行版/Approved、ADR8件Acceptedと意思決定日、10決定・6指摘・9変更管理行、RTM84要件（73 Not Run/11 N/A）・214観点ID/必須区分・結果不変、OpenAPI YAML重複キーなし・37操作/51スキーマ（JSON Schemaメタスキーマ）/312応答/478内部参照、関連Markdownの表列・コードフェンス、変更前後のMermaidブロック本文不変を静的検証した。実装・実環境・専用Mermaid parser/描画は未検証。


## BD-022 STEP 10 最終承認判定（2026-12-30・正式承認前の履歴）

対象：PR #82、修正前HEAD `1ccd5178445161bd83a63c3787b5434d5f690f4b`。責任者6件A。**基本設計全体の正式承認・承認者/承認日記入は未実施。**

| 決定 | 選択 | 反映・確認結果 |
|---|---|---|
| S10-D01 正式承認方式 | A | 再検証後、責任者が別途正式承認する。文書個別承認・PRマージと区別 |
| S10-D02 専用検証 | A | Mermaid 13.0.0 parser 86/86・Chromium SVG生成86/86、openapi-spec-validator 0.9.0合格。実装・実画面・実API試験ではない |
| S10-D03 残存TBD | A | 個別IDの状態・担当・期限・正本を下記に明記、旧工程ラベル訂正。具体値は新規決定しない |
| S10-D04 変更管理 | A | 9件の設計根拠・残条件を保持、確認済み設計項目のみチェック、PR概要を最新化。Issue期限・状態維持 |
| S10-D05 WBS・実績 | A | WBS0.9維持。257.9h当初基準・37.2h旧残計画、Actual未確認、現在残工数/消化率未算出。Phase 2B移行前または2027-01-13の早い方で確認 |
| S10-D06 工程移行 | A | 全体承認後にBD-023の計画・費用確認。BD-024/025は構築前ゲートと別途実行承認が必要 |

| 指摘 | 判定・残条件 |
|---|---|
| J-01 | 専用構文/仕様検証および全図SVG生成合格。図の視覚的品質を全図目視確認したわけではない |
| J-02 | 既決方針と実設定・試験の期限を区分、個別引継ぎ管理。残存具体値・実試験はゲート前 |
| J-03 | 9 Issueの本文チェック・根拠同期対象。実設定、未確認費用などは未完了。GitHub更新結果はPR概要とIssue本文で確認 |
| J-04 | Actual未確認を明示。実績取得、残工数再算定は移行前の責任者確認事項 |
| J-05 | PR概要を0.18・現行31個別承認/ADR8 Acceptedと未検証範囲へ更新対象。GitHub更新結果はPR概要で確認 |

### 工程移行・承認判定

設計文書の個別承認31件、別枠既承認3件、ADR8 Acceptedを維持する。最終承認判定は設計段階の合格候補（Conditional Go）。PR・Issue同期を含む再検証後の結果と残条件を責任者が確認し、別途承認するまで正式承認は未実施。承認後のBD-023は計画のみ。最新価格、税込5,000円（通常4,500円＋予備500円）、停止残存費・並行復元費、最小構成、実績工数、権限・手順を確認し、BD-024/025前に別途実行承認を得る。Phase 3/5の各必須開始条件・リリース品質ゲートは未合格のまま。RTMの84要件（73 Not Run、11 N/A）・214観点ID・結果を変更しない。GitHub Actions、実装、実API/DB、実機、負荷、AWS、バックアップ/復元、最新価格・Actualは未検証。mainへのマージ、Issue Close、AWSリソース作成は禁止。

個別残存TBD、正本、担当・工程は[設計指摘登録簿 STEP 10](design-issue-register.md)を参照。

## BD-022 基本設計全体の正式承認（2026-12-31・現行正本）

責任者はSTEP 10の検証結果と残存事項を確認し、最終意思決定Aとして「残存事項を後続工程の管理条件として引き継ぐ前提で、基本設計全体を正式承認」すると明示指示した。以下が現行の正式承認記録であり、STEP 9/10までの未承認表記は当時の履歴として維持する。

| 項目 | 記録 |
|---|---|
| 承認対象 | PR #82、検証済みHEAD `75f11312360658e5cc909b7e2f0a11b41f0607cd` の基本設計ベースライン |
| 承認者 | プロジェクト責任者（学習者本人、会話での明示承認） |
| 承認日 | 2026-12-31（JST） |
| 最終意思決定 | A |
| 基本設計全体 | Approved（残存事項を後続工程の管理条件として引継ぎ） |
| 個別承認 | 31/31 Approved、別枠既承認3件、ADR-001〜008 Acceptedを維持 |
| 検証根拠 | STEP 10：Mermaid構文86/86・SVG生成86/86、OpenAPI専用validator合格、7変更ファイルSHA一致、9変更管理Issue同期（55/58チェック） |
| 正式承認の範囲 | 基本設計の仕様・方針・記録。承認記録の改訂は仕様・要件・実行結果を変更しない |
| 未承認の範囲 | PRのmainマージ、Issue Close、AWSリソース作成・実行、実装・リリース承認 |

### 承認後の引継ぎ条件

| 対象・管理先 | 残条件・期限 |
|---|---|
| #75 / #77 | 未チェック3項目（残存TBD詳細、追加監視費、CI/CD費）を既存TBD期限・BD-023で確認。実設定・実試験は別 |
| BD-023 (#40) | 最新価格・税込上限5,000円（通常4,500円＋予備500円）、停止残存費・並行復元費、最小構成・手順を計画段階で確認 |
| WBS / Projects Actual | WBS0.9、当初257.9h・旧残計画37.2h維持。最新Actual・残工数・消化率は未確認、Phase 2B移行前または2027-01-13の早い方に確認・再算定 |
| BD-024/025 (#41/#42) | BD-023および構築前条件の充足、予算・権限の確認、別途実行承認。AWS先行検証と完成品試験は別 |
| Phase 3/4/5 | 実装前TBD・詳細ケース・CI/CD・実環境検証・リリース品質ゲート。必須試験の未実施や証跡不足はNo-Go |

設計専用検証の合格は実品質の合格ではない。Mermaid全図の目視品質、GitHub Actions、実装・DB/API・UI実機・負荷・AWS・復元、最新費用・Actualは未確認または未実施。RTM84要件（73 Not Run/11 N/A）と214観点IDを維持。変更管理の状態・期限・責任者は従前の正本およびSTEP 10引継ぎ表に従う。必須開始条件を満たさない工程は保留する。

今回の指示により正式承認記録を作成するが、PR #82はOpen・未マージ、#39および関連IssueはOpenのまま。AWSリソースは作成しない。GitHub PRレビューの承認操作・マージは行わない。

## BD-023 STEP 7 追補（0.20、2026-12-31）
この節はBD-022正式承認後の追補であり、上記のBD-022承認版一覧・対象SHA・審査履歴を改変しない。責任者STEP6 A、机上条件付き合格。[BD-023 検証手順と費用上限](aws-verification-plan.md)（1.0 Approved、2026-12-31責任者最終A）を追加。S6-F01〜04の反映と構築前ゲートを確認、実AWSはNo-Go。現行PR承認済み差分：計画1.5、WBS1.0、リスク0.8、コスト0.7、環境0.9、監視1.7、RTM1.2、テスト管理1.2、CI/CD Runbook1.6、登録簿0.20。BD-022の既承認基準を維持しBD-023差分は2026-12-31責任者最終Aで正式承認。計算15件・模擬51件・手順8件は机上のみ、既存RTM Not Run73/N/A11維持。BD-024/025は最新公式単価・全費用・権限・具体TBD・別途実行承認が必須。

## BD-024 変更管理レビュー（0.21、2026-12-31、正式承認前の履歴）
対象基準main `78ba3b06be7980b5de08e937428a9e8d851f7b0c`。責任者Aの反映、文書変更PR作成・コミット・Push・再検証の承認を記録。PR最終承認、AWS作成/変更/削除、プラン移行、mainマージ、Issue Closeは対象外。
現行差分候補：計画1.6、WBS1.1、リスク0.9、IAM0.12、環境0.10、コスト0.8、RTM1.3、AWS検証計画1.1、登録簿0.21、本レビュー0.21、BD-024管理基盤準備0.1、ADR-009提案。BD-022/023の正式承認版一覧・過去対象SHAは履歴として維持。非機能要件1.0（NFR-SEC-006）・MVP・既承認ADR8件・RTM84要件/214観点/73 Not Run/11 N/Aは保持。レビュー対象は[BD-024](aws-management-foundation-plan.md)。Actual、AWS設定、最新全東京単価、通知、課金、実試験、復元は未確認。STEP4 No-Go、STEP5未着手。

## BD-024 PR #86 最終横断レビュー・承認判定候補（2026-12-31、正式承認前の履歴）

対象HEAD `224b531d6c20fdbfb0cb52b4a513d1b17c952a7e`、[レビュー指摘](https://github.com/YuyaK0409/Inventory-Management--System/pull/86#issuecomment-8247553396)。責任者の意思決定7件全てA。指摘6件（Major 3・Minor 3）の設計差分を修正。[指摘登録簿](design-issue-register.md)に残条件を記録。

| 決定 | 選択 | 反映先・確認事項 |
|---|---|---|
| 1 実行判定 | A | 準備計画・検証手順・環境：G-M0、各段階、G-M7、G-Rpre/post、G08対象限定 |
| 2 Permission Set | A | IAM・環境・準備計画・RTM：アカウント別Set/グループ、3論理役割、初期Production未割当 |
| 3 Budgets・通知 | A | 費用・準備・環境：全体1＋補助4、実績50/80/100%、受信者確認と実通知分離 |
| 4 Cost Explorer | A | 費用・準備・環境：初回非有効化、必要時に別承認（自動設定含む）、API等対象外 |
| 5 初期資源 | A | 環境図表・IAM・準備：自動生成資産は棚卸し保持、流用/変更削除なし |
| 6 WBS・Issue・Actual | A | 計画・WBS・リスク・準備：改定案11.3h、Phase2B16.3h/Phase5 32.8h、合計267.0h、#41概要は最終承認後に同期、Actual未確認 |
| 7 ADR・承認 | A | ADR-009/一覧・レビュー・登録簿：Proposed/Draft、従前承認履歴保持、責任者の明示最終承認待ち |

### 最終承認条件

変更対象13ファイル（11文書、ADR-009、ADR管理一覧）の静的再検証及びGitHub反映確認が合格であれば、変更文書の最終承認可（責任者の別途承認待ち）とする。対象は準備・設計の差分のみであり、BD-022/023既承認の仕様・履歴は保持。最終承認時のみ変更文書をApproved、ADR-009をAcceptedへ変更し、対象SHA・承認者・日付を記録、#41概要を同期する。ADR管理ルール案そのものの採否は今回の対象外。RTM84要件・214観点、73 Not Run/11 N/Aは維持。既存Issue #39/#40は完了、#41はOpen、Actual/Projectsは未確認・変更しない。再検証の実結果はPR #86の検証記録に記載する。

AWS実行判定はNo-Go。契約変更、管理基盤、権限、受信者/実通知、最新東京全単価、実費用・監査、復元/安全停止/実環境試験は未完了。残条件は[G-M0〜G-Rpost](aws-management-foundation-plan.md)で個別確認する。mainマージ・Issue Close・AWS作成/変更/削除・契約変更・正式承認は今回行わない。

## BD-024 変更文書の正式承認（現行正本、2026-12-31 JST）

責任者（学習者本人）の明示最終意思決定Aにより、下記変更文書11件を正式承認し、ADR-009をAcceptedとする。残存条件は後続工程に引き継ぐ。PR #86の検証済みHEAD `73834987b481c25be53722e957f6e475149d945b` を承認対象とする。直前のレビュー候補・Draft/Proposed・承認待ちの記録は当時の履歴である。

| 対象 | 版 | 正式判定 |
|---|---|---|
| プロジェクト計画書 | 1.6 | Approved |
| WBS | 1.1 | Approved |
| リスク登録簿 | 0.9 | Approved |
| AWSコスト設計書 | 0.8 | Approved |
| AWS管理基盤準備・実行判定 | 0.1 | Approved |
| AWS先行検証計画 | 1.1 | Approved |
| 基本設計レビュー記録 | 0.21 | Approved |
| 設計指摘登録簿 | 0.21 | Approved |
| 環境設計書 | 0.10 | Approved |
| IAM・Security Group設計書 | 0.12 | Approved |
| 基本RTM | 1.3 | Approved |
| ADR-009 | — | Accepted |

承認日2026-12-31（JST）、承認者プロジェクト責任者、最終選択A。既承認ADR-001〜008 Accepted、BD-022/023承認履歴、業務要件・NFR・MVPを維持。ADR管理ルール案自体は対象外（一覧同期のみ）。

承認根拠：[PR #86再検証記録](https://github.com/YuyaK0409/Inventory-Management--System/pull/86#issuecomment-8247821763)。13ファイルSHA一致、F01〜F06修正、RTM84要件/214観点ID・73 Not Run/11 N/A、PERT8行・予算5件・USD候補4件・リスク15件・ゲート模擬10件の静的確認。変更Mermaid図の専用parser/描画なし、CI対象HEAD実行0。今回の承認記録・Issue同期の再検証結果はPR記録に追記する。

現行計画BD-024 11.3h（D00計画1.1h、残作業計画10.2h）、Phase2B 16.3h、Phase5 32.8h、一次開発267.0h。#41概要を新計画に同期し、旧2.2h/2.0h、当初257.9h、旧残計画37.2hを履歴保持。実績、現在残工数・消化率・Projectsは未確認/未変更。次工程移行前または2027-01-13の早い方に責任者確認。

承認範囲は設計・準備のみ。STEP4 No-Go、STEP5未着手。G-M0〜G-M7、G-Rpre/G-Rpostと個別G08を維持。契約/クレジット影響、最新東京全単価・費用、具体権限/回復、予算受信者/実通知、監査、棚卸し、バックアップ/復元・停止・実試験は残条件。mainマージ、Issue Close、AWSリソース作成/変更/削除、契約プラン変更、PRレビュー承認操作は未実施・別承認。
