# IAM・Security Group設計書

- 文書ID: BD-DOC-006
- 文書名: IAM・Security Group設計書
- Version: 0.12
- Status: Approved（BD-024変更文書、2026-12-31 JST・責任者最終意思決定A、従前版 0.11 Approved の履歴・判断を維持。AWS実行承認ではない）
- タスクID: BD-006
- 関連Issue: BD-006（[#23](https://github.com/YuyaK0409/Inventory-Management--System/issues/23)）
- 根拠: [計画書](../00_project/project-plan.md) 1.2、[WBS](../00_project/wbs.md) 0.8、[リスク](../00_project/risk-register.md) 0.7、[機能要件](../01_requirements/functional-requirements.md) 0.7、[非機能要件](../01_requirements/non-functional-requirements.md) 1.0、[スコープ](../01_requirements/scope.md) 0.5（Approved）。関連設計の現行版は[基本設計レビュー記録](basic-design-review.md)の最新版一覧を正とする。
- 作成日: 2026-12-19

本書は BD-006 の権限と通信の設計案である。WBS の完了条件は、不要な到達経路を残さない理由が書いてあることである。正式決定はプロジェクト責任者が行う。AWSリソースの作成、権限変更、Terraform、GitHub Actions の実装、アプリケーションコードは対象外である。

文中の区分は次のとおりとする。

- 決定済み: 責任者が BD-006 の設計方針として示した事項、または承認済み要件・選定・構成。Security Group は、責任者が BD-005 の設計案を正式採用した
- 提案: AI が整理した Permission Set の使い分け、ポリシー案、検証手順、図の描き方。責任者の承認前は未決
- 未決: 後続タスクで決める事項

アカウント ID、ARN、リソース名が未決の箇所は、プレースホルダーを使う。本書のポリシー JSON は設計案であり、構築前の検証が終わるまで実装可能な確定値として扱わない。

## 1. 目的・適用範囲

| 項目 | 内容 |
|---|---|
| 目的 | 最小権限と通信の許可を残し、不要な到達経路を残さない理由を示す |
| 対象範囲 | 一次開発の学習環境。Staging と Production は学習用の疑似環境 |
| 対象外 | AWSリソースの作成、権限の実変更、Terraform、GitHub Actions 実装、アプリの Admin / Staff 認可、Local の秘密情報管理、環境の物理分離の確定 |
| 後続 | BD-007 計算と保存、BD-008 費用、BD-009 環境分離、BD-013 認証、BD-014 認可、BD-018 バックアップ、BD-019 監視、BD-020 CI/CD |
| 承認 | 本書は Draft である。既存の承認済み文書は更新していない |

IAM は、誰が AWS リソースを操作してよいかを決める。Security Group は、どの通信を通してよいかを決める。アプリケーションの Admin と Staff は、IAM とは別の権限である。方式は BD-013、詳細は BD-014 で扱う。

## 2. 前提条件・制約

### 2.1 承認済みの前提

- 範囲の正本はスコープ 0.4 である。
- IAM は操作に必要な権限だけを持つ。NFR-SEC-005
- AWS の管理者は MFA を使う。NFR-SEC-006。AWS 利用開始前の必須である。
- 秘密情報を Git に置かない。NFR-SEC-007
- CI/CD で長期の AWS アクセスキーを使わない。NFR-SEC-008
- DB をインターネットへ直接公開しない。NFR-SEC-003
- 外部公開前に HTTPS を使う。NFR-SEC-001
- AWS 停止中も CI を実行できる。NFR-CICD-001
- Staging は自動デプロイ、Production は手動承認。NFR-CICD-002
- 承認なしに課金リソースを起動しない。NFR-CICD-004
- AWS は学習時だけ稼働し、停止が通常状態である。
- 月額予算は 5,000円以内である。
- リージョンは東京である。
- EC2 1台、RDS Single-AZ、ALB、NAT Gateway、Session Manager、Secrets Manager、ECR、OIDC、CloudTrail は BD-003 の承認済み選定である。
- Next.js と FastAPI は、同一 EC2 上の別コンテナである。BD-004
- VPC、サブネット、経路は BD-005 の設計値を参照する。BD-005 本文の Status は Draft のまま残す。

### 2.2 公式制約

- IAM Identity Center の Permission Set は、組織インスタンスで使える。アカウントインスタンスは Permission Set と、AWS アカウントへのサインインを提供しない。
- 組織インスタンスは、AWS Organizations の管理アカウントで有効にする。
- IAM Identity Center の MFA は、Identity Center の認証設定で行う。Permission Set 単位では強制できない。外部 IdP を使う場合、MFA は IdP 側が管理する。
- `ecr:GetAuthorizationToken` は、リポジトリ単位の Resource 指定をサポートしない。
- Secrets Manager の秘密値がカスタマー管理キーで暗号化されている場合、`GetSecretValue` に加えてそのキーへの `kms:Decrypt` が必要になる。AWS 管理キー `aws/secretsmanager` の場合、呼び出し側の `kms:Decrypt` は不要である。
- CloudWatch Logs の `CreateLogStream` と `PutLogEvents` は、ログストリームの ARN で認可する。
- コンテナ環境で IMDSv2 を必須にする場合、hop limit 1 ではメタデータ応答がコンテナまで届かないことがある。AWS は hop limit 2 を案内している。
- GitHub Actions の OIDC では、Trust Policy で `token.actions.githubusercontent.com:sub` または `job_workflow_ref` を評価する。AWS は、この条件が無い Trust Policy の作成または更新を拒否する。GitHub 向け Role 作成ページは、`sub` の評価を書いている。本書の Trust Policy 案は `sub` を使う。
- 2026-07-15 より後に作成した GitHub リポジトリは、OIDC の `sub` に所有者 ID とリポジトリ ID を含む。
- AWS の OIDC / GitHub 条件キーには、`aud`、`sub`、`actor`、`actor_id`、`repository`、`repository_id`、`repository_owner_id`、`ref`、`environment`、`workflow`、`job_workflow_ref`、`enterprise_id` がある。`event_name` は GitHub トークンにはあるが、AWS の GitHub 条件キー一覧には見当たらない。
- GitHub の Required reviewers は、Free / Pro / Team では Public リポジトリ向けである。Private または Internal で使うには Enterprise が必要である。
- Private リポジトリで Environment 自体を使うには、個人なら GitHub Pro、組織なら GitHub Team 以上が必要である。
- `workflow_dispatch` は、人がワークフローを開始する手動実行である。承認ゲートではない。

### 2.3 既存文書との扱い（旧版作成時点の履歴。現行状態は最新版一覧）

| 文書 | 現行の記述 | 本書での扱い |
|---|---|---|
| BD-005 0.2 | Status は Draft。Issue #22 は CLOSED。PR #51 は MERGED | Security Group は責任者の指示により正式採用する。BD-005 本文の正式承認は本書では行わない。承認後に参照版を揃える |
| BD-004 0.3 | ポート 3000、8000、5432 は候補 | 通信設計の値として使う。BD-004 本文は更新しない |
| 計画書 1.1 | 初回構成候補にリバースプロキシがある | BD-004 以降は Nginx を一次開発で採用しない。計画書は更新しない |
| BD-003 0.3 | ACM の証明書検証方法は BD-006、BD-009 | 今回の確定事項に含まれないため、未決のまま残す |
| GitHub | 本リポジトリは Public。所有者は個人アカウント。作成日は 2026-12-12。OIDC の `sub` 接頭辞は `repo:YuyaK0409@172795355/Inventory-Management--System@1493544680` | 契約プランは確認できなかった。仮定しない。完全な `sub` は構築時に再確認する |

## 3. セキュリティ設計方針

決定済みの方針は次のとおりである。

- 最小権限とする。
- 長期アクセスキーは原則発行しない。
- ルートユーザーは日常作業に使わない。Management root MFA必須、メンバーroot認証情報なし・集中管理を基本とする。
- 構築、運用、参照の権限を分ける。
- Staging と Production の権限を分ける。
- AWS の起動と停止は、開発者が明示的に操作する。
- CI/CD による無断起動を許可しない。
- AWS 停止中の CD は保留する。

提案として、IAM の読み方を次のとおり整理する。

| 用語 | 意味 |
|---|---|
| Trust Policy | 誰がその Role を引き受けてよいかを決める。Principal と Condition を書く |
| Permissions Policy | 引き受けたあと、何をしてよいかを決める。Action、Resource、Condition を書く |
| Principal | 操作する主体。IAM ユーザー、Role、AWS サービス、OIDC Provider など |
| Action | 許可または拒否する API 操作 |
| Resource | 操作の対象。ARN または、リソース指定できない API では `*` |
| Condition | 許可または拒否が成立する条件。OIDC の `sub`、MFA、送信元など |
| Explicit Deny | 明示的な拒否。Allow より優先する |
| Implicit Deny | 許可が無い状態。既定では拒否になる |

権限拡大を避けるため、次を守る。

- IAM の作成・変更権限は、日常運用の Role に付けない。
- `iam:PassRole` は、渡してよい Role に限定する。`Resource: "*"` にしない。
- デプロイ Role に、インフラの起動・停止・作成・削除を付けない。
- Systems Manager で任意コマンドを実行できる権限は、Role の権限を超えた操作につながる。対象インスタンスと実行できる文書を限定する。

直接権限と間接権限は次のとおり区別する。

| 種類 | 意味 | 例 |
|---|---|---|
| 直接権限 | IAM Policy が AWS API を許可する | ECR 取得、秘密情報取得、ログ送信 |
| 間接権限 | ホストや Session Manager を経由して、IAM に書いていない操作ができる | `ssm-user` の sudo、任意の SSM 文書、侵害されたアプリコードによる Role 利用 |

IAM Policy を絞っても、ホスト上の OS 権限やアプリコード経由で、同じ Role の一時認証情報が使われ得る。

## 4. IAM全体構成図

次図は将来構成の提案である。矢印は認証と権限の関係を示す。人の3役割は論理区分で、実際のアカウント別Set/グループと初期割当は§5・環境設計を正とする。Production資源/Roleは初期未構築・人の割当なし。

```mermaid
flowchart TB
  learner["学習者"]
  root["ルートユーザー。日常作業に使わない"]
  idc["IAM Identity Center"]
  admin["InfraAdmin（論理役割）"]
  operator["Operator（論理役割）"]
  readonly["ReadOnly（論理役割）"]

  subgraph aws["AWS アカウント"]
    stgEc2["inventory-staging-ec2-role"]
    prdEc2["inventory-production-ec2-role"]
    stg["inventory-staging-deploy-role"]
    prd["inventory-production-deploy-role"]
    secrets["Secrets Manager。環境ごとに分ける"]
    ecr["ECR。環境ごとに分ける"]
    logs["CloudWatch Logs。環境ごとに分ける"]
    ssm["Systems Manager"]
  end

  gha["GitHub Actions"]
  oidc["GitHub OIDC Provider"]

  learner -->|MFA 付きサインイン| idc
  idc --> admin
  idc --> operator
  idc --> readonly
  gha -->|OIDC。CD ジョブだけ| oidc
  oidc --> stg
  oidc --> prd
  stgEc2 --> secrets
  stgEc2 --> ecr
  stgEc2 --> logs
  stgEc2 --> ssm
  prdEc2 --> secrets
  prdEc2 --> ecr
  prdEc2 --> logs
  prdEc2 --> ssm
  stg --> ecr
  prd --> ecr
  stg --> ssm
  prd --> ssm
```

図の読み方は次のとおりである。

- 学習者の AWS 操作は、IAM Identity Center 経由とする。
- ルートユーザーは図の外側に置き、日常作業の経路にしない。
- GitHub Actions は、AWS を使う CD ジョブだけが OIDC で Role を引き受ける。
- EC2 上のアプリは、Instance Profile 経由の一時認証情報を使う。
- Staging と Production の EC2 Role は論理的に分ける。
- Staging と Production のデプロイ Role は分ける。
- 物理的な環境分離と EC2 の台数は BD-009 で決める。

## 5. 開発者の認証・Permission Set設計

決定済み:

- IAM Identity Center を使う。
- 構築、運用、参照の権限を分離する。
- Permission Set をアカウント・用途ごとに設計する。
- MFA を使う。
- ルートユーザーは日常作業に使わない。
- Management root MFA必須。メンバーrootは認証情報なし・集中管理、例外時のみ承認・時限付き回復・保護・監査・再保護。
- 長期アクセスキーは原則発行しない。

論理役割（従来の名称案は用途区分として維持）:

| 論理役割 | 用途 |
|---|---|
| InfraAdmin | 構築、削除、IAM 変更など、権限を強くする作業 |
| Operator | 起動、停止、Session Manager、ログ確認などの通常運用 |
| ReadOnly | 参照 |

決定済み（F02 A）：アカウント×役割ごとにPermission Setと専用グループを分離する（Inventory-Mgmt-ReadOnly、Inventory-Staging-Operator等）。名称・割当・初期Production全未割当は [BD-024準備計画 §3](aws-management-foundation-plan.md) と [環境設計 §7](environment-design.md) を正とする。

- 日常作業は割当先のOperator/ReadOnlyを使う。
- InfraAdminは対象構築・削除・権限変更が必要な時だけ限定承認で使う。Managementのroot/OrganizationAccountAccessRoleは初期・復旧に限定し、日常使用しない。
- MFA は Identity Center の認証設定で必須にする。方式の詳細は構築前に決める。
- Permission Set を使う前提として、IAM Identity Center の組織インスタンスを使う。
- 長期の IAM ユーザーアクセスキーは作らない。

未決:

- Organizations と Identity Center 組織インスタンス、内蔵ディレクトリは BD-009 で決定済み（BD-006-TBD-001 / 002）。実設定は未実施。
- Permission Set各1hは方針決定済み。設定・実セッション確認はBD-006-TBD-003。
- MFA 必須・パスキー等優先は方針決定済み。登録方式・復旧・実設定はBD-006-TBD-004（NFR-SEC-006）。

## 6. IAM Role一覧

| 名称案 | 信頼する主体 | 用途 | 区分 |
|---|---|---|---|
| inventory-staging-ec2-role | `ec2.amazonaws.com` | Staging の EC2 上のアプリと SSM Agent | 提案の名称案 |
| inventory-production-ec2-role | `ec2.amazonaws.com` | Production の EC2 上のアプリと SSM Agent | 提案の名称案 |
| inventory-staging-deploy-role | GitHub OIDC | Staging の承認済み SSM Document によるデプロイのみ | 決定済みの名称案 |
| inventory-production-deploy-role | GitHub OIDC | Production の承認済み SSM Document によるデプロイのみ | 決定済みの名称案。BD-020 A4 の6条件を確認するまで通常運用で有効化しない |
| Shared ECR Push Role | GitHub OIDC | Shared ECR登録のみ、Deploy Roleと分離 | BD-020 |
| Shared 記録 Role（候補・Staging検証・Production実行の各Role） | GitHub OIDC | 自区分の新規作成・必要な参照、無条件上書き・削除不可 | BD-020 A2 |
| 環境別バックアップ保護更新・期限削除・復元 Role | 承認された各処理主体 | 相互分離、通常EC2 Roleにprotected削除を付与しない | BD-018 |
| 環境別独立監視 Lambda Role / Scheduler Role | Lambda / Scheduler | 自環境参照・通知・ログ・Heartbeat / 対象Lambda起動のみ | BD-019 |
| Permission Set が作る Role | IAM Identity Center | 開発者のサインイン後の権限 | Identity Center が管理する |

Instance Profile の名称は、構築時に Role と対応付ける。本書では `inventory-staging-ec2-instance-profile` と `inventory-production-ec2-instance-profile` を案とする。BD-009 の決定どおり環境別 EC2 とし、初期は各環境単一サーバー。

## 7. Trust Policy設計

Trust Policy は、Role を誰が引き受けられるかを決める。Permissions Policy とは別に書く。

### 7.1 EC2 Role

決定済み: EC2 サービスを信頼する。Staging と Production で Role を分けても、Trust Policy の Principal は同じ `ec2.amazonaws.com` とする。

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": { "Service": "ec2.amazonaws.com" },
      "Action": "sts:AssumeRole"
    }
  ]
}
```

### 7.2 GitHub OIDC Role

決定済み: 対象リポジトリと実行条件を限定する。AWS STS による一時認証情報を使う。

提案の Condition:

- `token.actions.githubusercontent.com:aud` は `sts.amazonaws.com`
- `token.actions.githubusercontent.com:sub` は、確認済みの immutable 接頭辞と実行条件に限定する
- 補助条件として `repository_id`、`repository_owner_id`、`ref`、`environment`、`workflow` を使える
- ジョブが Environment を参照する場合、GitHub の `sub` は Environment 形式になる
- Environment が利用できない場合は代替方式を採用せず、影響するデプロイを保留する（第11節、BD-022 STEP 7-B A）
- `event_name` は AWS の GitHub 条件キー一覧に見当たらないため、Trust Policy だけで `workflow_dispatch` を強制できるとは書かない

2026-12-19 時点の確認結果:

- リポジトリ作成日は 2026-12-12 である。2026-07-15 より後である
- GitHub API では `use_immutable_subject` が true である
- `sub` 接頭辞は `repo:YuyaK0409@172795355/Inventory-Management--System@1493544680` である
- 完全な `sub` は、Environment やブランチの使い方で変わる。構築時に再確認するまで、Trust Policy は確定値としない

Environment を使える場合の Staging の例。次は設計案であり、確定値ではない。

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Federated": "arn:aws:iam::<ACCOUNT_ID>:oidc-provider/token.actions.githubusercontent.com"
      },
      "Action": "sts:AssumeRoleWithWebIdentity",
      "Condition": {
        "StringEquals": {
          "token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
          "token.actions.githubusercontent.com:sub": "repo:YuyaK0409@172795355/Inventory-Management--System@1493544680:environment:staging",
          "token.actions.githubusercontent.com:repository_id": "1493544680",
          "token.actions.githubusercontent.com:repository_owner_id": "172795355",
          "token.actions.githubusercontent.com:ref": "refs/heads/main"
        }
      }
    }
  ]
}
```

