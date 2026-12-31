# BD-024 AWS管理基盤準備・実行判定

- 文書ID: BD-DOC-024-PREP
- Version: 0.1
- Status: Draft（責任者のA決定反映済み、変更管理PRレビュー・最終承認待ち。AWS実行承認ではない）
- 対象: BD-024 / [Issue #41](https://github.com/YuyaK0409/Inventory-Management--System/issues/41) / 2026-12-31 JST
- 根拠: [環境](environment-design.md)、[IAM](iam-security-design.md)、[費用](aws-cost-design.md)、[BD-023](aws-verification-plan.md)、[WBS](../00_project/wbs.md)、[RTM](requirements-traceability-matrix.md)、[ADR-009案](../adr/ADR-009-centralized-member-root-access.md)

## 1. 決定・事前確認

責任者のSTEP1〜4 A、C05の管理基盤方針A・root/順序/予算/工数A、Free plan/再見積/次作業A、管理基盤詳細化と変更PR作成・コミット・Push・再検証承認を反映する。これはAWS実操作・Paid移行・mainマージ・Issue Closeへの承認ではない。

| 項目 | 確認結果 | 証跡区分 |
|---|---|---|
| アカウント・契約 | 1、2026年10月開設、Free plan、Organizations未作成 | 利用者申告 |
| root・IAM | 既存root MFA設定済み、IAMユーザー0、Identity Center未設定 | 利用者申告、独立照合なし |
| Bills・Budgets | 2026年12月表示0 USD、Budgets未設定 | 利用者申告、未反映/税は未確認 |
| Global View | EC2/EBS/RDS/NAT/EIP/S3各0、東京Default VPC 1、全リージョン表示との申告 | 対象別表示。全資産不存在の証明ではない |
| Tag Editor | 0件 | 対応外/権限/取得エラー不明 |
| AWS Free Tier | USD100、Active、使用0、残高/推定残高100 | 利用者提供画面 |
| Explore AWS予算特典 | USD20、Active、使用0、残高/推定残高20 | 利用者提供画面 |
| 両クレジット | 開始2026-10-23、期限2027-10-23、合計残120 | 利用者提供画面、適用条件個別未確認 |

Free planは開設から6か月または消尽の早い方で終了する。開設月申告から2027年4月頃と計画上の目安を置き、正確な日を確定しない。通常のPaid移行とOrganizations加入の特則を区別。Free planでOrganizationsに加入するとPaidへ移行しFree Tierクレジットの利用/獲得ができなくなる規約がある。USD120利用不能のリスクを評価し、現時点の実失効を主張しない。Free planは維持、今は組織を作らない。適用条件・請求・サポート契約・移行警告は対象操作前に確認。

## 2. 対象と順序（将来の操作案、実行未承認）

4アカウント：Management（既存候補、既存東京Default VPC保持、新規アプリ資源なし）、Shared Services / Infrastructure OU、Staging / NonProduction OU、Production / Production OU。初期Productionは空アカウントのみ。3つの固有メール受信先を本人が確保し、アドレス・アカウントID全文・認証情報を記録しない。

| ID | 将来の操作・設定候補 | 次へ進む条件 / 停止条件 |
|---|---|---|
| M00 | BillingのCurrent plan/期限、Creditsの適用条件、支払・税・Support plan、既存課金/資産・権限を参照。対象メール受信先を準備 | Paid移行とクレジット影響、AWS実行を別々に責任者承認。未承認/警告/不明な費用なら停止 |
| M01 | Organizations → Create organization（All features）、既存候補をManagement、一括請求 | 組織状態と管理アカウント一致。重複・誤招待・移行未承認は停止 |
| M02 | Billing → Budgets → 月次固定Cost budget、組織全体、実績50/80/100%メール通知。税・通貨・クレジット/返金を除外した保守的費用監視条件を確認 | 初回BudgetがCost Explorerを自動有効化する場合も明示承認。条件・通知先を確認、組織拡大後再確認。報告/Actions/有料APIなし。通知は遅延し得てハードキャップではない |
| M03 | IAM Root access managementでRoot credentials managementとPrivileged root actions、Managementで管理。OUを3件、新規メンバーを1件ずつ作成・配置 | 各作成完了、正しいOU/請求・回復経路、root認証情報なしを確認。広権限初期Roleは必要時のみ。既存Default VPC保持 |
| M04 | Identity Center 組織インスタンス（東京候補、可用性確認）、内蔵ディレクトリ、本人ユーザー、用途別グループ、Permission Set各1h、MFA必須・パスキー等優先 | 具体Policyと割当をレビュー、SSO/MFA/復旧経路、許可/拒否を確認。日常root禁止、長期キーなし。誤ったアカウントインスタンスは停止 |
| M05 | Management root MFA、メンバー資格情報なし・集中管理、回復手順、CloudTrail既存管理イベント履歴、予算・通知確認 | 回復手順や監査が不明なら停止、特権操作を必要なく実行しない。追加Trail/Lake/S3保存は別承認 |
| M06 | 既定FullAWSAccess維持、カスタム拒否SCPはBD-009-TBD-006でレビュー後Stagingから段階導入 | 未検証のRoot適用禁止。復旧経路・切戻し・許可/拒否試験を別途承認 |
| M07 | 4アカウント・OU・SSO・予算・監査・証跡の管理基盤完了判定 | 管理基盤完了とアプリ資源実行承認を分離。G04〜G08未充足ならR02以降No-Go |

Management rootはMFA必須。メンバーrootを日常作業に使わずroot認証情報なしを基本とする。必要時は集中管理による限定特権タスクを優先、認証情報回復が必要な場合は個別承認、期限・目的・MFA保護・監査記録・資格情報除去/再保護を確認する。実回復の演習は今回対象外。

## 3. 権限確認案

| 対象 | InfraAdmin | Operator | ReadOnly |
|---|---|---|---|
| Management | 組織管理時のみ | 割当なし | 組織・費用参照のみ |
| Shared Services | ECR等構築時のみ | イメージ一覧のみ | 参照 |
| Staging | 対象構築/削除時のみ | 対象起動停止・許可した運用 | 参照 |
| Production | 必要時のみ別承認 | 初期割当なし | 初期割当なし（必要時別承認） |

MFAはIdentity Center認証で必須化、各Permission Setセッション1h。役割名だけで権限差が担保されないので、最小権限Policy・対象ARN・タグ条件・依存API・アカウント別割当を対象前に確定する。Operator/ReadOnlyのIAM/Organizations変更、秘密値取得、削除、他環境アクセスは禁止。ReadOnlyの起動停止・Session Managerも拒否。Management/Sharedの条件に注意。既発行RoleセッションがSSOログアウトだけで即失効するとはみなさない。許可/拒否はポリシー照合・シミュレーションと対象限定実試験を分け、破壊操作を拒否試験として発行しない。具体権限や実試験は未決/Not Run。

## 4. 費用計画・判定

税込月額全体上限5,000円、通常4,500円未満、補助枠200/300/3500/500、予備500円。全体費用はクレジット・無料枠を前提にせず、BD-023の P=A+U+R+W+F（実績、未反映、残存、増分、安全余力）で各項目二重加算なく判定。170円/USDの税込USD基準上限29.41・通常26.47、税別（税10%仮定）上限26.73・通常24.06は端数切下げの候補。請求税/通貨/為替/コスト定義により再計算。実績50/80/100%通知、4,500円到達で追加裁量作業見合わせ、5,000円以上の見込みで新規構築・通常起動禁止、安全停止・保護は維持。

Organizations、IAM、Identity Center内蔵ディレクトリ、標準予算監視・メール通知、CloudTrail管理イベント履歴の管理機能は標準範囲の増分料金なしという前回机上照合の前提。追加Trail/Lake、外部IdP、追加ログ/KMS、Budgets Reports/Actions・Cost Explorer APIなどは別費用・別承認。管理機能の増分0はPaid移行、既存課金、税、全サービスの予算適合を保証しない。東京全単価/使用量・実課金は未検証。

## 5. 実行ゲート（STEP4 No-Go）

| Gate | 現在 | 不足・次の確認 |
|---|---|---|
| G01 | 文書/方針Pass | BD-022/023承認とBD-024方針（実試験を意味しない） |
| G02 | 未充足 | 4アカウント、権限・MFA・SSO、対象資産 |
| G03 | 未充足 | 契約、予算・通知、既存/未反映の全費用 |
| G04 | 未充足 | 最新東京単価・具体使用量と安全余力 |
| G05 | 未充足 | 対象ごとの具体TBD/最小権限/依存 |
| G06 | 未充足 | バックアップ/監視/復元・安全停止計画と実試験 |
| G07 | 未充足 | 実作業枠・担当/停止・削除条件、BD-025用保護 |
| G08 | 未承認 | Paid移行、対象限定AWS実行承認 |

G02/03未充足のためM01〜07も実行不可。R02〜10の具体操作はBD-023と#41 STEP3の条件を維持。最小構成が作成された後の起動/停止/削除・保存対象/残存課金確認、復元用世代保持、復元未証明のデータ削除禁止は別の実行検証。STEP5未着手。架空データのみ、Production構築・公開なし。

## 6. 計画・証跡

[WBS](../00_project/wbs.md)の11.3h（D00計画枠1.1h＋残作業計画枠10.2h）、Phase 2B 16.3h、Phase 5 32.8h、改定合計267.0h。当初基準257.9h、旧残計画37.2h維持。最新Actualは未確認。PRレビューを経て計画改定、Projectsと実績は別管理。

段階別証跡は実開始/終了、対象、担当、承認者、費用予測・実績、参照/試験結果、未確認、回復と中断/次回条件を記録。機密・個人情報を記録しない。ユーザー画面による確認・机上・実行結果を分離。RTM既存84要件・214観点・73 Not Run/11 N/Aを維持。

## 7. 公式資料

- [Free plan/paid plan](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier-plans.html)
- [AWS Free Tier Terms](https://aws.amazon.com/free/terms/)
- [Organizations アカウント作成](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_accounts_create.html)
- [メンバーroot集中管理](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_root-enable-root-access.html)
- [Identity Center セッション](https://docs.aws.amazon.com/singlesignon/latest/userguide/howtosessionduration.html)
- [Identity Center 認証セッション](https://docs.aws.amazon.com/singlesignon/latest/userguide/authconcept.html)
- [アカウント割当](https://docs.aws.amazon.com/singlesignon/latest/userguide/assignusers.html)
- [Budget作成・Cost Explorer](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-create.html)
- [Cost budget](https://docs.aws.amazon.com/cost-management/latest/userguide/create-cost-budget.html)

変更管理PRの承認・マージ・AWS実行はそれぞれ別。今回の文書に実行済みAWS操作はない。
