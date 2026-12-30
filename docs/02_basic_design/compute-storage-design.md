# コンピューティング・ストレージ設計書

- 文書ID: BD-DOC-007
- 文書名: コンピューティング・ストレージ設計書
- Version: 0.8
- Status: Approved（個別既承認維持、2026-12-30 STEP 10：TBD状態・期限の整合のみ。実試験・全体承認は別）
- タスクID: BD-007
- 関連Issue: BD-007（[#24](https://github.com/YuyaK0409/Inventory-Management--System/issues/24)）
- 根拠: [計画書](../00_project/project-plan.md) 1.2、[WBS](../00_project/wbs.md) 0.8、[リスク](../00_project/risk-register.md) 0.7、[機能要件](../01_requirements/functional-requirements.md) 0.7、[非機能要件](../01_requirements/non-functional-requirements.md) 1.0、[スコープ](../01_requirements/scope.md) 0.5（Approved）。関連設計の現行版は[基本設計レビュー記録](basic-design-review.md)の最新版一覧を正とする。
- 作成日: 2026-12-19

本書は BD-007 の計算資源と保存先の設計案である。WBS の完了条件は、BD-003 の選定案を参照していることである。正式決定はプロジェクト責任者が行う。AWSリソースの作成、Terraform、アプリケーション、Docker の実装は対象外である。正式な費用見積は BD-008、環境分離は BD-009、バックアップの詳細手順は BD-018、監視の詳細は BD-019 で行う。

文中の区分は次のとおりとする。

- 決定済み: 責任者が BD-007 の設計方針として示した事項、または承認済み要件・選定・構成
- 提案: AI が整理した採用案、比較、検証手順、図の描き方。責任者の承認前は未決
- 未決: 後続タスクで決める事項
- 公式制約: 公式資料で確認した AWS の動作。本書の承認事項とは分けて書く

初期スペックは、性能検証前の仮説である。アカウント ID、ARN、リソース名が未決の箇所は、プレースホルダーを使う。

## 1. 文書管理情報・変更履歴

| 項目 | 内容 |
|---|---|
| 目的 | 計算資源と保存の置き場を書き、BD-003 の選定案を具体化する |
| 対象範囲 | 一次開発の学習環境。Staging と Production は学習用の疑似環境 |
| 対象外 | AWSリソースの作成、費用の正式見積、環境の物理分離、バックアップ手順の確定、監視閾値の正式決定 |
| 後続 | BD-008 費用、BD-009 環境分離、BD-018 バックアップ、BD-019 監視 |
| 承認 | 本書は Draft である。既存の承認済み文書と、BD-005、BD-006 の本文は更新していない |

| Version | 日付 | 変更内容 |
|---|---|---|
| 0.1 | 2026-12-19 | BD-007 の初版 Draft。EC2、EBS、RDS、S3、サイジング、監視方針、復旧方針の概要、未決事項を記録した |
| 0.2 | 2026-12-20 | 0.1 に対する初回指摘 RV-BD007-001〜RV-BD007-008 を反映した。手動スナップショットの取得条件、ストレージ自動拡張の開始条件、RDS の Unlimited 固定、初期候補の区分、構築後検証、CloudWatch Agent の経路、負荷試験の件数条件、Gateway Endpoint の読み方を更新した。初期スペック、CIDR、SG の許可ポート、サービス選定は変えていない。BD-005 と BD-006 の本文は更新していない |
| 0.3 | 2026-12-20 | 0.2 に対する再レビュー指摘 M-001〜M-005、m-002、m-003 を反映した。CPU とメモリの見直し区分、RPO の検証条件、バックアップ前後の停止条件、Gateway Endpoint のポリシーと ECR レイヤー、Elastic IP とルート更新、TLS 検証、DB 接続の渡し先、同一 EC2 の共有制約、負荷試験の応答時間と整合性検証、BD-005 / BD-006 の参照状況を更新した。初期スペック、CIDR、SG の許可ポート、サービス選定は変えていない。BD-005 と BD-006 の本文は更新していない |

## 2. 設計目的

計算資源と保存先を分けて設計する。業務データは RDS に置き、バックアップと必要な監査ログは S3 に置く。EC2 のローカルディスクだけに重要な業務データを置かない。

WBS の完了条件に加え、次を読めるようにする。

- 初期スペックが性能検証前の仮説であること
- 単一サーバーと Single-AZ が単一障害点であること
- 学習時のみ稼働し、停止中も残る保存料金があること
- 99.5% と RTO 4時間は要件上の目標であり、初期構成での達成を保証しないこと
- RPO 24時間は、NFR-REC-001 の MVP必須の検証条件であること

## 3. 前提条件・制約

### 3.1 承認済みの前提

- 範囲の正本はスコープ 0.4 である。MVP の機能範囲は拡大しない。
- 同時利用者数は 10人である。NFR-PER-001
- 一次開発は 1社専用である。将来の SaaS 化は考慮するが、一次では実装しない。
- フロントエンドは Next.js / TypeScript、バックエンドは Python / FastAPI である。BD-004
- リージョンは東京である。
- 月額予算は 5,000円以内である。正式判定は BD-008
- AWS は学習時だけ稼働し、停止が通常状態である。
- 初期構成は単一サーバーである。
- 99.5% と RTO 4時間は目標であり、初期構成の保証ではない。
- RPO 24時間は MVP必須の検証条件である。NFR-REC-001
- 実際の顧客データは使わない。
- バックアップ保存は 7日間。最後に成功した復元可能な 1世代は、次の取得が成功するまで残す。
- 学習終了時は、バックアップの成功を確認してから停止する。NFR-REC-005
- 保存データとバックアップの暗号化は必須である。NFR-SEC-002
- DB をインターネットへ直接公開しない。NFR-SEC-003

### 3.2 承認済みの選定と構成

BD-003 0.3 と BD-004 0.3 から、次を参照する。

- EC2 1台 + Docker
- RDS for PostgreSQL Single-AZ、非公開
- EBS は EC2 の OS とアプリケーション
- S3 はバックアップファイル等
- ALB、Public NAT Gateway、ECR、CloudWatch、CloudTrail、Session Manager、Secrets Manager
- Next.js と FastAPI は、同一 EC2 上の別コンテナ
- EC2 は Private Application Subnet、RDS は Private DB Subnet

### 3.3 既存文書との扱い（旧版作成時点の履歴。現行状態は最新版一覧）

| 文書 | 現行の記述 | 本書での扱い |
|---|---|---|
| 計画書 1.1 | Next.js、PostgreSQL、Docker Compose、k6、CloudWatch は暫定 | 構成は BD-004 を使う。計画書は更新しない。Locust は学習順序の提案 |
| BD-003 0.3 | 試算仮定の EC2 は `t4g.small`。暗号化方式は BD-007。VPC Endpoint は未決 | 初期候補は `t3.small`。試算仮定とは分ける。暗号化方式と S3 Gateway Endpoint は本書の設計案 |
| BD-004 0.3 | ポート 3000、8000、5432 は候補 | 通信設計の値として使う。BD-004 本文は更新しない |
| BD-005 0.2 | 文書 Status は Draft。Issue [#22](https://github.com/YuyaK0409/Inventory-Management--System/issues/22) は CLOSED。PR [#51](https://github.com/YuyaK0409/Inventory-Management--System/pull/51) は MERGED。S3 等への通信は NAT Gateway 経由。VPC Endpoint は未決 | 設計値は参照する。Issue 完了を設計書の正式承認とは書かない。Gateway Endpoint の経路追加は影響として書く。本文は更新しない |
| BD-006 0.3 | 文書 Status は Draft。Issue [#23](https://github.com/YuyaK0409/Inventory-Management--System/issues/23) は CLOSED。PR [#52](https://github.com/YuyaK0409/Inventory-Management--System/pull/52) は MERGED。BD-005 の Security Group 案は正式採用。S3 権限はバックアップ方式確定後。CloudWatch Agent の権限は未記載 | 影響と引き継ぎだけ書く。Issue 完了を設計書の正式承認とは書かない。本文は更新しない |
| 非機能要件 0.5 | バックアップ保存先は NFR-TBD-015。暗号化方式は基本設計 | 設計書では S3 と方式案を書く。要件文書は更新しない |

### 3.4 公式制約

- `t3.small` は 2 vCPU、2 GiB、ベースライン 20%/vCPU、1時間あたり 24 クレジット、最大蓄積 576 クレジットである。
- `t3.medium` は 2 vCPU、4 GiB である。CPU ベースライン、クレジット獲得量、最大蓄積は `t3.small` と同じである。
- `t3.large` は 2 vCPU、8 GiB、ベースライン 30%/vCPU、1時間あたり 36 クレジットである。
- T3 の既定クレジットモードは Unlimited である。Unlimited では、24時間平均がベースラインを超えると余剰クレジットが課金される。
- T3 のクレジット残高は、停止後 7日間保持される。
- gp3 のベースラインは 3,000 IOPS、125 MiB/s である。この範囲はストレージ料金に含まれる。
- RDS の保存時暗号化は作成時に有効にする。既存インスタンスを後から暗号化したり、キーを変更したりはできない。
- RDS for PostgreSQL 15 以降は、`rds.force_ssl` の既定が 1 である。
- RDS は作成時に SSL 証明書を作る。証明書の検証を有効にすると、証明書の CN に DB インスタンスのエンドポイントが入る。libpq 系クライアントの既定 `sslmode` は `prefer` である。`verify-full` では CA 証明書と接続先ホスト名を検証する。
- RDS は最大 7日連続で停止できる。停止中はインスタンス時間を課金しない。ストレージとバックアップは課金する。7日後に自動再起動する。
- RDS の自動バックアップは、インスタンスが `available` のときだけ作成される。
- RDS の手動スナップショットは、インスタンスが `available` のときだけ取れる。停止操作のときに、任意で停止直前のスナップショットを取れる。停止中は取れない。
- 手動スナップショットは、自動バックアップの保持期間の対象ではない。自動的な有効期限はない。
- RDS の自動バックアップと手動スナップショットは、RDS が Amazon S3 に保存する。利用者が作るバケットとは別である。
- `db.t4g.micro` は 2 vCPU、1 GiB である。PostgreSQL の最大ストレージは 6 TiB である。
- RDS の gp3 は、PostgreSQL で 20〜399 GiB のとき 3,000 IOPS、125 MiB/s である。この範囲では追加の IOPS 指定はできない。
- RDS のバーストクラスは Unlimited で構成される。`db.t4g` も Unlimited である。`ModifyDBInstance` に、EC2 のようなクレジットモード変更項目はない。
- RDS のストレージ自動拡張は、空き容量が割り当て容量の 10% 以下で、その状態が少なくとも 5分続き、前回変更のストレージ最適化が完了し、過去 24時間のストレージ変更が 4回未満のときに始まる。上限は現行容量より少なくとも 10% 大きくする。拡張後は容量を減らせない。
- S3 の新規バケットは、既定で SSE-S3 により暗号化される。パブリックアクセスブロックは新規バケットで既定有効である。バージョニングは既定無効であり、明示的に有効化する。
- S3 Gateway Endpoint に追加料金はない。ルートテーブルへ関連付ける。Security Group は S3 への通信を許可する必要がある。
- Gateway Endpoint の既定ポリシーは Full Access である。Endpoint Policy は、Endpoint を通る操作の上限であり、IAM Role とバケットポリシーの代わりにはならない。
- ECR はイメージレイヤーを S3 に置く。レイヤー取得には、東京では `prod-ap-northeast-1-starport-layer-bucket` への `s3:GetObject` が必要になる。
- Public NAT Gateway には Elastic IP を関連付ける。関連付けを外した Elastic IP は、解放するまでアカウントに残り、課金され得る。
- EC2 の標準メトリクスに、メモリ使用率とディスク使用率は含まれない。CloudWatch Agent が必要である。
- 起動時に付けたルート EBS は、既定でインスタンス終了時に削除される。

## 4. コンピューティング設計

### 4.1 初期候補

責任者が示した初期候補は次のとおりである。性能検証前の仮説である。

| 項目 | 値 | 区分 |
|---|---|---|
| インスタンスタイプ | `t3.small` | 初期候補。性能検証前の仮説 |
| vCPU | 2 | 公式仕様 |
| メモリ | 2 GiB | 公式仕様 |
| OS | Amazon Linux 2023 | 決定済みの方針 |
| アーキテクチャ | x86-64 | 決定済みの方針 |
| 台数 | 1台 | 承認済みの単一サーバー |
| 配置 | Private Application Subnet。初期は Private App A | BD-004、BD-005 |
| コンテナ | Docker Compose で Next.js と FastAPI | BD-004 |
| 振り分け | ALB | BD-003、BD-004 |
| 管理アクセス | SSM Session Manager | BD-003、BD-006 |
| スケール | 初期は手動スケールアップ。Auto Scaling は使わない | 決定済みの方針 |

BD-003 の費用試算仮定は `t4g.small` である。本書の初期候補 `t3.small` とは別である。費用差は BD-008 で扱う。

2 GiB には、OS、Docker、Next.js、FastAPI、SSM Agent、CloudWatch Agent を載せる。同時 10人で足りるかは、負荷試験前には確定しない。

### 4.2 CPU クレジット

比較は次のとおりである。

| モード | クレジット不足時 | 費用 | 扱い |
|---|---|---|---|
| Standard | 蓄積クレジットを使い切ると、ベースラインまで性能が下がる | 余剰クレジット課金はない | 採用案 |
| Unlimited | ベースラインを超えて動き続けられる | 24時間平均がベースラインを超えると余剰クレジットが課金される | 代替案 |

決定済み: 初期は Standard とする。理由は、月額 5,000円、学習時のみ稼働、同時 10人である。Unlimited は T3 の既定だが、予算制約を優先して Standard を明示する案とする。

`t3.small` と `t3.medium` の CPU ベースラインおよび CPU クレジット獲得量は同じである。`t3.medium` への変更は、主にメモリ不足への対応とする。

Standard でクレジット不足が続く場合は、先に原因を見る。CPU 不足時は、処理の最適化、Unlimited モード、CPU ベースラインの高いインスタンスへの変更を検討する。例として `t3.large` はベースライン 30%/vCPU である。初期の CPU クレジットモードは Standard と確定した（BD-007-TBD-001）。

### 4.3 リソース使用とコンテナ制限

提案:

- CloudWatch Agent は初期のOSログ収集に利用し、メモリとディスク監視は後半に段階導入する。
- Next.js と FastAPI に、コンテナ単位のメモリ上限と CPU 上限を置く。
- 上限の具体値は、測定前の仮値とし、負荷試験後に見直す。BD-007-TBD-002
- アプリコンテナは awslogs で CloudWatch Logs に出力し、14日保持。ローカルに残るOS・Docker関連ログだけをサイズと世代で適切にローテーションする。
- コンテナの再起動だけで業務データを失わない。永続データは RDS に置く。

同一 EC2 上の制約は、BD-004 と BD-006 のままである。Next.js と FastAPI は、同じ Security Group と IAM Role を共有する。コンテナ単位の完全な分離はできない。コンテナを分けても、EC2 障害時は両方止まる。

### 4.4 AMI の選定・更新・再構築

提案:

- AMI は、SSM パラメータ `/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64` が指す Amazon Linux 2023 x86_64 を使う。
- 構築時点の AMI ID を記録する。
- 更新は、新しい AMI で再構築できることを確認してから行う。稼働中インスタンスへの場当たりの更新だけに頼らない。
- アプリは ECR のイメージから起動する。ルートボリュームをアプリの正本にしない。
- 再構築手順の詳細は、運用設計と BD-020 へ渡す。

### 4.5 将来学習

次は一次開発の必須にしない。

- ARM64（`t4g` 系）
- ECS + Fargate
- Auto Scaling

## 5. EBS設計

決定済みの方針:

| 項目 | 値 |
|---|---|
| ボリュームタイプ | gp3 |
| 初期容量 | 20 GiB |
| IOPS | 3,000 |
| スループット | 125 MiB/s |
| 保存時の暗号化 | 有効 |
| キー | AWS 管理キー `aws/ebs` |
| 構成 | 初期はルートボリューム 1個 |

提案:

- 指定した IOPS とスループットは、gp3 のベースラインであり、追加性能の課金対象にしない。
- EC2 停止時は EBS を保持する。停止中も容量料金は残る。
- EC2 終了時は、必要なバックアップと再構築可能性を確認したうえで、ルート EBS を削除する。
- 起動時のルートボリュームは既定で終了時削除である。終了前に、スナップショットまたは AMI、RDS、S3 の状態を確認する。
- 重要な業務データは、EBS だけに置かない。正本は RDS とする。
- OS、Docker イメージ、ログ、一時ファイルは EBS に置いてよい。ログはローテーションする。

スナップショットによる復元の概要は次のとおりである。詳細手順は BD-018 で書く。

1. 対象ボリュームまたはインスタンスからスナップショットを取る。
2. スナップショットから新しいボリューム、または AMI を作る。
3. 新しい EC2 を起動し、RDS と S3 の業務データと矛盾しないかを確認する。
4. 業務データの復旧は、EBS ではなく RDS のバックアップを正とする。

暗号化を有効にしたボリュームから取るスナップショットも暗号化される。

## 6. RDS設計

決定済みの方針:

| 項目 | 値 |
|---|---|
| エンジン | PostgreSQL |
| インスタンスクラス | `db.t4g.micro` |
| 構成 | Single-AZ |
| ストレージ | gp3、初期 20 GiB |
| Public Access | 無効 |
| 配置 | Private DB Subnet。初期は Private DB A |
| 保存時の暗号化 | 有効 |
| 通信時の暗号化 | TLS |
| 秘密情報 | Secrets Manager |
| 自動バックアップ保持 | 7日間 |
| 削除保護 | 有効 |
| リードレプリカ | 初期は採用しない |

公式仕様として、`db.t4g.micro` は 2 vCPU、1 GiB である。同時 10人で足りるかは仮説であり、負荷試験前には確定しない。

提案:

- 保存時暗号化のキーは、AWS 管理キー `aws/rds` とする。作成時に有効にする。BD-007-TBD-003
- PostgreSQL の版は構築前に決める。15 以降なら `rds.force_ssl` の既定は 1 である。版にかかわらず、TLS 以外の接続は拒否する。BD-007-TBD-004
- TLS では、RDS の証明書と接続先ホスト名を検証する。libpq 系クライアントでは `sslmode=verify-full` を使う。CA 証明書は、RDS が案内するものを信頼ストアまたは `sslrootcert` で参照する。
- 接続情報は Secrets Manager から取る。Git、イメージ、ログに出さない。DB 接続情報は FastAPI だけに渡す。Next.js には渡さない。
- アプリ用 DB ユーザーは、マスターユーザーと分ける。必要な接続と、業務に必要な DML に限る。詳細な GRANT は後続の DB 設計で書く。
- 将来の冗長化候補は Multi-AZ とリードレプリカである。初期は採用しない。

### 6.1 PITR と手動スナップショット

| 項目 | 自動バックアップと PITR | 手動スナップショット |
|---|---|---|
| 取得 | 保持期間中、RDS が自動で取る | 利用者が取る |
| 戻せる時点 | 保持期間内の任意時点。トランザクションログはおおむね 5分間隔で S3 へ上がる | スナップショットを取った時点 |
| 停止中 | 自動バックアップは作られない | 手動スナップショットは `available` のときに取る。停止操作時に、任意で停止直前のスナップショットを取れる。停止中は取れない。詳細は BD-018 |
| インスタンス削除後 | 削除時に自動バックアップを残すかを選ぶ。残さない場合は削除される | 手動スナップショットはインスタンス削除後も残る |
| 有効期限 | 保持期間を過ぎた自動バックアップは削除対象になる | 自動バックアップのような保持期間も、自動的な有効期限もない |
| 用途 | 障害直前への復旧 | 重要な変更前の保管、長期の計画停止前 |

RDS のバックアップ保管は、利用者がバックアップファイルを置く S3 バケットとは分ける。

取得時の方針:

- バックアップ取得前に、アプリケーションからの書き込みを停止する。具体手段は BD-018 で書く。
- 取得に失敗したら再実行する。5分間隔で最大2回自動再試行し、その後は運用者が成功まで対応する（BD-019）。
- 取得成功を確認してから RDS を停止する。

### 6.2 停止時の制約

- 最大 7日連続で停止できる。
- 7日を過ぎると自動再起動し、インスタンス時間の課金が再開する。BD-018 第11節の停止日時記録、6日以内の次回利用予定確認、自動再起動後の状態確認を行う。
- 停止中は自動バックアップが作られない。停止中の時間は、保持期間の計算に含めない。
- 停止中は手動スナップショットも取れない。停止操作時に、任意で停止直前のスナップショットを取れる。
- 停止中も、ストレージとバックアップの料金は残る。
- 停止中は、原則としてインスタンスを変更できない。
- 学習終了時は、アプリケーションからの書き込みを止め、バックアップの成功を確認してから RDS を停止する。EC2 の停止も同じ確認の後にする。
- バックアップに失敗したら再実行し、成功するまで停止しない。NFR-REC-005
- 短時間稼働時の取得方法は、BD-003-TBD-001 と BD-018 で扱う。

### 6.3 ストレージ自動拡張と CPU クレジット

ストレージ自動拡張の提案:

- 上限付きで有効にする。
- 拡張後は容量を減らせない。上限なしにはしない。
- 公式の開始条件は次のとおりである。
  - 空き容量が割り当て容量の 10% 以下
  - その状態が少なくとも 5分続く
  - 前回変更のストレージ最適化が完了している
  - 過去 24時間のストレージ変更が 4回未満
- 上限は、現行容量より少なくとも 10% 大きくする。上限接近の通知を避ける推奨は、現行容量より少なくとも 26% 大きくすることである。
- 自動拡張上限は30 GiBとする（BD-007-TBD-005 決定済み）。費用影響は BD-008 で見る。

CPU クレジット:

- 公式制約として、RDS のバーストクラスは Unlimited で構成される。`db.t4g.micro` も Unlimited である。
- `ModifyDBInstance` に、EC2 のようなクレジットモード変更項目はない。RDS を Standard へ変える前提にはしない。
- 24時間平均がベースラインを超えると、余剰クレジットが課金され得る。
- EC2 の Standard 採用案とは分けて書く。RDS の費用影響は BD-008 へ渡す。
- `CPUCreditBalance` と `CPUCreditUsage` を監視対象にする。
- クレジット不足や余剰課金が続く場合は、クラスの見直しを BD-008 と合わせて検討する。

## 7. S3設計

決定済みの方針:

- 用途は、バックアップと、必要な監査ログの保存である。
- 既存 MVP の機能範囲は拡大しない。商品画像や CSV 保管は足さない。
- ストレージクラスは Standard とする。
- 東京リージョンに置く。
- パブリックアクセスをブロックする。
- 保存時の暗号化は SSE-S3 とする。
- HTTPS を使う。
- バックアップ用バケットのバージョニングを有効にする。
- IAM Role による最小権限を適用する。

提案:

- バケットは、環境ごと、用途ごとに分ける。名称は構築前に決める。BD-007-TBD-007
- Staging と Production は別アカウント・別VPC、S3バケットは環境別（BD-009決定済み）。
- 監査ログ用バケットのバージョニング要否は、保存対象が決まってから決める。NFR-TBD-009
- バケットポリシーで、TLS 以外の通信を拒否する。
- EC2 Role の S3 権限は、対象バケットだけに限る。BD-006 の現行方針どおり、バックアップ方式の確定後に付ける。
- ライフサイクルで旧バージョンを管理する。通常の世代は 7日を前提にする。
- 最後に成功した復元可能な 1世代は、次の取得が成功するまで、ライフサイクルだけで消さない。daily/ 通常7日、protected/ は通常Lifecycle対象外（BD-018 A1/A3）。
- バージョニング中の旧バージョンも課金対象である。残し過ぎない。

### 7.1 S3 Gateway Endpoint

決定済み: S3 Gateway Endpoint を使う。Interface Endpoint は使わない。NAT Gateway は残す。

関連する BD-005/006 本文へ反映済み。影響は次のとおり。

| 対象 | 影響 | 引き継ぎ |
|---|---|---|
| ルートテーブル | Private App のルートテーブルへ、S3 のプレフィックスリスト経路を関連付ける。Private DB にインターネット既定経路は置かない | BD-005 の更新 |
| Security Group | 現行の EC2 外向き 443 でも到達し得る。S3 プレフィックスリスト指定への変更は任意の強化案 | BD-006 の更新 |
| NACL | 初期はデフォルト NACL のままとする。プレフィックスリストは NACL では参照できない | BD-005 |
| IAM | Gateway Endpoint は権限の代わりにならない。Role とバケットポリシーは別に必要。EC2 Role へ広い S3 権限は付けない | BD-006、BD-018 |
| Endpoint Policy | Endpoint を通る S3 操作の上限である。初期からカスタムポリシーでプロジェクトバケットと必要な ECR レイヤーバケットに限定する（BD-007-TBD-008 決定済み）。 | BD-006 |
| NAT Gateway | Session Manager、ECR API、CloudWatch、Secrets Manager には引き続き必要。CloudWatch Agent の HTTPS 送信も NAT Gateway 経由である | BD-005 |
| ECR | イメージレイヤーは S3 に置かれる。Gateway Endpoint 採用後は、レイヤー取得が Gateway Endpoint を通る。ECR API 自体は NAT Gateway 経由のままとする。東京のレイヤーバケットは `prod-ap-northeast-1-starport-layer-bucket` である | BD-005、BD-006 |
| 費用 | Gateway Endpoint 自体の追加料金はない。NAT Gateway のデータ処理量は減り得る | BD-008 |
| DNS | VPC の DNS 解決と DNS ホスト名は有効のままとする | BD-005 |

Gateway Endpoint 採用は決定済み。BD-004/005/006 と共通の経路として、S3 と ECR レイヤー取得を S3 Gateway Endpoint 経由、ECR API・Registry 等を NAT Gateway 経由とする。

| 通信 | 採用後の経路案 |
|---|---|
| S3 本体。バックアップ、監査ログ | Gateway Endpoint |
| ECR のイメージレイヤー取得 | Gateway Endpoint |
| ECR API、Session Manager、CloudWatch、CloudWatch Agent、Secrets Manager | NAT Gateway |

Gateway Endpoint は、同じリージョンの S3 にだけ使える。作成や変更のとき、既存の接続が切れることがある。

## 8. サイジング・スケーリング設計

方針:

- 最小限の実用的なスペックから始める。
- 初期スペックは性能検証前の仮説である。
- 初期は手動スケールアップとし、Auto Scaling は使わない。
- アプリケーションはステートレスを意識して設計する。
- JWT、Redis、Cognitoは初期不採用。FastAPI＋PostgreSQLセッション（BD-013/014決定済み）。

見直しの目安は提案である。正式な閾値は BD-019 で決める。

| 兆候 | 先に見ること | 見直し候補 |
|---|---|---|
| メモリ不足、コンテナの強制終了 | CloudWatch Agent のメモリ、コンテナ上限 | コンテナ上限の見直し、`t3.medium` |
| CPU クレジット不足 | `CPUCreditBalance`、CPU 使用率 | 処理の最適化、Unlimited、CPU ベースラインの高いインスタンス |
| ディスク逼迫 | ディスク使用率、Docker ログ | ログローテーション、容量見直し |
| DB 接続過多、CPU クレジット不足 | 接続数、RDS の CPU クレジット | 接続の見直し、クラス見直し |
| ストレージ逼迫 | RDS の空き容量 | 自動拡張の上限確認 |

`t3.small` と `t3.medium` は、CPU ベースラインとクレジット獲得量が同じである。`t3.medium` は主にメモリ不足への対応とする。スケールアップは手動とし、実施前に費用影響を見る。

## 9. 性能監視方針

決定済みの選定: CloudWatch を使う。

決定済み: CloudWatch Agent はOSログ収集に利用し、メモリ・ディスクの監視は段階導入する。Agent の権限はBD-019および更新した IAM 設計を参照する。Agent の HTTPS 送信は、S3 Gateway Endpoint を使っても NAT Gateway 経由である。Session Manager も NAT Gateway が必要である。

監視対象:

| 対象 | 取得元の案 |
|---|---|
| CPU 使用率 | EC2、RDS の標準メトリクス |
| CPU クレジット | EC2、RDS のクレジットメトリクス |
| メモリ使用率 | CloudWatch Agent |
| ディスク容量 | CloudWatch Agent。RDS は空き容量メトリクス |
| DB 接続数 | RDS の標準メトリクス |
| API 応答時間 | アプリまたは ALB。方式は BD-019 |
| エラー率 | ALB またはアプリログ。方式は BD-019 |

閾値は暫定提案である。正式決定は BD-019 で行う。非機能要件の暫定値がある項目は、その値を参照する。

| 項目 | 暫定提案 | 要件上の扱い |
|---|---|---|
| CPU またはメモリ | 80% 以上が 5分継続 | NFR-OPS-003。一次開発後半 |
| ディスク | 80% 以上 | NFR-OPS-004。一次開発後半 |
| HTTP 5xx | 5分に 5件以上 | NFR-OPS-005。一次開発後半 |
| CPU クレジット | 残高低下を見る。数値は未決 | BD-019 |
| DB 接続数 | 上限接近を見る。数値は未決 | BD-019 |
| API 応答時間 | p95 500ms は改善目標 | NFR-PER-005。常時監視は後半 |
| バックアップ失敗、未実施 | 失敗の都度、未実施 | NFR-OPS-007、011。MVP必須。詳細は BD-018、BD-019 |

通知先は開発者メール（BD-019 第11節、D12は有人対応時間）。計画停止中は対象サービスの通常通知のみ抑制し、独立バックアップ監視は維持する。

### 9.1 負荷試験

方針: 必須試験は k6 Smoke/Load（BD-021、NFR-PER-001）。Locust は任意の学習・比較であり、必須試験の代替にしない。

同時10人の必須シナリオは非機能要件1.0の確定条件を使う。

| 項目 | 要件・検証条件 |
|---|---|
| 同時仮想ユーザー | 10人 |
| 継続時間 | 10分間 |
| 操作間隔 | 1〜3秒 |
| 測定環境 | 起動中の Staging |
| 対象操作 | 商品、在庫、受注、発注の参照と 1件更新。集計は含めない |
| 商品データ | 10,000 SKU。改善目標の参考条件。合格条件にはしない |
| 受注データ | 100,000件。改善目標の参考条件。合格条件にはしない |
| 画面応答 | p95 2秒以内。NFR-PER-004。暫定改善目標。API 時間とは別に集計する |
| API 応答 | p95 500ms以内。NFR-PER-005。暫定改善目標。画面描画は含めない |

MVP 必須は、10人で操作できること（NFR-PER-001）である。画面応答、API 応答、10,000 SKU、100,000件は改善目標であり、未達だけでは不合格にしない。正常負荷の予期しないHTTP 5xx 0件、必須業務成立、在庫数量・履歴不整合0件は必須。1件以上はFail/Block。意図的障害注入は別試験、結果・件数・証跡保存（NFR-TBD-007 STEP 8-B A）。承認済み非機能要件の数値と適用区分は変えない。

同時操作時の整合性検証も行う。方式は後続の基本設計で決め、本書では合格条件の参照だけを書く。

| 項目 | 要件 | 確認内容 |
|---|---|---|
| 途中失敗時のロールバック | NFR-REL-001。MVP必須 | 1件の処理を失敗させ、数量が半分だけ変わらないこと |
| 同時操作時の在庫数量 | NFR-REL-002。MVPの品質条件 | 同時操作で在庫数量が崩れないこと。販売可能在庫数をゼロ未満にしないこと |
| 二重反映 | NFR-REL-003。MVPの品質条件 | 同一の入庫または出庫を二度、数量へ反映しないこと。同一利用者・同一操作・同一Idempotency Key（BD-021決定済み） |

測定、分析、改善、再テストの手順案:

1. 初期スペック、データ件数、監視項目を記録する。
2. k6 Smoke/Loadで同時10人の必須シナリオを実行する。
3. 画面応答、API 応答、エラー、CPU、クレジット、メモリ、ディスク、DB 接続数、在庫数量を残す。
4. ボトルネックがアプリ、EC2、RDS、ディスクのどこかを分ける。
5. 設定、問い合わせ、スペックのいずれかを 1つ変える。
6. 同じ条件で再テストし、前後を比較する。
7. Locustは任意の学習比較のみ。

## 10. バックアップ・復旧方針

本書では置き場と制約を書く。取得間隔、手順、復元試験の詳細は BD-018 で書く。

置き場:

- 業務データの正本は RDS とする。
- RDS の自動バックアップ、PITR、手動スナップショットを使う。
- サーバーから独立した保存として、S3 にバックアップファイル等を置く。BD-003 の選定。NFR-TBD-015 決定済み（RDS自動バックアップ/PITRと環境別S3論理バックアップ）。
- EBS スナップショットは、OS とアプリの再構築用とする。業務データの正本にはしない。

方針:

- 稼働中は20時間ごとに取得予定とし、学習停止前にも取得する。独立監視1時間、RPO上限24時間は別判定（BD-019 D2、NFR-REC-003）。
- バックアップ取得前に、アプリケーションからの書き込みを停止する。具体手段は BD-018 で書く。
- 取得に失敗したら再実行する。5分間隔で最大2回自動再試行し、その後は運用者が成功まで対応する（BD-019）。
- 取得成功を確認してから RDS を停止する。EC2 の停止も同じ確認の後にする。NFR-REC-005
- 通常の世代は 7日。最後に成功した 1世代は、次の成功まで残す。
- 手動スナップショットには、自動的な有効期限がない。
- RPO 24時間は MVP必須の検証条件である。NFR-REC-001。確認内容は、障害発生時刻と、復元できるデータの時刻の差が 24時間以内であること。実際に失う時間は、復元可能な時点と障害発生時刻の差で決まる。
- RTO 4時間は目標であり、初期構成の保証ではない。
- 初回リリース前に復元し、在庫数量が一致することを確認する。手順は BD-018

学習終了時の保持:

- EC2 と RDS は停止する。
- EBS、RDS ストレージ、バックアップ、S3 は保持する。
- ALB と NAT Gateway は削除する。
- NAT Gateway 削除後は、不要な Elastic IP を解放する。
- NAT Gateway 再構築時は、新しい NAT Gateway に Elastic IP を関連付け、Private App のルートテーブルを更新する。
- 停止中も、EBS、RDS ストレージ、スナップショット、S3、解放し忘れた Elastic IP の料金は残り得る。

## 11. セキュリティ設計との整合性

| 項目 | 本書の扱い | 関連 |
|---|---|---|
| DB 非公開 | Public Access 無効。Private DB。5432 は app-sg からだけ | NFR-SEC-003、BD-005、BD-006 |
| 管理アクセス | Session Manager。22 番は開けない | BD-006 |
| 秘密情報 | Secrets Manager。Git、イメージ、ログに出さない。DB 接続情報は FastAPI だけに渡す | NFR-SEC-007、BD-006 |
| 保存時暗号化 | EBS は `aws/ebs`、RDS は `aws/rds`、S3 は SSE-S3 | NFR-SEC-002、BD-003-TBD-003 |
| 通信時暗号化 | RDS は TLS。証明書と接続先ホスト名を検証する。libpq 系は `sslmode=verify-full`。S3 は HTTPS。外部公開は ALB の HTTPS | NFR-SEC-001 |
| 最小権限 | S3 とバックアップ操作は Role に限定する。詳細権限は方式確定後。アプリ用 DB ユーザーはマスターユーザーと分け、必要な接続と DML に限る | NFR-SEC-005、BD-006 |
| 同一 EC2 | Next.js と FastAPI は Security Group と IAM Role を共有する。コンテナ単位の完全分離はできない | BD-004、BD-006 |
| パブリックアクセス | S3 はブロックする | BD-003 |

カスタマー管理キーを使う場合だけ、対象 Role に `kms:Decrypt` が必要になる。本書の案は AWS 管理キーと SSE-S3 なので、その追加は初期案に含めない。Secrets Manager のキー方式は、BD-006 の未決と揃える。

## 12. コスト管理上の考慮事項

現行構成の正式な月額判定は BD-023 で行う。本書では、費用が増えやすい点だけを残す。

- `t3.small` と、BD-003 試算仮定の `t4g.small` は別である。
- EC2 を Unlimited にすると、余剰クレジット課金があり得る。採用案は Standard である。
- RDS の T4g は Unlimited で動作する。余剰クレジット課金があり得る。EC2 の Standard 採用案とは別である。
- EC2 と RDS を停止しても、EBS、RDS ストレージ、スナップショット、S3、解放し忘れた Elastic IP は課金され得る。
- RDS は 7日後に自動再起動し、インスタンス時間の課金が再開する。
- S3 のバージョニングは、旧バージョン分も課金される。
- ストレージ自動拡張は、容量料金を増やす。拡張後は減らせない。
- CloudWatch Agent のカスタムメトリクスは、標準メトリクスとは別に課金され得る。
- S3 Gateway Endpoint 自体に追加料金はない。NAT Gateway のデータ処理量は減り得る。
- gp3 の指定性能はベースライン内なので、追加の IOPS 料金は初期案に含めない。
- Staging と Production を同時に常時起動しない。詳細は BD-009

予算通知は、課金停止を保証しない。

## 13. リソース構成図

次図は提案である。初期の 1環境分を示す。Staging と Production の分け方は BD-009 で決める。

```mermaid
flowchart TB
  user["学習者"]
  igw["Internet Gateway"]

  subgraph vpc["VPC"]
    subgraph publicAz["Public Subnet"]
      alb["ALB"]
      nat["NAT Gateway"]
    end

    subgraph appAz["Private Application Subnet"]
      ec2["EC2 t3.small"]
      ebs["EBS gp3 20 GiB"]
      web["Next.js"]
      api["FastAPI"]
    end

    subgraph dbAz["Private DB Subnet"]
      rds["RDS PostgreSQL db.t4g.micro Single-AZ"]
    end

    s3ep["S3 Gateway Endpoint"]
  end

  s3["S3 バックアップ / 監査ログ"]
  awsapi["ECR / CloudWatch / Secrets Manager / Systems Manager"]

  user -->|HTTPS| igw --> alb
  alb --> web
  alb --> api
  api -->|5432 TLS verify-full| rds
  ec2 --- ebs
  web --- ec2
  api --- ec2
  ec2 -->|S3 向け| s3ep --> s3
  ec2 -->|HTTPS 443| nat --> igw --> awsapi
```

図の読み方は次のとおりである。

- 利用者の入口は ALB である。EC2 にパブリック IP は付けない。
- FastAPI だけが RDS に接続する。接続は TLS とし、証明書と接続先ホスト名を検証する。
- DB 接続情報は FastAPI だけに渡す。
- Next.js と FastAPI は、同じ Security Group と IAM Role を共有する。
- S3 向け通信は Gateway Endpoint を使う案である。Gateway Endpoint は Private App のルートテーブルへ関連付ける。ECR のイメージレイヤー取得も Gateway Endpoint を通る案である。
- Session Manager など、S3 以外の AWS API は NAT Gateway を通る。ECR API と CloudWatch Agent の HTTPS 送信も NAT Gateway を通る。
- RDS の自動バックアップは、RDS 側の保管であり、図の利用者バケットとは別である。
- EC2 1台と RDS Single-AZ は単一障害点である。

## 14. 設計採用理由・代替案の比較

| 項目 | 採用案 | 代替案 | 理由 |
|---|---|---|---|
| 計算 | EC2 `t3.small` + Docker | `t4g.small`、`t3.medium`、`t3.large`、Fargate | 依頼の初期候補は x86-64。ARM と Fargate は将来学習。メモリ不足時は `t3.medium`。CPU 不足時は処理の最適化、Unlimited、ベースラインの高いインスタンスを検討する |
| CPU クレジット | Standard | Unlimited | 予算制約を優先する。性能不足は監視してから判断する |
| ディスク | EBS gp3 20 GiB | gp2、容量追加 | ベースライン性能を容量と独立して確保できる |
| DB | RDS PostgreSQL `db.t4g.micro` Single-AZ | EC2 上の PostgreSQL、Multi-AZ | BD-003 の選定。初期は費用と単一構成を優先する |
| オブジェクト保存 | S3 Standard | EBS のみ、Glacier | サーバー削除後も残す。初期の取り出しやすさを優先する |
| S3 到達 | Gateway Endpoint | NAT Gateway のみ、Interface Endpoint | 追加料金なし。NAT は他の AWS API 用に残す |
| 暗号化 | AWS 管理キーと SSE-S3 | カスタマー管理キー | 初期は運用を単純にする。キー管理の追加学習は後からできる |
| 負荷試験 | k6 Smoke/Load必須、Locust任意 | Locustを必須とする案 | NFR1.0・テスト方針・RTMに整合 |

## 15. 検証方法・完了条件

設計段階の確認と、構築後の検証を分ける。本書の段階では設計の読み合わせを行う。実リソースでの確認は、承認後の構築時に行う。

### 15.1 設計段階の確認

| 項目 | 確認内容 |
|---|---|
| BD-003 参照 | EC2、EBS、RDS、S3 の選定案を参照している |
| 仮説 | 初期スペックが性能検証前の仮説だと書いてある |
| 保存先 | 業務データが RDS、バックアップが S3 に分かれている |
| 暗号化 | 保存時暗号化の方式案がある |
| 非公開 | RDS の Public Access が無効である |
| 単一障害点 | EC2 1台と Single-AZ が書いてある |
| 停止 | 学習時のみ稼働と、停止中の残存料金が書いてある |
| 後続境界 | BD-008、BD-009、BD-018、BD-019 を先取りしていない |

WBS の完了条件は、BD-003 の選定案を参照していることである。文書上の完了は、本書の承認後とする。

### 15.2 構築後の検証

| 項目 | 確認内容 |
|---|---|
| EC2 | `t3.small`、Amazon Linux 2023、x86-64、Private App、パブリック IP なし |
| クレジット | 承認したクレジットモードと一致する |
| コンテナ | Next.js と FastAPI が起動し、ALB から到達できる |
| EBS | gp3 20 GiB、暗号化有効、停止後も残る |
| RDS | Single-AZ、非公開、暗号化、TLS、`sslmode=verify-full`、削除保護、バックアップ 7日 |
| DB 接続 | FastAPI だけが接続情報を持ち、RDS へ接続できる。Next.js は接続情報を持たない |
| S3 | パブリックアクセスブロック、SSE-S3、バックアップ用バージョニング、HTTPS |
| Gateway Endpoint | Private App から S3 と ECR レイヤーへ到達できる。NAT Gateway 削除中も S3 以外の管理通信は失敗し得る |
| 監視 | CPU、クレジット、メモリ、ディスク、DB 接続数が見える |
| 負荷 | Staging で同時 10人が操作できる |
| 整合性 | 同時操作時の在庫数量、二重反映、途中失敗時のロールバックを確認する。詳細は NFR-REL-001〜003 |
| 復元 | 初回リリース前に復元し、数量が一致する。RPO 24時間を確認する。詳細は BD-018 |
| 停止 | 書き込み停止、バックアップ成功確認の後に RDS と EC2 を停止する。NAT Gateway 削除後は不要な Elastic IP を解放する |

## 16. リスク・未決事項

既存リスク ID は維持する。本書では新しいリスク ID を付けない。

| 関連 | 内容 | 本書での扱い |
|---|---|---|
| R-002 | 費用超過 | Standard、停止中の残存料金、自動拡張、バージョニング、解放し忘れた Elastic IP を BD-008 へ渡す |
| R-006 | セキュリティ設定の不備 | 暗号化、非公開、TLS、S3 の公開禁止 |
| R-011 | 単一サーバーの障害 | EC2 1台、RDS Single-AZ を許容する |
| R-012 | データ消失 | 置き場を分け、詳細手順は BD-018 |
| 2 GiB | OS と 2コンテナでメモリが足りない可能性 | 仮説とし、負荷試験で確認する |
| RDS 1 GiB | `db.t4g.micro` のメモリ不足 | 仮説とし、接続数と CPU クレジットを見る |

担当はプロジェクト責任者とする。既存 ID は維持する。

| ID | 内容 | 担当 | 決定予定 |
|---|---|---|---|
| BD-003-TBD-001 | 短時間稼働時のバックアップ取得と検証 | プロジェクト責任者 | 決定済み BD-018/019。20時間取得予定・停止前取得・独立監視1時間。実検証は後続 |
| BD-003-TBD-002 | RDS の 7日自動再起動への対策 | プロジェクト責任者 | 方針決定済み BD-018、手順検証は構築後 |
| BD-003-TBD-003 | 暗号化方式。NFR-SEC-002 | プロジェクト責任者 | 決定済み BD-007：EBS aws/ebs、RDS aws/rds、S3 SSE-S3。実設定は構築前 |
| BD-003-TBD-004 | バックアップ保存先を要件文書で確定するか。NFR-TBD-015 | プロジェクト責任者 | 決定済み NFR-TBD-015 / BD-018。環境別S3論理バックアップ・RDS PITR |
| BD-003-TBD-008 | 不要な手動スナップショットの削除条件 | プロジェクト責任者 | 決定済み BD-018 A3。7日経過・次正常世代・運用者承認、保護世代除外 |
| BD-003-TBD-018 | VPC Endpoint を NAT Gateway の補完として使うか | プロジェクト責任者 | 決定済み BD-007：S3 Gateway Endpoint、カスタムポリシー。Interfaceは初期不採用 |
| NFR-TBD-005 | 開発者メール、5分間隔で最大2回再実行 | プロジェクト責任者 | 決定済み BD-019：環境別SNS、学習時間外有人保証なし、5分間隔最大2回自動再試行 |
| NFR-TBD-007 | 負荷試験で許す HTTP 5xx の件数 | プロジェクト責任者 | 決定済み STEP 8-B A：正常負荷で予期しない5xx 0件。性能試験未実施 |
| NFR-TBD-009 | 監査ログに残す操作と保存期間 | プロジェクト責任者 | 部分決定 BD-019：認証認可監査90日必須、その他範囲は責任者が運用設計で確定 |
| NFR-TBD-010 | 認証方式 | プロジェクト責任者 | 決定済み BD-013/014：FastAPI＋PostgreSQLセッション、Cognito/Redisなし |
| NFR-TBD-015 | バックアップ保存先のサービス | プロジェクト責任者 | 決定済み BD-018：RDS自動バックアップ7日/PITR、環境別S3論理バックアップ |
| BD-007-TBD-001 | EC2 CPU Standard | プロジェクト責任者 | 決定済み BD-007：Standard |
| BD-007-TBD-002 | コンテナごとの CPU / メモリ上限 | プロジェクト責任者 | 負荷試験後 |
| BD-007-TBD-003 | RDS暗号化キー aws/rds | プロジェクト責任者 | 決定済み BD-007 |
| BD-007-TBD-004 | PostgreSQL の版 | プロジェクト責任者 | 構築前 |
| BD-007-TBD-005 | RDSストレージ上限30 GiB | プロジェクト責任者 | 決定済み BD-007：30 GiB |
| BD-007-TBD-006 | RDS T4g のクレジットモードを変更できるか | プロジェクト責任者 | 0.2 で閉じた。公式では Unlimited で構成され、`ModifyDBInstance` にクレジットモード変更項目はない |
| BD-007-TBD-007 | S3 バケット名と、監査ログ用バージョニング | プロジェクト責任者 | 方針はBD-009/018/019。バケット名・監査ログ用バージョニング具体値はBD-023確認、構築前 |
| BD-007-TBD-008 | S3 Gateway Endpoint カスタムポリシー | プロジェクト責任者 | 決定済み BD-007 |
| BD-006-TBD-006 | 秘密情報のローテーション | プロジェクト責任者 | 既決暗号化方針維持。ローテーションの具体値・手順は構築前（IAM正本） |
| BD-006-TBD-010 | S3 バックアップに必要な権限 | プロジェクト責任者 | 決定済み方針 BD-018：取得・保護・削除・復元権限分離。ARN・否定試験は構築前 |

## 17. 関連設計書への影響

| 文書 | 影響 | 今回の扱い |
|---|---|---|
| BD-003 | 試算仮定の `t4g.small` と、初期候補の `t3.small` が違う。暗号化方式と S3 Gateway の採否が進む | 選定書は更新しない。差分を本書に書く |
| BD-004 | 構成図の計算と保存を具体化する | 構成設計書は更新しない |
| BD-005 | Private App に S3 Gateway Endpoint の経路が必要になる。S3 本体と ECR レイヤー取得の経路を NAT Gateway から改める案。NAT Gateway 再構築時のルート更新と Elastic IP 解放は現行記載と揃える | 本文は更新しない。更新は別作業 |
| BD-006 | 通信一覧の S3 と ECR レイヤーを Gateway Endpoint 経由に改める案。Endpoint Policy は IAM の代わりにならない。S3 権限、CloudWatch Agent 権限、必要なら SG の S3 向け見直し | 本文は更新しない。更新は別作業 |
| BD-008 | `t3.small`、停止中料金、自動拡張、バージョニング、カスタムメトリクス、解放し忘れた Elastic IP を試算に含める | 引き継ぐ |
| BD-009 | 環境ごとの EC2、RDS、S3 の分け方 | 物理分離は確定しない |
| BD-018 | 書き込み停止の具体手段、取得、再実行、復元、最後の成功世代、S3 ライフサイクルの除外 | 詳細は先取りしない |
| BD-019 | 監視項目、暫定閾値、Agent、通知 | 正式閾値は先取りしない |
| 計画書、要件 | Locust、保存先サービス名、暗号化方式 | 更新しない |

## 18. AWS公式参考資料

| 資料 | 参照先 |
|---|---|
| T3 インスタンス | https://docs.aws.amazon.com/ec2/latest/instancetypes/gp.html |
| バーストインスタンスのクレジット | https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/burstable-credits-baseline-concepts.html |
| Unlimited モード | https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/burstable-performance-instances-unlimited-mode.html |
| Amazon Linux 2023 | https://docs.aws.amazon.com/linux/al2023/ug/ec2.html |
| gp3 | https://docs.aws.amazon.com/ebs/latest/userguide/general-purpose.html |
| EBS 暗号化 | https://docs.aws.amazon.com/ebs/latest/userguide/how-ebs-encryption-works.html |
| ルートボリュームの終了時削除 | https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configure-root-volume-delete-on-termination.html |
| RDS インスタンスクラス | https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.DBInstanceClass.Summary.html |
| RDS インスタンスクラスの種類。T4g の Unlimited | https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.DBInstanceClass.Types.html |
| RDS ストレージ | https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_Storage.html |
| RDS ストレージ自動拡張 | https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_PIOPS.Autoscaling.html |
| RDS の停止 | https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_StopInstance.html |
| RDS の手動スナップショット | https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_CreateSnapshot.html |
| RDS バックアップ | https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithAutomatedBackups.html |
| ModifyDBInstance | https://docs.aws.amazon.com/AmazonRDS/latest/APIReference/API_ModifyDBInstance.html |
| RDS の PITR | https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_PIT.html |
| RDS の暗号化 | https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Overview.Encryption.html |
| RDS for PostgreSQL の TLS | https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/PostgreSQL.Concepts.General.SSL.html |
| RDS for PostgreSQL の料金 | https://aws.amazon.com/rds/postgresql/pricing/ |
| S3 の既定暗号化 | https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucket-encryption.html |
| S3 パブリックアクセスブロック | https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html |
| S3 バージョニング | https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html |
| S3 ライフサイクル | https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lifecycle-mgmt.html |
| S3 Gateway Endpoint | https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-s3.html |
| ECR の VPC Endpoint とレイヤー用 S3 | https://docs.aws.amazon.com/AmazonECR/latest/userguide/vpc-endpoints.html |
| NAT Gateway | https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html |
| Elastic IP | https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/elastic-ip-addresses-eip.html |
| CloudWatch Agent のメトリクス | https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/metrics-collected-by-CloudWatch-agent.html |

プロジェクトの現行数値と条件は非機能要件1.0、スコープ0.5、計画書1.2を正とする。旧版参照・参考価格は当時の履歴であり、現行採否は本文および最新版一覧による。

## BD-022 関連変更（2026-12-30）

暗号化キー aws/rds、CPU Standard、RDS自動拡張上限30 GiB、S3 Gateway Endpoint カスタムポリシーは確定済み。CloudWatch Agent はOSログ収集を基本とし、メモリ/ディスク監視は段階導入。バックアップ保存・停止前保護は BD-018、監視間隔は BD-019 を参照。

関連Issue: #54、#73、#75。実環境・実装・正式承認は未実施。


## BD-022 再レビューによる整合補足（2026-12-30）

S3 の daily/ の Current/Noncurrent の通常保持は7日、protected/ は通常 Lifecycle から除外。手動スナップショットは7日経過・次正常世代・運用者承認を満たして削除し、保護世代は除外（BD-018 A1/A3）。ECR の稼働中・ロールバック・有効な保留候補は3世代方針より優先し、Preview で検証するまで自動削除しない（BD-020 A6）。

## BD-022 STEP 7-B 改訂（0.6）

承認済みのS3経路、RDS停止状態確認、独立監視を本文に統合。

自動再起動検知後は ALB とアプリを起動せず、業務書き込みを閉じたまま実状態と必要なバックアップ状態を確認し、不要ならRDSを再停止する（BD-018 第11節）。確認だけでは自動再起動を防げない。

## BD-022 STEP 8-C 個別承認（0.7、2026-12-30）

責任者のA決定により 0.6 から 0.7 へ改訂し個別Approved。開始HEAD `ef7424bd10ed97d587bc9f6c688417fb239af714`。承認済みの方針と構築前の具体値・実検証を区別する。過去版の変更記録・参考値は履歴。基本設計全体の承認、AWS操作、実装試験、Issue Close、mainマージは未実施。

環境別 RDS 自動バックアップ7日・PITR と S3 論理バックアップ（NFR-TBD-015 決定済み）。稼働中20時間ごとの取得予定、停止前取得、独立監視1時間、RPO24時間を別判定。失敗時は5分間隔最大2回自動再試行、以降は運用者対応、成功まで計画停止しない。daily/ 通常7日、protected/ は通常 Lifecycle 対象外。最後の正常復元可能世代を次の成功まで保持し、手動スナップショット削除は7日経過・次正常世代・運用者承認、保護世代除外（BD-018/019）。

Organizations 全体で税込月額5,000円以内、通常計画4,500円、予備500円。BD-023 の最新再見積・承認前に構築しない。旧単価・旧試算は履歴。

### STEP 10 関連改訂（0.8、2026-12-30）

既承認方針・仕様は変更せず、終了済み基本設計工程を指すTBDの状態・具体値の期限を訂正。個別管理と残条件は[設計指摘登録簿 STEP 10](design-issue-register.md)を参照。