Production は `environment:production` に置き換える。Production 用 Role は、BD-020 A4 の6条件を確認するまで通常運用で有効化しない。

Environment を利用しない旧案では Staging と Production の `sub` が同一の main ブランチ形式となり、Trust Policy で環境間を分離できないため採用しない。workflow_dispatch は承認ゲートではなく、これのみで Production の引き受けを制限しない。Environment 利用不可時は影響するデプロイを保留し、代替方式を設計・使用しない（BD-022 STEP 7-B A）。利用可能に戻った後、環境・Role・main・検証済み Digest を再確認し、Staging は再検証後に再開、Production は改めて手動判断し A4 の6条件を維持する。

## 8. Permissions Policy設計

カスタマー管理ポリシーを基本にする。AWS 管理ポリシーは学習用の比較対象とし、そのまま最終権限にはしない。

### 8.1 ワイルドカードが必要な理由

| Action | Resource | 理由 |
|---|---|---|
| `ecr:GetAuthorizationToken` | `*` | レジストリ認証トークンの取得は、リポジトリ ARN を Resource に取れない |
| Systems Manager の管理通信の一部 | `*` | 管理対象ノードの登録やメッセージ API が、インスタンス ARN を Resource に取れない |
| 一部の Describe / List | 必要に応じて `*` | 一覧 API がリソース指定を受けないことがある |

