# 環境設計書

- 文書ID: BD-DOC-009
- 文書名: 環境設計書
- Version: 0.11
- Status: Approved（Phase 3差分、2026-12-31 JST・責任者STEP 6全7件A、静的再検証済み。従前承認と履歴を維持。AWS実行/マージ/工程移行承認ではない）
- タスクID: BD-009
- 関連Issue: BD-009（[#26](https://github.com/YuyaK0409/Inventory-Management--System/issues/26)）
- 根拠: [計画書](../00_project/project-plan.md) 1.2、[WBS](../00_project/wbs.md) 0.8、[リスク](../00_project/risk-register.md) 0.7、[機能要件](../01_requirements/functional-requirements.md) 0.7、[非機能要件](../01_requirements/non-functional-requirements.md) 1.0、[スコープ](../01_requirements/scope.md) 0.5（Approved）。関連設計の現行版は[基本設計レビュー記録](basic-design-review.md)の最新版一覧を正とする。
- 作成日: 2026-12-20

本書は BD-009 の環境設計案である。WBS の完了条件は、同時に常時起動しないことが書いてあることである。正式決定はプロジェクト責任者が行う。AWSリソースの作成、Terraform、アプリケーション、Docker、GitHub Actions の実装は対象外である。バックアップの詳細手順は BD-018、監視の詳細は BD-019、パイプラインの実装詳細は BD-020 で扱う。実際のアカウント ID、秘密情報、認証情報は記載しない。

文中の区分は次のとおりとする。

- 確定事項: 責任者が示した方針、または承認済み要件・計画・選定・構成
- 実装時の検討事項: 構築時または後続設計で具体化する事項。独断では確定しない
- 将来対応事項: 一次開発では実施せず、後から検討する事項
- 公式制約: 公式資料で確認した AWS または GitHub の動作。本書の承認事項とは分けて書く
- 要追加確認: 単価、使用量、契約プランが未確定で、0円または利用可能と断定しない項目

既存の BD-003〜BD-008、計画書、要件、WBS、リスク登録簿の本文は、今回更新していない。

## 1. 文書管理情報・変更履歴

| 項目 | 内容 |
|---|---|
| 目的 | Local、Staging、Production の分け方を書き、同時に常時起動しないことを残す |
| 対象範囲 | 一次開発の学習環境。Staging と Production は学習用の疑似環境 |
| 対象外 | AWSリソースの作成、請求の確定、バックアップ手順の確定、監視閾値の正式決定、パイプライン実装 |
| 後続 | BD-018 バックアップ、BD-019 監視、BD-020 CI/CD、BD-023 検証手順と費用上限 |
| 承認 | 本書は Draft である。既存文書の本文は更新していない |

| Version | 日付 | 変更内容 |
|---|---|---|
| 0.1 | 2026-12-20 | BD-009 の初版 Draft。4アカウント、OU、Identity Center、SCP の段階導入、OIDC と Digest 制御、CI/CD、保留再開、費用、未決事項を記録した |

## 2. 設計目的

環境を分けて、データ、秘密情報、権限、費用を混ぜない。学習時だけ AWS を動かし、Staging と Production を同時に常時起動しない。

WBS の完了条件に加え、次を読めるようにする。

- Development はローカル、Staging と Production は AWS であること
- Organizations による 4アカウント構成であること
- ECR は共有し、検証済み Digest を配ること
- Staging から Production の DB と秘密情報へ届かないこと
- 停止中の CD は保留し、無断で起動しないこと
- 月額予算は Organizations 全体で税込 5,000円以内であり、根拠なく予算内と断定しないこと

## 3. 前提条件・制約事項

### 3.1 確定事項

- 最初から AWS Organizations によるマルチアカウント構成を採用する。
- アカウントは Management、Shared Services、Staging、Production の 4つとする。
- OU は Infrastructure、NonProduction、Production を採用する。
- Management Account にアプリケーションなどのワークロードを配置しない。
- Development はローカル、Staging と Production は AWS とする。
- VPC、EC2、RDS、ALB、Security Group、IAM Role、Secrets、S3 バケット、CloudWatch ロググループは環境ごとに分離する。
- Amazon ECR は環境間で共有する。
- AWS 環境は必要な場合のみ構築・稼働する。
- ローカルでは Git 管理外の `.env` を使い、AWS では環境別の Secrets Manager を使う。
- CI は自動実行、Staging は自動デプロイ、Production は開発者による手動判断後のデプロイとする。
- AWS 環境が停止中の場合、デプロイは保留する。
- Staging では架空のテストデータを使い、Production のデータと分離する。
- Build Once, Deploy Many を採用し、同一の Docker イメージ Digest を使う。
- Staging で検証していないイメージを Production へデプロイしない。
- ロールバックは以前の正常なイメージを使い、DB の復旧は別途設計する。
- 開発者の AWS アクセス管理には IAM Identity Center と Permission Set を使う。
- SCP は Staging で検証しながら段階的に導入する。
- 構築順序は Management、Shared Services、Staging、Production とする。
- デプロイ制御は OIDC と、検証済み Docker イメージの Digest で行う。
- 将来的に正式なデプロイ承認機能を追加する。
- AWS 全体の月額予算は税込 5,000円以内とし、500円を予備費とする。通常の計画上限は 4,500円とする。
- 範囲の正本はスコープ 0.4 である。MVP の機能範囲は拡大しない。
- リージョンは東京である。
- 初期構成は単一サーバーである。
- Production は学習用の疑似本番であり、実在顧客の可用性は保証しない。NFR-OPS-009
- 実際の顧客データは使わない。
- 初回構築は手動で行い、その後に IaC 化する。NFR-CICD-008

### 3.2 公式制約

- AWS Organizations と一括請求に追加料金はない。管理アカウントが組織内の利用料を支払う。
- IAM Identity Center に追加料金はない。Permission Set は組織インスタンスで使える。
- SCP は all features を有効にした組織でのみ使える。SCP は権限を付与せず、上限を定める。
- SCP は管理アカウントのユーザーと Role には効かない。メンバーアカウントの Root には効く。
- 管理アカウントへワークロードを置かないことが、AWS の推奨である。
- ECR のクロスアカウント操作では、呼び出し側の IAM と、リポジトリ側の Repository Policy の両方が関係する。
- `ecr:GetAuthorizationToken` は、リポジトリ単位の Resource 指定をサポートしない。
- GitHub Actions の OIDC では、Trust Policy で `sub` または `job_workflow_ref` を評価する。
- 本リポジトリは Public である。所有者は個人アカウントである。契約プランは確認できなかった。
- Private リポジトリで Environment を使うには、個人なら GitHub Pro 以上が必要である。
- Required reviewers は、Free / Pro / Team では Public リポジトリ向けである。Private で使うには Enterprise が必要である。
- `workflow_dispatch` は手動実行であり、承認ゲートではない。
- RDS は連続 7日まで停止できる。7日を過ぎると自動で再起動する。
- Budgets の通知は課金停止を保証しない。
- Cost Explorer の当月データは約 24時間後に見え、少なくとも 24時間ごとに更新される。さらに遅れる場合がある。
- 請求書は OU 構造を反映しない。費用の内訳は、アカウントとコスト配分タグで見る。

### 3.3 既存文書との扱い（旧版作成時点の履歴。現行状態は最新版一覧）

| 文書 | 現行の記述 | 本書での扱い |
|---|---|---|
| 計画書 1.1 | 月額 5,000円以内。税込とは書いていない | 確定事項として税込 5,000円を使う。計画書は更新しない |
| 非機能要件 0.5 | NFR-CICD-007 は論理分離。予算は 5,000円以内。ログ 30日は暫定 | 物理分離は論理分離を満たす強化とする。要件本文は更新しない |
| BD-003 0.3 | 環境ごとの ALB / NAT / RDS は BD-003-TBD-006 | 各 AWS 環境に置く。選定書は更新しない |
| BD-004 0.3 | 分け方は BD-004-TBD-009 | 4アカウントで分ける。構成設計書は更新しない |
| BD-005 0.2 Draft | 1 VPC。CIDR は `10.10.0.0/16`。S3 は NAT 経由 | 環境別 VPC の案を書く。本文は更新しない |
| BD-006 0.3 Draft | Role は論理分離。マルチアカウントは一次の必須にしない | 今回の確定事項を優先する。本文は更新しない |
| BD-007 0.3 Draft | 物理分離は BD-009 | 環境別保存と共有 ECR を書く。本文は更新しない |
| BD-008 0.1 Draft | 参考値は 1環境。Issue #25 は CLOSED | 2環境と Shared Services の費用影響を書く。本文は更新しない |
| BD-CHANGE-001 | Issue [#54](https://github.com/YuyaK0409/Inventory-Management--System/issues/54) は OPEN | 経路更新は別作業。NAT 処理量の減少は先に差し引かない |

## 4. 環境一覧・役割

| 環境 | 置き場 | 役割 | データ | 稼働 |
|---|---|---|---|---|
| Development | ローカル | 実装と単体確認 | 架空データ。Git 管理外の `.env` | 学習者の端末 |
| Staging | Staging Account | 結合、E2E、性能測定、復元試験 | 架空のテストデータ | 必要なときだけ |
| Production | Production Account | 学習用の疑似本番 | Staging と分離したデータ | 必要なときだけ |

確定事項:

- Staging と Production のデータと秘密情報を混ぜない。
- Staging から Production の DB と秘密情報へアクセスしない。
- 性能測定の環境は、起動中の Staging とする。

実装時の検討事項:

- 通常の学習では、Staging と Production を同時に起動しない。
- 環境間連携・リリース・復旧検証など必要な場合のみ同時起動し、事前費用確認と責任者承認を行う。BD-009-TBD-010 解消済み

## 5. AWSアカウント設計

確定事項: 4アカウント構成を採用する。

| アカウント | 役割 | 置くもの | 置かないもの |
|---|---|---|---|
| Management | Organizations、一括請求、全体予算、SCP、Identity Center | 組織管理に必要な設定、既存・自動生成資産は棚卸し保持 | アプリ用VPC・EC2・RDS・ALB・ECR・業務データの新規配置 |
| Shared Services | 共有リソース | ECR、登録用 Role、必要なら共有の監査保管 | Staging / Production の DB、Secrets、業務データ |
| Staging | 検証環境 | Staging の VPC、EC2、RDS、ALB、Secrets、S3、ログ | Production の資源 |
| Production | 疑似本番 | 初期はアプリ資源なし、Default VPC等は棚卸し保持。将来別承認でProduction用VPC、EC2、RDS、ALB、Secrets、S3、ログ | Staging の資源 |

採用理由:

- 管理アカウントへワークロードを置かない
- ECR を環境アカウントから独立させる
- Staging から Production へ届かない境界をアカウントで作る
- SCP をメンバーアカウントへ適用できる

アカウント名とメールアドレスは構築時に決める。本書に実アカウント ID は書かない。

3アカウント案は比較対象として残すが、採用しない。Management に ECR を置く案、および ECR を Staging に置く案は採らない。

## 6. Organizations・OU構成

確定事項:

- Organizations を使う。
- OU は Infrastructure、NonProduction、Production とする。

実装時の検討事項:

- Organizations は all features を有効にする。SCP を使うためである。
- Management Account は Root 直下に置く。OU には入れない。
- Shared Services Account は Infrastructure OU に置く。
- Staging Account は NonProduction OU に置く。
- Production Account は Production OU に置く。

```mermaid
flowchart TB
  root["Organizations Root"]
  mgmt["Management Account<br/>請求 / SCP / Identity Center"]
  infra["OU Infrastructure"]
  shared["Shared Services Account<br/>ECR"]
  nonprod["OU NonProduction"]
  stg["Staging Account"]
  prodOu["OU Production"]
  prod["Production Account"]
  root --> mgmt
  root --> infra
  root --> nonprod
  root --> prodOu
  infra --> shared
  nonprod --> stg
  prodOu --> prod
```

Management を OU に入れないのは、管理アカウントへ SCP が効かないことと、組織管理の置き場を分けるためである。

## 7. IAM Identity Centerによるアクセス管理方針

確定事項:

- 開発者の AWS アクセス管理には IAM Identity Center と Permission Set を使う。
- 構築、運用、参照の権限を分離する。BD-006 の方針を維持する。
- 長期の IAM ユーザーアクセスキーを日常操作に使わない。

論理役割はBD-006の3種類を維持し、F02 Aに従い実際のPermission Set・グループを権限の異なるアカウント別に分離する。具体設計名は下表の短縮名に接頭辞 Inventory- を付け、 [BD-024準備計画 §3](aws-management-foundation-plan.md) の専用グループ名に従う。

| Permission Set | 用途 |
|---|---|
| InfraAdmin（論理役割） | 構築、削除、IAM 変更など、権限を強くする作業 |
| Operator（論理役割） | 起動、停止、Session Manager、ログ確認などの通常運用 |
| ReadOnly（論理役割） | 参照 |

アカウント別割り当ての案:

| アカウント | InfraAdmin | Operator | ReadOnly |
|---|---|---|---|
| Management | Mgmt-InfraAdmin（組織管理時のみ） | 割当なし | Mgmt-ReadOnly（組織・費用のみ） |
| Shared Services | Shared-InfraAdmin（構築時のみ） | Shared-Operator（ECR一覧のみ） | Shared-ReadOnly（許可参照） |
| Staging | Staging-InfraAdmin（構築・削除時のみ） | Staging-Operator（対象運用） | Staging-ReadOnly（参照） |
| Production | Prod-InfraAdmin（将来候補、初期未割当） | Prod-Operator（将来候補、初期未割当） | Prod-ReadOnly（将来候補、初期未割当） |

実装時の検討事項:

- Identity Center は Management Account で組織インスタンスとして有効にする。
- 日常作業は Operator または ReadOnly を使う。
- InfraAdmin は、構築、削除、権限変更が必要なときに限る。
- Staging 用の割り当てでは、Production アカウントへ入れない。
- ID ソースは Identity Center 内蔵ディレクトリとする。BD-006-TBD-002、BD-009-TBD-005 は BD-009 最終意思決定で解消済み。
- Permission Setのセッションは各1時間、Identity Center認証時MFA必須。パスキー等を優先し、具体的な登録方式・復旧と実設定・試験はBD-006-TBD-003/004で追跡する。

```mermaid
flowchart LR
  user["開発者"]
  idc["IAM Identity Center<br/>Management Account"]
  mg["Mgmt-InfraAdmin / Mgmt-ReadOnly"]
  sh["Shared-InfraAdmin / Shared-Operator / Shared-ReadOnly"]
  st["Staging-InfraAdmin / Staging-Operator / Staging-ReadOnly"]
  mgmt["Management"]
  shared["Shared Services"]
  stg["Staging"]
  prod["Production<br/>初期割当なし"]
  user --> idc
  idc --> mg --> mgmt
  idc --> sh --> shared
  idc --> st --> stg
  idc -. 将来別承認 .-> prod
```

公式制約: アカウントインスタンスは Permission Set と、AWS アカウントへのサインインを提供しない。MFA は Identity Center の認証設定で行い、Permission Set 単位では強制できない。

## 8. Rootユーザーの保護・MFA

確定事項:

- AWS を使い始める前に、管理者の MFA を有効にする。NFR-SEC-006
- Root ユーザーは日常作業に使わない。
- Management の Root ユーザーは MFA 必須。メンバーは root 認証情報を持たず、集中管理を基本とする（BD-024 A）。

実装時の検討事項:

- メンバーrootの認証情報は復旧しないことを基本とし、Managementで集中管理（root credentials management・privileged root actions）。例外時のみ別承認・時限付き特権タスク、認証情報の回復が不可避ならMFA保護・監査・再保護を行う。設定と回復経路は未検証。
- Root の認証情報は、学習者本人が管理する。設計書、Git、チャットに書かない。
- メンバーアカウントの Root 操作は、SCP でも制限できる。
- Management の Root は SCP の対象外なので、利用自体を避ける。

## 9. SCPの適用対象・制約方針

確定事項:

- SCP は Staging で検証しながら段階的に導入する。

公式制約: SCP はメンバーアカウントにだけ効く。Management には効かない。SCP は許可を足さない。実効権限は、SCP と IAM Policy の両方で許可された範囲である。

責任分担:

| 制御 | 責任 |
|---|---|
| SCP | 組織としてやってはいけない操作の上限。許可は与えない |
| IAM Policy / Permission Set | 実際に許可する操作。最小権限 |
| Repository Policy | ECR リポジトリ側のクロスアカウント許可 |

段階導入の案:

1. Staging にだけ、影響の小さい拒否を付ける。
2. Staging で、必要な構築・起動・デプロイが止まらないことを確認する。
3. 問題がなければ Shared Services と Production へ広げる。
4. Root へ付ける場合は、その前にメンバーアカウントで影響を確認する。

実装時の検討事項。具体条文は BD-009-TBD-006 とする。

- メンバーアカウントが組織から離脱すること、アカウントを閉じることを拒否する
- CloudTrail の停止を拒否する
- 東京以外のリージョンでの資源作成を制限する。グローバルサービスは例外を検討する
- RDS の Publicly Accessible 化を拒否する
- IAM ユーザーの長期アクセスキー作成を制限する案を検討する

初期は拒否リストを小さくする。学習で必要な操作まで止めない。Root へ未検証の SCP を付けない。

検証方法:

- 付けた直後に、対象アカウントで許可すべき操作が成功することを確認する
- 拒否すべき操作が失敗することを確認する
- 失敗した場合は、その SCP を外すか緩めてから原因を見る

## 10. 環境別リソース構成

確定事項:

- Staging と Production で、VPC、EC2、RDS、ALB、Security Group、IAM Role、Secrets、S3、CloudWatch ロググループを分ける。
- ECR は共有する。
- 各 AWS 環境の初期構成は、BD-004 の単一サーバーを踏襲する。
- 各 AWS 環境に ALB、NAT Gateway、RDS を置く。BD-003-TBD-006

| 資源 | Staging | Production |
|---|---|---|
| VPC | 専用 | 専用 |
| EC2 | 1台。必要なときだけ起動 | 1台。必要なときだけ起動 |
| RDS | Single-AZ。専用 | Single-AZ。専用 |
| ALB / NAT Gateway | 必要な期間だけ作成 | 必要な期間だけ作成 |
| Secrets Manager | 環境専用 | 環境専用 |
| S3 | バックアップ用と監査ログ用を環境専用 | 同じ |
| CloudWatch Logs | 環境専用。アプリログ14日（30日改善目標）、認証認可監査90日 | 同じ |
| 独立バックアップ監視 | Scheduler・VPC外Lambda・SNS・Parameter Store・S3取得記録 | 同じ。環境別に分離 |
| Shared S3 | 候補・Staging検証のリリース証跡（Role分離） | Production実行の証跡（Role分離） |
| ECR | Shared Services を参照 | 同じ |

Management と Shared Services には、アプリ用の EC2 と RDS を置かない。

```mermaid
flowchart LR
  local["Development<br/>ローカル"]
  subgraph stgAcc["Staging Account"]
    stgApp["EC2 / ALB / RDS"]
    stgSec["Secrets / S3 / Logs"]
    stgMon["Scheduler / Lambda / SNS / Parameter Store"]
  end
  subgraph prodAcc["Production Account"]
    prodApp["EC2 / ALB / RDS"]
    prodSec["Secrets / S3 / Logs"]
    prodMon["Scheduler / Lambda / SNS / Parameter Store"]
  end
  subgraph sharedAcc["Shared Services Account"]
    ecr["共有 ECR"]
    evidence["Shared S3 リリース証跡"]
  end
  local -.->|"同じソース。環境変数は別"| stgApp
  ecr -->|"検証用 Digest を取得"| stgApp
  ecr -->|"Staging で検証済みの Digest を取得"| prodApp
  stgApp --- stgSec
  prodApp --- prodSec
  stgMon --- stgSec
  prodMon --- prodSec
  evidence -.->|検証・実行証跡の連携、業務データ分離| stgApp
  evidence -.->|検証・実行証跡の連携、業務データ分離| prodApp
```

Staging と Production の間に、業務通信の線は引かない。

## 11. ネットワークの分離方針

確定事項:

- 環境ごとに VPC を分ける。
- RDS はインターネットへ直接公開しない。

実装時の検討事項:

- Staging の VPC CIDR は `10.10.0.0/16`（決定済み BD-009）。
- Production の VPC CIDR は `10.20.0.0/16` とする。将来 Peering する場合でも重ねない。
- サブネットの切り方は、BD-005 の Public / Private App / Private DB を各 VPC で繰り返す。
- 初期は VPC Peering を採用しない。
- CIDRはBD-009-TBD-002決定済み。各サブネット具体値はBD-005。

BD-005は両VPCのCIDRと同じサブネット構造を反映済み。

## 12. AWSアカウント間の通信・アクセス制御

確定事項:

- Staging から Production の秘密情報へのアクセスを禁止する。

実装時の検討事項:

- アカウント間の業務通信は置かない。
- 共有するのは ECR のイメージ取得と、必要な監査・請求の管理操作だけとする。
- Staging の Role は、Production の DB、Secrets、S3、ログを操作できない。
- Production の Role は、Staging の資源を操作できない。
- Shared Services の Role は、環境アカウントの DB と Secrets を操作できない。
- クロスアカウント操作は、引き受ける Role を明示したものに限る。

## 13. クロスアカウントECRアクセス

確定事項:

- ECR は環境間で共有する。
- Build Once, Deploy Many とし、同一 Digest を使う。
- ECR への登録権限と取得権限を分離する。
- Staging で検証していないイメージを Production へデプロイしない。

実装時の検討事項:

- リポジトリは Shared Services Account に置く。フロントエンド用とバックエンド用を分ける。
- CI の登録 Role は Shared Services に置き、イメージを登録する。
- Staging と Production の EC2 Role は、自環境の起動に必要な取得だけを行う。
- デプロイ Role は、対象環境の EC2 へ Digest を渡す。登録権限は持たない。
- 取得側アカウントの IAM と、Shared 側の Repository Policy の両方で許可する。

```mermaid
flowchart LR
  ci["GitHub Actions<br/>build / push"]
  pushRole["Shared の登録 Role"]
  ecr["Shared ECR<br/>Digest で識別"]
  stgPull["Staging EC2 Role<br/>取得のみ"]
  prodPull["Production EC2 Role<br/>取得のみ"]
  ci -->|"OIDC"| pushRole
  pushRole -->|"登録"| ecr
  ecr -->|"Repository Policy + IAM"| stgPull
  ecr -->|"検証済み Digest のみ"| prodPull
```

公式制約: クロスアカウントでは、IAM と Repository Policy の両方を設計する。`GetAuthorizationToken` はレジストリ単位である。

クロスアカウント取得のデータ転送料は要追加確認とする。0円とは断定しない。

## 14. IAM RoleとRepository Policyの責任分担

| 対象 | 置き場 | 責任 | 許可する操作の案 |
|---|---|---|---|
| `inventory-shared-ecr-push-role` | Shared Services | イメージを登録する | 対象リポジトリへの登録。取得専用 Role とは分ける |
| `inventory-staging-ec2-role` | Staging | Staging でイメージを取得し、自環境の Secrets とログを使う | Shared の対象リポジトリからの取得。Production 資源は不可 |
| `inventory-production-ec2-role` | Production | Production でイメージを取得し、自環境の Secrets とログを使う | 同じ。Staging 資源は不可 |
| `inventory-staging-deploy-role` | Staging | Staging へ Digest を配る | Staging の対象インスタンスへのデプロイ操作。Production Role は引き受けない |
| `inventory-production-deploy-role` | Production | Production へ Digest を配る | Production の対象インスタンスへのデプロイ操作 |
| Repository Policy | Shared Services | どのアカウントのどの Role が取得または登録できるかを制限する | 登録 Role と、各環境の取得 Role を分ける |

Repository Policy は IAM の代わりにならない。IAM も Repository Policy の代わりにならない。

Repository Policy の案:

- 登録は Shared の登録 Role だけに許可する
- Staging の取得は Staging EC2 Role だけに許可する
- Production の取得は Production EC2 Role だけに許可する
- Staging の Role に Production 向けの追加許可は付けない

## 15. GitHub ActionsのOIDC信頼ポリシー

確定事項:

- OIDC を使う。
- GitHub Actions に長期間有効な AWS アクセスキーを保存しない。
- Trust Policy で、リポジトリ、ブランチ、環境などの条件を制限する。
- デプロイ制御は OIDC と検証済み Digest で行う。
- 手動実行だけを権限分離の根拠にしない。

実装時の検討事項:

- OIDC Provider は、Role を置く各アカウントに作る。Shared、Staging、Production が対象である。
- Audience は `sts.amazonaws.com` とする。
- `sub` は、BD-006 で確認した immutable 接頭辞 `repo:YuyaK0409@172795355/Inventory-Management--System@1493544680` を使う。完全な値は構築時に再確認する。
- Environment が使える場合は、`environment:staging` と `environment:production` を分ける。
- Environment 利用不可時は影響するデプロイを保留し、代替方式を設計・使用しない（BD-022 STEP 7-B A）。利用可能に戻った後、環境・Role・main・検証済み Digest を再確認し、Staging は再検証後に再開、Production は改めて手動判断し A4 の6条件を維持する。
- 実際のアカウント ID は Trust Policy の ARN に入るが、本書には書かない。

Production Role を Staging 用 Workflow から取得できないようにする制御案:

1. Production Role は Production Account にだけ置く。Staging Account には置かない。
2. Staging 用 Workflow の AWS 認証は、Staging のデプロイ Role と、必要な場合の Shared 登録 Role に限る。
3. Production Role の Trust Policy は、Production 用の `sub` だけを許可する。Staging 用 Environment または Staging 用ジョブの `sub` は許可しない。
4. Staging 用 Workflow に、Production Role を引き受ける権限も、Production の秘密情報を読む権限も付けない。
5. Production へ配る Digest は、Staging で検証済みの記録と照合する。Role を取得できても、未検証 Digest は配れないようにする。
6. `workflow_dispatch` であることだけを、Production Role 取得の根拠にしない。

Environment が使えない場合でも 1 から 5 の条件は緩和しない。ブランチ制限だけでは環境分離を証明できないため代替方式は不採用（BD-022 STEP 7-B A）。BD-020 A4 の6条件を確認するまで Production Deploy Role は通常運用で有効化しない。

## 16. Staging・Productionのデプロイ権限分離

確定事項:

- Staging と Production のデプロイ権限を分ける。
- CI/CD に EC2 と RDS の起動・停止権限を原則付与しない。
- Production のリリースは、開発者による手動判断とする。
- 将来的に正式なデプロイ承認機能を追加する。

実装時の検討事項:

- Staging の自動デプロイは、Staging が起動しているときに限る。
- Production のデプロイは、手動判断の後に限る。
- どちらの Role も、相手環境の Role を引き受けない。
- 起動と停止は、学習者の明示操作とする。
- 個人学習では、手動判断の実行者と判断者が同一になり得る。その場合でも、無断の自動実行とは区別する。

将来対応事項:

- GitHub の Required reviewers など、正式なデプロイ承認機能。契約プランが対応したときに検討する。

## 17. CI/CDフロー・品質ゲート

確定事項:

- CI は自動実行する。AWS 停止中も CI を実行できる。
- Staging は自動デプロイする。
- Production は開発者による手動判断後にデプロイする。
- Staging で E2E が失敗した場合、本番デプロイを禁止する。
- 本番デプロイ時は、Staging で検証済みの Digest であることを確認する。
- Staging で検証していないイメージを Production へデプロイしない。

実装時の検討事項。流れは次のとおりとする。

1. Pull Request で自動テストと静的解析を行う。
2. `main` へ入った変更から、フロントエンドとバックエンドのイメージをそれぞれ 1回だけビルドする。
3. Shared Services の ECR へ登録し、両方の Digest を組み合わせとして記録する。
4. Staging が起動していれば、その組み合わせを Staging へ配る。
5. Staging で E2E を行う。失敗したら Production へ進めない。
6. Production は、検証済みの組み合わせを手動判断の後に配る。

```mermaid
flowchart TB
  pr["Pull Request"]
  ci["自動テスト / 静的解析"]
  merge["main へ反映"]
  build["Frontend と Backend を1回ずつビルド"]
  push["Shared ECR へ登録し Digest の組み合わせを記録"]
  stgUp{"Staging は起動中か"}
  hold["デプロイを保留"]
  deployStg["Staging へ組み合わせを配る"]
  e2e{"Staging の E2E は成功か"}
  block["Production デプロイを禁止"]
  manual["開発者の手動判断"]
  digest{"Staging で検証済みの組み合わせか"}
  deployProd["Production へ同じ組み合わせを配る"]
  fail["失敗時は停止し、必要なら直前の正常 Digest へ戻す"]
  pr --> ci --> merge --> build --> push --> stgUp
  stgUp -->|"いいえ"| hold
  stgUp -->|"はい"| deployStg --> e2e
  e2e -->|"失敗"| block
  e2e -->|"成功"| manual --> digest
  digest -->|"いいえ"| block
  digest -->|"はい"| deployProd
  deployStg -->|"失敗"| fail
  deployProd -->|"失敗"| fail
```

品質ゲートの詳細なジョブ分割は BD-020 で確定する。本書では、失敗時に先へ進まないことだけを固定する。

GitHub Private リポジトリでは、契約プランによって Environment と Required reviewers が使えないことがある。手動実行と第三者による承認は区別する。現行の Production リリースは、開発者による手動判断である。

## 18. 環境停止中のデプロイ保留・再開処理

確定事項:

- AWS 環境が停止中の場合、デプロイは保留する。
- CI/CD は、承認なしに課金リソースを起動しない。

実装時の検討事項:

- 停止中は、対象環境のデプロイジョブを実行しない。失敗として握りつぶさない。
- 保留した Digest の組み合わせを記録する。
- 学習者が環境を起動した後、最新の有効候補のみを再検証する。Staging は自動再開、Production は改めて手動判断（BD-020 A1/A8）。
- 再開時に、対象環境、Digest、Staging の検証結果を再確認する。
- Production の再開は、手動判断の後に行う。
- 保留した CD は手動起動後、Staging は再検証して再開、Production は改めて手動リリース判断する（BD-020、NFR-TBD-017）。

```mermaid
flowchart TB
  start["デプロイ要求"]
  running{"対象環境は起動中か"}
  hold["保留。Digest の組み合わせを記録する"]
  human["学習者が環境を起動する"]
  recheck["対象環境と検証済み Digest を再確認する"]
  resume{"再開してよいか"}
  deploy["デプロイする"]
  stop["再開しない"]
  start --> running
  running -->|"いいえ"| hold --> human --> recheck --> resume
  running -->|"はい"| deploy
  resume -->|"はい"| deploy
  resume -->|"いいえ"| stop
```

無断起動はしない。起動手順の詳細は運用設計で確定する。

## 19. リリース管理・DockerイメージのDigest管理

確定事項:

- Build Once, Deploy Many を採用する。
- 同一の Docker イメージ Digest を使う。
- Staging で検証していないイメージを Production へデプロイしない。

実装時の検討事項:

- タグは人が読む補助とし、配布の正は Digest とする。
- フロントエンドとバックエンドの Digest を、1つのリリース組み合わせとして記録する。
- Staging へ配った組み合わせと、E2E の結果を記録する。
- Production は、その記録にある組み合わせだけを使う。片方だけ差し替えない。
- `latest` だけを見て配布しない。
- ECR は各アプリケーションの直近 3世代を基本に保持する。
- 稼働中およびロールバックに必要なイメージは削除しない。

## 20. ロールバック方針

確定事項:

- ロールバックは以前の正常なイメージを利用する。
- DB の復旧は別途設計する。
- デプロイ失敗時に前の版へ戻せる手順が必要である。NFR-REC-007

実装時の検討事項:

- デプロイに失敗したら、その環境への配布を止める。
- アプリの切戻しは、直前に正常だった Digest の組み合わせを再配布する。
- 切戻し前に、対象環境、現行の組み合わせ、戻す組み合わせを確認する。
- スキーマ変更を含むリリースでは、イメージを戻しても DB が戻るとは限らない。
- DB の復旧手順は BD-018 で確定する。本書では分離することだけを書く。

## 21. DBマイグレーション・復旧方針

確定事項:

- DB の構造変更に失敗したとき、復旧手順があること。NFR-REC-008
- 本番相当のデータ変更やマイグレーションでは、バックアップと復旧方法を確認する。
- アプリのロールバックと DB の復旧は分ける。

実装時の検討事項:

- マイグレーションは、対象環境の DB にだけ実行する。
- Staging で先に適用し、失敗したら Production へ進めない。
- 適用前に、その環境のバックアップ成功を確認する。
- 失敗時は、アプリの切戻しと DB の復旧を分けて判断する。
- 実行タイミングと失敗時復旧の詳細は BD-009-TBD-013、BD-018 とする。

## 22. 環境変数・秘密情報管理

確定事項:

- ローカルでは Git 管理外の `.env` を使う。
- AWS では環境別の Secrets Manager を使う。
- 秘密情報を Git に置かない。
- Staging から Production の秘密情報へアクセスしない。

実装時の検討事項:

- `.env` はコミットしない。見本は秘密を含まない `.env.example` とする。
- Staging と Production で、シークレット名も値も分ける。
- 取得できる主体は、その環境の EC2 Role に限る。
- デプロイ Role に秘密値の取得権限を付けない。
- 秘密情報を Docker イメージ、ログ、Actions の出力に書かない。

## 23. Next.jsのビルド時設定と実行時設定

確定事項:

- `NEXT_PUBLIC_` の変数に秘密情報を設定しない。
- 同一 Digest を複数環境へ配る。

制約: Next.js の `NEXT_PUBLIC_` は、ビルド時にクライアント向け成果物へ埋め込まれる。環境ごとに違う値をビルド時へ入れると、Digest が分かれる。

実装時の検討事項:

- ビルド時設定は、環境に依存しない値だけにする。
- ブラウザのAPIは相対パス、サーバー側のAPI接続先は実行時設定。環境依存値をNEXT_PUBLIC_に焼き込まない。
- 秘密情報はサーバー側の実行時だけ使い、`NEXT_PUBLIC_` に置かない。
- ブラウザは同一オリジンの相対パス `/api/v1/*`、ALB は `/api/*` を FastAPI に振り分け、パス変換しない。必要な Next.js サーバー側通信は Docker Compose 内部ネットワークのサービス名（例 `http://backend:8000/api/v1`）を実行時設定で利用し、ALB を再経由しない。Cookie・CSRF・Origin/Referer・認証認可・no-store・Request ID の既決条件を維持し、認証情報は必要なものだけ伝達、ログに出さず、利用者別応答を共有キャッシュしない。具体的な呼出箇所・転送ヘッダー・設定名は実装前に確定（STEP 8-C A）。

## 24. テストデータ管理

確定事項:

- Staging では架空のテストデータを使い、Production のデータと分離する。
- 実際の顧客データは使わない。

実装時の検討事項:

- Staging の初期データは、再投入できる架空データとする。
- Production のデータを Staging へ複製しない。
- Staging の試験データを Production へ移さない。
- 件数の多い性能データも架空データとする。測定環境は Staging である。

## 25. 環境別バックアップ管理

確定事項:

- バックアップ保存は 7日間。最後に成功した復元可能な 1世代は、次の取得が成功するまで残す。
- 学習終了時は、バックアップの成功を確認してから停止する。
- バックアップはサーバーと独立した場所に置く。

実装時の検討事項:

- Staging と Production で、バックアップ用バケットと取得対象を分ける。
- 一方のバックアップを、他方の復元元にしない。
- 詳細手順、最後の成功世代の残し方、スナップショット削除条件は BD-018 で確定する。
- 監査ログの保存期間は NFR-TBD-009 のまま未決である。

## 26. 起動・停止・削除方針

確定事項:

- AWS 環境は必要な場合のみ構築・稼働する。
- Staging と Production を同時に常時起動しない。
- 停止中も発生する料金を確認する。
- RDS の停止日時を記録する。
- 停止から 6日以内に、次回利用予定を確認する。
- 7日間連続停止による自動再起動を考慮する。
- 再起動後の状態を確認し、不要な場合は安全に再停止する。
- 長期間使用しない場合の削除は、復元可能性の確認と責任者の承認を必要とする。
- 将来的に自動化を検討する。

学習終了時の操作。環境ごとに行う。

| 対象 | 操作 |
|---|---|
| EC2 | 学習終了時に停止する |
| EBS | 原則保持する |
| RDS | バックアップの成功を確認して停止する |
| ALB、NAT Gateway | 不要な期間は削除する |
| 不要な Elastic IP | 解放する |
| VPC、必要な永続データ | 維持する |
| ECR | Shared Services に残す。稼働中と復旧用を消さない |

状態確認だけでは、RDS の自動再起動を防止できない。再起動検知後はALB・アプリを起動せず書込みを閉じたまま実状態とバックアップを確認し、不要なら安全に再停止（BD-018）。実操作手順は後続。

データを含む削除は、復旧できるかを確認し、承認後に実施する。

## 27. AWSコスト管理・一括請求

確定事項:

- Organizations 全体の月額予算は税込 5,000円以内とする。
- 予備費は 500円とする。
- 通常の計画上限は 4,500円とする。
- 予算通知は 50%、80%、100% とする。
- アカウント別コストを確認する。
- 学習開始時と終了時に費用を確認する。
- 2週間ごとに計画を見直す。
- 為替 150円は見積用仮定である。請求時の換算とは分けて記録する。

実装時の検討事項:

- 一括請求を使い、全体予算は Management で税込 5,000円として管理する。
- Cost Explorerは初回Budgetで有効化しない選択を確認し、不可なら停止。必要時（G-Rpre前）に自動設定・影響を確認し別承認で有効化、UIで各アカウント費用を参照する。有料API等は対象外。
- 全体予算に加えアカウント別補助予算を設ける。BD-023 STEP4 Aにより暫定補助枠 Management200/Shared300/Staging3500/Production500円、別途組織予備500円を決定。BD-009-TBD-011 は暫定金額決定、正式再見積/実設定は構築前。
- M02aで全体1件、M03後M02bでLinked account別4件を管理アカウントに設定・全体枠再確認する。各月次固定予算の50/80/100%実績通知、税/通貨/クレジット・返金の扱い、受信者検証を対象前に確定。実閾値通知は自然発生時に確認し、未実証を追跡（試験のため課金しない）。手動月末見込み判定・既承認の停止方針は継続する。
- 学習終了時の確認に加え、翌日以降に実績を再確認する（Cost Explorer有効化前はBills等の参照、有効化後はCost Explorer UIも利用）。
- Organizations、一括請求、Identity Center の追加料金は見込まない。

Shared Services の維持費:

- アプリ用の EC2、RDS、ALB、NAT Gateway は置かない。
- 残る主な費用は ECR 保存である。BD-008 0.1 の参考値では、保存 3 GB で税別 45円、税込 49.5円である。
- ライフサイクルで世代を抑えても、稼働中とロールバック用は残す。
- CloudTrail の追加保管など、Shared に置く監査資源の費用は要追加確認とする。

BD-008 0.1 の 1環境参考値を使う試算。正式判定ではない。ECR は Shared Services に一度だけ計上する。

| 条件 | 税込の目安 | 扱い |
|---|---:|---|
| 1環境、月 20時間 | 1,781.84円 | BD-008 0.1 の参考値 |
| Shared Services の ECR 維持 | 約 50円 | 停止中も残り得る |
| 1環境だけ稼働、他方は停止残存 | 約 2,846円 | 試算。ECR は共有 |
| 両環境を月 20時間稼働 | 約 3,514円 | 同時稼働 |
| 両環境を月 40時間稼働 | 約 4,580円 | 計画上限 4,500円を80円超過（旧参考値） |
| 両環境停止中の残存 | 約 2,177円 | ECR を含む |
| 1環境でも月 730時間 | 20,701.56円 | 予算超過 |

停止中も、各環境の EBS、RDS ストレージ、S3、Secrets Manager、CloudWatch、Route 53 と、Shared Services の ECR が残り得る。ALB、NAT Gateway、Elastic IP を残すと、さらに増える。

両環境 40時間の旧参考値4,580円は、未計上項目を足す前から計画上限4,500円を80円超過する。為替、税、同時稼働、未計上項目があるため、予算内とは断定しない。収まらない可能性は R-002 のリスクとする。

## 28. タグ・ログ管理

確定事項:

- コスト管理用タグの基本は Project、Environment、Owner とする。
- アプリケーションログの保存期間は 14日間とする。
- 非機能要件の 30日間は暫定改善目標である。

実装時の検討事項:

- Environment の値の案は `local`、`staging`、`production`、`shared` とする。
- 具体的なタグの値、命名規則、必須タグの適用方法、コスト配分タグの有効化は、後続の設計・構築時に確認する。
- ロググループは環境ごとに分ける。
- 14日を使う場合は、ロググループ単位で設定する。アカウント単位の保持ポリシーは最短 30日である。
- 監査ログの保存期間は未決のままとする。

## 29. 構築順序

確定事項: 構築順序は Management、Shared Services、Staging、Production とする。

実装時の検討事項。実際の構築は承認後である。無断で AWS を起動しない。

1. Management root MFA・契約/クレジットを確認。Paid移行・Organizations操作は別承認後にAll featuresと一括請求を用意する。
2. 全体予算と通知を先行（CE非有効化）、root集中管理を設定後メンバーアカウントとOUを順次作り、補助予算4件と全体枠を確認する。
3. Identity Center組織インスタンス、MFA、Permission Set割当と監査を検証する。詳細は [BD-024準備計画](aws-management-foundation-plan.md) M00〜M07。
4. Shared Services に ECR と登録 Role を置く。
5. Staging の VPC、SG、RDS、EC2、ALB、Secrets、S3、ログを作る。
6. Staging で SCP を小さく付け、影響を確認する。
7. Staging と Shared に OIDC Provider と必要な Role を置く。
8. Staging で Digest 配布と E2E を確認する。
9. Production は必要になったときに構築する。
10. Production の SCP は、Staging での検証後に付ける。

初期は手動で行い、同じ手順を後から IaC 化する。

## 30. 検証項目・合格基準

設計段階の合格基準。実リソースでの確認は構築後である。

| 項目 | 合格基準 |
|---|---|
| 完了条件 | Staging と Production を同時に常時起動しないことが書いてある |
| 環境分離 | データ、秘密情報、バックアップが環境ごとに分かれている |
| アカウント | 4アカウントであり、Management にアプリ資源を置かない |
| OU | Infrastructure、NonProduction、Production が図と本文で一致する |
| Identity Center | 構築、運用、参照が分かれ、アカウント別に割り当てる案がある。SSO MFA・各1hを確認 |
| Root 保護 | Management root MFA、メンバーroot認証情報なし・集中管理、例外回復と再保護を確認（実試験未実施） |
| ECR | 登録と取得が分かれ、検証済み Digest だけを Production へ配る |
| 到達制御 | Staging から Production の DB と秘密情報へ届かない |
| OIDC | 長期キーを置かず、Production Role を Staging Workflow から取得できない |
| 品質ゲート | Staging の E2E 失敗時は Production へ進まない |
| 停止中 CD | 停止中は保留し、無断起動しない |
| 費用 | 全体予算が税込 5,000円であり、2環境と Shared Services の残存を見ている |
| 秘密 | `NEXT_PUBLIC_` に秘密情報を置かない |
| 図と本文 | 6つの構成図が本文と矛盾しない |

未実施:

- AWS アカウント上の実構築
- GitHub 契約プランの確認
- クロスアカウント ECR の実取得
- SCP の実適用
- 2環境の実費確認

## 31. リスク・未決事項

既存リスク ID は維持する。本書では新しいリスク ID を付けない。

| 関連 | 内容 | 本書での扱い |
|---|---|---|
| R-002 | 費用超過 | 同時常時起動しない。2環境と Shared の残存を見る。予算内と断定しない |
| R-001 | 学習時間不足 | 初期は手動。SCP は Staging から段階導入する |
| R-006 | セキュリティ設定の不備 | アカウント分離、Role 分離、OIDC、秘密情報の分離 |
| R-012 | データ消失 | イメージの切戻しと DB 復旧を分ける |
| R-014 | 要件と設計の不整合 | 既存文書との差異を残し、変更管理の対象とする |
| GitHub | Private の承認機能が使えないことがある | 手動判断を第三者承認とみなさない |
| RDS | 7日で自動再起動する | 6日以内の確認を行う。状態確認だけでは防げない |
| SCP | 強すぎる拒否で構築やデプロイが止まる | Staging で検証してから広げる |

担当はプロジェクト責任者とする。既存 ID は維持する。

解消した未決:

| ID | 内容 | 解消結果 |
|---|---|---|
| BD-009-TBD-001 | 4アカウント構成を正式採用するか | 採用する |
| BD-009-TBD-008 | Production の正式な承認方式 | 現行は開発者による手動判断。正式な承認機能は将来対応 |
| BD-003-TBD-006 | 各環境に ALB、NAT Gateway、RDS を置くか | 各 AWS 環境に置く |
| BD-004-TBD-009 | Staging と Production の分け方 | 4アカウントで分ける |
| BD-006-TBD-001 | Organizations を有効にするか | 採用する |

残る未決:

| ID | 内容 | 担当 | 決定予定 | 区分 |
|---|---|---|---|---|
| BD-009-TBD-002 | Staging 10.10.0.0/16、Production 10.20.0.0/16 | プロジェクト責任者 | 決定済み BD-009 | 本文反映済み |
| BD-009-TBD-003 | 環境ごとのドメイン、ホストゾーン、証明書 | プロジェクト責任者 | 外部公開前 | 実装時の検討事項 |
| BD-009-TBD-004 | ACM の証明書検証方法 | プロジェクト責任者 | 決定済み STEP 8-C A：ACM DNS検証。具体設定は外部公開前 | 方針決定済み。実装・費用・実検証は後続 |
| BD-009-TBD-005 | Identity Center 内蔵ディレクトリ。BD-006-TBD-002 | プロジェクト責任者 | 決定済み BD-009 | 本文反映済み |
| BD-009-TBD-006 | SCP の具体条文 | プロジェクト責任者 | Staging 検証前 | 実装時の検討事項 |
| BD-009-TBD-007 | GitHub 契約プランと、使える承認機能 | プロジェクト責任者 | Phase 3/5 で実設定確認 | Environment 利用不可時は保留・代替不採用と決定済み |
| BD-009-TBD-009 | Staging 再検証後再開、Production 再判断。NFR-TBD-017 | プロジェクト責任者 | 決定済み BD-020 | 本文反映済み |
| BD-009-TBD-010 | 必要時のみ事前費用確認・承認後に同時稼働 | プロジェクト責任者 | 決定済み BD-009 | 本文反映済み |
| BD-009-TBD-011 | 全体予算＋アカウント別補助予算 | プロジェクト責任者 | 最新公式再見積・実配賦/設定は構築前 | 暫定金額決定済み（STEP4 A） |
| BD-009-TBD-012 | Next.js の環境差を実行時設定で吸収する方式 | プロジェクト責任者 | 決定済み STEP 8-C A：同一Digest、ブラウザ相対パス、サーバー実行時設定。詳細は実装前 | 方針決定済み。実装・費用・実検証は後続 |
| BD-009-TBD-013 | DB マイグレーションの実行タイミングと失敗時復旧 | プロジェクト責任者 | BD-018/020・STEP 8-G方針決定済み、具体手順は実装前 | 実試験はPhase 3/5 |
| BD-003-TBD-013 | DNS 管理方法 | プロジェクト責任者 | 決定済み STEP 8-C A：Route 53。具体値・疎通は外部公開前 | 方針決定済み。実装・費用・実検証は後続 |
| BD-004-TBD-010 | コンテナの起動・停止手順 | プロジェクト責任者 | BD-009/020・Runbook方針決定済み、BD-023確認・BD-024構築前 | 実設定・試験待ち |
| BD-007-TBD-007 | S3 バケット名と、監査ログ用バージョニング | プロジェクト責任者 | BD-009/018/019方針決定済み、具体値はBD-023確認・構築前 | 実設定待ち |
| NFR-TBD-005 | 開発者メール、5分間隔で最大2回再実行 | プロジェクト責任者 | 決定済み BD-019：環境別SNS、学習時間外有人保証なし、5分間隔最大2回自動再試行 | 方針決定済み。実装・費用・実検証は後続 |
| NFR-TBD-009 | 監査ログの範囲と保存期間 | プロジェクト責任者 | 部分決定 BD-019：認証認可監査90日必須、その他範囲は責任者が運用設計で確定 | 方針決定済み。実装・費用・実検証は後続 |
| BD-008 の再見積 | 2環境の正式な月額判定 | プロジェクト責任者 | BD-023 最新再見積・責任者承認前 | 実装時の検討事項 |
| 正式なデプロイ承認機能 | Required reviewers 等 | プロジェクト責任者 | 契約プラン確認後 | 将来対応事項 |

## 32. 将来の拡張方針

次は将来フェーズの対象であり、現時点では確定しない。一次開発の範囲も広げない。

- 正式なデプロイ承認機能
- OU とアカウントの追加
- VPC Peering または Transit Gateway
- 環境ごとの常時稼働
- ECS + Fargate への移行
- Identity Center の外部 IdP 連携
- 委任管理者による監査の集約
- SCP と停止操作の自動化

アカウントを増やす場合は、予算、SCP、ログ、費用影響を先に見直す。

## 33. 関連設計書への影響

承認前に確定済み設計書は変更しない。矛盾がある文書は次のとおりである。

| 対象ファイル | 現在の記載 | 修正案 | 修正理由 | 影響範囲 | 修正規模 | 同一PR | 別Issue |
|---|---|---|---|---|---|---|---|
| `system-architecture.md` | 分け方は BD-004-TBD-009。予算は 5,000円 | TBD-009 を解消し、4アカウントと同時常時起動しないことを追記する案 | 承認済み構成書の未決を閉じる | BD-004、BD-009 | 中 | 候補。ただし承認済み文書 | 要検討 |
| `aws-service-selection.md` | 1アカウント前提。環境ごとの ALB / NAT / RDS は TBD | マルチアカウント、ECR 共有、環境ごとの ALB / NAT / RDS を追記する案 | 選定書と確定事項がずれる | BD-003、費用、IAM | 中 | 候補外。承認済み選定の変更 | 要 |
| `network-design.md` | 1 VPC。S3 は NAT 経由 | 環境別 VPC と CIDR 分離を追記する案 | アカウント分離後は VPC も分かれる | BD-005、BD-CHANGE-001 | 大 | 不可。#54 と範囲が違う | 要 |
| `iam-security-design.md` | 論理分離。マルチアカウントは一次の必須にしない | アカウント別 Role、クロスアカウント ECR、OIDC、Identity Center を更新する案 | 確定事項と矛盾する | BD-006、BD-020 | 大 | 不可。権限設計の本文変更が大きい | 要 |
| `compute-storage-design.md` | 物理分離は BD-009 | 環境別 RDS / S3 / ログと、共有 ECR を追記する案 | 保存先の分離が必要 | BD-007、BD-018 | 中 | 候補。参照追記に限る場合 | 本文変更が大きいなら要 |
| `aws-cost-design.md` | 1環境の参考値。Draft 0.1 | 2環境、Shared Services、同時稼働を追記する案 | 予算判定の前提が変わる | BD-008、R-002 | 大 | 不可。再見積が必要 | 要 |
| `project-plan.md` | 月額5,000円以内 | 税込と予備費を書く案 | 予算方針と揃える | 計画、要件 | 小 | 不可。承認済み計画 | 要 |
| `non-functional-requirements.md` | 論理分離。5,000円以内。ログ 30日 | 物理分離と税込判定を書く案。30日は暫定のまま | 要件の正本と揃える | 要件 | 中 | 不可。承認済み要件 | 要 |
| `scope.md` | AWS月額 5,000円以内 | 税込の明記案。数値は変えない | 判定方法の明確化 | スコープ | 小 | 不可。承認済みスコープ | 要 |
| `risk-register.md` | 5,000円超過 | 税込 5,000円、同時稼働、アカウント残置を予防策へ足す案 | R-002 の判断基準が変わる | リスク | 小 | 候補外。承認済み登録簿 | 要 |
| `wbs.md` | 完了条件は同時常時起動しないこと | 今回は更新しない案 | 完了条件は満たせる | BD-009 | なし | 不要 | 不要 |

既存の変更管理 Issue は BD-CHANGE-001（#54）だけである。対象は S3 Gateway Endpoint に伴う BD-005 / BD-006 の更新であり、マルチアカウント化とは重複しない。ただし BD-005 / BD-006 を更新するときは、#54 の経路更新と同時に扱うかを別途判断する。

予算、非機能要件、スコープ、既存インフラ構成の本文更新は、責任者の個別承認後とする。今回は実施していない。

## 34. AWS / GitHub 公式参考資料

| 資料 | URL |
|---|---|
| AWS Organizations の料金 | https://docs.aws.amazon.com/organizations/latest/userguide/pricing.html |
| AWS Organizations FAQ | https://aws.amazon.com/organizations/faqs/ |
| 一括請求 | https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/consolidated-billing.html |
| 管理アカウントのベストプラクティス | https://docs.aws.amazon.com/organizations/latest/userguide/orgs_best-practices_mgmt-acct.html |
| SCP | https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html |
| all features の有効化 | https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_org_support-all-features.html |
| IAM Identity Center FAQ | https://aws.amazon.com/iam/identity-center/faqs/ |
| ECR Repository Policy | https://docs.aws.amazon.com/AmazonECR/latest/userguide/repository-policies.html |
| ECR Registry Policy | https://docs.aws.amazon.com/AmazonECR/latest/userguide/registry-permissions.html |
| GitHub Environments | https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments |
| GitHub 保護ブランチ | https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches |
| Cost Explorer | https://docs.aws.amazon.com/cost-management/latest/userguide/ce-what-is.html |
| RDS の停止 | https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_StopInstance.html |

プロジェクトの現行数値と条件は非機能要件1.0、スコープ0.5、計画書1.2を正とする。旧版参照・参考価格は当時の履歴であり、現行採否は本文および最新版一覧による。

## BD-022 関連変更の記録（2026-12-30）

既存の参考試算は最新構成の正式な判定ではない。Shared ECR とリリース記録用 S3、追加監視、停止時残存費用を再見積もりする。

関連 Issue: #84、#77、#73。この変更は既決定事項の本文反映であり、新しい業務要件の承認、実装・実環境の検証、Issue の完了を意味しない。以前の版の履歴・参考試算は当時の記録として維持する。


## BD-022 再レビューによる整合補足（2026-12-30）

Shared S3 のリリース記録は候補・Staging検証・Production実行を担当別に書込み分離し、GitHub Artifacts と合わせて証跡を保存する（BD-020 A2）。環境別の独立バックアップ監視、SNS、Parameter Store、S3 稼働履歴と実状態突合は BD-019 を正本とする。アカウント・環境別のロググループとバケット名の具体値は構築前。

## BD-022 STEP 7-B 改訂（0.4）

OIDCの環境分離の構築前ゲートと旧費用試算の判定を統一。金額の再見積もりはBD-023。

## BD-022 STEP 8-C 個別承認（0.6、2026-12-30）

責任者のA決定により 0.5 から 0.6 へ改訂し個別Approved。開始HEAD `ef7424bd10ed97d587bc9f6c688417fb239af714`。承認済みの方針と構築前の具体値・実検証を区別する。過去版の変更記録・参考値は履歴。基本設計全体の承認、AWS操作、実装試験、Issue Close、mainマージは未実施。

ブラウザは同一オリジンの相対パス `/api/v1/*`、ALB は `/api/*` を FastAPI に振り分け、パス変換しない。必要な Next.js サーバー側通信は Docker Compose 内部ネットワークのサービス名（例 `http://backend:8000/api/v1`）を実行時設定で利用し、ALB を再経由しない。Cookie・CSRF・Origin/Referer・認証認可・no-store・Request ID の既決条件を維持し、認証情報は必要なものだけ伝達、ログに出さず、利用者別応答を共有キャッシュしない。具体的な呼出箇所・転送ヘッダー・設定名は実装前に確定（STEP 8-C A）。

Route 53 の環境別ホスト名から各 ALB へ Alias レコードを設定し、ACM の DNS 検証を採用する。ALB 再作成時に対象環境の Alias を更新し、証明書・ターゲット・HTTPS 疎通を確認する。ドメイン名・登録先・費用・ホストゾーンの具体値は外部公開前、料金は BD-023、責任者が決定する。未検証では外部業務公開しない（STEP 8-C A）。

Organizations 全体で税込月額5,000円以内、通常計画4,500円、予備500円。BD-023 の最新再見積・承認前に構築しない。旧単価・旧試算は履歴。

環境別 RDS 自動バックアップ7日・PITR と S3 論理バックアップ（NFR-TBD-015 決定済み）。稼働中20時間ごとの取得予定、停止前取得、独立監視1時間、RPO24時間を別判定。失敗時は5分間隔最大2回自動再試行、以降は運用者対応、成功まで計画停止しない。daily/ 通常7日、protected/ は通常 Lifecycle 対象外。最後の正常復元可能世代を次の成功まで保持し、手動スナップショット削除は7日経過・次正常世代・運用者承認、保護世代除外（BD-018/019）。

## BD-022 STEP 8-E（2026-12-30）

csrf_secretは環境別Secrets Manager、Local/CIは独立テスト鍵。通常切替は最大8hの旧鍵猶予、漏えいは即時失効・影響セッション失効。Next.jsへ渡さない。

### STEP 10 関連改訂（0.8、2026-12-30）

既承認方針・仕様は変更せず、終了済み基本設計工程を指すTBDの状態・具体値の期限を訂正。個別管理と残条件は[設計指摘登録簿 STEP 10](design-issue-register.md)を参照。

## BD-023 STEP 7（0.9）

BD-023 STEP 1〜6 責任者Aを反映（2026-12-31、STEP 7、責任者最終Aで正式承認）。既承認版・業務要件の承認履歴を維持し、BD-023差分を正式承認。詳細は [BD-023 検証手順と費用上限](aws-verification-plan.md)。通常4,500円到達時は追加裁量作業見合わせ、5,000円到達時は新規構築・通常起動No-Go。要求上限は税込5,000円以内のまま。Budgets通知は50/80/100%、90%は運用判定のみ。安全停止・保護費用は強制停止で切らない。最新東京公式単価の全件照合/実設定/実請求/実試験未完了、構築は別承認。
初回はStagingのみ、Production未構築。月20課金h、40hは再試算/承認。停止保持目安2,200円。不要ALB/NAT/EIPの承認範囲内削除・データ削除個別承認・保護世代維持、RDS停止から6日以内確認・7日自動起動対策を適用。旧両環境試算は履歴。

## BD-024 変更管理追補（0.10、正式承認済み）
責任者A：4アカウント・3OUを維持。既存Management候補の東京Default VPCは既存資産として保持し、新規アプリ資源を置かない。初期Productionはアプリ資源・人の割当なし（Default VPC等の自動生成資源は棚卸し保持、変更削除は別承認）。将来必要時のみ別承認。Free plan維持、Paid移行/Organizations・AWS設定は別途実行承認。M00〜M07は[準備計画](aws-management-foundation-plan.md)を正とする。実構築・権限・課金・復旧・通知は未検証。

最終横断レビューA（F01〜F05）：M00→M01→M02a→M03→M02b→M04〜M07の段階ゲート、G-Rpre/G-Rpost分離を[準備計画](aws-management-foundation-plan.md)で定義。アカウント別Permission Set/グループと初期Production未割当を図表に統合。実設定・実試験は未実施。

BD-024 最終A（2026-12-31 JST、責任者）：Version 0.10 の変更差分を正式承認。対象HEAD `73834987b481c25be53722e957f6e475149d945b`、PR #86、[正式承認記録](basic-design-review.md)。既承認履歴を保持し、残条件を後続ゲートへ引継ぐ。AWS実行・契約変更・mainマージ・Issue Closeは別。

## Phase 3 STEP 1〜5 改訂差分（2026-12-31 JST、STEP 6でApproved）

Local/CIの採用方針：Python 3.14、Node.js 24 LTS、Next.js 16、React 19系、TypeScript strict、PostgreSQL 17。互換性をINF-001で確認、パッチ・イメージdigest・ロックを固定し、非互換なら責任者に再提案。Docker Composeでfrontend/backend/db、DBは内部ネットワーク、必要な開発ポートのみloopback、同一origin /api/v1/* をNext.jsから内部APIへパス保持で転送。Cookie/CSRFと認証を維持、秘密をクライアントに公開しない。Local/CIの設定・架空データを分離。AWSのALB、環境アカウント・権限・起動/停止の承認済み設計は変更しない。[Phase 3 開発基盤構築計画](../03_foundation/foundation-plan.md)参照。

## Phase 3 STEP 6 最終レビュー修正（2026-12-31 JST）

F01/F04/F06：Next.js GET /health、FastAPI GET /api/v1/health（DB接続確認/readiness込み）を対象に、正常はHTTP 200のみ、DB未接続等は非200を確認する。既承認ALBの間隔・閾値は変更せず、実ALBは後続。health成功は業務Smoke Testの代替ではない。設計OpenAPI 3.1/1.2.0（37操作）を正本とし、実装生成schemaを別保存、oasdiffの設計main対PRと実装済み操作の契約照合を分け、破壊的差分は変更管理、未実装操作はNot Run。検証済みschemaから型生成し、差分・再現性と失敗検出を確認する。 Local/CIはAWS非依存・架空データ・DB内部通信のみ。Next.js同一origin/APIパス保持を検証する。AWS実環境はPhase 2B別承認、GitHub保護設定もINF-016別承認。既存環境・アカウント設計を変えない。
