# システム構成設計書

- 文書ID: BD-DOC-004
- 文書名: システム構成設計書
- Version: 0.7
- Status: Approved（個別既承認維持、2026-12-30 STEP 10：TBD状態・期限の整合のみ。実試験・全体承認は別）
- タスクID: BD-004
- 関連Issue: BD-004（[#21](https://github.com/YuyaK0409/Inventory-Management--System/issues/21)）
- 根拠: [計画書](../00_project/project-plan.md) 1.2、[WBS](../00_project/wbs.md) 0.8、[リスク](../00_project/risk-register.md) 0.7、[機能要件](../01_requirements/functional-requirements.md) 0.7、[非機能要件](../01_requirements/non-functional-requirements.md) 1.0、[スコープ](../01_requirements/scope.md) 0.5（Approved）。関連設計の現行版は[基本設計レビュー記録](basic-design-review.md)の最新版一覧を正とする。
- 作成日: 2026-12-19

本書は BD-004 の構成設計書である。WBS の完了条件は、単一障害点と、学習時のみ稼働が図で読めることである。成果物の中心は構成図である。2026-12-19 にプロジェクト責任者が承認した。未決は完了にしない。CIDR・ポート・SG・認証方式は後続設計で決定済み。テーブル定義・API契約の個別承認は後続。AWSリソースの作成、アプリケーション、Docker、Terraform の実装は対象外である。

文中の区分は次のとおりとする。

- 決定済み: 責任者が BD-004 の構成として示した事項、または承認済み要件の数値と方針
- 提案: AI が整理した図の描き方、復旧方針案。モジュール境界は本書の承認事項とする
- 未決: 後続タスクで決める事項

## 1. 文書概要

| 項目 | 内容 |
|---|---|
| 目的 | 単一サーバーと疑似本番の論理構成、責任範囲、障害時の影響を残す |
| 対象範囲 | 一次開発の学習環境。Staging と Production は学習用の疑似環境 |
| 対象外 | CIDR、正式なポートと Security Group、認証方式の確定、ER 図、API 仕様、実装 |
| 後続 | BD-005 ネットワーク、BD-006 権限と通信、BD-007 計算と保存、BD-009 環境分離、BD-010 ER 図、BD-012 API、BD-013 認証 |
| 承認 | 本書は 2026-12-19 に承認済みである。未決は完了にしない。既存の承認済み文書は更新していない |
| 先行条件 | AWSサービス選定書 0.3 が承認済みであること。BD-004-TBD-011 は解消した |

## 2. 設計目的

学習の重点は、AWS、インフラ、CI/CD、品質管理である。構成は、単一サーバーを許容し、学習時だけ稼働する。

本書で示すことは次のとおりである。

- 画面、API、データの責任を分ける
- 外部公開の入口と、DB の非公開を分ける
- EC2 1台と RDS Single-AZ が単一障害点であることを図で読めるようにする
- 在庫数量の更新で、途中失敗、競合、二重更新への対策が必要であることを残す

99.5% と RTO 4時間は改善目標であり、初期構成が保証する意味ではない。RPO 24時間は、失ってよい範囲の目標値である。実際のデータ損失時間は、バックアップの取得と復元の状況で決まる。

## 3. 関連文書・前提条件

### 3.1 承認済みの前提

- 範囲の正本はスコープ 0.4 である。
- 初期構成は単一サーバーである。冗長化は後から行う。
- AWS は学習時だけ稼働し、停止が通常状態である。
- DB はインターネットへ直接公開しない。
- 外部公開前に HTTPS を使う。
- RPO は 24時間、バックアップ保存は 7日間。最後に成功した復元可能な 1世代は、次の取得が成功するまで残す。
- CI を行い、Staging は自動デプロイ、Production は手動承認とする。
- AWS 停止中も CI を実行できる。停止中の CD は保留し、承認された起動の後に実行する。
- 月額予算は 5,000円以内である。

### 3.2 参照する選定案

AWS サービスは、[AWSサービス選定書](aws-service-selection.md) 0.3 承認済みを参照する。

2026-12-19 時点の確認結果は次のとおりである。

| 項目 | 確認結果 |
|---|---|
| Issue [#20](https://github.com/YuyaK0409/Inventory-Management--System/issues/20) | CLOSED |
| PR [#47](https://github.com/YuyaK0409/Inventory-Management--System/pull/47) | MERGED。`main` の `5b60da5` |
| 選定書ファイル | `docs/02_basic_design/aws-service-selection.md` |
| 選定書の版 | Version 0.3 |
| 選定書の Status | 承認済み（2026-12-19）。未決は完了にしない |

選定書の承認により、BD-004-TBD-011 は解消した。選定書本文は本書では変更しない。選定書に残る未決事項は、選定書側で管理する。

選定書 0.3 の主な選定は次のとおりである。

- EC2 1台 + Docker
- RDS for PostgreSQL Single-AZ、非公開
- ALB、Public NAT Gateway、S3、ECR、CloudWatch、CloudTrail、IAM、Session Manager、Secrets Manager、ACM
- GitHub Actions、OIDC、Terraform。初回構築は手動

### 3.3 既存文書との差分（旧版作成時点の履歴。現行状態は最新版一覧）

次の承認済み文書は、本書作成時点では更新していない。

| 文書 | 現行の記述 | 本書での扱い |
|---|---|---|
| 計画書 1.1 | Next.js、PostgreSQL、Docker Compose は暫定。初回構成候補は EC2 上に Next.js、FastAPI、PostgreSQL、リバースプロキシ | 今回の構成案は RDS と ALB を使い、Nginx は一次開発で採用しない。計画書は未更新 |
| 計画書 1.1 | モジュラーモノリスは第一候補 | 本書ではバックエンドの決定済み構成として記録する |
| スコープ 0.4 | AWS のサービスは選定しない | 構成図は BD-003 の承認済み選定を使う。スコープは未更新 |
| 学習メモ | 製品選定は未決 | 学習記録としては残す |
| 非機能要件 0.5 | バックアップ保存先のサービス名は書かない。NFR-TBD-015 | 構成図では BD-003 の承認済み選定として S3 を書く。要件文書は未更新 |
| AWSサービス選定書 0.3 | Status は承認済み（2026-12-19）。未決は完了にしない | 本書は相対パスで参照する |

## 4. アーキテクチャ選定結果

次は、責任者が BD-004 の構成として示した決定済み事項である。

### 4.1 アプリケーション

- 3層アーキテクチャとする
- バックエンドはモジュラーモノリスとする
- フロントエンドは Next.js + TypeScript
- バックエンドは FastAPI + Python
- データベースは PostgreSQL
- API 通信は REST API + JSON
- コンテナは Docker
- コンテナ管理は Docker Compose

モジュラーモノリスはバックエンドのアーキテクチャである。フロントエンドとバックエンドは、別々の Docker コンテナとして管理する。画面と API を別コンテナにすることは、3層とデプロイ単位の話であり、モジュラーモノリスそのものではない。

### 4.2 AWS 構成

- ALB と NAT Gateway は Public Subnet に置く
- EC2 は Private Application Subnet に置く
- RDS は Private DB Subnet に置く
- EC2 は 1台
- RDS は Single-AZ
- Next.js と FastAPI は、同一 EC2 上の別コンテナで実行する
- RDS は非公開とする
- ALB と DB Subnet Group に必要な複数 AZ のサブネットを確保する
- その他の AWS サービスは BD-003 の承認済み選定に従う

RDS 用のサブネットを複数 AZ に用意しても、初期構成の RDS は Single-AZ である。複数サブネットの準備は、DB の冗長化を意味しない。

### 4.3 通信方式

- 外部からの通信は ALB を経由する
- ALB のパスベースルーティングを使う
- `/api/*` を FastAPI に振り分ける
- その他の画面リクエストを Next.js に振り分ける
- Nginx は一次開発で採用しない
- 外部公開時は HTTPS を使う
- FastAPI から RDS への通信は、必要なポートに限定して許可する

ブラウザは同一オリジンの相対パス `/api/v1/*`、ALB は `/api/*` を FastAPI に振り分け、パス変換しない。必要な Next.js サーバー側通信は Docker Compose 内部ネットワークのサービス名（例 `http://backend:8000/api/v1`）を実行時設定で利用し、ALB を再経由しない。Cookie・CSRF・Origin/Referer・認証認可・no-store・Request ID の既決条件を維持し、認証情報は必要なものだけ伝達、ログに出さず、利用者別応答を共有キャッシュしない。具体的な呼出箇所・転送ヘッダー・設定名は実装前に確定（STEP 8-C A）。

ポートは Next.js 3000、FastAPI 8000、PostgreSQL 5432（BD-005/006）。ALBのパス変換なし。

## 5. 代替案・採用理由・不採用理由

採用する構成は第4節の決定済み事項である。不採用理由の整理は提案である。

通常のモノリスとモジュラーモノリスの違いは、配置単位ではなく、バックエンド内部の境界の置き方である。

- 通常のモノリス: 1つのバックエンドとして配置する。業務領域の境界と依存方向を、設計上の単位としては置かない
- モジュラーモノリス: 配置は1つのバックエンドのまま、認証、商品、在庫、受注などの境界と依存を分ける

モジュラーモノリスを採用する理由は、責任分離、依存関係の明確化、保守性、テスト容易性である。フロントエンドとバックエンドを別コンテナにすることは、この比較とは別に、3層とデプロイ単位として扱う。

| 候補 | 扱い | 理由 |
|---|---|---|
| 3層 + モジュラーモノリス | 一次開発の構成 | 画面、業務処理、データを分ける。バックエンド内部では、責任、依存、保守、テストの単位をモジュールに置く |
| 通常のモノリス | 不採用案 | 1つのバックエンドにまとめる点は同じでも、業務領域の境界と依存方向を設計上の単位にしない。責任分離、保守性、テスト容易性が下がる |
| マイクロサービス | 不採用案 | 計画書どおり、初期から分割しない。週 5時間未満の学習範囲を超える |
| ALB のパスベースルーティング | 採用 | 外部入口を ALB にまとめ、HTTPS 終端と振り分けを学習する |
| Nginx によるルーティング | 一次開発では不採用 | 入口の振り分けは ALB で行う。EC2 上のリバースプロキシは一次の必須構成にしない |
| REST API + JSON | 採用 | 画面と API の境界を単純に保つ |
| GraphQL | 一次開発では不採用 | API 方式は REST とする。追加学習候補に残す |
| Docker Compose | 採用 | 同一 EC2 上の複数コンテナを管理する |
| Kubernetes | 一次開発では不採用 | 初期から導入しない、という計画書の方針に従う |

## 6. システムコンテキスト図

学習者と、学習用システム、およびシステムの外側にある AWS 管理面の関係を示す。実顧客の本番利用は対象外である。

```mermaid
flowchart LR
  learner["学習者"]
  admin["学習者（AWS 管理）"]
  sys["在庫・受発注管理システム（学習用）"]
  awsops["AWS 管理面（IAM / Session Manager / CloudTrail）"]

  learner -->|HTTPS。学習時のみ| sys
  admin --> awsops
  awsops --> sys
```

図の読み方は次のとおりである。

- 業務操作の入口は、学習者からシステムへの HTTPS である。
- AWS の管理操作は、業務画面とは別の管理面として扱う。
- 外部の販売サイトや実店舗システムとの連携は、一次開発の対象外である。

## 7. 論理構成図

受信通信と送信通信を分けて描く。EC2 は 1台であり、学習時だけ稼働する。

```mermaid
flowchart TB
  user["学習者のブラウザ"]

  subgraph receive["受信通信"]
    alb["ALB。HTTPS 受信とパス振り分け"]
    next["Next.js コンテナ。画面"]
    api["FastAPI コンテナ。API"]
    db["PostgreSQL on RDS"]
  end

  subgraph send["送信通信"]
    nat["NAT Gateway"]
    igw["Internet Gateway"]
    awsapi["ECR API・Registry / CloudWatch / Secrets Manager / Systems Manager"]
    s3ep["S3 Gateway Endpoint"]
    s3["S3（自環境バケット・ECRイメージレイヤー）"]
  end

  user -->|画面またはブラウザからの /api| alb
  alb -->|画面| next
  alb -->|/api/*| api
  next -.->|必要時 Docker 内部通信| api
  api --> db
  api --> nat
  nat --> igw
  igw --> awsapi
  api --> s3ep
  s3ep --> s3
```

図の読み方は次のとおりである。

- 利用者からの受信は ALB で受ける。
- `/api/*` は FastAPI、その他の画面は Next.js へ振り分ける。
- ブラウザから API を呼ぶ通信は、ALB の `/api/*` を経由する。
- Next.js サーバー側は必要時のみ Docker 内部ネットワークで FastAPI に接続する。
- FastAPI だけが RDS に接続する。
- EC2 から S3 と ECR イメージレイヤーへの通信は S3 Gateway Endpoint 経由、その他の AWS API（ECR API・Registry、CloudWatch、Secrets Manager、Systems Manager 等）は NAT Gateway と Internet Gateway 経由とする。受信の戻りと、外向き送信は別経路である。
- Next.js と FastAPI を別コンテナにしても、同じ EC2 上にある。コンテナ分離はサーバー冗長化ではない。

## 8. 物理構成図

AWS上の置き場。Staging/Production別VPC（CIDRはBD-005/009）、実AZ対応は構築前。

```mermaid
flowchart TB
  user["学習者のブラウザ"]
  igw["Internet Gateway"]

  subgraph vpc["VPC。学習時の置き場"]
    subgraph publicAz["Public Subnets（2 AZ 以上）"]
      alb["ALB"]
      nat["Public NAT Gateway"]
    end

    subgraph appAz["Private Application Subnet"]
      subgraph ec2["EC2 1台。単一障害点"]
        next["Next.js :3000"]
        api["FastAPI :8000"]
      end
    end

    s3ep["S3 Gateway Endpoint（Private App ルートテーブル）"]
    subgraph dbAz["Private DB Subnets（2 AZ 以上）"]
      rds["RDS PostgreSQL Single-AZ。非公開。:5432"]
    end
  end

  awsapi["ECR API・Registry / CloudWatch / Secrets Manager / Systems Manager"]
  s3["S3（自環境バケット・ECRイメージレイヤー）"]

  user -->|HTTPS| igw
  igw --> alb
  alb -->|画面| next
  alb -->|/api/*| api
  next -.->|必要時 Docker 内部通信| api
  api -->|必要なポートだけ| rds
  api -->|外向き HTTPS 等| nat
  next -->|外向きが必要な場合| nat
  nat --> igw
  igw --> awsapi
  api --> s3ep
  s3ep --> s3
```

図の読み方は次のとおりである。

- 利用者の通信は、Internet Gateway → ALB → EC2 → RDS の順である。
- EC2 から S3 と ECR イメージレイヤーへは S3 Gateway Endpoint（Private App のルートテーブルに関連付け）を経由する。ECR API・Registry 等、その他外向き通信は NAT Gateway → Internet Gateway を経由する。
- ALB から Internet Gateway へ戻る矢印は置かない。
- DB 用サブネットを 2 AZ 以上用意しても、RDS は Single-AZ であり、待機系はない。
- EC2 が止まると、その上の Next.js と FastAPI は両方止まる。
- 学習終了時は、EC2、RDS、ALB、NAT Gateway など課金対象リソースを停止または削除する。VPC は学習時の置き場であり、停止操作の対象にはしない。
- 停止中は、計算資源が止まっていることを通常状態として扱う。

## 9. コンポーネント一覧・責任範囲

| コンポーネント | 責任範囲 | 接続先 | 依存関係 |
|---|---|---|---|
| Next.js | 画面表示、利用者操作、入力補助 | ALB 経由の利用者、FastAPI の REST API | FastAPI が返す結果に依存する。業務処理の正は持たない |
| FastAPI | 入力検証、認証・認可、業務処理 | ブラウザからの API、Next.js サーバー側からの API、RDS、必要な AWS API | PostgreSQL と、認証・権限の判断に依存する |
| PostgreSQL | データの永続化、検索、データ整合性 | FastAPI | EC2 上のアプリからは独立して永続化する |
| ALB | HTTPS 通信の受信、ルーティング | 利用者、Next.js、FastAPI | ACM の証明書と、対象コンテナの稼働に依存する |
| NAT Gateway | Private Subnet からの外向き通信 | EC2、Internet Gateway | Public Subnet と外向き経路に依存する |
| S3 | バックアップファイル等の保存 | EC2 上の処理、運用作業 | サーバー削除後も残る保存先として扱う |
| CloudWatch | ログ・監視 | EC2、ALB、RDS などのメトリクスとログ | 監視対象の稼働と、ログ送信経路に依存する |
| CloudTrail | AWS 操作監査 | AWS 管理操作 | 業務データの正は持たない |
| ECR | コンテナイメージ保存 | GitHub Actions、EC2 | デプロイするイメージの保管先 |
| Secrets Manager | 機密情報の管理 | EC2 上のアプリ | DB 接続情報等を Git に置かないために使う |

フロントエンドの入力チェックだけで、業務処理の安全性は保証しない。バックエンドでも、必要な入力検証、認証、認可を行う。認証方式、トークン管理、詳細な認可方式は、後続のセキュリティ設計で決める。

## 10. モジュール構成

次の一覧と責任範囲は、2026-12-19 に承認したモジュール境界である。根拠は、機能要件 0.5 とスコープ 0.4 の Must である。Release 1.0 の返品、棚卸し、発注のシステム内承認は、一次の後半または Release 1.0 で足す候補とし、MVP の必須モジュールにはしない。未確定の業務ルールは確定しない。

| モジュール | 責任範囲 | MVP の根拠 | 主な依存 |
|---|---|---|---|
| 認証 | ログイン、ログアウト。PostgreSQLセッション認証 | FR-018 | ユーザー・権限管理が持つ利用者情報を参照する |
| ユーザー・権限管理 | 利用者の登録・変更、Admin と Staff の区分 | FR-019、FR-020 | なし。利用者情報の正を持つ |
| 商品管理 | SKU の登録、検索、変更 | FR-001、FR-014 | なし。在庫、受注、発注の前提 |
| 仕入先管理 | 仕入先の登録と参照。変更・無効化は MVP 外 | FR-002 | 発注管理から参照される |
| 在庫・入出庫管理 | 在庫一覧、入庫、出庫、数量の整合。数量が変わった成功操作の履歴登録 | FR-005、FR-006、FR-008、FR-016、FR-010 | 商品管理。入庫は発注管理の対象発注を前提にする |
| 受注管理 | 受注登録、引当、状況確認、未出庫の取消 | FR-007、FR-009、FR-015、FR-017、EX-01 | 商品管理、在庫・入出庫管理 |
| 発注管理 | 発注登録、納品前・納品済みの確認 | FR-004 | 商品管理、仕入先管理 |
| 在庫変更履歴 | 入庫、引当、出庫、未出庫取消の履歴参照 | FR-010 | 在庫・入出庫管理が登録した、数量が変わった成功操作 |

境界は次のとおりである。

- ユーザー・権限管理が利用者情報の正を持つ。認証はログイン時にその情報を参照する。ユーザー・権限管理は認証モジュールへ依存しない。認証方式は BD-013/014 決定済み：FastAPI＋PostgreSQLセッション、Admin/Staff固定RBAC。
- 受注登録だけでは在庫を動かさない。引当は受注管理が在庫モジュールへ依頼する。
- 入庫は発注を前提にするが、数量更新の正は在庫モジュールが持つ。
- 在庫数量を変える成功操作の履歴は、在庫・入出庫管理が1回だけ登録する。受注管理と発注管理は、同じ操作の履歴を重ねて登録しない。
- 引当前の取消のように数量が変わらない操作は、FR-010 の増減理由にしない。
- 変更された数量区分ごとに1レコード保存する（BD-011、SCOPE-TBD-008 決定済み）。Operation ID で関連履歴をまとめる。
- モジュールは、他モジュールの内部データへ直接書き込まない。
- 具体的なクラス設計、テーブル定義、API 仕様は後続タスクで決める。

```mermaid
flowchart TB
  auth["認証"]
  users["ユーザー・権限管理"]
  products["商品管理"]
  suppliers["仕入先管理"]
  inventory["在庫・入出庫管理"]
  orders["受注管理"]
  purchasing["発注管理"]
  history["在庫変更履歴"]

  auth --> users
  orders --> products
  orders --> inventory
  purchasing --> products
  purchasing --> suppliers
  inventory --> products
  inventory --> purchasing
  inventory --> history
```

## 11. システム間通信

| 経路 | 内容 | 区分 |
|---|---|---|
| 利用者 → ALB | HTTPS。外部公開時 | 決定済み |
| ALB → Next.js | 画面リクエスト | 決定済み。ポートは候補 |
| ALB → FastAPI | ブラウザからの `/api/*` | 決定済み。ポートは候補 |
| FastAPI → ALB → 利用者 | ブラウザ向け API の応答 | 決定済み。シーケンス図で戻り経路を示す |
| Next.js → ALB → 利用者 | 画面の応答 | 決定済み。シーケンス図で戻り経路を示す |
| Next.js サーバー側 → FastAPI | REST API + JSON。Docker内部ネットワーク、ALB再経由なし | BD-004-TBD-003 |
| FastAPI → RDS | 必要なポートだけ | 決定済み。5432 は候補 |
| EC2 → NAT Gateway → Internet Gateway → AWS API | ECR API・Registry、CloudWatch、Secrets Manager、Session Manager 等 | BD-005/007 の承認済み方針 |
| EC2 → S3 Gateway Endpoint → S3 | 自環境バケット・ECRイメージレイヤー | BD-005/007 の承認済み方針。許可バケットを限定 |
| 学習者 → Session Manager | EC2 の管理アクセス。SSH 公開はしない | BD-003 の承認済み選定 |

受信の制限と、必要な送信の許可は分ける。正式な Security Group は BD-006 で書く。

## 12. 主要処理のシーケンス図

次図は、責任範囲と通信経路を示す概念図である。認証方式、トークン、ロック方式、未確定の業務ルールは書かない。受注登録と在庫引当は、要件どおり別操作として描く。SQL、ロック、リトライ、トランザクション制御の実装詳細は後続タスクで決める。

### 12.1 ログイン

```mermaid
sequenceDiagram
  actor User as 学習者
  participant ALB
  participant Next as Next.js
  participant API as FastAPI
  participant Auth as 認証モジュール
  participant Users as ユーザー・権限管理
  participant DB as PostgreSQL

  User->>ALB: HTTPS でログイン画面
  ALB->>Next: 画面リクエスト
  Next-->>ALB: ログイン画面
  ALB-->>User: ログイン画面
  User->>ALB: HTTPS で /api のログイン
  ALB->>API: /api/*
  API->>API: 入力検証
  API->>Auth: 認証処理
  Auth->>Users: 利用者情報の参照
  Users->>DB: 利用者情報の参照
  DB-->>Users: 利用者情報
  Users-->>Auth: 利用者情報
  Auth-->>API: 認証結果
  API-->>ALB: 結果。成功時はセッションCookie（BD-014）、失敗時は既決エラー
  ALB-->>User: 結果
```

### 12.2 商品一覧取得

```mermaid
sequenceDiagram
  actor User as 学習者
  participant ALB
  participant Next as Next.js
  participant API as FastAPI
  participant Products as 商品管理
  participant DB as PostgreSQL

  User->>ALB: HTTPS で商品一覧画面
  ALB->>Next: 画面リクエスト
  Next-->>ALB: 画面
  ALB-->>User: 画面
  User->>ALB: HTTPS で /api の商品一覧
  ALB->>API: /api/*
  API->>API: 認証・認可と入力検証
  API->>Products: 一覧取得
  Products->>DB: 検索
  DB-->>Products: 商品一覧
  Products-->>API: 一覧
  API-->>ALB: JSON
  ALB-->>User: JSON
```

### 12.3 受注登録と在庫引当

受注登録だけでは引当しない。引当は別操作である。

```mermaid
sequenceDiagram
  actor User as 学習者
  participant ALB
  participant API as FastAPI
  participant Orders as 受注管理
  participant Inv as 在庫・入出庫管理
  participant Hist as 在庫変更履歴
  participant DB as PostgreSQL

  User->>ALB: HTTPS で /api の受注登録
  ALB->>API: /api/*
  API->>API: 認証・認可と入力検証
  API->>Orders: 受注登録
  Orders->>DB: 受注を保存。在庫数量、受注の引当済、履歴は変えない
  DB-->>Orders: 登録結果
  Orders-->>API: 引当前の受注
  API-->>ALB: 登録結果
  ALB-->>User: 登録結果

  User->>ALB: HTTPS で /api の在庫引当
  ALB->>API: /api/*
  API->>API: 認証・認可と入力検証
  API->>Orders: 引当
  Orders->>Inv: 販売可能在庫の確認と引当

  alt 販売可能在庫が足り、更新が成功する
    Inv->>DB: 引当在庫と販売可能在庫を更新
    Orders->>DB: 受注状態を引当済へ更新
    Inv->>Hist: 変更数量区分ごとの履歴記録を依頼。Operation ID で関連付け
    Hist->>DB: 履歴保存
    DB-->>Inv: 同じ業務操作として確定
    Inv-->>Orders: 引当成功
    Orders-->>API: 引当済
    API-->>ALB: 引当結果
    ALB-->>User: 引当結果
  else 在庫不足
    Inv-->>Orders: 不成立。数量、受注状態、履歴は変えない
    Orders-->>API: 在庫不足
    API-->>ALB: 不成立
    ALB-->>User: 不成立
  else 途中失敗
    Inv->>DB: この操作の変更を取り消し、処理前へ戻す
    Orders-->>API: 失敗
    API-->>ALB: 失敗
    ALB-->>User: 失敗
  end
```

販売可能在庫が足りないときは、FR-009 のとおり確定は成立せず、三つの数量は変わらない。受注状態と履歴も変えない。同時実行はBD-010/011/012の排他制御・ロック順序に従う。

### 12.4 入庫登録

```mermaid
sequenceDiagram
  actor User as 学習者
  participant ALB
  participant API as FastAPI
  participant PO as 発注管理
  participant Inv as 在庫・入出庫管理
  participant Hist as 在庫変更履歴
  participant DB as PostgreSQL

  User->>ALB: HTTPS で /api の入庫登録
  ALB->>API: /api/*
  API->>API: 認証・認可と入力検証
  API->>PO: 対象発注の確認
  PO->>DB: 発注の参照
  DB-->>PO: 発注
  API->>Inv: 実納品数で入庫要求。全明細残数・状態・冪等性を確認

  alt 入庫が成功する
    Inv->>DB: 実在庫と販売可能在庫を更新
    Inv->>PO: 全発注明細の各累計入庫に応じた納品状態の更新依頼
    PO->>DB: 納品前または納品済みを更新
    Inv->>Hist: 変更数量区分ごとの履歴記録を依頼。Operation ID で関連付け
    Hist->>DB: 履歴保存
    DB-->>API: 同じ業務操作として確定
    API-->>ALB: 入庫結果
    ALB-->>User: 入庫結果
  else 超過入庫または納品済みへの新規入庫
    Inv-->>API: 要求全体拒否。数量・状態・履歴不変
    API-->>ALB: 不成立
    ALB-->>User: 不成立
  else 途中失敗
    Inv->>DB: この操作の変更を取り消し、処理前へ戻す
    API-->>ALB: 失敗
    ALB-->>User: 失敗
  end
```

各発注明細の残数超過・納品済みへの新規入庫は要求全体を拒否し、全明細の累計入庫が各発注数量と一致した場合のみ納品済み。既成功同一キーの再送は冪等性規則に従う（BD-017）。

## 13. データ整合性に関する方針

承認済みの品質条件は次のとおりである。方式は基本設計の後続で決める。

- 入庫、引当、出庫、未出庫の取消は、途中失敗で一部だけ反映されない。NFR-REL-001
- 同時操作で在庫数量が崩れない。販売可能在庫数をゼロ未満にしない。NFR-REL-002
- 同一の入庫または出庫を二度、数量へ反映しない。同一利用者・同一操作・同一Idempotency Key は BD-021 で決定済み。NFR-REL-003
- 取消の再実行で数量を変えない規則は EX-01 であり、同一入出庫の条件には含めない

在庫管理では、次への対策が必要である。

- データの二重更新
- 在庫引当の競合
- 処理途中の失敗

提案として、同じ業務操作で変わるデータは、同じトランザクション境界に置く。

| 業務操作 | 同じ境界に置く変更 | 不成立または失敗時 |
|---|---|---|
| 受注登録（FR-015） | 受注の保存だけ。在庫数量、受注の引当済、履歴は変えない | 受注を残さない |
| 在庫引当（FR-007） | 引当在庫・販売可能在庫、受注状態の引当済、履歴 | 在庫不足では数量、受注状態、履歴を変えない。途中失敗では処理前へ戻す |
| 入庫（FR-005、FR-004） | 実在庫・販売可能在庫、発注の納品状態、履歴 | 途中失敗では処理前へ戻す。超過入庫は要求全体拒否（SCOPE-TBD-007決定済み） |

履歴は、成功操作で変更された数量区分ごとに在庫・入出庫管理が1レコードを同一トランザクションで登録し、Operation IDで関連付ける。受注管理と発注管理は、同じ操作の履歴を重ねて登録しない。

承認済み方針はBD-010/011/012/021。操作者ロック・権限再確認、既決ロック順序、冪等性を維持し、SQL・実装検証は後続。

数量の三区分は承認済み機能要件の定義である。構成設計では、その三区分を検証できる更新責任を在庫モジュールに置く案とする。

## 14. 障害時の影響範囲・単一障害点

復旧方針は案である。RTO 4時間は目標であり、初期構成が保証する意味ではない。RPO 24時間は、失ってよい範囲の目標値である。99.5% の扱いは非機能要件に従う。

RPO 24時間の数値は、承認済みの非機能要件のまま変えない。実際に失う時間は、最後に成功したバックアップまたは復元可能な時点と、障害発生時刻の差で決まる。取得失敗や、復元できない世代があると、24時間以内に戻せないことがある。詳細な取得・復元手順は BD-018 で書く。

| 障害 | 影響範囲 | 復旧方針案 |
|---|---|---|
| Next.js コンテナ停止 | 画面が表示できない。FastAPI と RDS が動いていても、画面操作はできない | コンテナを再起動する。原因がイメージや設定なら、直前の正常なイメージへ戻す |
| FastAPI コンテナ停止 | `/api/*` が失敗する。画面が表示できても、業務更新と参照はできない | コンテナを再起動する。処理途中だった更新は、数量が中途半端に残っていないかを確認する |
| EC2 障害 | 同一 EC2 上の Next.js と FastAPI が両方停止する。単一障害点である | EC2 の復旧または再作成。RDS のデータは EC2 とは別に残る前提で確認する |
| RDS 障害 | 永続データへの参照と更新ができない。アプリが動いていても業務は継続できない | RDS の復旧、またはバックアップからの復元。失う時間は、復元可能な時点と障害発生時刻の差で決まる。目標は RPO 24時間である |
| ALB へのアクセス障害 | 外部からの画面も API も届かない。EC2 と RDS が動いていても利用者は操作できない | ALB、証明書、経路、対象コンテナの状態を確認する |
| NAT Gateway 障害 | 外向き通信ができない。Session Manager、イメージ取得、ログ送信、秘密情報の取得が失敗し得る。受信の画面表示が直ちに止まるとは限らない | NAT Gateway と経路を復旧する。削除中も同じ制約がある |

コンテナの分離は、サーバーの冗長化を意味しない。Next.js と FastAPI は同一 EC2 上にあるため、EC2 障害時に両方停止する。

RDS は Single-AZ である。DB 用サブネットを複数用意しても、初期構成では DB の冗長化を意味しない。

学習時のみ稼働するため、停止中は業務操作ができない。これは障害ではなく、通常の停止状態として扱う。学習終了時は、課金対象リソースを停止または削除する。

## 15. 運用・CI/CD方針

BD-003 の承認済み選定と、承認済みの CI/CD 方針に合わせる。

- GitHub Actions で自動テストを行う
- ECR へ Docker イメージを登録する
- AWS 認証は OIDC を使い、長期のアクセスキーを保存しない
- Staging へは自動デプロイする
- Production へは手動承認後にデプロイする
- 初回の AWS 構築は手動とし、その後に Terraform で自動化する
- AWS 環境は学習時だけ構築・稼働する
- 学習終了時は、EC2、RDS、ALB、NAT Gateway など課金対象リソースを停止または削除する
- 永続データと一時的なリソースを分けて扱う
- 月額 5,000円以内で予算を管理する
- 自動テスト失敗時はマージせず、デプロイもしない
- AWS 停止中も CI は実行できる
- AWS 停止中の CD は保留し、承認された起動の後に実行する
- 承認なしに課金リソースを起動しない

環境分離の方法、コンテナの起動・停止の詳細、保留した CD を起動のたびに再承認するかは、後続設計へ引き継ぐ。

## 16. 将来的な拡張方針

次は二次開発および追加学習の候補であり、一次開発の必須スコープには含めない。

- ECS + Fargate への移行
- 冗長化・オートスケーリング
- RDS Multi-AZ
- SaaS 化・マルチテナント
- AI 機能
- GraphQL + Strawberry
- Kubernetes・Amazon EKS

スコープ 0.4 では、冗長化と負荷分散はインフラ改善、マルチテナントと AI は Release 2.0 以降の候補である。本書の候補列挙は、その範囲を広げない。

## 17. リスク・制約事項

既存リスク ID は維持する。本書では新しいリスク ID を付けない。

| 関連 | 内容 | 構成上の扱い |
|---|---|---|
| R-002 | 費用超過 | 学習時のみ稼働。学習終了時は課金対象リソースを停止または削除する。正式な費用判定は BD-008 |
| R-005 | 在庫データの不整合 | 途中失敗、競合、二重更新への対策が必要。方式は後続 |
| R-006 | セキュリティ設定の不備 | HTTPS、DB 非公開、バックエンドでの認証・認可 |
| R-011 | 単一サーバーの障害 | EC2 1台、RDS Single-AZ を許容する |
| R-012 | データ消失 | RPO 24時間は目標値。実際の損失時間はバックアップの取得と復元の状況で決まる。手順は BD-018 |
| R-014 | 要件と設計の不整合 | 承認済み文書は未更新のまま残し、差分を第3節に書く |
| 学習時間 | 週 5時間未満 | マイクロサービス、Kubernetes、Nginx は一次で採用しない |

## 18. 未決事項・後続タスク

| ID | 内容 | 担当 | 決定予定 |
|---|---|---|---|
| BD-004-TBD-001 | ポート 3000、8000、5432 を正式値にするか | プロジェクト責任者 | 決定済み BD-005/006：3000、8000、5432。実設定は構築前 |
| BD-004-TBD-002 | ALB のパス変換有無とルール | プロジェクト責任者 | 決定済み STEP 8-C A：ALB /api/* 振分・パス変換なし |
| BD-004-TBD-003 | Next.js のサーバー側から FastAPI を呼ぶとき、ALB を再経由するか | プロジェクト責任者 | 決定済み STEP 8-C A：ブラウザ相対パス・Next.jsサーバーはDocker内部。詳細は実装前 |
| BD-004-TBD-004 | 認証方式、トークン管理、詳細な認可。NFR-TBD-010、OPEN-17 | プロジェクト責任者 | 決定済み BD-013/014：PostgreSQLセッション、固定RBAC。契約レビュー済み STEP 8-D/E・ADR-004 Accepted。実装・実試験は後続 |
| BD-004-TBD-005 | モジュール境界の最終採用 | プロジェクト責任者 | 解消。2026-12-19 に第10節を承認 |
| BD-004-TBD-006 | トランザクション制御、ロック、リトライの方式 | プロジェクト責任者 | 決定済み方針 BD-010/011/012/021、DB/API正本はSTEP 8-D/E個別承認済み。SQL詳細は実装前 |
| BD-004-TBD-007 | 履歴は変更数量区分ごとに1レコード（SCOPE-TBD-008） | プロジェクト責任者 | 決定済み BD-011 |
| BD-004-TBD-008 | 発注残数を超える入庫は要求全体を拒否（SCOPE-TBD-007） | プロジェクト責任者 | 決定済み BD-017 |
| BD-004-TBD-009 | Staging と Production は別 AWS アカウント・VPC | プロジェクト責任者 | 決定済み BD-009：4アカウント・別VPC |
| BD-004-TBD-010 | コンテナの起動・停止手順 | プロジェクト責任者 | 方針決定済み BD-009/020・Runbook。具体手順はBD-023で確認、BD-024構築前 |
| BD-004-TBD-011 | BD-004 承認前に、AWSサービス選定書を責任者が確定し Status を更新する | プロジェクト責任者 | 解消。選定書 0.3 を承認済みとして参照 |
| BD-003-TBD-005 | CIDR、AZ、Security Group の正式値 | プロジェクト責任者 | CIDR・SG・ポート決定済み BD-005/006/009。実AZ名・設定・検証は構築前 |
| NFR-TBD-017 | 保留した CD を起動のたびに再承認するか | プロジェクト責任者 | 決定済み BD-020：Staging再検証後再開、Production改めて手動判断 |

後続タスクは次のとおりである。

- BD-005 で、サブネットと経路を決める
- BD-006 で、最小権限と通信許可を書く
- BD-007 で、計算資源と保存の置き場を書く
- BD-009 で、環境分離を書く
- BD-010 で、ER 図を描く
- BD-012 で、API 一覧を書く
- BD-013 で、認証方式を比較する
- BD-018 で、バックアップの取得と復元の手順を書く
- 計画書とスコープへ選定結果を反映するかは、責任者が別途判断する

## 19. 参考資料

| 資料 | 参照先 |
|---|---|
| プロジェクト計画書 1.1 | `docs/00_project/project-plan.md` |
| WBS 0.5 | `docs/00_project/wbs.md` |
| スコープ 0.4 | `docs/01_requirements/scope.md` |
| 機能要件 0.5 | `docs/01_requirements/functional-requirements.md` |
| 非機能要件 0.5 | `docs/01_requirements/non-functional-requirements.md` |
| リスク登録簿 0.3 | `docs/00_project/risk-register.md` |
| AWSサービス選定書 0.3 承認済み | `docs/02_basic_design/aws-service-selection.md` |
| AWS基礎学習メモ | `docs/02_basic_design/learning/aws-fundamentals.md` |
| ネットワーク基礎学習メモ | `docs/02_basic_design/learning/network-fundamentals.md` |
| ALB のサブネット | https://docs.aws.amazon.com/elasticloadbalancing/latest/application/application-load-balancers.html |
| RDS を VPC で使う | https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_VPC.WorkingWithRDSInstanceinaVPC.html |

プロジェクトの現行数値と条件は非機能要件1.0、スコープ0.5、計画書1.2を正とする。旧版参照・参考価格は当時の履歴であり、現行採否は本文および最新版一覧による。

## 20. 変更履歴

| Version | 日付 | 変更内容 |
|---|---|---|
| 0.1 | 2026-12-19 | BD-004 の初版 Draft。構成図、責任範囲、モジュール案、障害時の影響、未決事項を記録した。既存の承認済み文書は変更していない |
| 0.2 | 2026-12-19 | RV-BD004-001〜RV-BD004-006 を反映した。選定書の参照、トランザクション境界、通信経路、モジュール依存、モノリスの説明、RPO の扱いを更新した。既存の承認済み文書と選定書本文は変更していない |
| 0.3 | 2026-12-19 | プロジェクト責任者が承認した。選定書 0.3 承認済みを参照し、BD-004-TBD-011 を解消した。第10節のモジュール境界を承認し、BD-004-TBD-005 を解消した。構成、技術選定、残る未決事項は変えていない |

## BD-022 関連変更の記録（2026-12-30）

BD-009 を環境分離の正本とする。Local は Docker Compose、AWS は下図の分離構成。Staging CIDR 10.10.0.0/16、Production CIDR 10.20.0.0/16。環境ごとに ALB、NAT Gateway、EC2、RDS、S3、Secrets Manager、IAM Role を分離し、Shared ECR の検証済み Digest を利用する。同時稼働は連携・リリース・復旧検証等に限り事前費用確認と本人承認を必要とする。

```mermaid
flowchart TD
  O[Organizations] --> M[Management / Identity Center]
  O --> S[Infrastructure OU / Shared Services / ECR]
  O --> T[NonProduction OU / Staging / VPC 10.10.0.0/16]
  O --> P[Production OU / Production / VPC 10.20.0.0/16]
  S -->|Digest| T
  S -->|検証済み Digest| P
  S -->|リリース証跡| T
  S -->|リリース証跡| P
  T --> TM[環境別 Scheduler / Lambda / SNS / Parameter Store]
  P --> PM[環境別 Scheduler / Lambda / SNS / Parameter Store]
```

認証は FastAPI + PostgreSQL セッション（Cognito・Redis なし）、Admin/Staff 固定 RBAC。

関連 Issue: #84、#83、#66。この変更は既決定事項の本文反映であり、新しい業務要件の承認、実装・実環境の検証、Issue の完了を意味しない。以前の版の履歴・参考試算は当時の記録として維持する。

## BD-022 STEP 7-B 改訂（0.5）

S3経路を本文・構成図・通信表で統一。具体ARN、実環境到達性確認は構築前。

## BD-022 STEP 8-C 個別承認（0.6、2026-12-30）

責任者のA決定により 0.5 から 0.6 へ改訂し個別Approved。開始HEAD `ef7424bd10ed97d587bc9f6c688417fb239af714`。承認済みの方針と構築前の具体値・実検証を区別する。過去版の変更記録・参考値は履歴。基本設計全体の承認、AWS操作、実装試験、Issue Close、mainマージは未実施。

ブラウザは同一オリジンの相対パス `/api/v1/*`、ALB は `/api/*` を FastAPI に振り分け、パス変換しない。必要な Next.js サーバー側通信は Docker Compose 内部ネットワークのサービス名（例 `http://backend:8000/api/v1`）を実行時設定で利用し、ALB を再経由しない。Cookie・CSRF・Origin/Referer・認証認可・no-store・Request ID の既決条件を維持し、認証情報は必要なものだけ伝達、ログに出さず、利用者別応答を共有キャッシュしない。具体的な呼出箇所・転送ヘッダー・設定名は実装前に確定（STEP 8-C A）。

Route 53 の環境別ホスト名から各 ALB へ Alias レコードを設定し、ACM の DNS 検証を採用する。ALB 再作成時に対象環境の Alias を更新し、証明書・ターゲット・HTTPS 疎通を確認する。ドメイン名・登録先・費用・ホストゾーンの具体値は外部公開前、料金は BD-023、責任者が決定する。未検証では外部業務公開しない（STEP 8-C A）。

監視は環境別のVPC外Lambda・Scheduler・SNS・Parameter Store・S3取得記録と実状態突合（BD-019）。Shared ServicesはECR、リリース証跡S3を管理し、候補・Staging検証・Production実行の記録Roleを分離する。

### STEP 10 関連改訂（0.7、2026-12-30）

既承認方針・仕様は変更せず、終了済み基本設計工程を指すTBDの状態・具体値の期限を訂正。個別管理と残条件は[設計指摘登録簿 STEP 10](design-issue-register.md)を参照。