ワイルドカードを使う文は、Action を必要な操作に限定する。

### 8.2 EC2 Role の権限案

対象サービスと必要な操作は決定済みである。次の Action は提案である。Staging と Production で Role を分け、Resource も環境ごとに分ける。

| 対象 | 許可する操作の案 | Staging Role の Resource 案 | Production Role の Resource 案 |
|---|---|---|---|
| ECR | `ecr:GetAuthorizationToken` | `*`。上記の理由による | `*`。上記の理由による |
| ECR | `ecr:BatchGetImage`、`ecr:GetDownloadUrlForLayer`、`ecr:BatchCheckLayerAvailability` | Shared Services の指定リポジトリのみ（読取） | Shared Services の指定リポジトリのみ（読取） |
| Secrets Manager | `secretsmanager:GetSecretValue` | Staging の対象シークレットだけ | Production の対象シークレットだけ |
| KMS | `kms:Decrypt` | カスタマー管理キーを使う場合だけ。方式は未決 | 同じ |
| CloudWatch Logs | `logs:CreateLogStream`、`logs:PutLogEvents` | Staging のロググループ配下。事前作成し、`CreateLogGroup` は付けない | Production のロググループ配下。同じ |
| Systems Manager | SSM Agent の管理通信に必要な操作 | 公式の管理ポリシーを比較したうえで、カスタマー管理ポリシーへ落とす | 同じ |
| S3 | `s3:PutObject`、`s3:AbortMultipartUpload`、保存確認用 `s3:GetObject`、`s3:GetObjectVersion` | 自環境バックアップバケットの daily/ のみ | 同じ（Production の daily/ のみ） |

許可しないもの:

- 不要な AWS リソースの作成・削除
- IAM 変更
- 他環境の秘密情報取得
- ECR へのイメージ登録
- 課金リソースの起動・停止

Systems Manager について、AWS 管理ポリシー `AmazonSSMManagedInstanceCore` は Session Manager と Run Command の受信に使える。ただし Resource が `*` であり、含まれる操作も広い。初期学習では比較対象とし、最終は必要な操作だけを書いたカスタマー管理ポリシーとする案とする。

### 8.3 デプロイ Role の権限案

決定済み: Build/ECR登録専用 Role（Shared Services）と環境別 Deploy Role を分離する。Deploy Role は登録権限を持たない。IAM 変更やインフラの無断起動・停止・作成・削除を許可しない。

| 対象 | Staging Role | Production Role |
|---|---|---|
| ECR トークン取得 | 不要。取得は EC2 Role | 不要。取得は EC2 Role |
| ECR 登録 | 禁止。Shared Services の Build Role のみ | 禁止。Shared Services の Build Role のみ |
| ECR 取得 | 許可しない。取得は `inventory-staging-ec2-role` が行う | 許可しない。取得は `inventory-production-ec2-role` が行う |
| SSM SendCommand | Staging の対象インスタンスと、許可した文書だけ。実行パラメータも文書側で固定する | Production の対象インスタンスと、許可した文書だけ。同じ |
| SSM 文書の作成・変更 | 許可しない | 許可しない |
| IAM 変更 | 許可しない | 許可しない |
| EC2 / RDS / ALB / NAT の起動・停止・作成・削除 | 許可しない | 許可しない |
| 他環境の Role 引き受け | 許可しない | 許可しない |
| `iam:PassRole` | 付けない | 付けない |

`iam:PassRole` は、構築時に Instance Profile を EC2 へ渡す作業で必要になり得る。その場合も、渡せる Role を `inventory-staging-ec2-role` と `inventory-production-ec2-role` に限定し、対象アカウントのInfraAdminにだけ付ける案とする。デプロイ Role には付けない。

### 8.4 Permission Set の権限案

以下は論理役割の一般上限であり、一律の許可Policyではない。アカウント別Permission Set・グループごとに必要な操作のみ許可する。Management Operatorなし、Shared OperatorはECR一覧のみ、Mgmt ReadOnlyは組織/費用のみ。Productionは初期全未割当。具体Policy・ARN・タグ・依存APIと合成権限の否定試験は対象段階の実行前・構築後ゲートで分離。

| 操作 | InfraAdmin | Operator | ReadOnly |
|---|---|---|---|
| リソース参照 | 可 | 可 | 可 |
| ログ参照 | 可 | 可 | 可 |
| Session Manager | 可 | 可 | 不可 |
| SSM SendCommand | 構築時だけ。対象インスタンスと許可文書に限る | 不可 | 不可 |
| SSM 文書の作成・変更 | 構築時だけ | 不可 | 不可 |
| EC2 / RDS の起動・停止 | 可 | 可 | 不可 |
| ALB / NAT Gateway の作成・削除 | 可 | 不可 | 不可 |
| IAM / Permission Set の変更 | 可 | 不可 | 不可 |
| 秘密情報の値の参照 | 構築時に必要な場合だけ | 不可 | 不可 |
| 長期アクセスキーの発行 | 不可 | 不可 | 不可 |

秘密情報の値を日常運用で人が読む必要は、原則として置かない。アプリは、その環境の EC2 Role で取得する。

## 9. AWS STS・一時認証情報

決定済み:

- EC2 は一時的な認証情報を使う。
- GitHub Actions は AWS STS による一時的な認証情報を使う。
- AWS の長期アクセスキーを GitHub Secrets に保存しない。

提案:

- EC2 は IMDSv2 経由で Role の一時認証情報を取る。
- GitHub Actions は OIDC トークンを `AssumeRoleWithWebIdentity` に渡し、一時認証情報を取る。
- 一時認証情報の有効期限は、作業に足りる短い時間にする。具体値は構築前に決める。BD-006-TBD-005
- AWS を使わない CI 処理には、AWS 認証を付与しない。

## 10. EC2のInstance Profile設計

決定済み:

- Instance Profile を利用する。
- Trust Policy で EC2 サービスを信頼する。
- 一時的な認証情報を使用する。
- 最小権限の Permissions Policy を設定する。
- IMDSv2 を使用する方針とし、コンテナからのアクセス要件を確認する。

公式資料の確認結果:

- IMDSv2 では、メタデータ取得にトークンが必要である。
- hop limit は、PUT 応答が届くネットワークホップ数である。
- コンテナ環境で IMDSv2 を必須にし、hop limit が 1 だと、コンテナからの取得が失敗することがある。
- AWS は、コンテナを載せる場合の hop limit を 2 と案内している。

提案:

- `HttpTokens=required` とし、IMDSv2 を必須にする。
- IMDSv2 必須、HttpTokens=required、hop limit 2（BD-006-TBD-014、STEP 8-C A）。ホストの SSM・ECR・ログ等を維持し、AWS 認証情報が不要なコンテナ（Next.js 等）から IMDS への到達をホスト側制御で遮断する設計・否定試験を構築前に確定。必要主体の取得成功、不要主体の取得拒否、IMDSv1拒否、再起動後も制御維持を検証し、失敗時は公開・配布を保留。単一ホストの Role 共有・管理者や侵害された許可主体からの間接権限は残存リスクであり、完全分離ではない。
- アプリが AWS API を呼ぶ場合も、長期キーではなく Role の一時認証情報を使う。

比較案:

| 案 | hop limit | 意味 | 扱い |
|---|---|---|---|
| A | 2 | 必要な主体のみ利用・不要主体遮断を設計検証 | STEP 8-C A採用 |
| B | 1 | ホストが秘密情報を取得し、コンテナへ渡す | 不採用 |

制約と許容する残存リスク:

- hop limit 2 単独では同一EC2上の両コンテナがRoleの認証情報を取得し得る。不要主体への遮断を実設定・否定試験で確認する。
- IAM Role と Security Group だけでは、コンテナ単位の完全な分離はできない。
- デプロイしたアプリケーションコードが侵害されると、その環境の EC2 Role 権限を使われ得る。
- この制約は、一次開発の単一 EC2 構成で許容する。コンテナ単位の Role 分離は、将来の Fargate 移行時に見直す。
- BD-009で別アカウント・別EC2に決定済み。両環境を同一ホストに載せない。

## 11. GitHub Actions・OIDC設計

決定済み:

- OIDC を使う。
- AWS の長期アクセスキーを GitHub Secrets に保存しない。
- Trust Policy で対象リポジトリと実行条件を限定する。
- AWS STS による一時的な認証情報を使う。
- AWS を使わない CI 処理には AWS 認証を付与しない。
- AWS が停止していても CI を実行できる設計とする。
- Staging は自動デプロイを基本とする。
- Production は責任者の手動 Go/No-Go 判断後にデプロイする（別人の承認とは区別）。
- AWS 停止中の CD は保留する。
- CI/CD による無断起動を許可しない。

