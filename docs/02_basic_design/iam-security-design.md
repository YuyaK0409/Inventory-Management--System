# IAM・Security Group設計書

- 文書ID: BD-DOC-006
- 文書名: IAM・Security Group設計書
- Version: 0.2
- Status: Draft（承認前）。0.2 は RV-BD006-001〜RV-BD006-009 を反映した
- タスクID: BD-006
- 関連Issue: BD-006（[#23](https://github.com/YuyaK0409/Inventory-Management--System/issues/23)）
- 根拠: [プロジェクト計画書](../00_project/project-plan.md) 1.1、[WBS](../00_project/wbs.md) 0.5、[スコープ](../01_requirements/scope.md) 0.4、[非機能要件](../01_requirements/non-functional-requirements.md) 0.5、[リスク登録簿](../00_project/risk-register.md) 0.3、[AWSサービス選定書](aws-service-selection.md) 0.3 承認済み、[システム構成設計書](system-architecture.md) 0.3 承認済み、[ネットワーク設計書](network-design.md) 0.2 Draft、[AWS基礎学習メモ](learning/aws-fundamentals.md)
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
- GitHub Actions の OIDC では、Trust Policy で `token.actions.githubusercontent.com:sub` を限定する。AWS は、この条件が無い、または値がワイルドカードだけの Trust Policy を拒否する。
- GitHub の Required reviewers は、Free / Pro / Team では Public リポジトリ向けである。Private または Internal で使うには Enterprise が必要である。
- Private リポジトリで Environment 自体を使うには、個人なら GitHub Pro、組織なら GitHub Team 以上が必要である。
- `workflow_dispatch` は、人がワークフローを開始する手動実行である。承認ゲートではない。

### 2.3 既存文書との扱い

| 文書 | 現行の記述 | 本書での扱い |
|---|---|---|
| BD-005 0.2 | Status は Draft。Issue #22 は CLOSED | Security Group は責任者の指示により正式採用する。BD-005 本文は更新しない |
| BD-004 0.3 | ポート 3000、8000、5432 は候補 | 通信設計の値として使う。BD-004 本文は更新しない |
| 計画書 1.1 | 初回構成候補にリバースプロキシがある | BD-004 以降は Nginx を一次開発で採用しない。計画書は更新しない |
| BD-003 0.3 | ACM の証明書検証方法は BD-006、BD-009 | 今回の確定事項に含まれないため、未決のまま残す |
| GitHub | 本リポジトリは Private。所有者は個人アカウント。作成日は 2026-12-12 | 契約プランは確認できなかった。仮定しない |

## 3. セキュリティ設計方針

決定済みの方針は次のとおりである。

- 最小権限とする。
- 長期アクセスキーは原則発行しない。
- ルートユーザーは日常作業に使わない。ルートユーザーにも MFA を付ける。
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

## 4. IAM全体構成図

次図は提案である。矢印は認証と権限の関係を示す。

```mermaid
flowchart TB
  learner["学習者"]
  root["ルートユーザー。日常作業に使わない"]
  idc["IAM Identity Center"]
  admin["Inventory-InfraAdmin"]
  operator["Inventory-Operator"]
  readonly["Inventory-ReadOnly"]

  subgraph aws["AWS アカウント"]
    ec2role["inventory-ec2-role"]
    stg["inventory-staging-deploy-role"]
    prd["inventory-production-deploy-role"]
    secrets["Secrets Manager"]
    ecr["ECR"]
    logs["CloudWatch Logs"]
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
  ec2role --> secrets
  ec2role --> ecr
  ec2role --> logs
  ec2role --> ssm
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
- Staging と Production のデプロイ Role は分ける。

## 5. 開発者の認証・Permission Set設計

決定済み:

- IAM Identity Center を使う。
- 構築、運用、参照の権限を分離する。
- Permission Set を用途ごとに設計する。
- MFA を使う。
- ルートユーザーは日常作業に使わない。
- ルートユーザーにも MFA を付ける。
- 長期アクセスキーは原則発行しない。

名称案:

| Permission Set | 用途 |
|---|---|
| Inventory-InfraAdmin | 構築、削除、IAM 変更など、権限を強くする作業 |
| Inventory-Operator | 起動、停止、Session Manager、ログ確認などの通常運用 |
| Inventory-ReadOnly | 参照 |

提案:

- 日常作業は Inventory-Operator または Inventory-ReadOnly を使う。
- Inventory-InfraAdmin は、構築、削除、権限変更が必要なときに限って使う。
- MFA は Identity Center の認証設定で必須にする。方式の詳細は構築前に決める。
- Permission Set を使う前提として、IAM Identity Center の組織インスタンスを使う。
- 長期の IAM ユーザーアクセスキーは作らない。

未決:

- Identity Center のインスタンス種別。組織インスタンスが必要であることは公式制約である。実際に Organizations を有効にするかは構築前に確認する。BD-006-TBD-001
- ID ソース。Identity Center のディレクトリか、外部 IdP か。BD-006-TBD-002
- セッション時間。BD-006-TBD-003
- MFA の方式詳細。NFR-SEC-006 は方式の詳細を基本設計としている。BD-006-TBD-004

## 6. IAM Role一覧

| 名称案 | 信頼する主体 | 用途 | 区分 |
|---|---|---|---|
| inventory-ec2-role | `ec2.amazonaws.com` | EC2 上のアプリと SSM Agent | 決定済みの名称案 |
| inventory-staging-deploy-role | GitHub OIDC | Staging のイメージ登録とデプロイ | 決定済みの名称案 |
| inventory-production-deploy-role | GitHub OIDC | Production のイメージ登録とデプロイ | 決定済みの名称案 |
| Permission Set が作る Role | IAM Identity Center | 開発者のサインイン後の権限 | Identity Center が管理する |

Instance Profile の名称は、構築時に Role と対応付ける。本書では `inventory-ec2-instance-profile` を案とする。

## 7. Trust Policy設計

Trust Policy は、Role を誰が引き受けられるかを決める。Permissions Policy とは別に書く。

### 7.1 EC2 Role

決定済み: EC2 サービスを信頼する。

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
- `token.actions.githubusercontent.com:sub` は対象リポジトリと実行条件に限定する
- ジョブが Environment を参照する場合、GitHub の `sub` は Environment 形式になる
- Environment を使えない場合は、第11節の代替 `sub` を使う

Environment を使える場合の Staging の例:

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
          "token.actions.githubusercontent.com:sub": "repo:YuyaK0409/Inventory-Management--System:environment:staging"
        }
      }
    }
  ]
}
```

Production は `environment:production` に置き換える。

Environment を使えない場合の代替 `sub` は次のとおりとする。

| 環境 | 代替 `sub` の案 | 理由 |
|---|---|---|
| Staging | `repo:YuyaK0409/Inventory-Management--System:ref:refs/heads/main` | Staging は自動デプロイを基本とするため、対象リポジトリの `main` に限定する |
| Production | `repo:YuyaK0409/Inventory-Management--System:ref:refs/heads/main` | Production は手動実行に限定する。`workflow_dispatch` 自体は `sub` に出ないため、Trust Policy に加えてワークフロー側で手動実行以外を起動しない |

Production の代替では、`sub` だけでは手動実行を証明できない。正式な承認方式は BD-020 で決める。

本リポジトリは 2026-07-15 より前に作成されている。既定の `sub` は名前形式の見込みである。構築時に実際の `sub` 形式を確認する。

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

対象サービスと必要な操作は決定済みである。次の Action は提案である。

| 対象 | 許可する操作の案 | Resource の案 |
|---|---|---|
| ECR | `ecr:GetAuthorizationToken` | `*`。上記の理由による |
| ECR | `ecr:BatchGetImage`、`ecr:GetDownloadUrlForLayer`、`ecr:BatchCheckLayerAvailability` | 対象リポジトリ ARN だけ |
| Secrets Manager | `secretsmanager:GetSecretValue` | その環境の対象シークレットだけ |
| KMS | `kms:Decrypt` | カスタマー管理キーを使う場合だけ。方式は未決 |
| CloudWatch Logs | `logs:CreateLogStream`、`logs:PutLogEvents` | 対象ロググループ配下のストリーム。ロググループは事前作成し、`logs:CreateLogGroup` は付けない |
| Systems Manager | SSM Agent の管理通信に必要な操作 | 公式の管理ポリシーを比較したうえで、カスタマー管理ポリシーへ落とす |
| S3 | バックアップ方式確定後に必要な操作だけ | 対象バケットだけ。現時点では付けない |

許可しないもの:

- 不要な AWS リソースの作成・削除
- IAM 変更
- 他環境の秘密情報取得
- ECR へのイメージ登録
- 課金リソースの起動・停止

Systems Manager について、AWS 管理ポリシー `AmazonSSMManagedInstanceCore` は Session Manager と Run Command の受信に使える。ただし Resource が `*` であり、含まれる操作も広い。初期学習では比較対象とし、最終は必要な操作だけを書いたカスタマー管理ポリシーとする案とする。

### 8.3 デプロイ Role の権限案

決定済み: ECR への登録権限と EC2 へのデプロイ権限を必要最小限にする。IAM 変更やインフラの無断起動・停止・作成・削除を許可しない。

| 対象 | Staging Role | Production Role |
|---|---|---|
| ECR トークン取得 | 許可。Resource は `*` | 許可。Resource は `*` |
| ECR 登録 | Staging 用リポジトリだけ。`InitiateLayerUpload`、`UploadLayerPart`、`CompleteLayerUpload`、`PutImage`、`BatchCheckLayerAvailability` | Production 用リポジトリだけ。同じ登録操作 |
| ECR 取得 | 許可しない。取得は `inventory-ec2-role` が行う | 許可しない。取得は `inventory-ec2-role` が行う |
| SSM SendCommand | Staging の対象インスタンスと、許可した文書だけ | Production の対象インスタンスと、許可した文書だけ |
| IAM 変更 | 許可しない | 許可しない |
| EC2 / RDS / ALB / NAT の起動・停止・作成・削除 | 許可しない | 許可しない |
| 他環境の Role 引き受け | 許可しない | 許可しない |
| `iam:PassRole` | 付けない | 付けない |

`iam:PassRole` は、構築時に Instance Profile を EC2 へ渡す作業で必要になり得る。その場合も、渡せる Role を `inventory-ec2-role` に限定し、Inventory-InfraAdmin にだけ付ける案とする。デプロイ Role には付けない。

### 8.4 Permission Set の権限案

| 操作 | InfraAdmin | Operator | ReadOnly |
|---|---|---|---|
| リソース参照 | 可 | 可 | 可 |
| ログ参照 | 可 | 可 | 可 |
| Session Manager | 可 | 可 | 不可 |
| SSM SendCommand | 構築時だけ。対象インスタンスと許可文書に限る | 不可 | 不可 |
| EC2 / RDS の起動・停止 | 可 | 可 | 不可 |
| ALB / NAT Gateway の作成・削除 | 可 | 不可 | 不可 |
| IAM / Permission Set の変更 | 可 | 不可 | 不可 |
| 秘密情報の値の参照 | 構築時に必要な場合だけ | 原則不可 | 不可 |
| 長期アクセスキーの発行 | 不可 | 不可 | 不可 |

秘密情報の値を日常運用で人が読む必要は、原則として置かない。アプリは EC2 Role で取得する。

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
- hop limit は 2 とする。
- アプリが AWS API を呼ぶ場合も、長期キーではなく Role の一時認証情報を使う。

制約:

- hop limit を 2 にすると、同一 EC2 上の Next.js と FastAPI の両方が、同じインスタンス Role の一時認証情報を取得できる。
- IAM Role と Security Group だけでは、コンテナ単位の完全な分離はできない。
- この制約は、一次開発の単一 EC2 構成で許容する。コンテナ単位の Role 分離は、将来の Fargate 移行時に見直す。

## 11. GitHub Actions・OIDC設計

決定済み:

- OIDC を使う。
- AWS の長期アクセスキーを GitHub Secrets に保存しない。
- Trust Policy で対象リポジトリと実行条件を限定する。
- AWS STS による一時的な認証情報を使う。
- AWS を使わない CI 処理には AWS 認証を付与しない。
- AWS が停止していても CI を実行できる設計とする。
- Staging は自動デプロイを基本とする。
- Production は手動承認後にデプロイする。
- AWS 停止中の CD は保留する。
- CI/CD による無断起動を許可しない。

提案:

- OIDC Provider の URL は `https://token.actions.githubusercontent.com` とする。
- Audience は `sts.amazonaws.com` とする。
- `id-token: write` は、AWS 認証が必要なジョブだけに付ける。
- Staging の自動デプロイは、AWS が起動しているときに限る。停止中は保留する。
- Production の Trust Policy は、Production 用の実行条件に限定する。

### 11.1 GitHub Private リポジトリで使える承認機能

確認結果:

- 本リポジトリは Private である。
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

### 11.3 Required reviewers を使えない場合の代替案

提案:

1. Production デプロイは `workflow_dispatch` だけにする。
2. Production Role の Trust Policy を、対象リポジトリと `main` に限定する。`workflow_dispatch` は `sub` に出ないため、ワークフロー側で手動実行以外を起動しない。
3. Staging Role の Trust Policy は、Environment が使えない場合、対象リポジトリの `main` に限定する。
4. 実行前に、対象版、環境が起動していること、バックアップの要否を責任者が確認する。
5. 実行記録を残す。

この代替は、別人による承認ゲートではない。正式な承認方式は BD-020 で決める。保留した CD を起動のたびに再承認するかは、NFR-TBD-017 のまま未決である。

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
  GHA->>ECR: 対象リポジトリへイメージを登録
  GHA->>SSM: 対象インスタンスへ許可した文書だけを送る
  SSM->>EC2: デプロイ手順を実行
  EC2->>ECR: 対象リポジトリからイメージを取得
```

図の読み方は次のとおりである。

- AWS が停止しているときは、この CD を実行しない。
- デプロイ Role は、EC2 や RDS を起動しない。
- EC2 のイメージ取得は、デプロイ Role ではなく `inventory-ec2-role` が行う。

## 13. Staging・Productionの権限分離

決定済み:

- Staging と Production のロールを分離する。
- 対象環境のリソースに権限を限定する。
- Staging は自動デプロイを基本とする。
- Production は手動承認後にデプロイする。
- 正式な承認方式は BD-020 で決定する。
- 環境の物理的な分離方法は BD-009 で決定する。

提案:

- ECR リポジトリ、Secrets Manager のシークレット、ロググループ、EC2 を環境ごとに分ける。
- Staging Role は Production のリソースを操作できない。
- Production Role は Staging のリソースを操作できない。
- 同一アカウントに両環境を置く場合でも、Role と Resource ARN で分ける。アカウントを分けるかは BD-009 で決める。

Systems Manager Run Command を使う場合の決定済み方針:

- 対象インスタンスと実行可能なドキュメントを限定する。
- 任意コマンドの実行による権限拡大リスクを考慮する。

提案:

- `AWS-RunShellScript` のように任意コマンドを渡せる文書は使わない。
- カスタム文書に、取得するイメージ、対象 Compose、再起動手順を固定する。
- SSM Agent は高い OS 権限で動く。任意コマンドを許すと、デプロイ Role に無い操作もホスト上で実行できる。
- `ssm:SendCommand` では、文書 ARN と対象インスタンス ARN の両方を限定する。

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
| JWT 署名用の秘密情報等 | アプリ認証方式が決まったあとに対象を確定する。NFR-TBD-010 は未決 |

提案:

- 取得できる主体は、その環境の `inventory-ec2-role` に限る。
- デプロイ Role には、秘密情報の値の取得を付けない。
- 開発者の ReadOnly と Operator には、秘密情報の値の参照を付けない。
- シークレット名は環境を含める。例: `inventory/<environment>/db`。正式名は構築前に決める。
- ローテーションの実施有無と周期は、BD-007 の暗号化方針と合わせて決める。BD-006-TBD-006

暗号化:

- 保存データとバックアップの暗号化は必須である。NFR-SEC-002
- 方式は BD-003-TBD-003 のまま未決である。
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

ALB の Security Group は、リスナーとヘルスチェックのポートについて、両方向の通信を許可する必要がある。アウトバウンドは 3000 と 8000 の送信だけにする。ヘルスチェックのパス、間隔、成功条件は BD-005-TBD-003 のまま未決である。

### 15.2 EC2（app-sg）

| 方向 | 許可 | 相手 | 備考 |
|---|---|---|---|
| Inbound | TCP 3000 | alb-sg | Next.js |
| Inbound | TCP 8000 | alb-sg | FastAPI |
| Outbound | TCP 5432 | db-sg | RDS |
| Outbound | TCP 443 | `0.0.0.0/0` | NAT Gateway 経由の AWS API 等 |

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
  - `ec2messages.region.amazonaws.com`
- 現行の選定では、この HTTPS 送信は NAT Gateway を通る。
- NAT Gateway を削除しているあいだは、Session Manager では接続できない。

提案:

- 開発者側の Session Manager 利用は、Inventory-InfraAdmin と Inventory-Operator に限る。
- 開発者の通常運用は Session Manager とし、任意文書の SendCommand は付けない。
- SendCommand はデプロイ Role に限定し、対象インスタンスと許可文書だけにする。
- InfraAdmin が構築時に SendCommand を使う場合も、対象インスタンスと許可文書を限定する。
- 対象インスタンスを限定する。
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
- CloudTrail の証跡をイベント履歴以外へ残すか。BD-006-TBD-008

## 19. 権限一覧・アクセス制御マトリクス

| 操作 | InfraAdmin | Operator | ReadOnly | EC2 Role | Staging Deploy | Production Deploy |
|---|---|---|---|---|---|---|
| AWS リソースの参照 | 可 | 可 | 可 | 必要な範囲 | 必要な範囲 | 必要な範囲 |
| EC2 / RDS の起動・停止 | 可 | 可 | 不可 | 不可 | 不可 | 不可 |
| ALB / NAT の作成・削除 | 可 | 不可 | 不可 | 不可 | 不可 | 不可 |
| IAM 変更 | 可 | 不可 | 不可 | 不可 | 不可 | 不可 |
| ログ参照 | 可 | 可 | 可 | 不可 | 不可 | 不可 |
| Session Manager | 可 | 可 | 不可 | 受信側 | 不可 | 不可 |
| ECR への登録 | 構築時 | 不可 | 不可 | 不可 | Staging のみ | Production のみ |
| ECR からの取得 | 可 | 不可 | 不可 | 対象環境 | 不可 | 不可 |
| 秘密情報の値の取得 | 構築時に必要な場合だけ | 不可 | 不可 | 対象環境のみ | 不可 | 不可 |
| ログ送信 | 不可 | 不可 | 不可 | 対象ロググループ | 不可 | 不可 |
| SSM SendCommand | 構築時だけ。対象と許可文書に限る | 不可 | 不可 | 受信側 | Staging のみ | Production のみ |
| 他環境リソースの操作 | 構築時以外は避ける | 不可 | 不可 | 不可 | 不可 | 不可 |

通信の許可と拒否は、次表と第15節に従う。BD-005 第12節と同じ到達制御を、本書の正式設計として再掲する。

| 送信元 | 宛先 | ポート | 経路 | 扱い |
|---|---|---|---|---|
| 利用者 | ALB | 443 | IGW → ALB | 許可。HTTPS。外部公開前の検証後 |
| 利用者 | ALB | 80 | IGW → ALB | 許可。HTTPS へリダイレクト |
| ALB | EC2 の Next.js | 3000 | Public → Private App A | 許可。画面とヘルスチェック |
| ALB | EC2 の FastAPI | 8000 | Public → Private App A | 許可。`/api/*` とヘルスチェック |
| ALB | RDS | 5432 | 直接到達 | 拒否 |
| EC2 | RDS | 5432 | Private App A → Private DB A | 許可 |
| EC2 | AWS API 等 | 443 | NAT Gateway → IGW | 許可。Session Manager、ECR、S3、Secrets Manager、CloudWatch 等 |
| 学習者 | EC2 | Session Manager | Systems Manager。EC2 からの 443 送信が前提 | 許可。SSH は使わない |
| インターネット | EC2 | 任意 | 直接到達 | 拒否。パブリック IP なし、SG でも受けない |
| インターネット | EC2 | 22 | 直接到達 | 拒否 |
| インターネット | RDS | 5432 | 直接到達 | 拒否。Private DB、Publicly Accessible 無効 |
| RDS | インターネット | 任意 | 新規の外向き | 原則拒否。Private DB に既定経路なし |
| Private App B / Private DB B | 初期の業務通信 | なし | 初期は配置しない | 将来用 |

ECR からイメージを取得するとき、レジストリ本体に加えて、レイヤー取得のための S3 への HTTPS が必要になることがある。初期構成では、これらも NAT Gateway 経由とする。IAM では、`GetDownloadUrlForLayer` が返す取得先への通信であり、EC2 Role へ広い S3 権限は付けない。

## 20. 検証方法・テスト項目

設計段階の確認と、構築後の検証を分ける。本書の段階では設計の読み合わせを行う。実リソースでの確認は、承認後の構築時に行う。本書のポリシー案は、構築前に IAM Policy Simulator または実環境で検証する。

### 20.1 設計段階の確認

| 項目 | 確認内容 |
|---|---|
| 権限分離 | 構築、運用、参照が分かれている |
| 日常作業 | ルートユーザーと InfraAdmin を日常作業の既定にしていない |
| 長期キー | CI/CD と EC2 が長期アクセスキーを使わない設計である |
| Trust と Permissions | Role ごとに分けて書いてある |
| OIDC | 対象リポジトリと実行条件を限定している |
| CI | AWS を使わない処理に AWS 認証を付けない |
| 環境分離 | Staging と Production の Role が分かれている |
| デプロイ Role | 起動・停止・IAM 変更を許可していない |
| SG | BD-005 の採用ルールと一致している |
| 不要経路 | 第15.4節の拒否理由がある |
| コンテナ分離 | 同一 EC2 上では完全分離できないことが書いてある |
| 秘密情報 | Git、イメージ、ログに出さない方針がある |

### 20.2 構築後の検証

| 項目 | 確認内容 |
|---|---|
| MFA | 管理者のサインインで MFA が求められる。ルートユーザーでも MFA が求められる |
| ログ参照 | Operator と ReadOnly はログを参照できる。ReadOnly は起動・停止ができない |
| ReadOnly | 起動・停止・Session Manager が拒否される |
| Operator | IAM 変更と NAT Gateway 削除が拒否される |
| OIDC | 対象外リポジトリからの引き受けが失敗する。Environment を使う場合は対象外 Environment、使えない場合は `main` 以外からの引き受けが失敗する |
| SendCommand | Operator と ReadOnly は SendCommand できない。デプロイ Role は許可文書以外を実行できない |
| 長期キー | GitHub Secrets に AWS アクセスキーが無い |
| CI | AWS 停止中も CI が実行できる |
| CD 保留 | AWS 停止中は CD が実行されない |
| 無断起動 | デプロイ Role で EC2 / RDS を起動できない |
| ECR | 対象外リポジトリへの登録と取得が失敗する |
| 秘密情報 | 他環境のシークレット取得が失敗する |
| IMDSv2 | トークン無しのメタデータ取得が失敗する。hop limit は 2 である。コンテナから一時認証情報を取得できる |
| SG | 22 番が閉じている。ALB から RDS へ直接届かない |
| DB 非公開 | インターネットから 5432 へ直接届かない |
| EC2 直接到達 | インターネットから EC2 へ直接届かない |
| Session Manager | NAT Gateway があるときに接続できる |

## 21. 障害時・認証情報漏洩時の対応方針

提案である。詳細手順は運用設計で書く。

| 事象 | 影響 | 対応方針 |
|---|---|---|
| EC2 Role の一時認証情報漏洩 | その Role の権限で AWS API を呼ばれ得る | 対象インスタンスの Role を外す、または権限を絞る。CloudTrail を確認する |
| デプロイ Role の不正引き受け | 対象環境へのイメージ登録やコマンド実行があり得る | Trust Policy の条件を見直す。対象 Role の権限を一時停止する |
| OIDC 条件の設定誤り | 想定外のワークフローが Role を引き受け得る | `sub` と `aud` を直し、不要な実行を止める |
| 秘密情報の漏洩 | DB や署名鍵が使われ得る | 対象シークレットを更新する。ログと Git 履歴を確認する |
| Session Manager 権限の過剰付与 | ホスト上で強い操作をされ得る | 対象 Permission Set とインスタンスを絞る |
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
| 学習時間 | 週 5時間未満 | カスタム NACL、Fargate、マルチアカウントは一次の必須にしない |
| GitHub プラン | Private の承認機能が使えないことがある | 代替案を書き、正式決定は BD-020 に残す |
| Identity Center | Permission Set には組織インスタンスが必要 | 構築前に確認する |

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
| BD-004-TBD-001 | ポート 3000、8000、5432 | 通信設計の値として使った。BD-004 本文は未更新 |

### 24.2 後続へ残す事項

| ID | 内容 | 担当 | 決定予定 |
|---|---|---|---|
| BD-003-TBD-003 | 暗号化方式。NFR-SEC-002 | プロジェクト責任者 | BD-007 |
| BD-003-TBD-012 | ドメイン名と取得方針 | プロジェクト責任者 | 外部公開前 |
| BD-003-TBD-013 | DNS 管理方法 | プロジェクト責任者 | BD-009 |
| BD-003-TBD-014 | ACM の証明書検証方法 | プロジェクト責任者 | BD-009。BD-003 は BD-006 も挙げていたが、今回の確定事項に無い |
| BD-003-TBD-015 | ALB 再作成時の DNS 更新方法 | プロジェクト責任者 | BD-009、運用設計 |
| BD-003-TBD-018 | VPC Endpoint を NAT Gateway の補完として使うか | プロジェクト責任者 | BD-008 |
| BD-004-TBD-002 | ALB のパス変換有無とルール | プロジェクト責任者 | BD-012 または構築前。Security Group は 3000 と 8000 への到達で足りる |
| BD-004-TBD-003 | Next.js のサーバー側から FastAPI を呼ぶ経路 | プロジェクト責任者 | BD-012 |
| BD-004-TBD-004 | 認証方式、トークン管理、詳細な認可。NFR-TBD-010 | プロジェクト責任者 | BD-013、BD-014 |
| BD-004-TBD-009 | Staging と Production の分け方 | プロジェクト責任者 | BD-009 |
| BD-005-TBD-001 | AZ-A / AZ-B の正式名 | プロジェクト責任者 | 構築前 |
| BD-005-TBD-002 | VPC Flow Logs と Reachability Analyzer の採否 | プロジェクト責任者 | BD-008、BD-019 |
| BD-005-TBD-003 | ALB ヘルスチェックのパス、間隔、成功条件 | プロジェクト責任者 | 構築前。Security Group は 3000 と 8000 への到達で足りる |
| NFR-TBD-009 | 監査ログの範囲と保存期間 | プロジェクト責任者 | 基本設計の後続、BD-019 |
| NFR-TBD-010 | アプリの認証方式 | プロジェクト責任者 | BD-013 |
| NFR-TBD-017 | 保留した CD を起動のたびに再承認するか | プロジェクト責任者 | BD-020 |
| BD-006-TBD-001 | IAM Identity Center のインスタンス種別と Organizations の利用 | プロジェクト責任者 | 構築前 |
| BD-006-TBD-002 | Identity Center の ID ソース | プロジェクト責任者 | 構築前 |
| BD-006-TBD-003 | Permission Set のセッション時間 | プロジェクト責任者 | 構築前 |
| BD-006-TBD-004 | MFA の方式詳細。NFR-SEC-006 | プロジェクト責任者 | 構築前 |
| BD-006-TBD-005 | 一時認証情報の有効期限 | プロジェクト責任者 | 構築前 |
| BD-006-TBD-006 | 秘密情報のローテーション | プロジェクト責任者 | BD-007、運用設計 |
| BD-006-TBD-007 | Session Manager のログ保存と KMS | プロジェクト責任者 | BD-019 または構築前 |
| BD-006-TBD-008 | CloudTrail 証跡の保存先 | プロジェクト責任者 | BD-019 |
| BD-006-TBD-009 | GitHub 契約プランと Production の正式な承認方式 | プロジェクト責任者 | BD-020 |
| BD-006-TBD-010 | S3 バックアップに必要な権限 | プロジェクト責任者 | BD-018 |
| BD-006-TBD-011 | Local 環境の秘密情報管理 | プロジェクト責任者 | Phase 3 |
| BD-006-TBD-012 | ECR リポジトリ名、シークレット名、ロググループ名 | プロジェクト責任者 | 構築前、BD-009 |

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
| SSM Agent と root 権限 | https://docs.aws.amazon.com/systems-manager/latest/userguide/ssm-agent-restrict-root-level-commands.html |
| IMDSv2 | https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-options.html |
| Security Group | https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html |

プロジェクトの数値と条件は、非機能要件 0.5、スコープ 0.4、計画書 1.1 を正とする。公式ページの一般説明で、未決の暗号化方式、環境分離、GitHub 契約プランを埋めない。

## 26. 改訂履歴

| Version | 日付 | 変更内容 |
|---|---|---|
| 0.1 | 2026-12-19 | BD-006 の初版 Draft。IAM、OIDC、秘密情報、Security Group、検証項目、未決事項を記録した。既存の承認済み文書と BD-005 本文は変更していない |
| 0.2 | 2026-12-19 | RV-BD006-001〜RV-BD006-009 を反映した。OIDC の代替 `sub`、SendCommand の限定、デプロイ Role の ECR 権限、通信一覧、ルートユーザーの MFA、ログ権限、検証項目、未決の扱いを更新した。CIDR、SG の許可ポート、サービス選定は変えていない |
