# BD-024 AWS管理基盤準備・実行判定

- 文書ID: BD-DOC-024-PREP
- Version: 0.1
- Status: Approved（BD-024変更文書、2026-12-31 JST・責任者最終意思決定A。AWS実行承認ではない）
- 対象: BD-024 / [Issue #41](https://github.com/YuyaK0409/Inventory-Management--System/issues/41) / 2026-12-31 JST
- 根拠: [環境](environment-design.md)、[IAM](iam-security-design.md)、[費用](aws-cost-design.md)、[BD-023](aws-verification-plan.md)、[WBS](../00_project/wbs.md)、[RTM](requirements-traceability-matrix.md)、[ADR-009](../adr/ADR-009-centralized-member-root-access.md)

## 1. 決定・事前確認

責任者のSTEP1〜4 A、C05の管理基盤方針A・root/順序/予算/工数A、Free plan/再見積/次作業A、管理基盤詳細化と変更PR作成・コミット・Push・再検証承認、PR #86最終横断レビューの7件Aを反映する。これはAWS実操作・Paid移行・mainマージ・Issue Closeへの承認ではない。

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

4アカウント：Management（既存候補、既存東京Default VPC保持、新規アプリ資源なし）、Shared Services / Infrastructure OU、Staging / NonProduction OU、Production / Production OU。初期Productionはアプリ資源を置かないアカウントのみ（資源ゼロという意味ではない）。既存/新規全アカウントのDefault VPC・サブネット・IGW・SG・自動作成Roleなどを参照棚卸しし、所有・リージョン・依存・費用・保持条件・確認漏れを記録。新規アプリの配置先にDefault VPCを流用しない。変更・削除は別途承認。3つの固有メール受信先を本人が確保し、アドレス・アカウントID全文・認証情報を記録しない。

| ID | 将来の操作・設定候補 | 次へ進む条件 / 停止条件 |
|---|---|---|
| M00 | BillingのCurrent plan/期限、Creditsの適用条件、支払・税・Support plan、既存課金/資産・権限・管理基盤限定増分費用を参照。対象メール受信先を準備 | G-M0：Paid移行とクレジット影響、管理基盤限定AWS実行を別々に責任者承認。未承認/警告/不明な費用なら停止。完成済み4アカウント/予算は前提としない |
| M01 | Organizations → Create organization（All features）、既存候補をManagement、一括請求 | 組織状態と管理アカウント一致。重複・誤招待・移行未承認は停止 |
| M02 | M02a：Managementで組織全体の月次固定Cost budgetを1件、実績50/80/100%メール通知。Cost Explorerを有効化しない選択を確認。M02b：M03のアカウントID確定後、全体1件を再確認し、アカウント別補助Budget4件をLinked accountで設定（§4） | M02a/b各対象を別承認、税/通貨/クレジット・返金扱い、範囲、受信者検証を確認。Cost Explorer非有効化を選べない場合は作成前に停止。後日のCE有効化は自動設定も含め別の明示承認。実通知は閾値到達時に別証跡。Reports/Actions/有料APIなし |
| M03 | IAM Root access managementでRoot credentials managementとPrivileged root actions、Managementで管理。OUを3件、新規メンバーを1件ずつ作成・配置 | 各作成完了、正しいOU/請求・回復経路、root認証情報なしを確認。広権限初期Roleは必要時のみ・日常割当なし。既存/自動生成資源を棚卸し保持し、M02bへ進む |
| M04 | Identity Center 組織インスタンス（東京候補、可用性確認）、内蔵ディレクトリ、本人ユーザー、アカウント×論理役割別グループ/Permission Set（§3）、各1h、MFA必須・パスキー等優先 | 具体Policyと割当をレビュー、SSO/MFA/復旧経路、許可/拒否を確認。日常root禁止、長期キーなし。誤ったアカウントインスタンスは停止 |
| M05 | Management root MFA、メンバー資格情報なし・集中管理、回復手順、CloudTrail既存管理イベント履歴、予算・通知確認 | 回復手順や監査が不明なら停止、特権操作を必要なく実行しない。予算5件/受信者設定の確認と実通知未実証を区別。追加Trail/Lake/S3保存は別承認 |
| M06 | 既定FullAWSAccess維持、カスタム拒否SCPはBD-009-TBD-006でレビュー後Stagingから段階導入 | 未検証のRoot適用禁止。復旧経路・切戻し・許可/拒否試験を別途承認 |
| M07 | 4アカウント・OU・SSO・予算・監査・証跡の管理基盤完了判定 | G-M7の管理基盤完了とG-Rpreのアプリ資源実行承認を分離。G-Rpre未充足ならR02以降No-Go |

Management rootはMFA必須。メンバーrootを日常作業に使わずroot認証情報なしを基本とする。必要時は集中管理による限定特権タスクを優先、認証情報回復が必要な場合は個別承認、期限・目的・MFA保護・監査記録・資格情報除去/再保護を確認する。実回復の演習は今回対象外。

## 3. 権限確認案

| 対象 | InfraAdmin | Operator | ReadOnly |
|---|---|---|---|
| Management | 組織管理時のみ | 割当なし | 組織・費用参照のみ |
| Shared Services | ECR等構築時のみ | イメージ一覧のみ | 参照 |
| Staging | 対象構築/削除時のみ | 対象起動停止・許可した運用 | 参照 |
| Production | 必要時のみ別承認 | 初期割当なし | 初期割当なし（必要時別承認） |

論理役割は3種類を維持する。F02 A：異なる権限を同一Permission Set/グループに混在させない。次表は設計名（実アカウントへの作成なし）。グループを1セット・1対象アカウントだけに割り当て、複数割当による権限の合成/別環境への展開を確認する。

| 対象 | Permission Set名（接頭辞 Inventory-） | 専用グループ名（接頭辞 InvGrp-） | 初期割当 |
|---|---|---|---|
| Management | Mgmt-InfraAdmin / Mgmt-ReadOnly | Mgmt-InfraAdmin / Mgmt-ReadOnly | 管理時のみ前者、費用/組織参照は後者。Operatorなし |
| Shared Services | Shared-InfraAdmin / Shared-Operator / Shared-ReadOnly | Shared-InfraAdmin / Shared-Operator / Shared-ReadOnly | 構築時のみAdmin、OperatorはECR一覧、ReadOnlyは許可した参照 |
| Staging | Staging-InfraAdmin / Staging-Operator / Staging-ReadOnly | Staging-InfraAdmin / Staging-Operator / Staging-ReadOnly | 構築時のみAdmin、通常は対象運用/参照 |
| Production | Prod-InfraAdmin / Prod-Operator / Prod-ReadOnly（将来候補） | Prod-InfraAdmin / Prod-Operator / Prod-ReadOnly（将来候補） | 全て初期未割当、個別承認後のみ |

MFAはIdentity Center認証で必須化、各Permission Setセッション1h。アカウント別の最小権限Policy・対象ARN・タグ条件・依存APIを対象前に精査し、許可/拒否とグループ/アカウント割当を検証する。Management既存MFA rootと初期広権限Roleはブートストラップ/復旧の必要時のみ、利用前に範囲・期限・監査を承認し、SSO確認後は日常利用から外す。Operator/ReadOnlyのIAM/Organizations変更、秘密値取得、削除、他環境アクセスは禁止。ReadOnlyの起動停止・Session Managerも拒否。Management/Sharedの条件に注意。既発行RoleセッションがSSOログアウトだけで即失効するとはみなさない。許可/拒否はポリシー照合・シミュレーションと対象限定実試験を分け、破壊操作を拒否試験として発行しない。具体権限や実試験は未決/Not Run。

## 4. 費用計画・判定

税込月額全体上限5,000円、通常4,500円未満、補助枠200/300/3500/500、予備500円。全体費用はクレジット・無料枠を前提にせず、BD-023の P=A+U+R+W+F（実績、未反映、残存、増分、安全余力）で各項目二重加算なく判定。170円/USDの税込USD基準上限29.41・通常26.47、税別（税10%仮定）上限26.73・通常24.06は端数切下げの候補。請求税/通貨/為替/コスト定義により再計算。実績50/80/100%通知、4,500円到達で追加裁量作業見合わせ、5,000円以上の見込みで新規構築・通常起動禁止、安全停止・保護は維持。

| Budget | 対象 | 税込円（月額） | 実績通知 |
|---|---|---:|---|
| Inventory-Org | 組織全体（全メンバー・Management） | 5000 | 50/80/100% |
| Inventory-Mgmt | Managementのみ | 200 | 50/80/100% |
| Inventory-Shared | Shared Servicesのみ | 300 | 50/80/100% |
| Inventory-Staging | Stagingのみ | 3500 | 50/80/100% |
| Inventory-Prod | Productionのみ | 500 | 50/80/100% |

補助枠合計4,500円＋予備500円。予備は全体枠内で別管理し追加Budgetとして費用を加算しない。Managementで管理、M02a全体1件→M03→M02bアカウント別4件（Linked accountの確定IDでフィルタ、全体枠を再確認）。全体と内訳を二重加算しない。補助枠超過/見込みは対象の追加裁量作業を保留し配分再承認、組織予備自動転用不可。固定予算、通貨・税・請求定義に応じて設定額を再計算。実績通知先の本人確認・メール検証/設定5件の証跡を先に確認し、実際の閾値到達通知は自然に発生した時点で実証。不達でも試験目的の課金なし、未実証として担当/期限を記録し手動総費用判定/安全停止を維持する。初回BudgetはCost Explorer非有効化を選択。選択不可・副作用不明なら停止。Cost Explorerが費用管理に必要な段階（G-Rpre前）に、Console UIとCost Anomaly Detection等の自動設定の範囲/費用/通知先を確認し別途明示承認（未承認ならR02以降No-Go）。API、Reports、Actionsは対象外。

Organizations、IAM、Identity Center内蔵ディレクトリ、標準予算監視・メール通知、CloudTrail管理イベント履歴の管理機能は標準範囲の増分料金なしという前回机上照合の前提。追加Trail/Lake、外部IdP、追加ログ/KMS、Budgets Reports/Actions・Cost Explorer APIなどは別費用・別承認。管理機能の増分0はPaid移行、既存課金、税、全サービスの予算適合を保証しない。東京全単価/使用量・実課金は未検証。

## 5. 段階別実行ゲート（STEP4 No-Go）

現在は机上準備・文書修正のみで、G-M0/G08未承認。G02〜G07の既存要求を緩めず、操作前と操作後の証跡を分離する。

| ゲート | 前提・判定 | 次に許す範囲 | 現在 |
|---|---|---|---|
| G-M0 | G01既承認設計/文書、M00の契約条件・支払/税・既存資産/権限/MFA・管理基盤限定費用見込み・復旧経路・Paid移行承認、G08-M1限定実行承認 | M01のみ | No-Go（文書Approved、Paid移行・実行未承認、M00残条件未充足） |
| G-M1〜G-M6 | 直前の検証を記録し、個別対象・具体権限/費用・依存・復旧/中止条件・G08-M個別承認（M02a→M03→M02b→M04→M05→M06、M06は既定SCP確認のみ。カスタムは別承認） | 次の承認済み管理基盤段階のみ | 未着手 |
| G-M7 | G02の4アカウント/OU/資産、MFA/SSO/権限・復旧、G03の契約・5予算/受信者設定・既存費用/見込み、監査証跡確認。実通知未発生は未実証として追跡し手動費用確認を継続 | 管理基盤の完了判定のみ | 未充足、G02/G03は未合格 |
| G-Rpre | G-M7完了、G02/G03再確認（必要なCE有効化を別承認・設定）、G04最新東京単価・全費用/安全余力、G05対象TBD/Policy/依存、G06バックアップ/監視/安全停止の準備・検証計画、G07担当/時間・停止/削除条件と保護、G08-R対象限定実行承認 | 承認済みR02〜R10の次の対象操作のみ、条件変化で停止 | 未充足、R02以降No-Go |
| G-Rpost | 各対象の構築後、G05〜G07の実設定/許可拒否/監視/バックアップ/安全停止・実測・証跡を確認。失敗/未確認のまま利用・公開・次段階・破壊操作に進まない | 対象別の利用/次段階/完了判断（別承認） | Not Run |

G02/G03完成証跡はG-M7で判定するため、M01開始前に管理基盤完成を要求しない。G06等の構築後試験合格を構築前に要求せず、実行前に試験計画/安全条件を確認し、構築後の通過条件にする。G08はPaid移行承認とAWS操作承認を区別し、対象・期限・操作範囲を記録する。包括承認なし。段階ごとに承認未了、不明な費用、権限不足、回復不能、閾値/時間超過なら停止。R02〜10の具体操作はBD-023と#41 STEP3に従う。データ削除は個別承認・復元実証・保護世代保持が前提、BD-025との順序が衝突する場合は停止保持して再判断。STEP4 No-Go、STEP5未着手、架空データのみ、Productionアプリ構築・公開なし。

## 6. 計画・証跡

[WBS](../00_project/wbs.md)の11.3h（D00計画枠1.1h＋残作業計画枠10.2h）、Phase 2B 16.3h、Phase 5 32.8h、改定合計267.0h。当初基準257.9h、旧残計画37.2h維持。最新Actualは未確認。責任者最終Aで11.3hを正式採用し、Issue #41概要へ同期（結果はPR記録参照）、2.2h/2.0hを履歴化。最新Actual・正式再基準化・Projects値は別管理（担当：責任者、2027-01-13または次の工程移行前の早い方）。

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
- [Budgetメール受信者確認](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-email-recipients.html)
- [Cost Explorer有効化](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-enable.html)
- [Permission SetのIAM Policy](https://docs.aws.amazon.com/singlesignon/latest/userguide/howtocmp.html)
- [Default VPC](https://docs.aws.amazon.com/vpc/latest/userguide/default-vpc.html)

変更管理PRの承認・マージ・AWS実行はそれぞれ別。今回の文書に実行済みAWS操作はない。

BD-024 最終A（2026-12-31 JST、責任者）：Version 0.1 の変更差分を正式承認。対象HEAD `73834987b481c25be53722e957f6e475149d945b`、PR #86、[正式承認記録](basic-design-review.md)。既承認履歴を保持し、残条件を後続ゲートへ引継ぐ。AWS実行・契約変更・mainマージ・Issue Closeは別。