提案:

- OIDC Provider の URL は `https://token.actions.githubusercontent.com` とする。
- Audience は `sts.amazonaws.com` とする。
- `id-token: write` は、AWS 認証が必要なジョブだけに付ける。
- Staging の自動デプロイは、AWS が起動しているときに限る。停止中は保留する。
- Trust Policy の `sub` は、確認済みの immutable 接頭辞 `repo:YuyaK0409@172795355/Inventory-Management--System@1493544680` を使う。完全な値は構築時に再確認する。
- Production の Trust Policy は、Production 用の実行条件に限定する。
- Production の正式な承認方式が決まるまで、Production 用 Role を有効化しない。
- `workflow_dispatch` は手動実行であり、承認ゲートではない。

### 11.1 GitHub Public リポジトリとリリース制御

確認結果:

- 本リポジトリは Public である。個人学習の Production は責任者の手動リリース判断と OIDC・検証済み Digest で制御し、第三者承認とは区別する。
- 所有者は個人アカウントである。
- 契約プランは確認できなかった。
- Required reviewers は、Free / Pro / Team では Public リポジトリ向けである。Private で使うには Enterprise が必要である。
- Private で Environment を使うには、個人なら Pro 以上が必要である。
- Environment が使える場合でも、Required reviewers が使えるとは限らない。

### 11.2 手動実行と手動承認

| 方式 | 意味 | 本リポジトリでの扱い |
|---|---|---|
| `workflow_dispatch` | 人がワークフローを開始する。手動実行 | 利用できる。承認ゲートではない |
| Environment の Required reviewers | ジョブ開始前に承認を待つ。手動承認 | プラン次第。未確認 |
| 保護ブランチのレビュー | マージ前の確認 | Production デプロイの承認そのものではない |

手動実行は、開始する人が自分で起動することである。手動承認は、開始後に別の確認を待つことである。個人学習では承認者と実行者が同一になり得る。その場合でも、無断の自動実行とは区別する。

### 11.3 Environment・承認機能が利用できない場合

BD-020 第15節を正本とする。Environment が利用可能で Required reviewers のみ利用不可の場合、A1/D9 の個人学習における手動判断と実行記録を維持する（別人による承認ゲートではない）。Production Deploy Role は A4 の6条件を確認するまで通常運用で有効化しない。Environment 利用不可時は影響するデプロイを保留し、代替方式を設計・使用しない（BD-022 STEP 7-B A）。利用可能に戻った後、環境・Role・main・検証済み Digest を再確認し、Staging は再検証後に再開、Production は改めて手動判断し A4 の6条件を維持する。

## 12. OIDC認証シーケンス図

次図は提案である。CI 専用ジョブはこの流れに入らない。

```mermaid
sequenceDiagram
  actor User as 学習者
  participant GHA as GitHub Actions
  participant OIDC as GitHub OIDC
  participant STS as AWS STS
  participant Role as デプロイ Role
  participant ECR as Amazon ECR
  participant SSM as Systems Manager
  participant EC2 as EC2

  User->>GHA: Staging は自動。Production は手動実行または承認後
  GHA->>GHA: CI が成功していることを確認
  GHA->>OIDC: OIDC トークンを要求
  OIDC-->>GHA: JWT。sub と aud を含む
  GHA->>STS: AssumeRoleWithWebIdentity
  STS->>STS: Trust Policy の aud と sub を検証
  STS-->>GHA: 一時認証情報
  GHA->>GHA: 検証済み Shared ECR Digest とリリース記録を確認
  GHA->>SSM: 対象インスタンスへ許可した文書だけを送る
  SSM->>EC2: デプロイ手順を実行
  EC2->>ECR: 対象リポジトリからイメージを取得
```

図の読み方は次のとおりである。

- AWS が停止しているときは、この CD を実行しない。
- デプロイ Role は、EC2 や RDS を起動しない。
- EC2 のイメージ取得は、デプロイ Role ではなく、その環境の EC2 Role が行う。

## 13. Staging・Productionの権限分離

決定済み:

- Staging と Production のデプロイ Role を分離する。
- Staging と Production の EC2 Role も論理的に分離する。
- 対象環境のリソースに権限を限定する。
- Staging は自動デプロイを基本とする。
- Production は責任者の手動 Go/No-Go 判断後にデプロイする（別人の承認とは区別）。
- 正式な承認方式は BD-020 で決定する。
- 環境の物理的な分離方法は BD-009 で決定する。

提案:

- ECR リポジトリ、Secrets Manager のシークレット、ロググループ、EC2 を環境ごとに分ける。
- Staging Role は Production のリソースを操作できない。
- Production Role は Staging のリソースを操作できない。
- 同一アカウントに両環境を置く場合でも、Role と Resource ARN で分ける。アカウントを分けるか、EC2 を環境ごとに置くかは BD-009 で決める。
- 同一ホストに両環境を載せる場合、EC2 Role の論理分離だけでは秘密情報を分けられない。

Systems Manager Run Command を使う場合の決定済み方針:

- 対象インスタンスと実行可能なドキュメントを限定する。
- 任意コマンドの実行による権限拡大リスクを考慮する。

提案:

- `AWS-RunShellScript` のように任意コマンドを渡せる文書は使わない。
- カスタム文書に、取得するイメージ、対象 Compose、再起動手順を固定する。
- SSM Agent は高い OS 権限で動く。任意コマンドを許すと、デプロイ Role に無い操作もホスト上で実行できる。
- `ssm:SendCommand` では、文書 ARN と対象インスタンス ARN の両方を限定する。
- カスタム文書の作成・変更権限は、対象アカウントのInfraAdminの構築作業に限る。
- デプロイ Role は、許可した文書と、その文書が受け取るパラメータだけを実行できる。任意パラメータでコマンドを差し替えられないようにする。

## 14. 秘密情報管理

決定済み:

- AWS 上では Secrets Manager を利用する。
- 秘密情報をソースコード、GitHub、Docker イメージ、ログに出力しない。
- Staging と Production の秘密情報を分離する。
- 秘密情報の取得者を限定する。
- 暗号化方式、KMS キー、ローテーション方針は既存の未決事項との整合性を維持する。
- Local 環境の秘密情報管理は別途設計する。

管理対象として検討するもの:

| 秘密情報 | 扱い |
|---|---|
| DB 接続情報 | 管理対象とする |
| アプリ認証 | FastAPI＋PostgreSQLセッション、JWT署名鍵・Cognito・Redisは初期不採用（BD-014） |

提案:

- 取得できる主体は、その環境の EC2 Role に限る。Staging は `inventory-staging-ec2-role`、Production は `inventory-production-ec2-role` とする。
- デプロイ Role には、秘密情報の値の取得を付けない。
- 開発者の ReadOnly と Operator には、秘密情報の値の参照を付けない。
- シークレット名は環境を含める。例: `inventory/<environment>/db`。正式名は構築前に決める。
- ローテーションの実施有無と周期は、BD-007 の暗号化方針と合わせて決める。BD-006-TBD-006

暗号化:

- 保存データとバックアップの暗号化は必須である。NFR-SEC-002
- EBS aws/ebs、RDS aws/rds、S3 SSE-S3 は決定済み BD-007。Secrets Managerのキー詳細・ローテーションは構築前/運用設計。
- カスタマー管理キーを使う場合だけ、対象 Role にそのキーの `kms:Decrypt` を足す。

## 15. Security Group設計

BD-005 の設計案を正式採用する。ポートの設計値は、Next.js `3000`、FastAPI `8000`、PostgreSQL `5432` とする。

デフォルト Security Group は使わない。新規作成時に付くアウトバウンド全許可は、設計上必要な許可ルールへ置き換える。

VPC のネットワーク分割と、IAM の権限管理は役割が違う。サブネットと経路は到達できる場所を分け、Security Group は通す通信を分け、IAM は AWS API を呼べる主体を分ける。

同一 EC2 上の Next.js と FastAPI では、IAM Role と Security Group だけで完全なコンテナ単位の分離はできない。ホスト内のコンテナ間通信は、Security Group の対象外である。

### 15.1 ALB（alb-sg）

| 方向 | 許可 | 相手 | 備考 |
|---|---|---|---|
| Inbound | TCP 443 | `0.0.0.0/0` | 外部公開時の HTTPS。独自ドメインと証明書の検証後に使う |
| Inbound | TCP 80 | `0.0.0.0/0` | HTTPS へリダイレクトする。業務通信には使わない |
| Outbound | TCP 3000 | app-sg | 画面とヘルスチェック |
| Outbound | TCP 8000 | app-sg | `/api/*` とヘルスチェック |

ALB の Security Group は、リスナーとヘルスチェックのポートについて、両方向の通信を許可する必要がある。アウトバウンドは 3000 と 8000 の送信だけにする。ヘルスチェックは BD-005/BD-022 の確定値（Next.js GET /health（3000）、FastAPI GET /api/v1/health（8000）、HTTP 200 のみ成功、間隔60秒、タイムアウト5秒、3回連続失敗で異常、異常から2回連続成功で正常復帰）。

### 15.2 EC2（app-sg）

