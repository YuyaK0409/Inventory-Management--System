# ADR-003: OpenAPI契約・型定義生成・CI品質ゲート

## 1. ADR ID・タイトル

- ID: ADR-003
- タイトル: OpenAPI契約・型定義生成・CI品質ゲート

## 2. ステータス

Accepted

2026-12-30、責任者が BD-022 STEP 9 の A を選択し、現行の承認済み設計との静的照合に基づき本 ADR を個別承認した。以前の Proposed は履歴。基本設計全体の正式承認、実装・実試験とは別。

## 3. 作成日

2026-12-25

## 4. 意思決定日

2026-12-30（ADR 個別Accepted日。従前の方式選択日・文書承認日とは別）

## 5. 関連タスク・Issue

- BD-012 / [#29](https://github.com/YuyaK0409/Inventory-Management--System/issues/29)（CLOSED。設計書 1.0 承認とは別）
- Pull Request: BD-012 設計書（[#62](https://github.com/YuyaK0409/Inventory-Management--System/pull/62)）。本 ADR 追記（[#63](https://github.com/YuyaK0409/Inventory-Management--System/pull/63)）
- 関連要件: FR-018〜020、NFR-SEC-004、NFR-REL-001〜003、BD-012-D12〜14

## 6. 背景・課題

Next.jsとFastAPIで入出力型がずれること、実装変更で既存クライアント互換性が壊れることを防ぎたい。

## 7. 意思決定の評価基準

- 型と契約の追跡性、テストの独立性。
- AWS停止中もCIを実行できる。
- 承認済み仕様に沿った開発と変更管理。

## 8. 検討した選択肢

STEP 8で比較: Design FirstとCode Firstの併用、Design Firstのみ、Code Firstのみ。型の自動生成または手動作成。CIは単体・結合・契約・互換性、単体・結合のみ、Swagger手動中心。

## 9. 採用した方針

- BD-012-D12〜14：Design First と Code First の併用、OpenAPI から TypeScript 型生成、CI の単体・結合・契約・互換性検査。生成物で承認された設計を無断上書きしない。
- OpenAPI 3.1.0、契約版1.2.0、37操作を現行正本とする。ID文字列、明細上限100、X-Request-ID、認証 Session challenge、Cookie/CSRF/no-store、getCsrf の失効 Cookie 処理を既存契約どおり維持する。
- 実装 OpenAPI を設計契約と比較し、検証済み契約から型生成、破壊的差分は変更管理。AWS停止中も CI を実行する。生成パス・ツール版・具体ブランチ保護・公開設定は Phase 3、責任者、BD-012-TBD-008。実装・CI 試験は未実施。

## 10. 採用理由

仕様レビューとコードからの型生成を両立させ、仕様・型・動作の差をCIで検出できる。

## 11. 不採用案とその理由

Design Firstのみでは実装とのずれを別途検証する必要があり、Code Firstのみでは事前レビューが弱くなる。手動型管理・手動テストのみは差分確認の負担が大きい。

## 12. メリット

API変更に対する影響を早く発見し、同一仕様から型を生成できる。AWSを常時稼働しなくてもCIを実行できる。

## 13. デメリット・トレードオフ

契約と生成仕様の比較やツールの固定が必要。型だけでは実行時の業務ルールや安全性は保証できない。

## 14. リスクと対策

- 認証仕様はBD-013/014で追加し、未確定で公開しない。
- 本番Swagger UI・OpenAPI公開は原則無効。Stagingもアクセスを制限する。
- 初回の比較ベースライン、破壊的変更時の承認ルールを明記し、CIの失敗を隠蔽しない。

## 15. 関連設計書

| 文書 | STEP 9 現行版・状態 |
|---|---|
| [API設計](../02_basic_design/api-design.md) | 1.3 Approved |
| [OpenAPI契約案](../02_basic_design/openapi.yaml) | 1.2.0 Approved |
| [システム構成](../02_basic_design/system-architecture.md) | 0.6 Approved |

### 過去の参照版・関連性（当初の記録、最新の状態ではない）

- [API設計](../02_basic_design/api-design.md) 0.1 Draft
- [OpenAPI契約案](../02_basic_design/openapi.yaml)
- [システム構成](../02_basic_design/system-architecture.md) 0.3 承認済み


## 16. 後続タスクへの影響

BD-013/014の認証、BD-020のCI/CD、BD-021テスト設計、Phase 3のツール導入。アプリやCIワークフローの実装は今回の範囲外。

## 17. 将来の見直し条件

クライアント追加、APIの破壊的変更、FastAPI/Pydantic/OpenAPIバージョン更新時に再評価する。

## 18. 変更履歴

| 日付 | 内容 |
|---|---|
| 2026-12-25 | 初版、Proposed |
| 2026-12-25 | 関連 PR #62 を追記した。STEP 8 方針と Draft 詳細を分けた。Status は Proposed のまま |

## BD-022 STEP 7-C 現行文書との照合（2026-12-30）

API0.5・OpenAPI0.2.2・CI/CD1.1-draft・テスト方針0.4・RTM0.5が現行差分。型生成・契約比較方針を参照し、ツール版と実装はPhase 3で確認。契約文書とADRの個別承認は未実施。

既存Status Proposed、未記入承認日を維持する。今回の記録は文書の正式承認・ADR Acceptedを意味しない。

## BD-022 STEP 8-D 整合更新（2026-12-30）

API1.0とOpenAPI1.0.0が個別Approved。37操作維持、ID文字列、明細100、X-Request-ID、Session challenge、表示名と入庫発注ID。契約と生成物・互換性検査は実装前/CI。ADRはProposed維持。

## BD-022 STEP 9（2026-12-30）

OpenAPI1.2.0の37操作、CI型生成・契約差分・互換性検査、実装前ツール版を整理。#77/#80。 現行の仕様と版は[レビュー記録](../02_basic_design/basic-design-review.md)・[RTM](../02_basic_design/requirements-traceability-matrix.md)を参照。既存の比較・旧版/Proposed/起票前の記録は履歴。担当・期限は設計指摘登録簿と各承認済み設計のTBDを維持する。実装、実試験、全体正式承認は未実施。
