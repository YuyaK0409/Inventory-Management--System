# AWSサービス選定書

- 文書ID: BD-DOC-003
- 文書名: AWSサービス選定書
- Version: 0.6
- Status: Approved（2026-12-30、BD-022 STEP 8-C 個別承認。基本設計全体・構築承認とは別）
- タスクID: BD-003
- 関連Issue: BD-003（[#20](https://github.com/YuyaK0409/Inventory-Management--System/issues/20)）
- 根拠: [計画書](../00_project/project-plan.md) 1.2、[WBS](../00_project/wbs.md) 0.8、[リスク](../00_project/risk-register.md) 0.7、[機能要件](../01_requirements/functional-requirements.md) 0.7、[非機能要件](../01_requirements/non-functional-requirements.md) 1.0、[スコープ](../01_requirements/scope.md) 0.5（Approved）。関連設計の現行版は[基本設計レビュー記録](basic-design-review.md)の最新版一覧を正とする。
- 作成日: 2026-12-19

本書は BD-003 の選定書である。WBS の完了条件は、選定案、不採用案、費用への影響があることである。2026-12-19 にプロジェクト責任者が承認した。未決は完了にしない。承認済みの要件・計画・スコープは上書きしない。AWSリソースの作成、Terraform の実装、費用の正式見積は対象外である。現行構成の正式費用見積は BD-023 で行う。

文中の区分は次のとおりとする。

- 決定済み: 責任者が BD-003 の選定案として示した事項、または承認済み要件の数値と方針
- 提案: AI が整理した評価基準、試算仮定、構成図の描き方。選定そのものとは分けて残す
- 未確認: 公式資料から東京リージョンの単価または条件を確認できなかった事項

## 1. 文書概要

| 項目 | 内容 |
|---|---|
| 目的 | 学習用の AWS サービス選定案、不採用案、費用への影響を残す |
| 対象範囲 | 一次開発の学習環境。Staging と Production は学習用の疑似環境 |
| 対象外 | 業務ルールの確定、CIDR とポートの正式設計、IAM ポリシーの詳細、リソース作成、IaC 実装 |
| 後続 | BD-004 構成、BD-005 ネットワーク、BD-006 権限と通信、BD-007 計算と保存、BD-008 費用、BD-009 環境分離 |
| 承認 | 本書は 2026-12-19 に承認済みである。未決は完了にしない。既存文書への反映は責任者が別途判断する |

## 2. 技術選定の目的

学習の重点は、AWS、インフラ構築、運用、CI/CD である。一次開発では、Linux、ネットワーク、サーバー構築、コンテナ化、デプロイを自分で説明できる構成を優先する。

選定は、承認済みの次の条件を満たす案として整理する。

- AWS 月額 5,000円以内
- AWS は学習時だけ稼働し、停止が通常状態
- 初期は単一サーバー。冗長化は後から
- DB をインターネットへ直接公開しない
- 外部公開前に HTTPS、暗号化、認証と認可を満たす
- CI/CD で長期の AWS アクセスキーを使わない
- RPO 24時間、バックアップ保存 7日間。RTO 4時間は目標であり、保証ではない

## 3. 前提条件・制約

### 3.1 承認済みの前提

- 範囲の正本はスコープ 0.4 である。マルチテナントと AI 機能は一次開発の対象外である。
- 初期構成は単一サーバーである。冗長化の時期は NFR-TBD-004 であり、Phase 7 である。
- 初回構築は手動で行い、その後に IaC 化する。NFR-CICD-008。
- バックアップはサーバーから独立した場所に置く。通常の世代は 7日。最後に成功した復元可能な 1世代は、次の取得が成功するまで残す。NFR-REC-002、NFR-REC-004、RV-062。
- 計画停止が 7日を超えても、停止前に成功した最後の 1世代を保持する。長期停止中に 24時間以内の新規取得は求めない。
- 暗号化必須。EBS aws/ebs、RDS aws/rds、S3 SSE-S3（BD-007）。
- バックアップ保存先のサービスは、非機能要件では NFR-TBD-015 のまま未決である。NFR-REC-004 はサービス名を書かない。
- Staging と Production の常時稼働は、予算に応じて判断する。

### 3.2 本書作成時点の文書状態（旧版作成時点の履歴。現行状態は最新版一覧）

次の承認済み文書は、本書作成時点では更新していない。

| 文書 | 現行の記述 | 本書での扱い |
|---|---|---|
| 計画書 1.1 | PostgreSQL、Docker、Terraform、CloudWatch は暫定。初回構成候補は EC2 上の Docker Compose。RDS、ALB、ECR は発展項目 | 選定案として記録する。計画書は未更新 |
| スコープ 0.4 | AWS のサービスは選定しない | 本書は承認済みの選定。スコープは未更新 |
| 非機能要件 0.5 | サービス選定とバックアップ保存先は基本設計で決める | 保存先の要件文書上の確定は、責任者の別判断 |
| WBS 0.5 | BD-004 は単一サーバー。BD-008 が正式な費用試算 | EC2 1台の選定案は単一サーバー方針と両立する |
| 学習メモ | 製品選定、NAT Gateway の採用、バックアップ保存先は未決 | 学習記録としては残す。本書が選定案を持つ |

### 3.3 公式制約

- Application Load Balancer は、異なる AZ のサブネットを少なくとも 2つ必要とする。
- DB Subnet Group は、Single-AZ でも少なくとも 2つの AZ にサブネットを置く。
- Public Subnet に置いただけでは、インターネットへ到達できるとは限らない。経路とアドレスの設定が必要である。
- RDS は連続 7日まで停止できる。7日を過ぎると自動で再起動する。
- RDS の自動バックアップは、インスタンスが available のときだけ作成される。停止中は作成されない。
- RDS の停止中時間は、バックアップ保存期間の計算に含めない。
- RDS のバックアップは Amazon S3 に保存される。利用者が作る S3 バケットとは別の保管である。

## 4. 選定評価基準

次の基準は提案である。責任者が採否を判断する。

| 基準 | 見方 |
|---|---|
| 学習目的 | Linux、ネットワーク、サーバー構築、コンテナ、デプロイを説明できるか |
| 予算 | 起動中と停止中の残存料金を含め、月額 5,000円以内の見込みがあるか |
| 承認済み要件 | 単一サーバー、DB 非公開、HTTPS、暗号化、短期認証、バックアップ条件と矛盾しないか |
| 運用 | 学習終了時に停止・削除でき、必要な永続データを残せるか |
| 後続設計 | BD-004 以降で CIDR、権限、環境分離を具体化できるか |

費用が予算を超えそうな場合は、NFR-CST-003 に従い、構築前に構成を見直す。

## 5. 採用サービス一覧

次表は、責任者が承認した一次開発の選定である。

| 領域 | 選定案 | 区分 |
|---|---|---|
| コンピューティング | Amazon EC2 1台 + Docker | 決定済みの選定案 |
| データベース | Amazon RDS for PostgreSQL。初期は Single-AZ。非公開 | 決定済みの選定案 |
| ブロックストレージ | Amazon EBS。EC2 の OS とアプリケーション | 決定済みの選定案 |
| オブジェクトストレージ | Amazon S3。バックアップファイル等 | 決定済みの選定案 |
| 負荷分散 | Application Load Balancer | 決定済みの選定案 |
| 外向き通信 | Public NAT Gateway（S3以外）、S3 Gateway Endpoint（S3・ECRレイヤー） | 決定済み BD-007 |
| ネットワーク | VPC、Public Subnet、Private Application Subnet、Private DB Subnet、Internet Gateway、Route Table、Security Group | 決定済みの選定案 |
| 監視 | Amazon CloudWatch | 決定済みの選定案 |
| 監査 | AWS CloudTrail | 決定済みの選定案 |
| 権限 | AWS IAM。最小権限 | 決定済みの選定案 |
| 組織・アカウント | AWS Organizations（4アカウント、3 OU、一括請求） | BD-009 確定 |
| 開発者アクセス | IAM Identity Center 組織インスタンス、内蔵ディレクトリ、Permission Set | BD-009 確定 |
| 独立バックアップ監視 | EventBridge Scheduler、Lambda、SNS、SSM Parameter Store | BD-019 確定 |
| 管理アクセス | AWS Systems Manager Session Manager | 決定済みの選定案 |
| 秘密情報 | AWS Secrets Manager | 決定済みの選定案 |
| 証明書・DNS | AWS Certificate Manager（DNS検証）、Route 53 | 決定済み STEP 8-C A |
| 予算通知 | AWS Budgets | 承認済み方針 |
| CI | GitHub Actions | 承認済み方針 |
| イメージ保管 | Amazon ECR | 決定済みの選定案 |
| AWS 認証 | GitHub Actions の OIDC | 決定済みの選定案 |
| IaC | Terraform | 決定済みの選定案。初回構築は手動（NFR-CICD-008） |

試算用の仮設定であり、正式な設計値ではないものは次のとおりである。

- リージョン: 東京
- EC2: t4g.small
- RDS: db.t4g.micro
- EBS: gp3 20GB
- RDS ストレージ: 20GB
- ALB: 1台
- NAT Gateway: 1台
- 月間稼働時間: 20時間
- 為替: 1ドル 150円

## 6. サービスごとの代替案・採用理由・不採用理由

採用理由のうち、学習目的と各サービスの位置づけは責任者の選定理由である。代替案の整理は提案である。

### 6.1 コンピューティング

| 候補 | 扱い | 理由 |
|---|---|---|
| EC2 + Docker | 一次開発の選定案 | Linux、ネットワーク、サーバー構築、コンテナ化、デプロイを学習するため |
| ECS + Fargate | 二次開発の移行候補 | サーバー管理を減らせる。一次では EC2 の学習を優先する |
| Lambda | 将来のバッチ・イベント駆動処理の候補 | 常時稼働の業務画面と API の一次構成には使わない |
| EC2 上で Docker を使わない構成 | 不採用案 | コンテナ化とデプロイの学習対象から外れる |

EC2 は 1台とし、初期段階では冗長化しない。ALB を置いても、EC2 が 1台である限り単一障害点は残る。

### 6.2 データベース

| 候補 | 扱い | 理由 |
|---|---|---|
| RDS for PostgreSQL Single-AZ | 一次開発の選定案 | 計画書の PostgreSQL 方針に沿い、DB をアプリサーバーから分けて非公開にできる |
| RDS Multi-AZ | 将来の冗長化候補 | 初期は単一サーバー方針と費用を優先する |
| EC2 上の PostgreSQL | 不採用案 | DB の運用を EC2 に載せると、非公開化とバックアップの学習対象がアプリサーバーと混ざる |
| Aurora PostgreSQL | 不採用案 | 一次の学習範囲と予算に対して構成が大きい |

計画書 1.1 では PostgreSQL は暫定のままである。本書は BD-003 の選定案として RDS for PostgreSQL を記録する。

### 6.3 ストレージ

| 候補 | 扱い | 理由 |
|---|---|---|
| EBS | 採用 | EC2 の OS とアプリケーションを保存する |
| S3 | 採用 | バックアップファイル等を、サーバーとは別の場所へ置く |
| EFS | 不採用 | 共有ファイル領域が不要 |
| EC2 内だけにバックアップを置く | 不採用 | サーバー削除後も残る保存先、という承認済み条件を満たしにくい |

RDS の自動バックアップと手動スナップショットは、RDS が Amazon S3 に保存する。利用者がバックアップファイルを置く S3 バケットとは分けて扱う。

### 6.4 ネットワークと公開

| 候補 | 扱い | 理由 |
|---|---|---|
| 3層構成 + ALB + NAT Gateway | 一次開発の選定案 | 公開面、アプリ、DB を分け、DB を直接公開しない |
| EC2 を Public Subnet に置き、ALB を使わない | 不採用案 | 管理面と公開面が同じサーバーに寄り、HTTPS 終端と到達制御の学習が狭くなる |
| NAT Instance | 不採用案 | 選定案は Public NAT Gateway。NAT Gateway は Private Subnet から IPv4 で外へ出る代表的な方法であり、唯一の方法ではない |
| VPC Endpoint だけで外向き通信を置き換える | 未決の補完候補 | S3 等への通信費を下げられる可能性がある。採否は BD-005 と BD-008 |

Public Subnet と DB Subnet Group は、それぞれ必要な AZ 数を確保する。提案として、ALB 用の Public Subnet は 2 AZ、DB Subnet も 2 AZ を前提に図を描く。CIDR と AZ 名は BD-005 で決める。

### 6.5 監視・セキュリティ

| 候補 | 扱い | 理由 |
|---|---|---|
| CloudWatch、CloudTrail、IAM、Systems Manager、Secrets Manager、ACM | 選定案 | 監視、監査、最小権限、管理アクセス、秘密情報、証明書を分ける |
| EC2 への SSH 公開 | 不採用の基本方針 | 管理アクセスは Session Manager を基本とし、不要な SSH ポートの公開を避ける |
| S3 のパブリックアクセス許可 | 不採用 | パブリックアクセスを禁止する |
| 長期の IAM アクセスキーを GitHub に保存 | 不採用 | OIDC を使い、長期キーの保存を避ける |

暗号化方式は BD-007 の決定に従う。

### 6.6 CI/CD・IaC

| 候補 | 扱い | 理由 |
|---|---|---|
| GitHub Actions + Docker + ECR + OIDC | 選定案 | PR 時の自動テストと、短期認証によるデプロイを学習する |
| Terraform | 選定案 | IaC の学習対象。ただし初回構築は手動とし、IaC 化は後続とする |
| 環境全体への無条件の `terraform destroy` | 不採用の運用方針 | 永続リソースまで消す危険がある |

## 7. AWS論理構成図（Mermaid）

次図は選定案の論理構成である。CIDR、AZ 名、ポート番号の正式値は含めない。学習時だけ起動し、EC2 は 1台である。

```mermaid
flowchart TB
  user["学習者のブラウザ"]
  igw["Internet Gateway"]

  subgraph vpc["VPC"]
    subgraph publicAz["Public Subnets（2 AZ 以上）"]
      alb["Application Load Balancer"]
      nat["Public NAT Gateway"]
    end

    subgraph appAz["Private Application Subnet"]
      ec2["EC2 1台 + Docker"]
    end

    subgraph dbAz["Private DB Subnets（2 AZ 以上）"]
      rds["RDS for PostgreSQL Single-AZ 非公開"]
    end
  end

  awsapi["ECR API / Registry / CloudWatch / Secrets Manager / Systems Manager"]
  ep["S3 Gateway Endpoint"]
  s3["S3 / ECR layers"]

  user -->|HTTPS| igw
  igw --> alb
  alb -->|必要なポートだけ| ec2
  ec2 -->|必要なポートだけ| rds
  ec2 -->|外向き HTTPS 等| nat
  nat --> igw
  igw --> awsapi
  ec2 --> ep
  ep --> s3
```

図の読み方は次のとおりである。

- 利用者の通信は、Internet Gateway → ALB → EC2 → RDS の順である。
- EC2 は Private Application Subnet に置く。
- RDS は Private DB Subnet に置き、インターネットから直接接続させない。
- EC2 の外部通信は、NAT Gateway → Internet Gateway を経由する。
- S3 と ECR イメージレイヤーは S3 Gateway Endpoint（カスタムポリシー）を利用する。ECR API、CloudWatch、Secrets Manager、Systems Manager は NAT Gateway 経由を基本とする。
- S3 Gateway Endpoint は採用済み。Interface Endpoint は初期不採用。
- ALB から Internet Gateway へ戻る矢印は置かない。戻り通信は、確立済みの接続として扱う。
- Route Table と Security Group は図では省略する。詳細は BD-005 と BD-006 で書く。
- 図は環境ごとの構成。Staging 10.10.0.0/16、Production 10.20.0.0/16 の別アカウント・別VPC（BD-009）。

## 8. ネットワーク・セキュリティ方針

決定済みの選定案は次のとおりである。

- 一次開発は 3層構成とする。
- Public Subnet に ALB と Public NAT Gateway を置く。
- Private Application Subnet に EC2 + Docker を置く。
- Private DB Subnet に RDS を置く。
- ALB から EC2、EC2 から RDS への通信だけを、必要なポートに限定して許可する。
- RDS は非公開とし、インターネットから直接接続させない。
- EC2 への管理アクセスは Systems Manager Session Manager を基本とし、不要な SSH ポートの公開を避ける。
- IAM は最小権限とする。
- S3 はパブリックアクセスを禁止する。
- 外部公開前に HTTPS を使う。証明書は ACM を選定案とする。

提案として、受信通信の制限と、必要な送信通信の許可を分けて書く。正式なルールとポート番号は BD-006 で書く。

受信通信の制限:

- ALB の Security Group は、利用者からの HTTPS を受ける。
- EC2 の Security Group は、ALB からの必要なポートだけを受ける。
- RDS の Security Group は、EC2 からのデータベースポートだけを受ける。
- EC2 への SSH ポートは公開しない。
- DB Subnet の Route Table には、インターネットへの既定経路を置かない。

必要な送信通信の許可:

- EC2 から RDS へのデータベース通信を許可する。
- EC2 の外向き443は、S3・ECRレイヤーはS3 Gateway Endpoint、その他のAWS APIはNAT Gateway経由。
- ALB から EC2 へのヘルスチェックと業務通信に必要な送信を許可する。

Session Manager の利用条件は次のとおりである。詳細な設定値は BD-006 で決める。

- EC2 に SSM Agent が入っていること。
- EC2 に Systems Manager 用の IAM ロールがあること。
- SSM Agent は ssm と ssmmessages の HTTPS 443 を必須とし、東京の ec2messages は互換経路として必要時に確認（Agent 3.3.40.0 以降は ssmmessages 優先）。
- 現行の選定案では、この HTTPS 送信は NAT Gateway → Internet Gateway を通る。
- Interface VPC Endpoint は初期不採用。
- NAT Gateway を削除しているあいだは、上記の外向き HTTPS 経路がなくなるため、Session Manager では接続できない。学習中に管理接続が必要なときは、NAT Gateway を残すか、別経路を先に用意する。代替経路の採否は決めない。

パブリック IPv4 は、ALB と NAT Gateway で必要になる。インターネット向け ALB を 2 AZ に置く場合、公開 IPv4 は複数になり得る。実際の個数は構築時に確認する。

## 9. バックアップ・復旧方針

承認済みの数値と条件は変えない。

- RPO: 24時間
- RTO: 4時間。目標であり、初期構成が保証する意味ではない
- バックアップ保存期間: 7日間
- 最後に成功した復元可能な 1世代は、次の取得が成功するまで削除しない
- 稼働中20時間ごとの取得予定、独立監視1時間、RPO24時間の上限を別判定し、停止前にも取得する
- バックアップの成功を確認してから停止する。失敗時は5分間隔最大2回自動再試行、以降運用者対応、成功まで計画停止しない
- 初回リリース前に復元し、在庫数量が一致することを確認する

決定済みのバックアップ運用は次のとおりである。

- RDS 自動バックアップの保存期間は 7日間
- 重要な変更前に手動スナップショットを取得する
- 手動スナップショット削除はBD-018 A3
- 定期的に復元テストを実施する
- バックアップファイル等は S3 に置く

RDS の制約は次のとおりである。

- 停止中は自動バックアップが作成されない
- 停止中の時間は保存期間の計算に含めない
- 無料のバックアップ保管枠は、同一リージョンの確保済み DB ストレージ合計までである。超過分は課金される
- インスタンス削除時に自動バックアップを残すかどうかで、削除後の復元可否が変わる

環境別 RDS 自動バックアップ7日・PITR と S3 論理バックアップ（NFR-TBD-015 決定済み）。稼働中20時間ごとの取得予定、停止前取得、独立監視1時間、RPO24時間を別判定。失敗時は5分間隔最大2回自動再試行、以降は運用者対応、成功まで計画停止しない。daily/ 通常7日、protected/ は通常 Lifecycle 対象外。最後の正常復元可能世代を次の成功まで保持し、手動スナップショット削除は7日経過・次正常世代・運用者承認、保護世代除外（BD-018/019）。

## 10. 監視・運用方針

選定案の監視と運用は次のとおりである。

- CloudWatch でメトリクス、ログ、アラームを扱う
- CloudTrail で AWS 操作の監査記録を残す
- CloudWatchアプリログは14日（30日は改善目標）、認証・認可監査は90日。監視条件は BD-019 を正本とし、計画停止時も独立バックアップ監視を維持する
- 通知先は開発者メール（BD-019 第11節、D12は有人対応時間）
- 計画停止中は対象サービスの通常通知のみ抑制し、独立バックアップ監視、Budgets、CloudTrail は維持する
- BD-019 D1/D2/D4 により、EventBridge Scheduler と VPC 外 Lambda で独立バックアップ監視（1時間ごと、取得予定20時間ごと）、環境別 SNS 通知、Parameter Store の停止情報、S3 の稼働履歴と実状態の突合を採用する。実行主体、猶予時間などは BD-019 の残事項に従う。

学習終了時の運用方針は次のとおりである。

- EC2 と RDS を停止する
- 不要な ALB と NAT Gateway を削除する
- 不要なパブリック IPv4 アドレスを解放する
- RDS、EBS、バックアップ、S3、Terraform の状態管理データ等の必要な永続リソースを保持する
- 停止と削除のあと、残っている課金リソースを確認する。対象は ALB、NAT Gateway、パブリック IPv4、EBS、RDS ストレージ、スナップショット、S3、ECR、Secrets Manager、CloudWatch Logs、残したアドレスである

NAT Gateway を削除したあとは、Session Manager の外向き HTTPS 経路がなくなる。管理接続が必要な作業は、NAT Gateway を削除する前に終える。

RDS は停止から 7日経過すると自動再起動する。再起動後はインスタンス時間の課金が再開する。BD-018 第11節に従い、停止日時を記録し6日以内に次回利用予定を確認、自動再起動後の実状態を確認する。

停止中も、RDS ストレージ、EBS、バックアップ、S3、残したスナップショット、解放し忘れたアドレスの料金が残り得る。月額 5,000円は、起動している時間だけでは守らない。

## 11. CI/CD・IaC方針

承認済みの方針と、今回の選定案を分けて書く。

承認済み:

- Pull Request で Lint、型チェック、自動テストを行う
- テスト失敗時はマージしない
- Staging は自動デプロイ、Production は手動承認
- AWS 停止中も CI を実行できる
- AWS停止中のCDは保留。Stagingは再検証後再開、Productionは改めて手動判断（BD-020）
- 承認なしに課金リソースを起動しない
- 初回は手動で構築し、その後に IaC 化する

選定案:

- GitHub Actions、Docker、Amazon ECR、OIDC、Terraform を使う
- テスト失敗時はデプロイしない
- GitHub Actions はOIDC短期認証。Environment利用不可時はデプロイ保留、代替なし（STEP 7-B A）。長期キーを使わない

提案:

- Terraform では、永続リソースと一時的なリソースを分けて管理する
- 状態管理データは永続側に置く。バックエンドの製品とロック方式は未決
- 環境全体への無条件の `terraform destroy` は行わない
- Terraform を初回手動構築の後のどの時点で使うかは、NFR-CICD-008 に従い未決とする

## 12. コスト試算・予算管理

### 12.1 予算と通知

- 月額予算は 5,000円以内。この承認済み上限は変えない
- AWS Budgets の通知閾値は、50% が 2,500円相当、80% が 4,000円相当、100% が 5,000円相当
- 通知は課金の強制停止を保証しない
- AWS Budgets の情報は 1日最大 3回更新され、前回更新から通常 8〜12時間後である。利用から請求と通知までに遅れがあり、通知の時点で閾値を超えていることがある。通知後も費用は増え得る
- Organizations全体の税込月額上限5,000円、通常計画上限4,500円、予備費500円（10%）はBD-008で決定済み
- 学習終了時は、EC2 と RDS の停止だけで終わらせず、残っている課金リソースを確認する
- 過去の概算値（24時間稼働 約 16,900円、EC2・RDS のみ月 20時間 約 11,930円、ALB・NAT Gateway 等も必要時のみ 約 1,150円）は正式値にしない

### 12.2 確認できた東京リージョンの単価

2026-12-19 時点。税抜、オンデマンド。為替 150円は仮定である。

| 項目 | 単価 | 出典 |
|---|---|---|
| EC2 t4g.small Linux | 0.0216 USD/時 | AWS 東京 Linux オンデマンド価格データ。公開 2026-12-19 |
| RDS db.t4g.micro PostgreSQL Single-AZ | 0.025 USD/時 | RDS 価格表。公開 2026-12-14、適用 2026-12-01 |
| RDS gp3 PostgreSQL | 0.138 USD/GB-月 | 同上 |
| RDS バックアップ（無料枠超過分） | 0.095 USD/GB-月 | 同上 |
| EBS gp3 | 0.096 USD/GB-月 | AWS EBS 価格データ。公開 2026-12-19 |
| ALB | 0.0243 USD/時 | ELB 価格表。適用 2026-11-01 |
| ALB LCU | 0.008 USD/LCU-時 | 同上 |
| NAT Gateway | 0.062 USD/時 | EC2 価格表。公開 2026-12-19。`APN1-NatGateway-Hours` |
| NAT Gateway データ処理 | 0.062 USD/GB | 同上。`APN1-NatGateway-Bytes` |
| パブリック IPv4（使用中・未使用） | 0.005 USD/時 | VPC 価格表。適用 2026-12-01 |
| AZ 間等のリージョン内データ転送 | 0.01 USD/GB | EC2 価格表。`APN1-DataTransfer-Regional-Bytes` |
| S3 Standard（最初の 50TB） | 0.025 USD/GB-月 | S3 価格表。公開 2026-12-14 |
| ECR ストレージ | 0.10 USD/GB-月 | ECR 価格表。公開 2026-12-10 |
| Secrets Manager | 0.40 USD/シークレット-月、10,000 API リクエストあたり 0.05 USD | Secrets Manager 価格表。公開 2026-12-10 |
| CloudWatch Logs 保存 | 0.033 USD/GB-月 | CloudWatch 価格表。適用 2026-12-01 |
| CloudWatch Logs 取り込み（Standard） | 0.76 USD/GB | 同上 |
| CloudWatch 標準アラーム | 0.10 USD/アラーム-月 | 同上 |
| ACM 公開証明書（ACM 連携サービスで使う場合） | 追加料金なし | ACM 料金ページ |
| CloudTrail イベント履歴、管理イベントの最初の 1コピーの S3 配信 | 追加料金なし | CloudTrail 料金ページ。S3 保管料は別 |

未確認:

- インターネットへのデータ転送（東京）
- 税込額
- Systems Manager の料金
- Route 53 等の DNS 料金
- ドメイン取得、証明書検証、ALB 再作成に伴う費用
- ALB の実 LCU、通信量、NAT Gateway の実データ処理量
- 無料利用枠の適用可否

### 12.3 選定判断用の試算

次の計算は提案である。正式見積ではない。仮定は、1か月 730時間、1環境、公開 IPv4 3個、RDS と EBS は各 20GB である。LCU、通信量、NAT データ処理、税、S3、ECR、Secrets Manager、CloudWatch、バックアップ超過分は含めていない。

| 稼働条件 | 含めたもの | 概算 |
|---|---|---|
| 24時間稼働 | EC2、RDS、ALB、NAT Gateway、公開 IPv4、RDS ストレージ、EBS | 約 16,897円/月 |
| EC2 と RDS だけ月 20時間。ALB、NAT Gateway、公開 IPv4 は止めない。ストレージは保持 | 同上の単価 | 約 11,934円/月 |
| EC2、RDS、ALB、NAT Gateway、公開 IPv4 を月 20時間だけ動かし、ストレージは保持 | 同上の単価 | 約 1,146円/月 |
| 停止中の残存 | RDS ストレージ 20GB と EBS 20GB | 約 702円/月 |

読み取れる費用影響は次のとおりである。

- 24時間稼働は、確認済み項目だけで月額 5,000円を超える。NAT Gateway と ALB の時間料金が大きい。
- ALB と NAT Gateway を学習時以外も残すと、EC2 と RDS を止めても予算を超えやすい。
- 必要時だけ ALB と NAT Gateway を作り、学習後に削除する運用なら、確認済み項目の範囲では予算内に見える。ただし未確認費用があるため、予算内とは判定しない。
- Staging と Production がそれぞれ RDS、EBS、ALB、NAT Gateway を持つ場合、残存料金と稼働料金は環境数に応じて増える。同時常時稼働しない。必要な場合のみ費用確認・責任者事前承認（BD-009）。
- 最後の 1世代を 7日より長く残す場合、その保管料を残存料金に含める。

gp3 のベースライン性能を超える IOPS やスループットは、試算に含めていない。必要になった時点で追加する。

## 13. リスク・制約事項

既存リスク ID は維持する。本書では新しいリスク ID を付けない。

| 関連 | 内容 | 選定案での扱い |
|---|---|---|
| R-002 | 停止し忘れと残存料金による費用超過 | 学習後に ALB、NAT Gateway、不要な IPv4 を削除する。Budgets 通知は停止を保証しない |
| R-006 | セキュリティ設定の不備 | DB 非公開、最小権限、Session Manager、S3 非公開、OIDC を選定案に含める |
| R-011 | 単一サーバーの障害 | EC2 1台、RDS Single-AZ を許容する。RTO 4時間は目標 |
| R-012 | データ消失 | 24時間以内の取得、独立した保存先、復元試験、最後の 1世代保持を維持する |
| R-014 | 要件と設計の不整合 | 承認済み文書は未更新のまま残し、差分を第3節に書く |
| RDS 制約 | 7日で自動再起動する。停止中は自動バックアップが動かない | 停止日時記録・6日以内の確認・自動再起動後の実状態確認は決定済み。短時間稼働時の具体的取得検証は構築前 |
| ALB 制約 | 2 AZ 以上のサブネットが必要 | EC2 が 1台でも Public Subnet は複数 AZ を用意する |
| 学習時間 | 週 5時間未満 | 一次で冗長化、マルチテナント、AI は実装しない |

## 14. 将来的な拡張方針

次は拡張候補であり、現時点の実装スコープではない。

- ECS + Fargate
- Auto Scaling
- RDS Multi-AZ
- NAT Gateway の冗長化
- マルチテナント
- Lambda
- AI 需要予測・発注提案

スコープ 0.4 では、冗長化と負荷分散はインフラ改善、マルチテナントと AI は Release 2.0 以降の候補である。本書の候補列挙は、その範囲を広げない。

## 15. 未決事項・後続タスク

| ID | 内容 | 担当 | 決定予定 |
|---|---|---|---|
| BD-003-TBD-001 | 短時間稼働時のバックアップ取得と検証。停止中は自動バックアップが動かない | プロジェクト責任者 | 決定済み BD-018/019。20時間取得予定・停止前取得・独立監視1時間。実検証は後続 |
| BD-003-TBD-002 | RDS の 7日自動再起動への対策 | プロジェクト責任者 | 方針決定済み（BD-018 第11節）、手順検証は構築後 |
| BD-003-TBD-003 | 暗号化方式。NFR-SEC-002 | プロジェクト責任者 | 決定済み BD-007：EBS aws/ebs、RDS aws/rds、S3 SSE-S3。実設定は構築前 |
| BD-003-TBD-004 | バックアップ保存先を要件文書で確定するか。NFR-TBD-015 | プロジェクト責任者 | 決定済み NFR-TBD-015 / BD-018。環境別S3論理バックアップ・RDS PITR |
| BD-003-TBD-005 | CIDR、AZ、ポート、Security Group の正式値 | プロジェクト責任者 | CIDR・SG・ポート決定済み BD-005/006/009。実AZ名・設定・検証は構築前 |
| BD-003-TBD-006 | 各 AWS 環境に ALB、NAT Gateway、RDS を配置する | プロジェクト責任者 | 決定済み（BD-009）。必要環境のみ構築・稼働 |
| BD-003-TBD-007 | Terraform を初回手動構築の後のどの時点で使うか。NFR-CICD-008 | プロジェクト責任者 | インフラ改善の前 |
| BD-003-TBD-008 | 不要な手動スナップショットの削除条件 | プロジェクト責任者 | 決定済み BD-018 A3。7日経過・次正常世代・運用者承認、保護世代除外 |
| BD-003-TBD-009 | 停止後に残す料金の上限と、削除してよいリソース | プロジェクト責任者 | BD-023 最新試算・責任者承認前。保護世代の削除禁止 |
| BD-003-TBD-010 | 未確認料金の再確認。正式な月額判定 | プロジェクト責任者 | BD-023 最新試算・責任者承認前。現時点の予算適合は未確認 |
| BD-003-TBD-011 | Terraform 状態管理の置き場とロック方式 | プロジェクト責任者 | IaC 化の前 |
| BD-003-TBD-012 | ドメイン名と取得方針。計画書ではドメイン等は AWS 予算と分け、上限は未定 | プロジェクト責任者 | 外部公開前 |
| BD-003-TBD-013 | DNS 管理方法 | プロジェクト責任者 | 決定済み STEP 8-C A：Route 53。具体値・疎通は外部公開前 |
| BD-003-TBD-014 | ACM の証明書検証方法 | プロジェクト責任者 | 決定済み STEP 8-C A：ACM DNS検証。実証明書は外部公開前 |
| BD-003-TBD-015 | ALB 再作成時の DNS 更新方法 | プロジェクト責任者 | 決定済み STEP 8-C A：環境別Alias更新・HTTPS再検証。手順は構築前 |
| BD-003-TBD-016 | ドメイン、DNS、証明書検証、ALB 再作成に伴う費用 | プロジェクト責任者 | BD-023 最新試算、ドメイン具体費用は外部公開前 |
| BD-003-TBD-017 | 予備費 500円（10%） | プロジェクト責任者 | 決定済み BD-008 |
| BD-003-TBD-018 | S3 Gateway Endpoint、カスタムポリシー | プロジェクト責任者 | 決定済み BD-007：S3 Gateway Endpoint、カスタムポリシー。Interfaceは初期不採用 |
| NFR-TBD-017 | 保留した CD を起動のたびに再承認するか | プロジェクト責任者 | 決定済み BD-020：Staging再検証後再開、Production改めて手動判断 |
| NFR-TBD-009 | 監査ログの範囲と保存期間 | プロジェクト責任者 | 部分決定 BD-019：認証認可監査90日必須、その他範囲は責任者が運用設計で確定 |

後続タスクは次のとおりである。

- BD-004 で、単一障害点と学習時のみ稼働が読める構成図を描く
- BD-005 で、サブネットと経路を決める。DNS 管理方法と VPC Endpoint の採否もここで扱う
- BD-006 で、最小権限と、受信制限・送信許可を分けた通信ルールを書く。Session Manager の詳細設定と ACM 検証方法もここで扱う
- BD-007 で、計算資源と保存の置き場を書く
- BD-008 で、起動中と停止中の残存料金を分けて試算する。DNS、ドメイン関連費用、予備費の扱いも含める
- BD-009 で、環境分離と、ALB 再作成時の DNS 更新方法を扱う
- 計画書、スコープ、非機能要件、学習メモへ選定結果を反映するかは、責任者が別途判断する

## 16. 参考資料

| 資料 | URL |
|---|---|
| ALB のサブネット | https://docs.aws.amazon.com/elasticloadbalancing/latest/application/application-load-balancers.html |
| RDS を VPC で使う | https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_VPC.WorkingWithRDSInstanceinaVPC.html |
| RDS の停止 | https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_StopInstance.html |
| RDS バックアップ | https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithAutomatedBackups.html |
| RDS バックアップ保存期間 | https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithAutomatedBackups.BackupRetention.html |
| NAT Gateway | https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html |
| NAT Gateway の料金説明 | https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-pricing.html |
| EC2 価格表（東京） | https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonEC2/current/ap-northeast-1/index.json |
| RDS 価格表（東京） | https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonRDS/current/ap-northeast-1/index.csv |
| ELB 価格表（東京） | https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AWSELB/current/ap-northeast-1/index.csv |
| VPC 価格表（東京） | https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonVPC/current/ap-northeast-1/index.csv |
| S3 価格表（東京） | https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonS3/current/ap-northeast-1/index.csv |
| ECR 価格表（東京） | https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonECR/current/ap-northeast-1/index.csv |
| Secrets Manager 価格表（東京） | https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AWSSecretsManager/current/ap-northeast-1/index.csv |
| CloudWatch 価格表（東京） | https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonCloudWatch/current/ap-northeast-1/index.csv |
| ACM 料金 | https://aws.amazon.com/certificate-manager/pricing/ |
| CloudTrail 料金 | https://aws.amazon.com/cloudtrail/pricing/ |
| Session Manager の前提条件 | https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-prerequisites.html |
| AWS Budgets | https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html |

プロジェクトの現行数値と条件は非機能要件1.0、スコープ0.5、計画書1.2を正とする。旧版参照・参考価格は当時の履歴であり、現行採否は本文および最新版一覧による。

## 17. 変更履歴

| Version | 日付 | 変更内容 |
|---|---|---|
| 0.1 | 2026-12-19 | BD-003 の初版 Draft。選定案、不採用案、費用への影響、未決事項を記録した。既存の承認済み文書は変更していない |
| 0.2 | 2026-12-19 | RV-BD003-001〜RV-BD003-004。論理構成図の通信経路、受信と送信の区別、Session Manager の利用条件、ドメイン・DNS・ACM の未決事項、Budgets の通知遅延と予備費の提案、学習終了時の課金リソース確認を追記した。技術選定と月額 5,000円は変えていない |
| 0.3 | 2026-12-19 | プロジェクト責任者が承認した。Status を承認済みに更新した。技術選定、費用条件、未決事項は変えていない |

## BD-022 関連変更の記録（2026-12-30）

Management（組織管理・一括請求）、Shared Services（Infrastructure OU、ECR共有）、Staging（NonProduction OU）、Production（Production OU）の4アカウント。Management にアプリ資源を置かない。SCP は Staging 検証から段階導入。各環境の DB・秘密情報・バックアップを分離。費用は税込5,000円以内（通常4,500円・予備500円）、最新の料金検証は BD-023 で行う。

関連 Issue: #84、#54、#75。この変更は既決定事項の本文反映であり、新しい業務要件の承認、実装・実環境の検証、Issue の完了を意味しない。以前の版の履歴・参考試算は当時の記録として維持する。

## BD-022 STEP 7-B 改訂（0.5）

承認済み予算・ログ・RDS運用方針を本文に統合。

自動再起動検知後は ALB とアプリを起動せず、業務書き込みを閉じたまま実状態と必要なバックアップ状態を確認し、不要ならRDSを再停止する（BD-018 第11節）。確認だけでは自動再起動を防げない。

## BD-022 STEP 8-C 個別承認（0.6、2026-12-30）

責任者のA決定により 0.5 から 0.6 へ改訂し個別Approved。開始HEAD `ef7424bd10ed97d587bc9f6c688417fb239af714`。承認済みの方針と構築前の具体値・実検証を区別する。過去版の変更記録・参考値は履歴。基本設計全体の承認、AWS操作、実装試験、Issue Close、mainマージは未実施。

Route 53 の環境別ホスト名から各 ALB へ Alias レコードを設定し、ACM の DNS 検証を採用する。ALB 再作成時に対象環境の Alias を更新し、証明書・ターゲット・HTTPS 疎通を確認する。ドメイン名・登録先・費用・ホストゾーンの具体値は外部公開前、料金は BD-023、責任者が決定する。未検証では外部業務公開しない（STEP 8-C A）。

Organizations 全体で税込月額5,000円以内、通常計画4,500円、予備500円。BD-023 の最新再見積・承認前に構築しない。旧単価・旧試算は履歴。