| 方向 | 許可 | 相手 | 備考 |
|---|---|---|---|
| Inbound | TCP 3000 | alb-sg | Next.js |
| Inbound | TCP 8000 | alb-sg | FastAPI |
| Outbound | TCP 5432 | db-sg | RDS |
| Outbound | TCP 443 | `0.0.0.0/0` | NAT Gateway 経由の AWS API 等、S3 Gateway Endpoint 経由の S3 |

- パブリック IP を割り当てない。
- SSH 用の 22 番ポートを開放しない。
- 管理アクセスは Session Manager を使う。
- 同一 EC2 上の 3000 と 8000 は、どちらも alb-sg から受ける。
- アウトバウンドは 5432 と 443 の送信だけにする。

### 15.3 RDS（db-sg）

| 方向 | 許可 | 相手 | 備考 |
|---|---|---|---|
| Inbound | TCP 5432 | app-sg | FastAPI からの DB 接続 |
| Outbound | 新規の外向き通信は原則許可しない | なし | ステートフルな戻り通信は Security Group が通す |

Publicly Accessible は無効にする。インターネットから RDS へ直接届く経路は置かない。ALB から RDS へ直接つなぐ許可も置かない。

### 15.4 不要な到達経路を残さない理由

| 経路 | 扱い | 理由 |
|---|---|---|
| インターネット → EC2 | 拒否 | 公開入口は ALB に限る。EC2 にパブリック IP を付けない |
| インターネット → EC2 の 22 番 | 拒否 | 管理アクセスは Session Manager を使う |
| インターネット → RDS | 拒否 | DB を直接公開しない。NFR-SEC-003 |
| ALB → RDS | 拒否 | DB 接続は FastAPI だけが行う |
| EC2 → インターネットの 443 以外 | 拒否 | 必要な外向きは AWS API 等の HTTPS に限る |
| RDS → 新規の外向き | 原則拒否 | DB から外へ出る必要がない |
| デフォルト SG の利用 | 使わない | 用途が分かれず、最小権限にならない |
| アウトバウンド全許可の残置 | 置き換える | 不要な送信を残さない |

## 16. NACL設計

決定済み:

- デフォルト NACL を使用する。
- 通信制御の中心は Security Group とする。

デフォルト NACL はステートレスであり、初期状態では IPv4 の入出力を許可する。サブネット単位の拒否は、初期構成では置かない。カスタム NACL は将来の追加学習対象とする。Security Group はステートフルであり、許可した通信の戻りを自動で通す。

## 17. 管理アクセス・Session Manager設計

決定済み:

- EC2 への管理アクセスは Session Manager を使う。
- SSH 用 22 番ポートを開放しない。

利用条件:

- EC2 に SSM Agent が入っていること。
- EC2 に Systems Manager 用の権限を持つ Role があること。
- 管理対象ノードから、次へ HTTPS（443）の送信ができること。
  - `ssm.region.amazonaws.com`
  - `ssmmessages.region.amazonaws.com`
- `ssmmessages` は、Session Manager のセッションチャネル作成に使う。
- `ec2messages` は、東京では互換用の残存経路である。SSM Agent 3.3.40.0 以降は、使える場合 `ssmmessages` を優先する。必須条件からは外す。
- Session Manager の前提条件ページは、今も 3 エンドポイントを書いている。本書は、エンドポイント解説と Agent の障害対応に合わせる。BD-005 本文は更新しない。
- 現行の選定では、この HTTPS 送信は NAT Gateway を通る。
- NAT Gateway を削除しているあいだは、Session Manager では接続できない。

提案:

- 開発者側の Session Manager 利用は、許可された対象環境のInfraAdminとOperatorに限る。
- 開発者の通常運用は Session Manager とし、任意文書の SendCommand は付けない。
- SendCommand はデプロイ Role に限定し、対象インスタンスと許可文書だけにする。
- InfraAdmin が構築時に SendCommand を使う場合も、対象インスタンスと許可文書を限定する。
- 対象インスタンスを限定する。
- 既定の OS ユーザーは `ssm-user` である。初期状態では sudo または管理者権限を持つ。
- Session Manager 通常運用は Run As による限定 OS ユーザー（sudo・Docker ソケット・秘密参照・制御変更不可）。構築・緊急復旧時のみ InfraAdmin が管理者権限を使用し、対象・理由・証跡を記録。ユーザーが存在しない場合は拒否し、通常運用の ssm-user fallback は許容しない。Run As タグ/設定・権限昇格拒否・復旧経路を構築前に確認（BD-006-TBD-013、STEP 8-C A）。
- セッションログの保存先と KMS 暗号化の採否は未決である。BD-006-TBD-007
- KMS、CloudWatch Logs、S3 へのログ保存を使う場合は、対応するエンドポイントへの 443 も必要になる。

## 18. セキュリティ監査・ログ管理

決定済みの選定:

- CloudTrail で AWS 操作の監査記録を残す。
- CloudWatch でログを扱う。

提案:

- IAM の変更、Role の引き受け、秘密情報の取得、Session Manager の開始を、後から追える状態にする。
- 秘密情報、トークン、パスワードをログに出さない。
- アプリログの保存先は、環境ごとのロググループとする。

未決:

- 監査ログに残す操作と保存期間。NFR-TBD-009
- ログ 30日は改善目標であり、適用の詳細は BD-019 で扱う。
- CloudTrail は初期イベント履歴（BD-019 D11、BD-006-TBD-008決定済み）。追加証跡は後続検討。

## 19. 権限一覧・アクセス制御マトリクス

人の3列は論理役割の一般上限。アカウント別の割当・実Policyは§5、§8.4およびBD-024準備計画§3の制限を優先する。環境別サービスRoleは変更しない。

| 操作 | InfraAdmin | Operator | ReadOnly | Staging EC2 | Production EC2 | Staging Deploy | Production Deploy |
|---|---|---|---|---|---|---|---|
| AWS リソースの参照 | 可 | 可 | 可 | 必要な範囲 | 必要な範囲 | 必要な範囲 | 必要な範囲 |
| EC2 / RDS の起動・停止 | 可 | 可 | 不可 | 不可 | 不可 | 不可 | 不可 |
| ALB / NAT の作成・削除 | 可 | 不可 | 不可 | 不可 | 不可 | 不可 | 不可 |
| IAM 変更 | 可 | 不可 | 不可 | 不可 | 不可 | 不可 | 不可 |
| ログ参照 | 可 | 可 | 可 | 不可 | 不可 | 不可 | 不可 |
| Session Manager | 可 | 可 | 不可 | 受信側 | 受信側 | 不可 | 不可 |
| ECR への登録 | 構築時 | 不可 | 不可 | 不可 | 不可 | 不可 | 不可 |
| ECR からの取得 | 可 | 不可 | 不可 | Staging のみ | Production のみ | 不可 | 不可 |
| 秘密情報の値の取得 | 構築時に必要な場合だけ | 不可 | 不可 | Staging のみ | Production のみ | 不可 | 不可 |
| ログ送信 | 不可 | 不可 | 不可 | Staging のみ | Production のみ | 不可 | 不可 |
| SSM SendCommand | 構築時だけ。対象と許可文書に限る | 不可 | 不可 | 受信側 | 受信側 | Staging のみ | Production のみ |
| SSM 文書の作成・変更 | 構築時だけ | 不可 | 不可 | 不可 | 不可 | 不可 | 不可 |
| 他環境リソースの操作 | 当該アカウントの限定割当からは不可（別アカウントの個別承認/専用割当が必要） | 不可 | 不可 | 不可 | 不可 | 不可 | 不可 |

Shared Services・運用Roleの追加権限マトリクス（既存権限一覧を補完、ARN・実検証は構築前）:

| Role | 許可 | 禁止・制限 |
|---|---|---|
| Shared ECR Push | 指定ECR登録 | 環境Deploy・他環境Secrets不可 |
| Shared 候補/検証/実行記録（各Role） | 自区分の新規作成・必要な参照 | 無条件上書き・削除・他区分書込不可 |
| 環境別バックアップ取得 | 自環境daily/取得記録・必要な参照 | protected/削除・他環境不可 |
| 環境別保護更新 | daily/読取・protected/書込 | 期限削除・他環境不可 |
| 環境別期限削除/復元（別Role） | 承認済み期限削除/復元対象のみ | 保護世代の無条件削除・他環境不可 |
| 環境別独立監視Lambda | 自環境Parameter Store/S3取得記録・実状態参照、SNS、ログ、Heartbeat | 業務更新、起動停止、他環境不可 |
| 環境別Scheduler | 対象Lambdaのみ起動 | 他対象・他環境不可 |

通信の許可と拒否は、次表と第15節に従う。BD-005 第12節と同じ到達制御を、本書の正式設計として再掲する。

