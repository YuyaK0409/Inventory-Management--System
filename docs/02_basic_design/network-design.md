# ネットワーク設計書

- 文書ID: BD-DOC-005
- 文書名: ネットワーク設計書
- Version: 0.7
- Status: Approved（2026-12-30、BD-022 STEP 8-E 責任者A・設計静的再検証。実装・実試験・全体承認は別）
- タスクID: BD-005
- 関連Issue: BD-005（[#22](https://github.com/YuyaK0409/Inventory-Management--System/issues/22)）
- 根拠: [計画書](../00_project/project-plan.md) 1.2、[WBS](../00_project/wbs.md) 0.8、[リスク](../00_project/risk-register.md) 0.7、[機能要件](../01_requirements/functional-requirements.md) 0.7、[非機能要件](../01_requirements/non-functional-requirements.md) 1.0、[スコープ](../01_requirements/scope.md) 0.5（Approved）。関連設計の現行版は[基本設計レビュー記録](basic-design-review.md)の最新版一覧を正とする。
- 作成日: 2026-12-19

本書は BD-005 のネットワーク設計案である。WBS の完了条件は、サブネットと経路が構成図と矛盾しないことである。正式決定はプロジェクト責任者が行う。Security Group の最終確定と IAM は BD-006 で行う。AWSリソースの作成、Terraform、アプリケーションコードは対象外である。詳細な費用見積は BD-008 で行う。

文中の区分は次のとおりとする。

- 決定済み: 責任者が BD-005 の設計方針として示した事項、または承認済み要件・選定・構成
- 提案: AI が整理した図の描き方、監視手段、検証手順。責任者の承認前は未決
- 未決: 後続タスクで決める事項

## 1. 目的・適用範囲

| 項目 | 内容 |
|---|---|
| 目的 | VPC、サブネット、経路、到達制御の分け方を残し、BD-004 の構成図と矛盾しないことを示す |
| 対象範囲 | 一次開発の学習環境。Staging と Production は学習用の疑似環境 |
| 対象外 | AWSリソースの作成、IAM の最終設計、Terraform、詳細な費用見積、環境分離の確定 |
| 後続 | BD-006 権限と通信、BD-007 計算と保存、BD-008 費用、BD-009 環境分離、BD-019 監視 |
| 承認 | 本書は Draft である。既存の承認済み文書は更新していない |

学習メモの VPC `10.0.0.0/16` は学習用の例である。正式な CIDR は Staging `10.10.0.0/16`、Production `10.20.0.0/16` とする（BD-009）。本書の図・表はStagingの例。Productionは同じサブネット構造で第2オクテットを20へ置換する。

## 2. 前提条件・制約

### 2.1 承認済みの前提

- 範囲の正本はスコープ 0.4 である。
- 初期構成は単一サーバーである。冗長化は後から行う。
- AWS は学習時だけ稼働し、停止が通常状態である。
- DB はインターネットへ直接公開しない。NFR-SEC-003
- 外部公開前に HTTPS を使う。NFR-SEC-001
- 学習終了時は、バックアップの成功を確認してからサーバーを停止する。NFR-REC-005
- 月額予算は 5,000円以内である。
- リージョンは東京である。BD-003 の選定に合わせる。
- ALB、Public NAT Gateway、EC2 1台、RDS Single-AZ、Session Manager は BD-003 の承認済み選定である。
- ALB と NAT Gateway は Public Subnet、EC2 は Private Application Subnet、RDS は Private DB Subnet に置く。BD-004

### 2.2 公式制約

- Application Load Balancer は、異なる AZ のサブネットを少なくとも 2つ必要とする。各サブネットは `/27` 以上、空き IPv4 アドレス 8個以上が推奨される。
- ALB には標準 DNS 名が付く。形式は `name-id.elb.region.amazonaws.com` である。
- ACM のパブリック証明書は、所有を検証できる FQDN に対して発行する。`amazonaws.com` など Amazon 所有ドメインには要求できない。
- ALB の標準 DNS 名で HTTPS すると、証明書のドメイン名と一致せず失敗する。
- RDS の DB Subnet Group は、Single-AZ でも少なくとも 2つの AZ にサブネットを置く。
- Public NAT Gateway は Public Subnet に置き、Elastic IP を関連付け、Internet Gateway への経路を持つ。
- NAT Gateway を削除すると、その NAT Gateway を指すルートは blackhole になる。
- Session Manager は、管理対象ノードから次のエンドポイントへ HTTPS（443）の送信ができることを必要とする。
  - `ssm.region.amazonaws.com`
  - `ssmmessages.region.amazonaws.com`
  - `ec2messages.region.amazonaws.com` は東京の互換経路（必要時確認）
- `ssmmessages` は、SSM Agent から Session Manager への通信に使う。
- デフォルト NACL は、IPv4 の入出力を許可する。番号付き規則に一致しない通信は、末尾の `*` 規則で拒否する。
- 新規 Security Group には、初期状態でアウトバウンド全許可が付く。

### 2.3 既存文書との扱い（旧版作成時点の履歴。現行状態は最新版一覧）

| 文書 | 現行の記述 | 本書での扱い |
|---|---|---|
| BD-004 0.3 | ポート 3000、8000、5432 は候補 | 本書では設計値として使う。BD-004 本文は更新しない |
| BD-003 0.3 / BD-004 0.3 / WBS 0.5 | Security Group の正式設計は BD-006 | 本書は到達制御の方針とルール案を書く。最終確定は BD-006 |
| BD-002 学習メモ | CIDR は学習用の例 | 学習記録としては残す |
| BD-003-TBD-013 | DNS 管理方法 | 決定済み Route 53（STEP 8-C A） |
| BD-003-TBD-018 | VPC Endpoint の採否 | S3 Gateway Endpoint 採用済み（BD-007） |

## 3. ネットワーク全体構成図

次図は提案である。AZ の正式名は未決のため、AZ-A / AZ-B と書く。subgraph は所属を示し、矢印は通信経路を示す。

```mermaid
flowchart TB
  user["学習者のブラウザ"]
  igw["Internet Gateway"]
  awsapi["ECR API / CloudWatch / Secrets Manager / Systems Manager"]
  s3["S3 / ECR image layers"]

  subgraph vpc["VPC 10.10.0.0/16"]
    alb["ALB。Public A と Public B に配置"]
    endpoint["S3 Gateway Endpoint"]

    subgraph azA["AZ-A"]
      subgraph pubA["Public A 10.10.1.0/24"]
        nat["Public NAT Gateway"]
      end
      subgraph appA["Private App A 10.10.11.0/24"]
        ec2["EC2 1台。Next.js :3000 / FastAPI :8000"]
      end
      subgraph dbA["Private DB A 10.10.21.0/24"]
        rds["RDS PostgreSQL Single-AZ :5432"]
      end
    end

    subgraph azB["AZ-B"]
      subgraph pubB["Public B 10.10.2.0/24"]
        albNodeB["ALB 用サブネット。初期の NAT Gateway は置かない"]
      end
      subgraph appB["Private App B 10.10.12.0/24"]
        appBHold["将来用。初期は EC2 を置かない"]
      end
      subgraph dbB["Private DB B 10.10.22.0/24"]
        dbBHold["DB Subnet Group 用。初期の待機系ではない"]
      end
    end
  end

  user -->|HTTPS。外部公開前の検証後| igw
  igw --> alb
  alb -->|画面 :3000| ec2
  alb -->|/api/* :8000| ec2
  ec2 -->|TCP 5432| rds
  ec2 -->|S3 HTTPS 443| endpoint
  endpoint --> s3
  ec2 -->|その他の外向き HTTPS 443| nat
  nat --> igw
  igw --> awsapi
```

図の読み方は次のとおりである。

- 利用者の入口は ALB である。ALB は Public A と Public B に置く。
- NAT Gateway は Public A、EC2 は Private App A、RDS は Private DB A に属する。
- EC2、Single-AZ RDS、NAT Gateway は原則 AZ-A に置く。
- Public B は、ALB が異なる AZ のサブネットを少なくとも 2つ必要とするため確保する。
- Private App B は、将来のアプリ冗長化と ECS Fargate 移行のために確保する。初期は EC2 を置かない。
- Private DB B は、DB Subnet Group が Single-AZ でも 2 AZ を必要とするため確保する。初期の待機系ではない。
- EC2 から S3 本体と ECR レイヤーへの通信は S3 Gateway Endpoint を経由する。ECR API・CloudWatch・Secrets Manager・SSM 等は NAT Gateway → Internet Gateway を経由する。
- RDS 用サブネットを 2 AZ 用意しても、初期の RDS は Single-AZ である。
- Next.js と FastAPI は同一 EC2 上の別コンテナである。サブネット分割では、この2つを別ホストのようには分けられない。
- 独自ドメインが未決定のあいだは、外部公開を前提とした業務機能の利用を行わない。

## 4. VPC設計

次は決定済みである。

| 項目 | 値 |
|---|---|
| VPC CIDR | Staging `10.10.0.0/16`、Production `10.20.0.0/16` |
| アドレス | IPv4 のみ |
| AZ 数 | 2 |
| DNS | VPC の DNS 解決と DNS ホスト名は、RDS のエンドポイント利用のため有効にする案とする |
| 環境分離 | Staging と Production は別アカウント・別VPC。表・図はStaging例、Productionは第2オクテット20 |

`10.10.0.0/16` は、Public、Private App、Private DB を分けても、将来の拡張用アドレスを残せる。IPv6 は初期構成に含めない。

## 5. サブネット・AZ設計

次は決定済みである。

| 名前 | CIDR | AZ | 確保理由 | 初期の配置 |
|---|---|---|---|---|
| Public A | `10.10.1.0/24` | AZ-A | ALB と NAT Gateway を置く | ALB ノード、NAT Gateway |
| Public B | `10.10.2.0/24` | AZ-B | ALB が異なる AZ のサブネットを少なくとも 2つ必要とする | ALB ノード |
| Private App A | `10.10.11.0/24` | AZ-A | アプリケーションを置く | EC2 1台 |
| Private App B | `10.10.12.0/24` | AZ-B | 将来のアプリ冗長化、ECS Fargate 移行 | 初期は EC2 を置かない |
| Private DB A | `10.10.21.0/24` | AZ-A | データベースを置く | RDS Single-AZ |
| Private DB B | `10.10.22.0/24` | AZ-B | DB Subnet Group が 2 AZ を必要とする。将来の Multi-AZ | 初期は待機系を置かない |

AZ-A / AZ-B の正式名は未決である。構築時に東京リージョンの AZ 名へ対応付ける。

配置の方針は次のとおりである。

- ALB は 2 AZ に配置する。
- EC2、Single-AZ RDS、単一の Public NAT Gateway は原則同一 AZ に置く。
- `/24` は、ALB が必要とする `/27` 以上と空き IP の条件を満たす。
- 複数サブネットの準備は、初期のサーバー冗長化を意味しない。

同一 EC2 上の制約は次のとおりである。

- Next.js は 3000、FastAPI は 8000 を、同じ EC2 で待ち受ける設計値とする。
- ALB は、同じ EC2 をポート違いのターゲットとして登録する。
- ホスト内のコンテナ間通信は、VPC のサブネットや Security Group では分けられない。
- Next.js サーバー側は必要時のみDocker内部ネットワークを経由（BD-004-TBD-003決定済み）。

## 6. ルートテーブル設計

次は決定済みである。

| ルートテーブル | 経路 | 関連付けるサブネット |
|---|---|---|
| Public | VPC local、`0.0.0.0/0` → Internet Gateway | Public A、Public B |
| Private App | VPC local、S3管理プレフィックスリスト → S3 Gateway Endpoint、`0.0.0.0/0` → NAT Gateway | Private App A、Private App B（各環境） |
| Private DB | VPC local のみ | Private DB A、Private DB B |

Private DB にインターネットへの既定経路を置かないことで、RDS をインターネットへ直接公開しない。RDS の Publicly Accessible も無効にする。

NAT Gateway を削除すると、Private App の `0.0.0.0/0` は blackhole になる。再作成後は、Private App のルートを新しい NAT Gateway へ更新する。

## 7. Internet Gateway・NAT Gateway設計

次は決定済みである。

- VPC に Internet Gateway を 1つ付ける。
- Public NAT Gateway は 1台とし、Public A に置く。
- NAT Gateway には Elastic IP を関連付ける。
- Private App からの外向き IPv4 は、NAT Gateway を経由する。
- NAT Gateway 自身の外向きは、Public ルートテーブルの Internet Gateway を使う。

NAT Gateway の障害時、または削除時の影響は次のとおりである。

- Private App の既定経路は blackhole になる。
- EC2 から Session Manager、ECR API、Secrets Manager、CloudWatch 等への外向き HTTPS が失敗し得る。S3 Gateway Endpoint の経路が正常なら S3 到達は維持される場合がある。
- Session Manager による管理接続はできなくなる。
- 利用者から ALB への受信、および ALB から EC2 への画面・API 通信は、直ちに止まるとは限らない。
- 学習中に管理接続が必要なときは、NAT Gateway を残すか、別経路を先に用意する。代替経路の採否は決めない。

再作成時は、新しい NAT Gateway を Public A に置き、Elastic IP を関連付け、Private App のルートを更新する。

S3 Gateway Endpoint を採用済み（BD-007、BD-003-TBD-018）。Interface Endpoint は初期不採用。

## 8. Security Group設計

本章は、到達制御の方針とルール案である。最終確定と IAM は BD-006 で行う。

ポートの設計値は、Next.js `3000`、FastAPI `8000`、PostgreSQL `5432` とする。

デフォルト Security Group は使わず、用途別の Security Group を使う。新規作成時に付くアウトバウンド全許可は、次の設計上必要な許可ルールへ置き換える。

### 8.1 ALB（alb-sg）

| 方向 | 許可 | 相手 | 備考 |
|---|---|---|---|
| Inbound | TCP 443 | `0.0.0.0/0` | 外部公開時の HTTPS。独自ドメインと証明書の検証後に使う |
| Inbound | TCP 80 | `0.0.0.0/0` | HTTPS へリダイレクトする。業務通信には使わない |
| Outbound | TCP 3000 | app-sg | 画面とヘルスチェック |
| Outbound | TCP 8000 | app-sg | `/api/*` とヘルスチェック |

ALB の Security Group は、リスナーとヘルスチェックのポートについて、両方向の通信を許可する必要がある。アウトバウンドは 3000 と 8000 の送信だけにする。

### 8.2 EC2（app-sg）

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

### 8.3 RDS（db-sg）

| 方向 | 許可 | 相手 | 備考 |
|---|---|---|---|
| Inbound | TCP 5432 | app-sg | FastAPI からの DB 接続 |
| Outbound | 新規の外向き通信は原則許可しない | なし | ステートフルな戻り通信は Security Group が通す |

Publicly Accessible は無効にする。インターネットから RDS へ直接届く経路は置かない。ALB から RDS へ直接つなぐ許可も置かない。

## 9. NACL設計

次は決定済みである。

- 初期はデフォルト NACL を使う。
- 通信制御の中心は Security Group とする。
- カスタム NACL は将来の追加学習対象とする。

デフォルト NACL はステートレスであり、初期状態では IPv4 の入出力を許可する。サブネット単位の拒否は、初期構成では置かない。Security Group はステートフルであり、許可した通信の戻りを自動で通す。

## 10. ALBのパスベースルーティング

BD-004 の決定済み事項に合わせる。

- 外部からの通信は ALB を経由する。
- `/api/*` を FastAPI（8000）に振り分ける。
- その他の画面リクエストを Next.js（3000）に振り分ける。
- HTTP 80 は HTTPS へリダイレクトする。
- Nginx は一次開発で採用しない。

ブラウザは同一オリジンの相対パス `/api/v1/*`、ALB は `/api/*` を FastAPI に振り分け、パス変換しない。必要な Next.js サーバー側通信は Docker Compose 内部ネットワークのサービス名（例 `http://backend:8000/api/v1`）を実行時設定で利用し、ALB を再経由しない。Cookie・CSRF・Origin/Referer・認証認可・no-store・Request ID の既決条件を維持し、認証情報は必要なものだけ伝達、ログに出さず、利用者別応答を共有キャッシュしない。具体的な呼出箇所・転送ヘッダー・設定名は実装前に確定（STEP 8-C A）。

BD-019 D6 と BD-022 STEP 7-B（責任者決定A）により、画面用と API 用の別ターゲットグループを使う。Next.js GET /health（3000）、FastAPI GET /api/v1/health（8000）、HTTP 200 のみ成功、間隔60秒、タイムアウト5秒、3回連続失敗で異常、異常から2回連続成功で正常復帰。

FastAPI は実際の PostgreSQL 接続を短い読取専用クエリ（例 SELECT 1）で確認し、接続不能・タイムアウト時は503を返す。DBアクセスは5秒未満に収まるよう制限し、具体的な接続・クエリの予算配分は詳細設計で確認する。Next.js は自プロセスの応答可否を判定する。認証不要の読み取り専用運用エンドポイントで、Cookie・CSRF・セッション・業務データの参照・更新を行わず、秘密情報・障害原因詳細を応答しない。

ALB は全ターゲット異常時に fail-open で通信を流すことがあるため、業務更新拒否・認証認可をアプリ側で維持する。ヘルスチェックを業務アクセス遮断の仕組みとして扱わない。

ALB を再作成した場合は、DNS を新しい ALB へ向け、ターゲットを再登録し、ヘルスチェックと疎通を確認する。Route 53 の環境別ホスト名から各 ALB へ Alias レコードを設定し、ACM の DNS 検証を採用する。ALB 再作成時に対象環境の Alias を更新し、証明書・ターゲット・HTTPS 疎通を確認する。ドメイン名・登録先・費用・ホストゾーンの具体値は外部公開前、料金は BD-023、責任者が決定する。未検証では外部業務公開しない（STEP 8-C A）。

## 11. DNS・HTTPS・管理アクセス設計

決定済みの方針は次のとおりである。

- 外部公開前に HTTPS を使う。
- 証明書は ACM を使う。BD-003
- EC2 への管理アクセスは Session Manager とし、SSH を公開しない。

### 11.1 DNS と ACM の制約

- ALB の標準 DNS 名は、AWS が付ける `amazonaws.com` 配下の名前である。
- ACM パブリック証明書は、利用者が所有を検証できる独自ドメインに対して発行する。
- ALB の標準 DNS 名には、ACM パブリック証明書を発行できない。
- HTTPS では、証明書のドメイン名と、利用者が要求するホスト名が一致する必要がある。
- 独自ドメインが未決定のあいだは、外部公開を前提とした業務機能の利用を行わない。
- 外部公開前に、DNS、独自ドメイン、ACM 証明書、HTTPS 通信の検証が必要である。

Route 53 の環境別ホスト名から各 ALB へ Alias レコードを設定し、ACM の DNS 検証を採用する。ALB 再作成時に対象環境の Alias を更新し、証明書・ターゲット・HTTPS 疎通を確認する。ドメイン名・登録先・費用・ホストゾーンの具体値は外部公開前、料金は BD-023、責任者が決定する。未検証では外部業務公開しない（STEP 8-C A）。

### 11.2 Session Manager の接続要件

Session Manager を使う条件は次のとおりである。詳細な IAM は BD-006 で書く。

- EC2 に SSM Agent が入っていること。
- EC2 に Systems Manager 用の IAM ロールがあること。
- 管理対象ノードから、次へ HTTPS（443）の送信ができること。
  - `ssm.region.amazonaws.com`
  - `ssmmessages.region.amazonaws.com`
  - `ec2messages.region.amazonaws.com` は東京の互換経路（必要時確認）
- `ssmmessages` は、SSM Agent から Session Manager への通信に使う。
- KMS 暗号化、CloudWatch Logs、S3 へのログ保存を使う場合は、`kms`、`logs`、`s3` の各リージョンエンドポイントへの HTTPS 443 も必要になる。これらの採否は未決である。
- 現行の選定では、この HTTPS 送信は NAT Gateway → Internet Gateway を通る。
- Interface VPC Endpoint は初期不採用。S3 Gateway Endpoint は採用済み。
- NAT Gateway を削除しているあいだは、上記の外向き HTTPS 経路がなくなるため、Session Manager では接続できない。

## 12. 通信許可・拒否一覧

| 送信元 | 宛先 | ポート | 経路 | 扱い |
|---|---|---|---|---|
| 利用者 | ALB | 443 | IGW → ALB | 許可。HTTPS。外部公開前の検証後 |
| 利用者 | ALB | 80 | IGW → ALB | 許可。HTTPS へリダイレクト |
| ALB | EC2 の Next.js | 3000 | Public → Private App A | 許可。画面とヘルスチェック |
| ALB | EC2 の FastAPI | 8000 | Public → Private App A | 許可。`/api/*` とヘルスチェック |
| ALB | RDS | 5432 | 直接到達 | 拒否 |
| EC2（FastAPI） | RDS | 5432 | Private App A → Private DB A | 許可 |
| Next.js サーバー | FastAPI | 8000 | 同一EC2 Docker内部ネットワーク | 必要時のみ、アプリ認証認可を維持 |
| EC2 | AWS API 等 | 443 | NAT Gateway → IGW | 許可。Session Manager、ECR API、Secrets Manager、CloudWatch 等 |
| EC2 | S3・ECRレイヤー | 443 | S3 Gateway Endpoint | カスタムポリシーの許可範囲のみ |
| 学習者 | EC2 | Session Manager | Systems Manager。EC2 からの 443 送信が前提 | 許可。SSH は使わない |
| インターネット | EC2 | 任意 | 直接到達 | 拒否。パブリック IP なし、SG でも受けない |
| インターネット | EC2 | 22 | 直接到達 | 拒否 |
| インターネット | RDS | 5432 | 直接到達 | 拒否。Private DB、Publicly Accessible 無効 |
| RDS | インターネット | 任意 | 新規の外向き | 原則拒否。Private DB に既定経路なし |
| Private App B / Private DB B | 初期の業務通信 | なし | 初期は配置しない | 将来用 |

ECR API は NAT Gateway、S3上のイメージレイヤー取得は S3 Gateway Endpoint を利用する。

## 13. 障害時の影響範囲

| 障害 | 影響範囲 | 扱い |
|---|---|---|
| ALB 障害 | 外部からの画面も API も届かない | 単一の入口である。復旧は ALB、証明書、経路、ターゲットの確認 |
| AZ-A 障害 | EC2、RDS、NAT Gateway が同時に影響を受け得る | 初期は単一 AZ 配置を許容する。冗長化は後から |
| AZ-B 障害 | ALB の片側ノードが使えなくなる。初期の EC2 と RDS は AZ-A にある | ALB は残る AZ で継続できる場合がある。保証はしない |
| EC2 障害 | Next.js と FastAPI が両方止まる | 同一 EC2 上にあるため |
| NAT Gateway 障害または削除 | Private App の既定経路が blackhole になる。外向き HTTPS が失敗する。Session Manager、イメージ取得、ログ送信、秘密情報の取得が失敗し得る | 受信の画面表示が直ちに止まるとは限らない。再作成後はルートを更新する |
| RDS 障害 | 永続データへの参照と更新ができない | Single-AZ。DB サブネットが 2 AZ でも待機系はない |
| IGW または Public 経路の障害 | 利用者からの受信と、NAT Gateway 経由の外向きが止まる | Public ルートを確認する |

99.5% と RTO 4時間は改善目標であり、初期のネットワークが保証する意味ではない。

## 14. ネットワーク監視・障害調査方針

初期に使う監視は、承認済み選定の CloudWatch と CloudTrail を前提とする。詳細な通知条件は BD-019 で書く。

VPC Flow Logs と Reachability Analyzer は初期の障害調査・疎通検証に必要な場合のみ利用を検討し、常時利用はインフラ改善工程へ回す。使用前に BD-023 で追加費用を確認し責任者が承認。既存の必須監視・疎通確認は維持する（STEP 8-C A）。

- VPC Flow Logs。通信量と保存先により費用が発生する
- Reachability Analyzer。到達可否の調査に使える。実行回数に応じた費用を確認してから使う

障害調査の順序案は次のとおりである。

1. 対象が受信か、外向きか、DB 接続かを分ける
2. ルートテーブル、NAT Gateway、Internet Gateway の状態を見る。blackhole の有無も見る
3. Security Group の許可を見る
4. ALB のターゲットヘルスを見る
5. Session Manager の場合は、NAT Gateway と 443 の外向きを先に見る

## 15. 検証方法・テスト項目

設計段階の確認と、構築後の検証を分ける。本書の段階では設計の読み合わせを行う。実リソースでの確認は、承認後の構築時に行う。

### 15.1 設計段階の確認

| 項目 | 確認内容 |
|---|---|
| 構成図との一致 | サブネット、配置、経路が BD-004 の構成図と矛盾しない |
| 所属と経路 | 構成図で、リソースの所属と通信経路が分かれている |
| ALB のサブネット | Public A と Public B の 2 AZ がある |
| DB Subnet Group | Private DB A と Private DB B の 2 AZ がある |
| Public 経路 | `0.0.0.0/0` が Internet Gateway を向く |
| Private App 経路 | `0.0.0.0/0` が NAT Gateway を向く |
| Private DB 経路 | local 以外の既定経路がない |
| HTTPS の前提 | 独自ドメイン未決定のあいだは、外部公開を前提とした業務利用をしない設計である |
| ALB から RDS | ALB から RDS へ直接つなぐ許可を置いていない |
| インターネットから EC2 | インターネットから EC2 へ直接つなぐ経路を置いていない |
| EC2 から RDS | EC2 から RDS への 5432 だけを許可する設計である |
| DB 非公開 | インターネットから 5432 へ直接届かない設計である |
| SSH 非公開 | 22 番を開けない設計である |
| Security Group | アウトバウンド全許可を、設計上必要な許可へ置き換える方針がある |

### 15.2 構築後の検証

| 項目 | 確認内容 |
|---|---|
| HTTPS | 独自ドメイン、ACM 証明書、DNS、HTTPS 通信を外部公開前に検証する |
| ALB から RDS への接続拒否 | ALB から RDS へ直接接続できない |
| インターネットから EC2 への直接接続拒否 | インターネットから EC2 へ直接接続できない |
| EC2 から RDS への正常接続 | EC2 から RDS へ 5432 で接続できる |
| DB 非公開 | インターネットから 5432 へ直接届かない |
| SSH 非公開 | 22 番が開いていない |
| Session Manager | NAT Gateway があるときに接続できる。削除中は接続できない |
| 同一 EC2 | 3000 と 8000 の両方が ALB から到達できる |
| NAT Gateway 削除時 | 外向き通信が失敗し、Private App の既定経路が blackhole になる |
| NAT Gateway 再作成後 | ルート更新後に、外向き通信と Session Manager が復旧する |
| ALB 再作成後 | ターゲット登録、ヘルスチェック、画面と `/api/*` の疎通を確認する |
| 学習終了 | バックアップ成功を確認したあと、EC2 と RDS を停止し、ALB と NAT Gateway を削除し、不要な Elastic IP を解放する。VPC、サブネット、必要な永続データは維持する |

## 16. コスト管理方針

学習終了時の操作は、次のように区別する。

| 対象 | 操作 |
|---|---|
| EC2、RDS | 停止 |
| ALB、NAT Gateway | 削除 |
| 不要な Elastic IP | 解放 |
| VPC、サブネット、必要な永続データ | 維持 |

- AWS 月額予算は 5,000円以内である。
- 学習時のみ構築・稼働する。
- 学習終了時は、バックアップの成功を確認してから EC2 と RDS を停止する。NFR-REC-005
- NAT Gateway、ALB、Elastic IP は、停止ではなく削除または解放しないと料金が残ることがある。
- VPC 自体を停止する運用にはしない。
- 詳細な費用見積は BD-008 で行う。
- Flow Logs と Reachability Analyzer を使う場合は、その費用を BD-008 の試算に含める。

## 17. 将来の拡張・冗長化方針

次は将来候補であり、初期の必須構成には含めない。

- EC2 または ECS Fargate の複数 AZ 化。Private App B を使う
- RDS Multi-AZ。Private DB B を使う
- NAT Gateway の AZ ごとの配置
- カスタム NACL
- VPC Endpoint による NAT Gateway 依存の低減
- IPv6 または dualstack

冗長化の時期は、承認済み方針どおり後から行う。本書のサブネット確保は、その準備である。

## 18. リスク・未決事項

既存リスク ID は維持する。本書では新しいリスク ID を付けない。

| 関連 | 内容 | ネットワーク上の扱い |
|---|---|---|
| R-002 | 費用超過 | NAT Gateway、ALB、Elastic IP の残存課金に注意する。正式判定は BD-023 |
| R-006 | セキュリティ設定の不備 | HTTPS、DB 非公開、SSH 非公開、SG の限定許可 |
| R-011 | 単一サーバーの障害 | EC2、RDS、NAT Gateway の同一 AZ 配置を許容する |
| R-012 | データ消失 | 学習終了時は、バックアップ成功を確認してから停止する |

| ID | 内容 | 担当 | 決定予定 |
|---|---|---|---|
| BD-005-TBD-001 | AZ-A / AZ-B の正式名 | プロジェクト責任者 | 構築前 |
| BD-003-TBD-005 | Security Group の最終確定。CIDR は本書の設計値 | プロジェクト責任者 | CIDR・SG・ポート決定済み BD-005/006/009。実AZ名・設定・検証は構築前 |
| BD-003-TBD-012 | ドメイン名と取得方針 | プロジェクト責任者 | 外部公開前 |
| BD-003-TBD-013 | DNS 管理方法 | プロジェクト責任者 | 決定済み STEP 8-C A：Route 53。具体値・疎通は外部公開前 |
| BD-003-TBD-014 | ACM の証明書検証方法 | プロジェクト責任者 | 決定済み STEP 8-C A：ACM DNS検証。実証明書は外部公開前 |
| BD-003-TBD-015 | ALB 再作成時の DNS 更新方法 | プロジェクト責任者 | 決定済み STEP 8-C A：環境別Alias更新・HTTPS再検証。手順は構築前 |
| BD-003-TBD-018 | S3 Gateway Endpoint 採用 | プロジェクト責任者 | 決定済み BD-007：S3 Gateway Endpoint、カスタムポリシー。Interfaceは初期不採用 |
| BD-004-TBD-002 | ALB のパス変換有無とルール | プロジェクト責任者 | 決定済み STEP 8-C A：ALB /api/* 振分・パス変換なし |
| BD-004-TBD-003 | Next.js のサーバー側から FastAPI を呼ぶ経路 | プロジェクト責任者 | 決定済み STEP 8-C A：ブラウザ相対パス・Next.jsサーバーはDocker内部。詳細は実装前 |
| BD-004-TBD-009 | Staging と Production は別アカウント・別VPC | プロジェクト責任者 | 決定済み BD-009：4アカウント・別VPC |
| BD-005-TBD-002 | VPC Flow Logs と Reachability Analyzer の採否 | プロジェクト責任者 | 決定済み STEP 8-C A：必要時検討・BD-023費用確認、常時利用はインフラ改善 |
| BD-005-TBD-003 | ALB ヘルスチェック設定 | プロジェクト責任者 | 決定済み BD-022 STEP 7-B A。実設定、異常・復帰試験は Phase 5 |

## 19. 参考資料

| 資料 | 参照先 |
|---|---|
| プロジェクト計画書 1.1 | `docs/00_project/project-plan.md` |
| WBS 0.5 | `docs/00_project/wbs.md` |
| 非機能要件 0.5 | `docs/01_requirements/non-functional-requirements.md` |
| AWSサービス選定書 0.3 | `docs/02_basic_design/aws-service-selection.md` |
| システム構成設計書 0.3 | `docs/02_basic_design/system-architecture.md` |
| ネットワーク基礎学習メモ | `docs/02_basic_design/learning/network-fundamentals.md` |
| ALB のサブネット | https://docs.aws.amazon.com/elasticloadbalancing/latest/application/application-load-balancers.html |
| ALB の証明書 | https://docs.aws.amazon.com/elasticloadbalancing/latest/application/https-listener-certificates.html |
| ALB の HTTPS 制約 | https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html |
| ACM の証明書要求 | https://docs.aws.amazon.com/acm/latest/userguide/troubleshooting-cert-requests.html |
| RDS を VPC で使う | https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_VPC.WorkingWithRDSInstanceinaVPC.html |
| NAT Gateway | https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html |
| デフォルト NACL | https://docs.aws.amazon.com/vpc/latest/userguide/default-network-acl.html |
| デフォルト Security Group | https://docs.aws.amazon.com/vpc/latest/userguide/default-security-group.html |
| Session Manager の前提条件 | https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-prerequisites.html |
| Session Manager と PrivateLink | https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-getting-started-privatelink.html |
| Security Group | https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html |

プロジェクトの現行数値と条件は非機能要件1.0、スコープ0.5、計画書1.2を正とする。旧版参照・参考価格は当時の履歴であり、現行採否は本文および最新版一覧による。

## 20. 改訂履歴

| Version | 日付 | 変更内容 |
|---|---|---|
| 0.1 | 2026-12-19 | BD-005 の初版 Draft。VPC、サブネット、経路、到達制御案、障害時の影響、未決事項を記録した。既存の承認済み文書は変更していない |
| 0.2 | 2026-12-19 | RV-BD005-001〜RV-BD005-006 を反映した。DNS と ACM の制約、停止・削除・再作成、構成図、Session Manager、検証項目、Security Group のアウトバウンド方針を更新した。CIDR、サブネット、AZ の分け方、サービス選定は変えていない |

## BD-022 関連変更（2026-12-30）

各環境の Private App のルートテーブルに S3 Gateway Endpoint を関連付け、S3向けプレフィックスリスト経路を追加する。NAT はその他の外向き通信で維持。DB サブネットはインターネット既定経路なし。カスタム Endpoint Policy の許可対象はプロジェクトバケットと必要なECRレイヤーバケット（実環境の ARN とアクセス確認は構築前）。ALB ヘルスチェックは第10節に従う（設定値決定済み、構築前後の検証は未実施）。

関連Issue: #54、#84、#75。実環境・実装・正式承認は未実施。

## BD-022 STEP 7-B 改訂（0.4）

BD-019 D6 の決定値を本文に統合。SGのポート・CIDRは変更しない。

## BD-022 STEP 7-B 意思決定反映（0.5）

BD-005-TBD-003 の設計値を解消。構築・実動作確認は未実施。

## BD-022 STEP 8-C 個別承認（0.6、2026-12-30）

責任者のA決定により 0.5 から 0.6 へ改訂し個別Approved。開始HEAD `ef7424bd10ed97d587bc9f6c688417fb239af714`。承認済みの方針と構築前の具体値・実検証を区別する。過去版の変更記録・参考値は履歴。基本設計全体の承認、AWS操作、実装試験、Issue Close、mainマージは未実施。

Route 53 の環境別ホスト名から各 ALB へ Alias レコードを設定し、ACM の DNS 検証を採用する。ALB 再作成時に対象環境の Alias を更新し、証明書・ターゲット・HTTPS 疎通を確認する。ドメイン名・登録先・費用・ホストゾーンの具体値は外部公開前、料金は BD-023、責任者が決定する。未検証では外部業務公開しない（STEP 8-C A）。

SSM Agent は ssm と ssmmessages の HTTPS 443 を必須とし、東京の ec2messages は互換経路として必要時に確認（Agent 3.3.40.0 以降は ssmmessages 優先）。

VPC Flow Logs と Reachability Analyzer は初期の障害調査・疎通検証に必要な場合のみ利用を検討し、常時利用はインフラ改善工程へ回す。使用前に BD-023 で追加費用を確認し責任者が承認。既存の必須監視・疎通確認は維持する（STEP 8-C A）。

## BD-022 STEP 8-E（2026-12-30）

AWSのログイン・匿名CSRF発行は信頼済みALB appendのX-Forwarded-For右端の検証済みIPのみ。直接公開禁止、欠落・不正・未信頼経路は安全側に拒否。
