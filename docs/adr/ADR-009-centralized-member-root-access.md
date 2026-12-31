# ADR-009: Organizationsメンバーrootの集中管理

- ID: ADR-009
- Status: Accepted（2026-12-31 JST・責任者最終意思決定A）
- 正式承認者: プロジェクト責任者（学習者本人）
- 承認対象HEAD: `73834987b481c25be53722e957f6e475149d945b`
- 作成日・方針決定日: 2026-12-31
- 関連: BD-024 / [PR #86](https://github.com/YuyaK0409/Inventory-Management--System/pull/86) / [Issue #41](https://github.com/YuyaK0409/Inventory-Management--System/issues/41)、NFR-SEC-006、BD-006-TBD-004

## 背景・評価基準

既承認の4アカウント設計は全root MFAを前提とした。メンバーrootの長期認証情報を保持しない集中管理が利用可能なため、管理者MFA必須、最小権限、回復可能性、運用負荷と監査を満たす方式へ変更管理する。

## 選択肢と採用方針

- A（責任者承認）：Management root MFAを必須・日常利用禁止、メンバーrootは認証情報なし・集中管理。例外の特権操作は個別承認、時限・監査・再保護、回復で認証情報が必要ならMFA保護。
- B（不採用）：従来の全4rootに個別認証情報/MFAを持たせる方式を再検討。長期資格情報と復旧経路の維持負担が増えるためAを採用。

Aは長期root資格情報を減らすが、Management保護と集中管理の回復経路が重要になる。MFA要件自体を緩和しない。

## 影響・リスク・見直し

[環境設計](../02_basic_design/environment-design.md) 0.10、[IAM設計](../02_basic_design/iam-security-design.md) 0.12、[RTM](../02_basic_design/requirements-traceability-matrix.md) 1.3、[BD-024準備計画](../02_basic_design/aws-management-foundation-plan.md) 0.1（変更文書正式承認済み）。NFR-SEC-006は不変、既存RTM試験未実施。Management root MFA・メンバー認証情報なし・回復/監査を確認するまで実環境合格としない。集中管理・契約・権限変更は別承認。AWS仕様変更、回復経路不備、監査/権限試験失敗時は責任者が再評価する。

根拠: [AWS root集中管理](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_root-enable-root-access.html)。

| 日付 | 内容 |
|---|---|
| 2026-12-31 | 方針Aを記録、ADR文書レビュー候補として作成 |
| 2026-12-31 | PR #86 最終横断レビュー決定7 A：Proposed維持、関連設計差分Draft、既承認ADRは変更しない |
| 2026-12-31 | 責任者最終A、ADR-009 Accepted。実操作・契約変更は別承認 |

G-M0〜G-M7の段階承認とG-Rpre/postを区別する。アカウント別Permission Setと専用グループ、初期Production未割当、既存・自動生成資産の保持は関連設計の管理条件。MFA・回復経路・監査の実証は未実施。責任者の変更文書最終AによりAcceptedとした。詳細は[正式承認記録](../02_basic_design/basic-design-review.md)（AWS実行・契約変更とは別）。