| 送信元 | 宛先 | ポート | 経路 | 扱い |
|---|---|---|---|---|
| 利用者 | ALB | 443 | IGW → ALB | 許可。HTTPS。外部公開前の検証後 |
| 利用者 | ALB | 80 | IGW → ALB | 許可。HTTPS へリダイレクト |
| ALB | EC2 の Next.js | 3000 | Public → Private App A | 許可。画面とヘルスチェック |
| ALB | EC2 の FastAPI | 8000 | Public → Private App A | 許可。`/api/*` とヘルスチェック |
| ALB | RDS | 5432 | 直接到達 | 拒否 |
| EC2 | RDS | 5432 | Private App A → Private DB A | 許可 |
| EC2 | AWS API 等 | 443 | NAT Gateway → IGW | 許可。Session Manager、ECR API、Secrets Manager、CloudWatch 等 |
| EC2 | S3・ECRレイヤー | 443 | S3 Gateway Endpoint | 許可範囲のみ |
| 学習者 | EC2 | Session Manager | Systems Manager。EC2 からの 443 送信が前提 | 許可。SSH は使わない |
| インターネット | EC2 | 任意 | 直接到達 | 拒否。パブリック IP なし、SG でも受けない |
| インターネット | EC2 | 22 | 直接到達 | 拒否 |
| インターネット | RDS | 5432 | 直接到達 | 拒否。Private DB、Publicly Accessible 無効 |
| RDS | インターネット | 任意 | 新規の外向き | 原則拒否。Private DB に既定経路なし |
| Private App B / Private DB B | 初期の業務通信 | なし | 初期は配置しない | 将来用 |

ECR からイメージを取得するとき、レジストリ本体に加えて、レイヤー取得のための S3 への HTTPS が必要になることがある。S3上のレイヤーは Gateway Endpoint を経由する。IAM では、`GetDownloadUrlForLayer` が返す取得先への通信であり、EC2 Role へ広い S3 権限は付けない。

## 20. 検証方法・テスト項目

設計段階の確認と、構築後の検証を分ける。本書の段階では設計の読み合わせを行う。実リソースでの確認は、承認後の構築時に行う。IAM Policy Simulator で確認できる範囲と、実環境で確認する範囲を分ける。Policy Simulator は IAM の許可と拒否を見る。Security Group、IMDS、Session Manager の OS 権限、実際の OIDC `sub` は実環境で確認する。

### 20.1 設計段階の確認

| 項目 | 確認内容 |
|---|---|
| 権限分離 | 構築、運用、参照が分かれている |
| 日常作業 | ルートユーザーと InfraAdmin を日常作業の既定にしていない |
| 長期キー | CI/CD と EC2 が長期アクセスキーを使わない設計である |
| Trust と Permissions | Role ごとに分けて書いてある |
| OIDC | 対象リポジトリと実行条件を限定している |
| CI | AWS を使わない処理に AWS 認証を付けない |
| 環境分離 | Staging と Production のデプロイ Role と EC2 Role が分かれている |
| 直接権限と間接権限 | IAM の API 権限と、ホスト経由の操作が区別されている |
| Production Role | BD-020 A4 の6条件を確認するまで通常運用で有効化しない方針がある |
| デプロイ Role | 起動・停止・IAM 変更を許可していない |
| SG | BD-005 の採用ルールと一致している |
| 不要経路 | 第15.4節の拒否理由がある |
| コンテナ分離 | 同一 EC2 上では完全分離できないことが書いてある |
| 秘密情報 | Git、イメージ、ログに出さない方針がある |

### 20.2 構築後の検証

| 項目 | 確認内容 |
|---|---|
| MFA | 管理者のSSO認証でMFA必須、Management root MFA、メンバーroot認証情報なし・集中管理を確認。例外回復時はMFA保護・監査・再保護。実試験未実施 |
| ログ参照 | 各アカウントで許可した範囲のみ。Shared OperatorはECR一覧のみ、Mgmt ReadOnlyは費用・組織のみ。ReadOnlyは起動・停止不可 |
| ReadOnly | 起動・停止・Session Manager が拒否される |
| Operator | IAM/Organizations変更・秘密値取得・削除・他環境操作が拒否される。Shared OperatorはECR一覧以外の変更・起動停止・Session Managerが拒否される |
| アカウント別割当 | Mgmt Operatorなし、Production全未割当、専用グループ/Permission Setが他アカウントに割り当てられていない。許可/拒否と権限合成を確認 |
| OIDC | 対象外リポジトリからの引き受けが失敗する。対象外 Environment、main 以外、CI/PR/Staging から Production Role への引き受けが失敗する。Environment が使えない場合はデプロイを保留し、代替Role・長期アクセスキーを使わない。実際の immutable `sub` は実環境で確認する |
| 長期キー | GitHub Secrets に AWS アクセスキーが無い |
| CI | AWS 停止中も CI が実行できる |
| CD 保留 | AWS 停止中は CD が実行されない |
| 無断起動 | デプロイ Role で EC2 / RDS を起動できない |
| ECR 正常系 | EC2 から対象環境の ECR へイメージを取得できる |
| ECR 拒否 | 対象外リポジトリへの登録と取得が失敗する。EC2 から他環境の ECR へアクセスできない |
| 秘密情報の正常系 | EC2 から対象環境のシークレットを取得できる |
| 秘密情報の拒否 | 他環境のシークレット取得が失敗する |
| ログの拒否 | EC2 から他環境のロググループへ送信できない |
| 未許可ワークフロー | 未許可ワークフローから Role を引き受けられない |
| Production 未承認 | Production の未承認デプロイが拒否される。正式な承認方式が決まるまでは Role を有効化しない |
| SendCommand | Operator と ReadOnly は SendCommand できない。デプロイ Role は許可文書以外を実行できない |
| Session Manager の OS 権限 | Session Manager 経由で不要な sudo や他環境の権限を取得できない |
| IMDSv2 | トークン無し取得拒否、hop limit 2、必要主体成功・不要主体拒否、再起動後維持。失敗時公開・配布保留 |
| Run As | 通常運用者のsudo・Dockerソケット・秘密参照・制御変更を拒否、InfraAdmin復旧経路と証跡を確認 |
| SG | 22 番が閉じている。ALB から RDS へ直接届かない |
| DB 非公開 | インターネットから 5432 へ直接届かない |
| EC2 直接到達 | インターネットから EC2 へ直接届かない |
| Session Manager | NAT Gateway があるときに接続できる |
| Policy Simulator | IAM の許可と拒否を確認する。SG、IMDS、OS 権限、実際の `sub` は対象外とする |

## 21. 障害時・認証情報漏洩時の対応方針

提案である。詳細手順は運用設計で書く。漏洩時は、次の順で区別して対応する。

| 段階 | 内容 |
|---|---|
| 1. 新規の Role 引き受けの制限 | Trust Policy を厳しくする、対象 Role の新規引き受けを止める、漏えいした経路のワークフローを止める |
| 2. 発行済みセッションの権限失効 | Role を外す、または権限を絞る。発行済みの一時認証情報は有効期限まで残り得るため、必要ならセッションの取り消しや権限の明示拒否を行う |
| 3. 漏洩した秘密情報の更新 | 対象シークレットを更新し、古い値を無効にする |
| 4. CloudTrail 等による調査 | Role の引き受け、秘密情報の取得、Session Manager、ECR 操作を確認する |
| 5. 安全性確認後の復旧 | 条件と秘密情報を直したあと、対象 Role とデプロイを再開する |

| 事象 | 影響 | 対応方針 |
|---|---|---|
| EC2 Role の一時認証情報漏洩 | その Role の権限で AWS API を呼ばれ得る | 上表の 1 から 5 の順で扱う |
| デプロイ Role の不正引き受け | 対象環境への不正なコマンド実行があり得る | 上表の 1 から 5 の順で扱う |
| OIDC 条件の設定誤り | 想定外のワークフローが Role を引き受け得る | `sub`、`aud`、`repository_id` を直し、不要な実行を止める |
| 秘密情報の漏洩 | DB や署名鍵が使われ得る | 対象シークレットを更新する。ログと Git 履歴を確認する |
| Session Manager 権限の過剰付与 | ホスト上で強い操作をされ得る | 対象 Permission Set とインスタンスを絞る。sudo と Run As も見直す |
| NAT Gateway 削除 | Session Manager と秘密情報取得が失敗する | 管理作業の前に NAT Gateway を残す。BD-005 |

長期アクセスキーは原則発行しない前提である。万一発行した場合は、直ちに無効化し、利用履歴を確認する。

## 22. リスク・制約

既存リスク ID は維持する。本書では新しいリスク ID を付けない。

| 関連 | 内容 | 本書での扱い |
|---|---|---|
| R-002 | 費用超過 | CI/CD による無断起動を許可しない。起動は開発者の明示操作とする |
| R-006 | セキュリティ設定の不備 | 最小権限、MFA、OIDC、秘密情報の分離、SG の限定許可 |
| R-011 | 単一サーバーの障害 | 同一 EC2 上のコンテナは Role も SG も共有する |
| R-012 | データ消失 | 秘密情報とバックアップの権限は、方式確定後に最小化する |
| 学習時間 | 週 5時間未満 | カスタム NACL、Fargate は初期の必須にしない。マルチアカウントは BD-009 により一次から採用する |
| GitHub プラン | Private の承認機能が使えないことがある | Environment 利用不可時はデプロイ保留。代替は採用しない（決定済み） |
| Identity Center | Permission Set には組織インスタンスが必要 | 構築前に確認する |
| 間接権限 | アプリ侵害や sudo により、Role の権限を使われ得る | 残存リスクとして許容し、構築前に IMDS、sudo、文書パラメータを検証する |
| BD-005 | Issue と PR は完了しているが、設計書は Draft | 正式承認は別作業。承認後に参照版を揃える |

## 23. 将来のECS Fargate移行時の権限設計

次は将来候補であり、一次開発では実装しない。

- タスクロールと、イメージ取得・ログ送信用の実行ロールを分ける。
- コンテナ単位で Role を分けられる。
- EC2 Instance Profile と IMDSv2 の hop limit は、Fargate では同じ形では使わない。
- Security Group は、タスクの ENI に付ける形へ変わる。
- Staging と Production の Role 分離は維持する。

## 24. 未決事項

担当はプロジェクト責任者とする。既存 ID は維持する。

### 24.1 本書で設計値として扱った事項

次は、責任者の承認後に BD-006 の設計値とする。文書上の完了は、本書の承認後とする。

| ID | 内容 | 本書での扱い |
|---|---|---|
| BD-003-TBD-005 | Security Group の正式値。CIDR は BD-005 の設計値 | 第15節で正式採用した |
| BD-004-TBD-001 | ポート 3000、8000、5432 | 通信設計の値として使った。BD-004 現行版に反映済み |

### 24.2 後続へ残す事項

| ID | 内容 | 担当 | 決定予定 |
|---|---|---|---|
| BD-003-TBD-003 | 暗号化方式。NFR-SEC-002 | プロジェクト責任者 | 決定済み BD-007：EBS aws/ebs、RDS aws/rds、S3 SSE-S3。実設定は構築前 |
| BD-003-TBD-012 | ドメイン名と取得方針 | プロジェクト責任者 | 外部公開前 |
| BD-003-TBD-013 | DNS 管理方法 | プロジェクト責任者 | 決定済み STEP 8-C A：Route 53。具体値・疎通は外部公開前 |
| BD-003-TBD-014 | ACM の証明書検証方法 | プロジェクト責任者 | 決定済み STEP 8-C A：ACM DNS検証。実証明書は外部公開前 |
| BD-003-TBD-015 | ALB 再作成時の DNS 更新方法 | プロジェクト責任者 | 決定済み STEP 8-C A：環境別Alias更新・HTTPS再検証。手順は構築前 |
| BD-003-TBD-018 | VPC Endpoint を NAT Gateway の補完として使うか | プロジェクト責任者 | 決定済み BD-007：S3 Gateway Endpoint、カスタムポリシー。Interfaceは初期不採用 |
| BD-004-TBD-002 | ALB のパス変換有無とルール | プロジェクト責任者 | 決定済み STEP 8-C A：ALB /api/* 振分・パス変換なし |
| BD-004-TBD-003 | Next.js のサーバー側から FastAPI を呼ぶ経路 | プロジェクト責任者 | 決定済み STEP 8-C A：ブラウザ相対パス・Next.jsサーバーはDocker内部。詳細は実装前 |
| BD-004-TBD-004 | 認証方式、トークン管理、詳細な認可。NFR-TBD-010 | プロジェクト責任者 | 決定済み BD-013/014：PostgreSQLセッション、固定RBAC。契約レビュー済み STEP 8-D/E・ADR-004 Accepted。実装・実試験は後続 |
| BD-004-TBD-009 | Staging と Production のアカウント分離 | プロジェクト責任者 | 決定済み BD-009：4アカウント・別VPC |
| BD-005-TBD-001 | AZ-A / AZ-B の正式名 | プロジェクト責任者 | 構築前 |
| BD-005-TBD-002 | VPC Flow Logs と Reachability Analyzer の採否 | プロジェクト責任者 | 決定済み STEP 8-C A：必要時検討・BD-023費用確認、常時利用はインフラ改善 |
| BD-005-TBD-003 | ALB ヘルスチェック設定 | プロジェクト責任者 | 決定済み BD-022。実設定・検証はPhase 5。SGポートは変更しない |
| NFR-TBD-009 | 監査ログの範囲と保存期間 | プロジェクト責任者 | 部分決定 BD-019：認証認可監査90日必須、その他範囲は責任者が運用設計で確定 |
| NFR-TBD-010 | アプリの認証方式 | プロジェクト責任者 | 決定済み BD-013/014：FastAPI＋PostgreSQLセッション、Cognito/Redisなし |
| NFR-TBD-017 | 保留した CD を起動のたびに再承認するか | プロジェクト責任者 | 決定済み BD-020：Staging再検証後再開、Production改めて手動判断 |
| BD-006-TBD-001 | Organizations と Identity Center 組織インスタンス | プロジェクト責任者 | 決定済み BD-009 |
| BD-006-TBD-002 | Identity Center 内蔵ディレクトリ | プロジェクト責任者 | 決定済み BD-009 |
| BD-006-TBD-003 | Permission Set各1h決定済み、設定・実セッション確認 | プロジェクト責任者 | 構築前 |
| BD-006-TBD-004 | MFA必須・パスキー等優先決定済み、具体登録方式・復旧・実設定/試験。NFR-SEC-006 | プロジェクト責任者 | 構築前 |
| BD-006-TBD-005 | 一時認証情報の有効期限 | プロジェクト責任者 | 構築前 |
| BD-006-TBD-006 | 秘密情報のローテーション | プロジェクト責任者 | 既決暗号化方針維持。具体ローテーション値・手順は構築前 |
| BD-006-TBD-007 | Session Manager のログ保存と KMS | プロジェクト責任者 | BD-019方針を参照し、ログ保存先・KMS具体設定は構築前 |
| BD-006-TBD-008 | 決定済み BD-019 D11：初期はイベント履歴、追加証跡は後続検討 | プロジェクト責任者 | 実設定確認は構築前 |
| BD-006-TBD-009 | BD-020 A4/STEP 7-B決定済み：Production手動承認、Environment利用不可時は保留 | プロジェクト責任者 | Phase 3/5で利用可否・実設定・否定試験 |
| BD-006-TBD-010 | S3 バックアップに必要な権限 | プロジェクト責任者 | 決定済み方針 BD-018：取得・保護・削除・復元権限分離。ARN・否定試験は構築前 |
| BD-006-TBD-011 | Local 環境の秘密情報管理 | プロジェクト責任者 | Phase 3 |
| BD-006-TBD-012 | ECR リポジトリ名、シークレット名、ロググループ名 | プロジェクト責任者 | BD-009方針決定済み、具体名称は構築前 |
| BD-006-TBD-013 | Session Manager の Run As と `ssm-user` の sudo | プロジェクト責任者 | 決定済み STEP 8-C A：Run As限定OSユーザー。具体設定と否定試験は構築前 |
| BD-006-TBD-014 | IMDSv2 の hop limit を 1 にするか 2 にするか。現行提案は 2 | プロジェクト責任者 | 決定済み STEP 8-C A：IMDSv2必須、hop limit 2、不要主体遮断。構築前確認 |

## 25. 参考資料

| 資料 | 参照先 |
|---|---|
| プロジェクト計画書 1.1 | `docs/00_project/project-plan.md` |
| WBS 0.5 | `docs/00_project/wbs.md` |
| 非機能要件 0.5 | `docs/01_requirements/non-functional-requirements.md` |
| AWSサービス選定書 0.3 | `docs/02_basic_design/aws-service-selection.md` |
| システム構成設計書 0.3 | `docs/02_basic_design/system-architecture.md` |
| ネットワーク設計書 0.2 | `docs/02_basic_design/network-design.md` |
| IAM のベストプラクティス | https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html |
| IAM JSON ポリシー要素 | https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements.html |
| Explicit Deny と評価論理 | https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html |
| iam:PassRole | https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_passrole.html |
| IAM Identity Center のインスタンス種別 | https://docs.aws.amazon.com/singlesignon/latest/userguide/identity-center-instances.html |
| Permission Set | https://docs.aws.amazon.com/singlesignon/latest/userguide/permissionsetsconcept.html |
| Identity Center の MFA | https://docs.aws.amazon.com/singlesignon/latest/userguide/mfa-configure.html |
| GitHub OIDC 用 Role | https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_create_for-idp_oidc.html |
| AWS の GitHub OIDC 条件キー | https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_iam-condition-keys.html |
| 共有 OIDC Provider の制御 | https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_providers_oidc_secure-by-default.html |
| GitHub OIDC の AWS 設定 | https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws |
| GitHub OIDC リファレンス | https://docs.github.com/en/actions/reference/security/oidc |
| GitHub Environment | https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments |
| GitHub の手動実行 | https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow |
| ECR と IAM | https://docs.aws.amazon.com/AmazonECR/latest/userguide/security_iam_service-with-iam.html |
| ECR のイメージ操作権限 | https://docs.aws.amazon.com/AmazonECR/latest/userguide/security_iam_id-based-policy-examples.html |
| Secrets Manager の IAM | https://docs.aws.amazon.com/secretsmanager/latest/userguide/auth-and-access_iam-policies.html |
| Secrets Manager の暗号化 | https://docs.aws.amazon.com/secretsmanager/latest/userguide/security-encryption.html |
| CloudWatch Logs の IAM | https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/iam-identity-based-access-control-cwl.html |
| Systems Manager のインスタンス権限 | https://docs.aws.amazon.com/systems-manager/latest/userguide/setup-instance-permissions.html |
| Session Manager の前提条件 | https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-prerequisites.html |
| Systems Manager のメッセージ API | https://docs.aws.amazon.com/systems-manager/latest/userguide/systems-manager-setting-up-messageAPIs.html |
| SSM Agent のエンドポイント障害 | https://docs.aws.amazon.com/systems-manager/latest/userguide/troubleshooting-ssm-agent.html |
| ssm-user の権限 | https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-getting-started-ssm-user-permissions.html |
| SSM Agent と root 権限 | https://docs.aws.amazon.com/systems-manager/latest/userguide/ssm-agent-restrict-root-level-commands.html |
| IMDSv2 | https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-options.html |
| Security Group | https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html |

プロジェクトの現行数値と条件は非機能要件1.0、スコープ0.5、計画書1.2を正とする。旧版参照・参考価格は当時の履歴であり、現行採否は本文および最新版一覧による。

## 26. 改訂履歴

| Version | 日付 | 変更内容 |
|---|---|---|
| 0.1 | 2026-12-19 | BD-006 の初版 Draft。IAM、OIDC、秘密情報、Security Group、検証項目、未決事項を記録した。既存の承認済み文書と BD-005 本文は変更していない |
| 0.2 | 2026-12-19 | 0.1 に対する初回指摘 RV-BD006-001〜RV-BD006-009 を反映した。OIDC の代替 `sub`、SendCommand の限定、デプロイ Role の ECR 権限、通信一覧、ルートユーザーの MFA、ログ権限、検証項目、未決の扱いを更新した。CIDR、SG の許可ポート、サービス選定は変えていない |
| 0.3 | 2026-12-19 | Ver.0.1 に対する責任者レビュー RV-BD006-001〜RV-BD006-007 を反映した。OIDC の immutable `sub`、環境別 EC2 Role、間接権限、BD-005 の承認状態、Session Manager の接続先、漏洩時対応、検証項目を更新した。CIDR、SG の許可ポート、サービス選定は変えていない。BD-005 本文は更新していない |

## BD-022 関連変更の記録（2026-12-30）

Management で組織インスタンスを管理し、Permission Set は構築・運用・参照を分離し、各環境アカウントへ必要な割当のみ行う。AWS 管理者 MFA 必須、外部 IdP は初期不採用。SCP は Staging で検証して段階導入する。GitHub OIDC の Role は環境別・責務別に分離し、Production Role は BD-020 の検証後のみ有効化、Deploy Role に ECR 登録権限を付与しない。S3 Gateway Endpoint のカスタムポリシーはプロジェクトバケットと必要な ECR レイヤーバケットに限定し、実行 IAM/バケットポリシーとは独立して評価する。具体 ARN、信頼条件、MFA方式、実環境検証は構築前の残作業。

関連 Issue: #84、#77、#54。この変更は既決定事項の本文反映であり、新しい業務要件の承認、実装・実環境の検証、Issue の完了を意味しない。以前の版の履歴・参考試算は当時の記録として維持する。


## BD-022 再レビューによる整合補足（2026-12-30）

- Shared Services に ECR Push Role と候補記録、Staging 記録、Production 記録の各 Role を分離する。ECR のリポジトリポリシーは各 EC2 Role の読取のみを許可する。記録 Role は自身の記録区分への新規作成・必要な参照に限定し、既存記録の無条件上書き・削除を禁止する（BD-020 第15節）。OIDC の実際の claim、プラン、Environment 制限と否定テストは構築前のゲート。
- バックアップ取得主体は daily/ のみ、保護更新権限は daily/ の読取と protected/ の書込み、期限削除・復元権限は別。本体・取得記録の Version ID を確認する。通常 EC2 Role に protected/ 削除や他環境バケットへの権限を与えない（BD-018 第11節）。
- 監視 Lambda は自環境の Parameter Store、S3 取得記録・リソース状態の参照、SNS 通知、自身のログ、必要な Heartbeat メトリクスに限定する。Scheduler の起動権限は対象 Lambda のみ。EC2 Agent は事前作成ロググループの CreateLogStream/PutLogEvents と必要に応じ DescribeLogStreams、後半の PutMetricData は CWAgent namespace 限定。各 ARN・信頼条件・否定テストは構築前に確定する（BD-019 第17節の権限表を正本とする）。

## BD-022 STEP 7-B 改訂（0.6）

BD-020 の環境別 OIDC 制限・A4 ゲートを旧本文に統合。例は構築前の案であり実際の Trust Policy は未作成。

## BD-022 STEP 8-C 個別承認（0.8、2026-12-30）

責任者のA決定により 0.7 から 0.8 へ改訂し個別Approved。開始HEAD `ef7424bd10ed97d587bc9f6c688417fb239af714`。承認済みの方針と構築前の具体値・実検証を区別する。過去版の変更記録・参考値は履歴。基本設計全体の承認、AWS操作、実装試験、Issue Close、mainマージは未実施。

IMDSv2 必須、HttpTokens=required、hop limit 2（BD-006-TBD-014、STEP 8-C A）。ホストの SSM・ECR・ログ等を維持し、AWS 認証情報が不要なコンテナ（Next.js 等）から IMDS への到達をホスト側制御で遮断する設計・否定試験を構築前に確定。必要主体の取得成功、不要主体の取得拒否、IMDSv1拒否、再起動後も制御維持を検証し、失敗時は公開・配布を保留。単一ホストの Role 共有・管理者や侵害された許可主体からの間接権限は残存リスクであり、完全分離ではない。

Session Manager 通常運用は Run As による限定 OS ユーザー（sudo・Docker ソケット・秘密参照・制御変更不可）。構築・緊急復旧時のみ InfraAdmin が管理者権限を使用し、対象・理由・証跡を記録。ユーザーが存在しない場合は拒否し、通常運用の ssm-user fallback は許容しない。Run As タグ/設定・権限昇格拒否・復旧経路を構築前に確認（BD-006-TBD-013、STEP 8-C A）。

ブラウザは同一オリジンの相対パス `/api/v1/*`、ALB は `/api/*` を FastAPI に振り分け、パス変換しない。必要な Next.js サーバー側通信は Docker Compose 内部ネットワークのサービス名（例 `http://backend:8000/api/v1`）を実行時設定で利用し、ALB を再経由しない。Cookie・CSRF・Origin/Referer・認証認可・no-store・Request ID の既決条件を維持し、認証情報は必要なものだけ伝達、ログに出さず、利用者別応答を共有キャッシュしない。具体的な呼出箇所・転送ヘッダー・設定名は実装前に確定（STEP 8-C A）。

Route 53 の環境別ホスト名から各 ALB へ Alias レコードを設定し、ACM の DNS 検証を採用する。ALB 再作成時に対象環境の Alias を更新し、証明書・ターゲット・HTTPS 疎通を確認する。ドメイン名・登録先・費用・ホストゾーンの具体値は外部公開前、料金は BD-023、責任者が決定する。未検証では外部業務公開しない（STEP 8-C A）。

VPC Flow Logs と Reachability Analyzer は初期の障害調査・疎通検証に必要な場合のみ利用を検討し、常時利用はインフラ改善工程へ回す。使用前に BD-023 で追加費用を確認し責任者が承認。既存の必須監視・疎通確認は維持する（STEP 8-C A）。

追加Roleの権限詳細はBD-018/019/020を正とし、各ARN・信頼条件・S3 prefix・動作確認は構築前。記録RoleにECR登録・環境Deployを付けない。監視Roleに業務更新・停止権限を付けない。

## BD-022 STEP 8-E（2026-12-30）

環境別csrf_secretの読取はFastAPIの対象Roleのみ。CLIは対象環境のInfraAdmin限定。OperatorのSSM接続はsudo/Docker/CLI/秘密アクセスと分離し、OS・DB実行権限と操作者監査を構築前に具体化、公開前に実証。

## BD-022 STEP 9（2026-12-30）

既承認仕様の本文・要件ID・API契約・テスト実行状態は維持。ADR-001〜008は個別Accepted。過去のDraft/Proposedの記載、当初の版や起票前の記録は当時の履歴。現行参照は[基本設計レビュー記録](basic-design-review.md)、未決と実設定・実試験の区分は[設計指摘登録簿](design-issue-register.md)を正とする。

### STEP 10 関連改訂（0.11、2026-12-30）

既承認方針・仕様は変更せず、終了済み基本設計工程を指すTBDの状態・具体値の期限を訂正。個別管理と残条件は[設計指摘登録簿 STEP 10](design-issue-register.md)を参照。

## BD-024 変更管理追補（0.12、正式承認済み）
§8.4は役割の一般上限でありアカウント別割当・権限によってさらに絞る。Management Operatorなし、ReadOnlyは組織・費用参照のみ。Shared OperatorはECRイメージ一覧確認のみ。StagingのOperatorは対象資源の運用、ReadOnlyは参照のみ、両者の秘密値取得・IAM変更・削除・他環境アクセスは禁止。Productionの日常操作は初期未割当、必要時に別承認。具体のPolicy/ARN/タグ/依存API、シミュレーション・実権限テストは未検証。SSOログアウトのみで既発行Roleセッションが即時失効するとはみなさない。詳細は[BD-024](aws-management-foundation-plan.md)。管理者MFA・日常root禁止の要件は変更しない。

最終横断レビューA：F02/F04の方針を本文に統合。既承認の役割区分・MFA・root集中管理を維持し、具体権限・実設定・セッション/拒否試験は未検証。

BD-024 最終A（2026-12-31 JST、責任者）：Version 0.12 の変更差分を正式承認。対象HEAD `73834987b481c25be53722e957f6e475149d945b`、PR #86、[正式承認記録](basic-design-review.md)。既承認履歴を保持し、残条件を後続ゲートへ引継ぐ。AWS実行・契約変更・mainマージ・Issue Closeは別。
