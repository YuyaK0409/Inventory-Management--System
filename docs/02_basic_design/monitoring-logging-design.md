# 監視・ログ基本設計書

- 文書ID: BD-DOC-019
- 文書名: 監視・ログ基本設計書
- Version: 0.1
- Status: Draft（責任者レビュー前）
- タスクID: BD-019 / WBS 2.19 / [Issue #36](https://github.com/YuyaK0409/Inventory-Management--System/issues/36)
- 作成日: 2026-12-29
- 基準: [計画書](../00_project/project-plan.md) 1.1、[WBS](../00_project/wbs.md) 0.5、[リスク登録簿](../00_project/risk-register.md) 0.4、[スコープ](../01_requirements/scope.md) 0.4、[非機能要件](../01_requirements/non-functional-requirements.md) 0.5、[要件レビュー](../01_requirements/requirements-review.md) 0.4、[AWSサービス選定](aws-service-selection.md) 0.3、[システム構成](system-architecture.md) 0.3、[DB設計](database-design.md) 1.0、[認証・認可](authentication-authorization-design.md) 1.0、[納品完了・超過入庫](delivery-receipt-design.md) 1.0（以上、承認済みまたは Approved）
- 参照 Draft: [ネットワーク](network-design.md) 0.2、[IAM・SG](iam-security-design.md) 0.3、[計算・ストレージ](compute-storage-design.md) 0.3、[コスト](aws-cost-design.md) 0.1、[環境](environment-design.md) 0.1、[在庫](inventory-design.md) 0.2、[API](api-design.md) 0.1、[OpenAPI](openapi.yaml)、[認証方式比較](authentication-comparison.md) 0.3、[バックアップ・復旧](backup-recovery-design.md) 0.2
- ADR: [ADR-001](../adr/ADR-001-inventory-movement-history.md)、[ADR-002](../adr/ADR-002-api-idempotency.md)、[ADR-003](../adr/ADR-003-openapi-contract.md)、[ADR-004](../adr/ADR-004-postgresql-session-authentication.md)、[ADR-006](../adr/ADR-006-backup-and-restore.md) は Proposed。[ADR-005](../adr/ADR-005-over-receipt-rejection.md) は Accepted
- 変更管理: 関連文書の本文更新は未実施。候補は第21節。既存の OPEN は [#54](https://github.com/YuyaK0409/Inventory-Management--System/issues/54)、[#66](https://github.com/YuyaK0409/Inventory-Management--System/issues/66)、[#71](https://github.com/YuyaK0409/Inventory-Management--System/issues/71)、[#73](https://github.com/YuyaK0409/Inventory-Management--System/issues/73)

本書は BD-019 の監視・ログ基本設計である。WBS と Issue #36 の完了条件は、スコープ第9節の MVP必須と一次開発後半の区分が一致することである。アプリケーション実装、監視スクリプト、IaC、AWS リソースの作成・起動・変更は対象外である。

文中の区分は次のとおりとする。

- 承認済み意思決定: 責任者が BD-019 の最終意思決定 15 項目として示した事項
- 承認済み要件・設計: 既存の承認済み文書
- Draft 参照: 参照先が Draft の設計
- 意思決定済み・反映未完了: 責任者の判断はあるが、関連文書の本文更新が終わっていない事項
- 提案: 承認前の詳細案。責任者の追加判断前は未決
- 公式制約: 公式資料で確認した AWS または Docker の動作
- 未決: 後続タスクまたは責任者が決める事項
- 変更管理: 既存文書の更新。本書の作成だけでは本文を変えない

## 1. 文書情報・改訂履歴

| Version | 日付 | 変更内容 |
|---|---|---|
| 0.1 | 2026-12-29 | BD-019 の初版 Draft。最終意思決定 15 項目、監視項目、アラーム設定、監視テスト、要件トレーサビリティ、未決事項、変更管理候補を記載した |

## 2. 目的・対象範囲

| 項目 | 内容 |
|---|---|
| 目的 | MVP で有効にする通知と、一次開発後半へ送る通知を分け、ログ、監視、障害対応の方針を残す |
| 対象範囲 | Staging と Production のメトリクス、ログ、通知、バックアップ監視、計画停止、SLO、障害対応、監視テスト。Development はログ方針のみ |
| 対象外 | AWS 操作、実装、IaC、要件本文の更新、既存 TBD の独断解消 |
| 後続 | BD-020 CI/CD、BD-021 テスト方針・品質設計、BD-022 基本設計レビュー・承認、BD-023〜BD-025 AWS 先行検証 |
| 承認 | 本書は Draft である。最終承認はプロジェクト責任者が行う |

## 3. 前提条件と15項目の意思決定

### 3.1 前提条件

| 項目 | 内容 |
|---|---|
| システム | 小売業向け在庫・受発注管理システム |
| 技術 | Next.js、FastAPI、PostgreSQL。モジュラーモノリス |
| 初期構成 | EC2 1台、Docker Compose、RDS Single-AZ、ALB、NAT Gateway |
| 環境 | Development はローカル。Staging と Production は環境別 AWS アカウント |
| Production | 学習用の疑似本番。NFR-OPS-009 |
| 稼働 | 学習時のみ構築・稼働。NFR-OPS-001 |
| 予算 | 税込月額 5,000円以内。予備費 500円。通常計画上限 4,500円。通知 50%、80%、100% |
| SLO | 99.5%。改善目標 |
| RTO | 4時間。改善目標 |
| RPO | 24時間。MVP必須 |
| バックアップ | 保存 7日間。最新の正常世代を保護 |
| 障害対応 | 24時間の有人障害対応は保証しない。SLA は一次開発では設定しない |

### 3.2 承認済み意思決定

| # | 承認済み事項 | 本書での反映 |
|---|---|---|
| 1 | 標準 Metrics と EC2 Basic Monitoring を基本とし、取得と自動アラームを分ける | 第6節、第10節 |
| 2 | CloudWatch Agent を OS ログ収集に使い、追加監視は段階導入する | 第7節、第19節 |
| 3 | JSON 構造化ログ、STDOUT/STDERR、`awslogs`、UTC、Request ID、秘密情報の非出力 | 第8節 |
| 4 | CloudWatch ログ 14日、認証・認可監査 90日、環境・サービス別分離、30日は改善目標 | 第9節 |
| 5 | 既存 NFR の暫定閾値を維持し、未確定の評価条件は追加意思決定または TBD とする | 第10節 |
| 6 | 環境別 SNS Topic と開発者へのメール通知 | 第11節 |
| 7 | バックアップの失敗と未実施を別々に検知し、未実施監視を対象 EC2 だけに依存させない | 第12節 |
| 8 | 計画停止の事前記録、対象通知の抑制、起動後の監視再開。初期は手動 | 第13節 |
| 9 | 可用性 SLI、SLO 99.5%、1か月単位、Error Budget 0.5% | 第14節 |
| 10 | OpenTelemetry と AWS X-Ray は MVP 後に段階導入する | 第15節 |
| 11 | SEV-1〜SEV-4、障害対応の流れ、MTTD・MTTA・MTTR | 第16節 |
| 12 | Markdown と Mermaid の Runbook、Blameless Postmortem、GitHub での改善管理 | 第17節 |
| 13 | 監視テストを CI と Staging に分け、必須品質ゲートを維持する | 第18節 |
| 14 | 既存 FinOps 方針を継承し、監視追加前に費用を見積もる | 第20節 |
| 15 | 本書を作成し、関連文書の変更は BD-022 までの変更管理とする | 第21節、第22節 |

## 4. MVP・一次開発後半・将来拡張の区分

適用範囲の正本はスコープ 0.4 第9節である。本書は既存要件の適用時期を変更しない。

| 区分 | 要件・項目 | 本書での扱い |
|---|---|---|
| MVP必須 | NFR-OPS-001 学習時のみ稼働 | 第13節の停止・再開手順 |
| MVP必須 | NFR-OPS-002 ログが保存されること | 第8節、第9節。初期値 14日 |
| MVP必須 | NFR-OPS-007 バックアップ失敗通知・再実行 | 第12節 |
| MVP必須 | NFR-OPS-008 停止中の残存料金確認 | 第20節 |
| MVP必須 | NFR-OPS-009 疑似本番の位置付け | 第3節、第16節 |
| MVP必須 | NFR-OPS-010 計画停止時の通知抑制 | 第13節 |
| MVP必須 | NFR-OPS-011 バックアップ未実施通知 | 第12節 |
| MVP必須 | NFR-CST-001〜003 予算 | 第20節 |
| MVP必須 | NFR-SEC-001〜009 セキュリティ。NFR-SEC-006 は AWS 利用開始前、NFR-SEC-009 の合格基準は未決 | 第8節、第19節 |
| MVP必須 | NFR-REC-001〜008 復旧。NFR-REC-008 の失敗演習は後半 | BD-018 を参照。第12節、第17節 |
| MVP必須 | NFR-AVL-004 24時間有人対応を保証しない | 第11節、第16節 |
| MVPの改善目標 | ログ 30日、SLO 99.5%、RTO 4時間、API p95 500ms | 未達だけでは MVP を不合格にしない |
| 一次開発後半 | NFR-OPS-003 CPU・メモリ通知 | 第10節 |
| 一次開発後半 | NFR-OPS-004 ディスク通知 | 第10節 |
| 一次開発後半 | NFR-OPS-005 HTTP 5xx 通知 | 第10節 |
| 一次開発後半 | NFR-OPS-006 ヘルスチェック連続失敗通知 | 第10節 |
| 一次開発後半 | NFR-OPS-012 API 応答時間の常時監視 | 第10節 |
| 将来拡張 | OpenTelemetry、AWS X-Ray、AWS FIS、監視・停止操作の自動化 | 第13節、第15節、第18節 |

標準 Metrics の参照と SLO の測定方法の整備は MVP から行う。後半の自動アラームは MVP リリースの必須条件にしない。

## 5. 監視全体構成

監視資源は Staging と Production の各アカウントに置く。下図は 1環境分である。AWS Budgets は Organizations 全体の予算として Management アカウントで管理する案を環境設計 0.1 から継承する。

```mermaid
flowchart TB
  subgraph env["Staging または Production アカウント"]
    alb["ALB<br/>学習時のみ作成"]
    ec2["EC2<br/>Next.js / FastAPI<br/>CloudWatch Agent"]
    ebs["EBS"]
    rds[("RDS PostgreSQL<br/>業務データ・audit_logs")]
    nat["NAT Gateway<br/>学習時のみ作成"]
    s3["S3 バックアップ<br/>daily/ protected/"]
    state["稼働状態・予定の記録<br/>記録先は未決"]
    logs["CloudWatch Logs<br/>環境・サービス別 14日"]
    metrics["CloudWatch Metrics<br/>標準 Metrics"]
    mon["独立したバックアップ監視<br/>方式は未決"]
    sns["SNS Topic<br/>環境別"]
    later["後半の Alarm<br/>CPU・メモリ・ディスク<br/>5xx・ヘルス・応答時間"]
    future["OpenTelemetry / X-Ray<br/>将来拡張"]
  end
  mgmt["Management アカウント<br/>AWS Budgets"]
  trail["CloudTrail<br/>各アカウントの操作監査"]
  dev["開発者メール"]

  alb --> ec2
  ec2 --- ebs
  ec2 --> rds
  ec2 -->|"Gateway Endpoint"| s3
  ec2 --> nat --> logs
  alb --> metrics
  ec2 --> metrics
  ebs --> metrics
  rds --> metrics
  ec2 -->|"失敗通知"| sns
  mon --> state
  mon --> s3
  mon --> sns
  metrics -.-> later -.-> sns
  ec2 -.-> future
  sns --> dev
  mgmt --> dev

  classDef mvp fill:#e8f5e9,stroke:#2e7d32
  classDef late fill:#fff8e1,stroke:#f9a825
  classDef fut fill:#eeeeee,stroke:#757575,stroke-dasharray: 5 5
  class alb,ec2,ebs,rds,nat,s3,state,logs,metrics,mon,sns,mgmt,trail,dev mvp
  class later late
  class future fut
```

凡例: 緑は MVP、黄は一次開発後半、灰の破線は将来拡張である。以降の図も同じ凡例を使う。

- CloudWatch へのログ送信は NAT Gateway 経由である。S3 への通信は S3 Gateway Endpoint を使う。
- バックアップ監視は EC2 の外で動かし、NAT Gateway が無い状態でも状態を確認できるようにする。
- CloudTrail と AWS Budgets は計画停止中も維持する。

## 6. CloudWatch Metrics

承認済み意思決定 1 により、標準 Metrics と EC2 Basic Monitoring を基本とする。標準 Metrics の取得と自動アラームの有効化は別々に管理する。

### 6.1 公式制約

- EC2 Basic Monitoring では、Status Check は 1分間隔、その他の既定メトリクスは 5分間隔である。Detailed Monitoring は 1分間隔で、メトリクスごとに課金される。
- EC2 と RDS の CPU クレジット系メトリクスは 5分間隔である。
- RDS の標準メトリクスは既定で 1分間隔である。
- EBS のメトリクスは、インスタンスに接続中は 1分間隔で送られる。
- ALB のメトリクスは 60秒間隔である。`HTTPCode_ELB_5XX_Count` と `TargetResponseTime` は値が 0 でないときだけ報告される。ヘルスチェック要求は ALB のメトリクスに含まれない。
- CloudWatch の 1分粒度データは 15日、5分粒度は 63日、1時間粒度は 455日保持される。

### 6.2 監視項目一覧

Period は参照時の提案値である。

| 対象 | Metric | Namespace | Dimension | Statistic | Period | 監視目的 | Alarm |
|---|---|---|---|---|---|---|---|
| EC2 | `CPUUtilization` | `AWS/EC2` | `InstanceId` | Average | 300秒 | CPU 負荷 | 後半 MON-101 |
| EC2 | `CPUCreditBalance` | `AWS/EC2` | `InstanceId` | Minimum | 300秒 | クレジット枯渇 | 参照のみ |
| EC2 | `CPUCreditUsage` | `AWS/EC2` | `InstanceId` | Sum | 300秒 | クレジット消費 | 参照のみ |
| EC2 | `StatusCheckFailed` | `AWS/EC2` | `InstanceId` | Maximum | 60秒 | インスタンス・基盤障害 | 参照のみ |
| EC2 | `StatusCheckFailed_AttachedEBS` | `AWS/EC2` | `InstanceId` | Maximum | 60秒 | 接続 EBS の障害 | 参照のみ |
| EC2 | `NetworkIn` / `NetworkOut` | `AWS/EC2` | `InstanceId` | Sum | 300秒 | 通信量 | 参照のみ |
| RDS | `CPUUtilization` | `AWS/RDS` | `DBInstanceIdentifier` | Average | 60秒 | DB の CPU 負荷 | 後半 MON-102 |
| RDS | `CPUCreditBalance` | `AWS/RDS` | `DBInstanceIdentifier` | Minimum | 300秒 | クレジット枯渇 | 参照のみ |
| RDS | `CPUSurplusCreditsCharged` | `AWS/RDS` | `DBInstanceIdentifier` | Sum | 300秒 | Unlimited の余剰課金 | 参照のみ |
| RDS | `FreeableMemory` | `AWS/RDS` | `DBInstanceIdentifier` | Minimum | 60秒 | 空きメモリ | 後半 MON-104 |
| RDS | `FreeStorageSpace` | `AWS/RDS` | `DBInstanceIdentifier` | Minimum | 300秒 | 空きストレージ | 後半 MON-106 |
| RDS | `DatabaseConnections` | `AWS/RDS` | `DBInstanceIdentifier` | Maximum | 60秒 | 接続数 | 参照のみ |
| RDS | `ReadLatency` / `WriteLatency` | `AWS/RDS` | `DBInstanceIdentifier` | Average | 60秒 | I/O 遅延 | 参照のみ |
| ALB | `RequestCount` | `AWS/ApplicationELB` | `LoadBalancer`、`TargetGroup` | Sum | 300秒 | 要求数とサンプル数 | 参照のみ |
| ALB | `HTTPCode_ELB_5XX_Count` | `AWS/ApplicationELB` | `LoadBalancer` | Sum | 300秒 | ALB 自身の 5xx | 後半 MON-107 |
| ALB | `HTTPCode_Target_5XX_Count` | `AWS/ApplicationELB` | `LoadBalancer`、`TargetGroup` | Sum | 300秒 | ターゲットの 5xx | 後半 MON-107 |
| ALB | `HTTPCode_Target_4XX_Count` | `AWS/ApplicationELB` | `LoadBalancer`、`TargetGroup` | Sum | 300秒 | 4xx の傾向 | 参照のみ |
| ALB | `TargetResponseTime` | `AWS/ApplicationELB` | `LoadBalancer`、`TargetGroup` | p95 | 300秒 | 応答時間の補助 | 参照のみ |
| ALB | `HealthyHostCount` | `AWS/ApplicationELB` | `LoadBalancer`、`TargetGroup` | Minimum | 60秒 | 正常ターゲット数 | 後半 MON-108 |
| ALB | `UnHealthyHostCount` | `AWS/ApplicationELB` | `LoadBalancer`、`TargetGroup` | Maximum | 60秒 | 異常ターゲット数 | 参照のみ |
| ALB | `TargetConnectionErrorCount` | `AWS/ApplicationELB` | `LoadBalancer`、`TargetGroup` | Sum | 300秒 | ターゲット接続失敗 | 参照のみ |
| EBS | `VolumeQueueLength` | `AWS/EBS` | `VolumeId` | Average | 60秒 | I/O 待ち | 参照のみ |
| EBS | `VolumeAvgReadLatency` / `VolumeAvgWriteLatency` | `AWS/EBS` | `VolumeId` | Maximum | 60秒 | I/O 遅延 | 参照のみ |
| EBS | `VolumeIOPSExceededCheck` | `AWS/EBS` | `VolumeId` | Maximum | 60秒 | IOPS 上限超過 | 参照のみ |
| EBS | `VolumeStalledIOCheck` | `AWS/EBS` | `VolumeId` | Maximum | 60秒 | I/O 停止 | 参照のみ |
| EC2 OS | `mem_used_percent` | `CWAgent` | `InstanceId` | Average | 60秒 | メモリ使用率 | 後半 MON-103 |
| EC2 OS | `disk_used_percent` | `CWAgent` | `InstanceId`（集約案） | Average | 300秒 | ファイルシステム使用率 | 後半 MON-105 |
| API | `ApiDurationMs`（名称案） | `Inventory/Api`（名称案） | なし | p95、SampleCount | 300秒 | 対象 API の応答時間 | 後半 MON-109 |
| 監視処理 | `Errors` | `AWS/Lambda` | `FunctionName` | Sum | 監視間隔 | 監視処理の失敗 | MVP 提案 MON-003A |
| 監視処理 | `Invocations` | `AWS/Lambda` | `FunctionName` | Sum | 監視間隔 | 監視処理の生存 | MVP 提案 MON-003B |

- `CWAgent` と Metric Filter のメトリクスはカスタムメトリクスであり、課金対象になり得る。
- `AWS/Lambda` の項目は、第12節で Lambda を採用した場合に使う。
- CPU クレジットと DB 接続数の閾値は未決である。本書では参照のみとする。
- ALB の `LoadBalancer` は `app/名前/ID`、`TargetGroup` は `targetgroup/名前/ID` の形式である。ALB を再作成すると値が変わる。
- RDS を別インスタンスへ復元した場合は、`DBInstanceIdentifier` を更新する。

## 7. CloudWatch Agent

承認済み意思決定 2 により、CloudWatch Agent は OS ログ収集に使用する。メモリとファイルシステム使用率などの追加監視は段階的に導入する。

| 段階 | 取得対象 | 時期 |
|---|---|---|
| 1 | OS ログ | MVP |
| 2 | `mem_used_percent`、`disk_used_percent` | 一次開発後半。NFR-OPS-003、004 の導入時 |
| 3 | その他の追加メトリクス | 必要時に費用を確認して判断 |

### 7.1 OS ログ

OS は計算・ストレージ設計 0.3 の Amazon Linux 2023 を前提とする。CloudWatch Agent の `journald` 収集を使う案である。

| 対象案 | 内容 |
|---|---|
| Docker デーモン | 起動・停止の失敗、ログ送信の失敗 |
| SSM Agent | 管理接続の異常 |
| システム全体の重大ログ | カーネルやサービスの `err` 以上 |
| CloudWatch Agent 自身 | 送信失敗 |

収集する unit と優先度の正式値は構築時に決める。アプリケーションログは第8節の `awslogs` で送るため、Agent で二重に収集しない。

### 7.2 追加メトリクス

- `append_dimensions` で `InstanceId` を付ける案とする。
- ディスクはルートファイルシステムに限定し、`drop_device` を使う案とする。監視対象のマウントポイントを増やすとメトリクス数が増える。
- `aggregation_dimensions` と `drop_original_metrics` で `InstanceId` 単位に集約する案とする。実際に出力される Dimension は構築時に確認する。
- 収集間隔は 60秒を案とする。

### 7.3 権限・通信・費用

- 権限は第19節の限定ポリシーとする。
- 通信は Private App Subnet から NAT Gateway を経由する HTTPS 443 である。NAT Gateway 削除中は送信できない。
- Agent 自体は EC2 のメモリを使う。`t3.small` の 2 GiB に収まるかは負荷試験で確認する。
- 費用はログ取り込み量とカスタムメトリクス数で決まる。第20節。

## 8. アプリケーションログと秘密情報の保護

承認済み意思決定 3 により、次を採用する。

| 項目 | 方針 |
|---|---|
| 形式 | JSON 形式の Structured Logging。1行1イベント |
| 出力先 | STDOUT/STDERR |
| 収集 | Docker `awslogs` logging driver |
| レベル | Staging・Production は INFO を基本。Development は DEBUG または INFO |
| 時刻 | UTC |
| 追跡 | Request ID |
| 秘密情報 | 出力しない |

### 8.1 ログ項目

項目名は承認済みの基本候補である。必須・任意の区分は提案である。

| 項目 | 区分案 | 内容 |
|---|---|---|
| `timestamp` | 必須 | UTC の ISO 8601 |
| `level` | 必須 | DEBUG、INFO、WARNING、ERROR、CRITICAL |
| `service` | 必須 | `frontend`、`backend`、`backup` など |
| `environment` | 必須 | `local`、`staging`、`production`。環境設計 0.1 の値案に合わせる |
| `event` | 必須 | `http_request`、`backup_failed` などの固定名 |
| `message` | 必須 | 人が読む短い説明 |
| `request_id` | HTTP 処理で必須 | サーバーが生成した UUID |
| `method` | HTTP 完了ログで必須 | HTTP メソッド |
| `route` | HTTP 完了ログで必須 | ルートテンプレート。例 `/api/v1/products/{id}` |
| `status_code` | HTTP 完了ログで必須 | HTTP ステータス |
| `duration_ms` | HTTP 完了ログで必須 | サーバー処理時間。0 以上 |
| `error_code` | エラー時に必須 | API の `code` と同じ値 |

追加の任意項目として、API 設計 0.1 にある `actor_id` と `operation_id` を候補にする。採否は詳細設計で決める。

例:

```json
{"timestamp":"2026-12-29T03:00:00.000Z","level":"INFO","service":"backend","environment":"staging","event":"http_request","request_id":"e881d3d4-3bfe-4a4e-91f9-ef067e88ab9a","method":"POST","route":"/api/v1/receipts","status_code":409,"duration_ms":42,"error_code":"OVER_RECEIPT","message":"request completed"}
```

`route` の値は説明用の例である。正式なパスは API 設計と OpenAPI に従う。

### 8.2 Request ID

- FastAPI がサーバー側で UUID を生成し、応答ヘッダー `X-Request-ID` とエラー応答の `request_id` に入れる。API 設計 0.1 に従う。
- 外部から渡された値をそのまま Request ID にしない。
- 再送ごとに別の Request ID になる。
- Next.js のサーバー側から FastAPI を呼ぶ場合は、応答の `X-Request-ID` を Next.js 側のログに記録する案とする。呼び出し経路は BD-004-TBD-003 のまま未決である。
- `audit_logs` の `request_id` と同じ値を使い、アプリログと監査ログを照合できるようにする。

### 8.3 業務エラーとシステム障害

| 区分 | 例 | レベル案 | 扱い |
|---|---|---|---|
| 正常 | 2xx | INFO | 記録 |
| 入力・業務エラー | 400、404、409、422。`OVER_RECEIPT`、`INVALID_ORDER_STATE`、`INSUFFICIENT_STOCK` | INFO | システム障害にしない |
| 認証・認可の拒否 | 401、403、429 | WARNING | 個別には障害にしない。急増は調査対象 |
| システム障害 | 500、503 | ERROR | 5xx 監視の対象 |
| ALB 自身のエラー | 502、503、504 | アプリログに出ない場合がある | ALB メトリクスで確認 |

BD-017 から引き継いだ `OVER_RECEIPT` と `INVALID_ORDER_STATE` は、`error_code` として記録する案とする。503 `OPERATION_IN_PROGRESS` を 5xx 件数に含めるかは未決である。

### 8.4 出力しない情報

- パスワード、パスワードハッシュ、仮パスワード
- Cookie、Session ID、CSRF Token、ブラウザ識別子、認証ヘッダー
- Idempotency Key
- Secrets Manager の値、DB 接続情報、AWS 認証情報
- リクエスト本文とレスポンス本文の全体
- クエリ文字列の生値

対策案は、出力項目の許可リスト、例外メッセージの安全化、ログ出力前のマスキングである。スタックトレースは ERROR 時に限定し、入力値を含めない。

### 8.5 収集構成

```mermaid
flowchart LR
  next["Next.js コンテナ<br/>JSON を STDOUT/STDERR へ"]
  api["FastAPI コンテナ<br/>JSON を STDOUT/STDERR へ"]
  drv["Docker awslogs driver<br/>EC2 Instance Profile"]
  cache["ローカルキャッシュ<br/>サイズ上限付き"]
  nat["NAT Gateway"]
  lgf["CloudWatch Logs<br/>frontend 14日"]
  lgb["CloudWatch Logs<br/>backend 14日"]
  agent["CloudWatch Agent<br/>journald"]
  lgo["CloudWatch Logs<br/>os 14日"]
  mf["Metric Filter<br/>ApiDurationMs"]
  otel["OpenTelemetry<br/>Trace ID の付与"]

  next --> drv
  api --> drv
  drv --- cache
  drv --> nat
  agent --> nat
  nat --> lgf
  nat --> lgb
  nat --> lgo
  lgb -.-> mf
  api -.-> otel

  classDef mvp fill:#e8f5e9,stroke:#2e7d32
  classDef late fill:#fff8e1,stroke:#f9a825
  classDef fut fill:#eeeeee,stroke:#757575,stroke-dasharray: 5 5
  class next,api,drv,cache,nat,lgf,lgb,agent,lgo mvp
  class mf late
  class otel fut
```

- ロググループは事前に作成し、`awslogs-create-group` は既定の `false` のままとする。
- Docker デーモンは EC2 Instance Profile の認証情報を使う。長期アクセスキーは置かない。
- `awslogs` 使用時も Docker はローカルキャッシュを持つ。既定は 1コンテナあたり 20MB × 5ファイルである。計算・ストレージ設計 0.3 のローテーション方針は、`cache-max-size` と `cache-max-file` で満たす案とする。
- 送信モードの既定は `blocking` である。`non-blocking` はアプリの停止を避けられる一方、バッファ超過時にログを失い得る。採否は構築時に決める。
- Next.js やフレームワーク標準の出力が JSON でない場合の扱いは詳細設計で決める。
- Development では `awslogs` を使わず、ローカルの標準出力で確認する。

## 9. 保存期間・環境分離・監査ログ

承認済み意思決定 4 により、次のとおりとする。

| 対象 | 保存先 | 保存期間 | 備考 |
|---|---|---|---|
| アプリケーションログ | CloudWatch Logs | 14日 | |
| OS ログ | CloudWatch Logs | 14日を基本 | |
| バックアップ実行ログ | CloudWatch Logs | 14日を基本 | 最終成功日時の正本にはしない |
| 監視処理ログ | CloudWatch Logs | 14日を案 | 方式決定後に確定 |
| 認証・認可監査ログ | PostgreSQL `audit_logs` | 90日 | BD-014 1.0 |
| 在庫変更履歴 | PostgreSQL `inventory_movements` | 業務データとして保持 | 削除 API は無い |
| AWS 操作監査 | CloudTrail | 既存方針を継承 | 証跡の保存先は BD-006-TBD-008 |

### 9.1 14日と30日の関係

- NFR-OPS-002 で MVP必須なのは、ログが残ることである。
- 14日は MVP で設定する初期値である。コスト設計 0.1、環境設計 0.1、認証・認可 1.0 と一致する。
- 30日は NFR-OPS-002 の暫定改善目標として残す。要件本文は変更しない。
- 30日への延長は、調査に必要な期間と保存費用を確認して責任者が判断する。延長時期は未決である。
- 監査ログ 90日は、運用ログとは別の目的で定める保存期間である。

### 9.2 ロググループ

名称案は `/inventory/{environment}/{service}` である。正式名称は BD-006-TBD-012 として構築前に決める。

| service 案 | 内容 |
|---|---|
| `frontend` | Next.js |
| `backend` | FastAPI |
| `os` | OS ログ |
| `backup` | バックアップ実行ログ |
| `monitor` | バックアップ監視処理のログ |

- ロググループは各環境アカウントに作る。
- 保持期間はロググループ単位で設定する。未設定では無期限に保存される。
- アカウント単位の保持ポリシーはロググループの設定を上書きする。コスト設計 0.1 によれば最短 30日であるため、14日を使う間は適用しない。
- 期限を過ぎたログの削除には最大 72時間程度かかることがある。
- Metric Filter を使うロググループは Standard ログクラスにする。

### 9.3 監査ログ

- 認証・認可監査の対象と項目は BD-014 1.0 第11節に従う。
- 期限切れの削除は専用の運用 Role で行う。
- NFR-SEC-010 は在庫履歴以外の監査ログを一次開発後半としている。BD-014 の監査を MVP で実装するかは未決である。第22節 D10。
- 認証・認可以外の操作監査の範囲は NFR-TBD-009 のまま未決である。

### 9.4 バックアップ状態の保持

最終成功日時と保護世代は、S3 `protected/` の取得記録と RDS スナップショットを正とする。CloudWatch ログが 14日で消えても判定できるようにする。

## 10. アラーム一覧と評価条件

承認済み意思決定 5 により、既存 NFR の暫定閾値を維持する。以下の評価条件のうち、NFR に無い値は提案である。

### 10.1 アラームの目的と運用

対象環境はすべて Staging と Production である。通知先は各環境の SNS Topic である。重要度は提案である。

| Alarm ID | NFR ID | 目的 | 重要度案 | 導入時期 | 計画停止中の動作 | 検証方法 |
|---|---|---|---|---|---|---|
| MON-001 | NFR-OPS-007 | バックアップ失敗を都度通知 | SEV-2 | MVP | 停止前取得の成功後に抑制 | ML-T08 |
| MON-002 | NFR-OPS-011 | バックアップ未実施・期限超過を通知 | SEV-2 | MVP | 計画停止中は通知しない | ML-T09 |
| MON-003A | NFR-OPS-007、011 | 監視処理の失敗を通知 | SEV-2 | MVP（提案） | 維持する案 | ML-T09 |
| MON-003B | NFR-OPS-007、011 | 監視処理の停止を通知 | SEV-2 | MVP（提案） | 維持する案 | ML-T09 |
| MON-101 | NFR-OPS-003 | EC2 CPU 高負荷 | SEV-3 | 一次開発後半 | 通知を抑制 | ML-T07 |
| MON-102 | NFR-OPS-003 | RDS CPU 高負荷 | SEV-3 | 一次開発後半 | 通知を抑制 | ML-T07 |
| MON-103 | NFR-OPS-003 | EC2 メモリ高負荷 | SEV-3 | 一次開発後半 | 通知を抑制 | ML-T07 |
| MON-104 | NFR-OPS-003 | RDS メモリ不足 | SEV-3 | 一次開発後半 | 通知を抑制 | ML-T07 |
| MON-105 | NFR-OPS-004 | EC2 ディスク逼迫 | SEV-3 | 一次開発後半 | 通知を抑制 | ML-T07 |
| MON-106 | NFR-OPS-004 | RDS ストレージ逼迫 | SEV-2 | 一次開発後半 | 通知を抑制 | ML-T07 |
| MON-107 | NFR-OPS-005 | HTTP 5xx の増加 | SEV-2 | 一次開発後半 | 通知を抑制 | ML-T07、ML-T12 |
| MON-108 | NFR-OPS-006 | ヘルスチェック連続失敗 | SEV-1 | 一次開発後半 | 通知を抑制 | ML-T07、ML-T12 |
| MON-109 | NFR-OPS-012 | API 応答時間の悪化 | SEV-4 | 一次開発後半 | 通知を抑制 | ML-T04、ML-T07 |

MON-003A と MON-003B は、監視処理自体の失敗を考慮するための提案である。導入の要否は D1 と合わせて決める。

### 10.2 アラームの評価設定案

| Alarm ID | Metric | Statistic | Threshold | 比較演算子 | Period | Evaluation Periods | Datapoints to Alarm | Treat Missing Data |
|---|---|---|---|---|---|---|---|---|
| MON-001 | 失敗イベントを SNS へ直接発行 | 対象外 | 失敗 1回 | 対象外 | 対象外 | 対象外 | 対象外 | 対象外 |
| MON-002 | 独立監視処理の判定 | 対象外 | 取得期限超過 | 対象外 | 監視間隔は未決 | 対象外 | 対象外 | 状態不明も通知 |
| MON-003A | `AWS/Lambda` `Errors` | Sum | 1 | >= | 監視間隔 | 1 | 1 | notBreaching |
| MON-003B | `AWS/Lambda` `Invocations` | Sum | 1 | < | 監視間隔 | 2 | 2 | breaching |
| MON-101 | EC2 `CPUUtilization` | Average | 80 | >= | 300秒 | 1 | 1 | missing |
| MON-102 | RDS `CPUUtilization` | Average | 80 | >= | 60秒 | 5 | 5 | missing |
| MON-103 | `mem_used_percent` | Average | 80 | >= | 60秒 | 5 | 5 | missing |
| MON-104 | RDS `FreeableMemory` | Average | 搭載メモリの 20% 相当 | <= | 60秒 | 5 | 5 | missing |
| MON-105 | `disk_used_percent` | Average | 80 | >= | 300秒 | 1 | 1 | missing |
| MON-106 | RDS `FreeStorageSpace` | Average | 割当容量の 20% 相当 | <= | 300秒 | 1 | 1 | missing |
| MON-107 | ELB 5xx + Target 5xx | Sum | 5 | >= | 300秒 | 1 | 1 | notBreaching |
| MON-108 | `HealthyHostCount` | Minimum | 1 | < | 60秒 | 1 | 1 | breaching |
| MON-109 | `ApiDurationMs` | p95 | 500 | > | 300秒 | 1 | 1 | notBreaching |

比較演算子の CloudWatch 上の名称は、`>=` が `GreaterThanOrEqualToThreshold`、`>` が `GreaterThanThreshold`、`<=` が `LessThanOrEqualToThreshold`、`<` が `LessThanThreshold` である。

### 10.3 CPU とメモリ

5分平均が 80% 以上であることと、実測値が 5分間連続して 80% 以上であることは同じではない。たとえば 2分間 100%、3分間 70% でも 5分平均は 82% になる。

| 対象 | 取得間隔 | NFR-OPS-003 との整合 |
|---|---|---|
| EC2 CPU | Basic Monitoring で 5分 | 5分平均による近似であり、連続超過は厳密に判定できない |
| RDS CPU | 1分 | 1分平均が 5回連続で超過したことを判定できる。1分未満の変動は見ない |
| EC2 メモリ | Agent で 60秒案 | RDS CPU と同じ |
| RDS メモリ | 1分 | 空きバイト数から換算する近似 |

EC2 CPU の扱いは D5 で決める。候補は、5分平均を近似として許容する、Agent で 1分間隔の CPU を取る、Detailed Monitoring を使う、の3つである。

RDS `FreeableMemory` は `MemAvailable` に相当する。`db.t4g.micro` の 1 GiB を基準にすると 20% は約 205 MiB である。換算方法は未決である。

### 10.4 ディスク

NFR-OPS-004 は 80% 以上で通知すると定めるが、評価期間は定めていない。5分平均は追加設計候補であり、D7 で決める。

RDS は `FreeStorageSpace` を使う。初期 20 GiB なら 20% は 4 GiB である。ストレージ自動拡張で割当容量が変わった場合は閾値を見直す。

### 10.5 HTTP 5xx

- `HTTPCode_ELB_5XX_Count` は ALB 自身が返した 5xx である。
- `HTTPCode_Target_5XX_Count` はターゲットが返した 5xx である。
- 両者は別々に参照できるようにする。
- 判定は Metric Math で合計する案とする。別々に 5件で判定すると、3件と 3件の合計 6件を見逃す。採否は D8 で決める。
- 合計式では欠損を `FILL(m, 0)` で 0 に補う案とする。メトリクスの到着が遅れると最新の点が 0 で埋まることがあるため、構築時に動作を検証する。
- 合計に使う 2つのメトリクスは、どちらも `LoadBalancer` の Dimension でそろえる。
- メンテナンス状態の更新拒否を 5xx で返す場合、件数に混ざる。HTTP 契約は #73 と連携する。

### 10.6 ヘルスチェック

ALB のターゲット判定と CloudWatch Alarm の評価は別である。

| 層 | 設定案 | 意味 |
|---|---|---|
| ALB | `HealthCheckIntervalSeconds` 60 | 約 1分ごとに確認する。候補値 |
| ALB | `UnhealthyThresholdCount` 3 | 3回連続失敗で異常と判定する |
| ALB | `HealthyThresholdCount` | 正常復帰に必要な連続成功回数。未決 |
| Alarm | `HealthyHostCount` < 1 を 1回 | ALB が異常と判定した時点で通知する |

Alarm 側でも 3回連続にすると、検知がさらに遅れる。そのため Alarm は 1回で判定する案とする。

- Next.js と FastAPI のターゲットグループごとに Alarm を置く案とする。
- ターゲットがすべて異常な場合、ALB は fail open となり通信を流し続ける。
- ターゲットの登録が外れると `HealthyHostCount` は減るが、`UnHealthyHostCount` は増えない。このため `HealthyHostCount` を使う。
- ヘルスチェックのパスと成功条件は BD-005-TBD-003 のまま未決である。API 設計 0.1 と OpenAPI にヘルスチェック用エンドポイントは無い。
- 間隔 1分は追加設計候補であり、NFR-TBD-006 は未決のままである。

### 10.7 API 応答時間

- NFR-PER-005 の対象は、商品、在庫、受注、発注の参照と 1件更新である。
- ALB の `TargetResponseTime` は、ターゲットが応答ヘッダーを送り始めるまでの秒数であり、対象操作を絞れない。補助として参照する。
- 判定には、対象操作の `http_request` ログから Metric Filter で `duration_ms` を取り出す案を使う。
- Metric Filter に既定値 0 を設定しない。0 が混ざると p95 が下がる。
- `request_id` や `route` を Dimension にしない。Dimension の値ごとにカスタムメトリクスが増える。
- 集計間隔 5分は追加設計候補であり、NFR-TBD-018 は未決のままである。
- NFR-OPS-012 は監視を求める要件である。通知まで行うかは未決である。

低トラフィック時の扱い案:

- CloudWatch は p95 について、評価期間のサンプルが 200件未満の場合を低サンプルとして扱える。
- 低サンプル時は評価しない設定（`ignore`）を案とする。
- `SampleCount` を併記し、サンプル不足の期間は参考値とする。
- データが無い期間は notBreaching とする。これは応答時間が良好だったことを意味しない。
- 学習時の利用量では 5分に 200件へ届かない可能性が高い。その場合の代替評価は D7 で決める。

### 10.8 欠損データ

| 設定 | 意味 | 本書での用途案 |
|---|---|---|
| `missing` | 評価範囲がすべて欠損なら INSUFFICIENT_DATA | CPU、メモリ、ディスク |
| `notBreaching` | 欠損を正常扱い | エラー件数、応答時間 |
| `breaching` | 欠損を異常扱い | ヘルス状態、監視処理の生存 |
| `ignore` | 現在の状態を維持 | 採用しない |

`breaching` を使う MON-108 は、計画停止中に通知を抑制する。MON-003B は計画停止中も監視処理を動かし続ける前提で維持する案である。

## 11. Amazon SNS 通知

承認済み意思決定 6 により、次のとおりとする。

- Staging と Production で SNS Topic を分離する。各環境アカウントに Standard Topic を置く案とする。
- 開発者へメールで通知する。
- 構築時にメール購読を確認し、試験通知を送る。
- 24時間の有人対応は保証しない。
- メールアドレスの実値は GitHub に登録しない。
- SNS 通知は運用者向けである。アプリ利用者向けのメール送信機能とは別である。

通知内容の案:

| 項目 | 内容 |
|---|---|
| 環境 | Staging または Production |
| 通知 ID | MON-001 など |
| 事象 | 何が起きたか |
| 重要度 | SEV-1〜SEV-4 |
| 発生時刻 | UTC |
| 対象 | リソースや世代 ID |
| 対応手順 | 第17節の Runbook ID |

Alarm の説明欄に Runbook ID を入れる案とする。通知本文に秘密情報や業務データを含めない。

```mermaid
flowchart TB
  src["CloudWatch Metrics"] --> alarm{"Alarm の評価"}
  alarm -->|"状態遷移"| act{"通知アクションは有効か"}
  act -->|"有効"| sns["環境別 SNS Topic"]
  act -->|"計画停止で抑制"| hold["状態だけ記録"]
  fail["バックアップ失敗イベント"] -->|"試行ごとに直接発行"| sns
  mon["独立バックアップ監視"] --> sns
  src -.-> later
  later["後半の Alarm<br/>MON-101〜109"] -.-> act
  sns --> mail["開発者メール"]
  mail --> rb["Runbook を参照して対応"]
  future["通知の自動振り分け・自動化"] -.-> sns

  classDef mvp fill:#e8f5e9,stroke:#2e7d32
  classDef late fill:#fff8e1,stroke:#f9a825
  classDef fut fill:#eeeeee,stroke:#757575,stroke-dasharray: 5 5
  class src,alarm,act,sns,hold,fail,mon,mail,rb mvp
  class later late
  class future fut
```

CloudWatch Alarm は状態が変わったときにだけアクションを実行する。ALARM 状態が続いても再通知されない。

## 12. バックアップ監視

承認済み意思決定 7 により、バックアップ監視は MVP必須とする。失敗と未実施・取得期限超過を別々に検知する。

### 12.1 監視対象

| 対象 | 失敗の検知 | 未実施の判定 |
|---|---|---|
| `pg_dump` と S3 保存 | 実行処理のエラー | 最終成功世代の取得データ時点 |
| `protected/` への保護更新 | コピー・保存確認のエラー | 保護世代が更新されていない |
| RDS 手動スナップショット | 作成要求のエラー、状態が `available` にならない | 停止前取得の有無 |
| RDS 自動バックアップ | バックアップ無効化や異常状態 | `LatestRestorableTime` の遅れを参考にする |

### 12.2 失敗通知

- 失敗した試行ごとに SNS へ直接発行する案とする。Alarm の状態遷移だけには依存しない。
- 通知には世代 ID、試行回数、失敗した段階を含める。
- RDS のイベント一覧には、通常の RDS for PostgreSQL のスナップショット作成失敗を直接示すイベントが見当たらない。手動スナップショットは、作成を要求した処理が API エラーと状態を確認して通知する案とする。
- 自動バックアップの異常は、独立監視処理が保持期間の設定と `LatestRestorableTime` を確認する案とする。
- 失敗通知の発行自体に失敗した場合は、実行ログに残し、未実施監視で期限超過として検知する。

### 12.3 再試行

- 失敗後は原因を確認して再実行する。
- 成功を確認するまで通常の計画停止へ進まない。NFR-REC-005
- 無制限の自動リトライは採用しない。
- 自動再試行の回数、間隔、運用者への引継条件は未決である。D3 の提案は、自動再試行を最大 2回、間隔 5分とし、その後は運用者へ引き継ぐ案である。

### 12.4 未実施監視の方式候補

未実施監視は監視対象の EC2 だけに依存させない。方式は未決である。

| 候補 | 内容 | 長所 | 短所 |
|---|---|---|---|
| A. EventBridge Scheduler + Lambda | VPC 外の Lambda を定期起動し、状態とバックアップを確認する | EC2 と NAT Gateway に依存しない。計画停止や存在確認を判定できる | 新しいサービスの導入と実装が必要 |
| B. CloudWatch Alarm による成功信号の欠落検知 | 成功時にカスタムメトリクスを送り、欠落で通知する | 構成が単純 | 計画停止や存在確認の扱いが難しい。EC2 からの送信に依存する |
| C. GitHub Actions の定期実行 | 外部から AWS を確認する | AWS 外で動く | 定期実行の遅延があり、AWS への読取権限が必要 |

第一候補は A である。BD-003 0.3 では Lambda は将来候補であり、EventBridge Scheduler は採用一覧に無い。採用は D1 で決める。

### 12.5 判定に使う情報

| 情報 | 内容 | 保持先案 |
|---|---|---|
| 実行予定 | 次回取得の予定時刻と期限 | 稼働状態の記録 |
| 最終成功日時 | 成功した世代の取得データ時点 | S3 `protected/` の取得記録 |
| 成功判定 | 取得成功、ハッシュ確認、保護世代の保存確認 | 取得記録 |
| 存在確認 | S3 のダンプと取得記録、RDS スナップショットの状態 | S3、RDS |
| 計画停止状態 | 稼働中、停止準備中、計画停止 | 稼働状態の記録 |

- 期限の基準は取得データ時点とする。処理終了時刻は使わない。
- 存在確認は取得成功の確認であり、実復元による復旧可能性の確認とは区別する。
- 稼働開始直後は、前回の停止前世代が 24時間より古いことがある。この場合の期限の数え方は未決である。提案は、稼働開始時刻から数える案である。

### 12.6 判定規則案

| 状態 | 判定 |
|---|---|
| 計画停止 | 未実施通知を出さない |
| 稼働中で期限内 | 正常 |
| 稼働中で期限超過、失敗記録なし | 未実施として通知 |
| 稼働中で期限超過、失敗記録あり | 失敗通知に加えて期限超過を通知するかは未決 |
| 状態やバックアップ情報を取得できない | 監視異常として通知 |
| 予定稼働時間を過ぎても稼働中 | 停止忘れの候補として通知する案。採否は未決 |

実行予定と監視間隔は未決である。D2 の提案は、稼働中は 20時間程度で取得して 24時間前に余裕を持たせ、監視を 1時間ごとに行う案である。

### 12.7 監視処理自体の失敗

- Lambda の `Errors` を MON-003A で見る。
- Lambda の `Invocations` が途絶えたことを MON-003B で見る。
- 状態情報が読めない場合は、正常とみなさず通知する。
- Scheduler の再試行回数には上限を設ける。
- 同じ未実施を毎回通知するか、初回だけにするかは未決である。

```mermaid
flowchart TB
  run["バックアップ処理を実行"] --> ok{"成功したか"}
  ok -->|"いいえ"| failN["失敗通知を SNS へ直接発行"]
  failN --> retry{"再試行の上限内か<br/>回数は未決"}
  retry -->|"はい"| wait["原因確認と再試行<br/>方針は D3"]
  wait --> run
  retry -->|"いいえ"| hand["運用者へ引き継ぐ<br/>計画停止へ進まない"]
  ok -->|"はい"| save["S3 protected/ に<br/>世代と取得記録を保存"]

  sched["EventBridge Scheduler<br/>候補"] --> lam["VPC 外の Lambda<br/>候補"]
  lam --> read{"状態を読めるか"}
  read -->|"いいえ"| unk["監視異常を通知"]
  read -->|"はい"| stop{"計画停止中か"}
  stop -->|"はい"| skip["未実施通知を出さない"]
  stop -->|"いいえ"| due{"最終成功世代は期限内か"}
  save -.-> due
  due -->|"はい"| fine["正常"]
  due -->|"いいえ"| miss["未実施・期限超過を通知"]
  lam --> self["監視処理の失敗・停止を検知"]
  auto["バックアップ運用の追加自動化"] -.-> run

  classDef mvp fill:#e8f5e9,stroke:#2e7d32
  classDef fut fill:#eeeeee,stroke:#757575,stroke-dasharray: 5 5
  class run,ok,failN,retry,wait,hand,save,sched,lam,read,unk,stop,skip,due,fine,miss,self mvp
  class auto fut
```

## 13. 計画停止と監視再開

承認済み意思決定 8 により、次の順で行う。初期は手動操作とし、後から自動化する。

### 13.1 記録

| 項目 | 内容 |
|---|---|
| 環境 | Staging または Production |
| 予定稼働時間 | 開始予定と終了予定 |
| 計画停止 | 開始時刻と理由 |
| 記録時刻 | 実際に記録した時刻 |
| 記録者 | AWS 運用者 |
| RDS 停止日時 | 6日以内の確認に使う |

- 予定稼働時間と計画停止は事前に記録する。
- 記録先は EC2 の外とする。候補は SSM Parameter Store の標準パラメータである。標準パラメータは 4 KB までなので、月次の履歴は S3 に残す案とする。D4 で決める。
- 計画停止を事後に登録して予定外停止を隠さない。記録時刻が停止開始より後のものは予定外停止として扱う案とする。
- 予定稼働時間の曜日と時刻は NFR-TBD-002 のまま未決である。

### 13.2 停止手順

1. 予定稼働時間と計画停止を事前に記録する。
2. メンテナンス状態へ移し、新規更新を拒否する。
3. 実行中処理の完了を確認する。
4. バックアップを取得し、成功を確認する。
5. 計画停止対象の通知を抑制する。
6. 稼働状態を計画停止に更新する。
7. EC2 と RDS を停止する。
8. ALB と NAT Gateway を削除し、不要な Elastic IP を解放する。
9. 残存料金の対象を確認する。

### 13.3 再開手順

1. 予定稼働時間を事前に記録する。
2. NAT Gateway、RDS、EC2、ALB を起動または再作成する。
3. 後半の ALB Alarm を導入している場合は、再作成した ALB に合わせて Dimension を更新する。SLO 集計に使う Dimension も更新する。
4. ログ送信、メトリクス、ヘルス状態を確認する。
5. 既存の ALARM 状態を確認する。
6. 稼働状態を稼働中に更新し、通知を再有効化する。
7. ALARM のまま残っているものがあれば対応する。

### 13.4 停止中の扱い

| 対象 | 計画停止中 |
|---|---|
| MON-001、MON-002 | 抑制する。NFR-OPS-010 |
| MON-003A、MON-003B | 維持する案。未決 |
| MON-101〜109 | 導入後に抑制する |
| AWS Budgets | 維持する |
| CloudTrail | 維持する |
| CloudWatch Logs の保持 | 維持する |
| RDS 自動再起動の確認 | 6日以内の確認を維持する |

すべてのアラームを無条件に停止しない。計画停止中のバックアップ未取得は、稼働中の未取得と区別する。

```mermaid
flowchart TB
  pre["予定稼働時間と計画停止を事前記録"] --> maint["メンテナンス状態で新規更新を拒否"]
  maint --> drain["実行中処理の完了を確認"]
  drain --> bak{"バックアップは成功したか"}
  bak -->|"いいえ"| rb2["RB-02 バックアップ失敗対応"]
  bak -->|"はい"| mute["対象通知を抑制"]
  mute --> down["EC2・RDS を停止<br/>ALB・NAT Gateway を削除"]
  down --> keep["Budgets と CloudTrail は維持"]
  keep --> up["次回の予定稼働を記録して起動"]
  up --> chk["ログ・メトリクス・ヘルスを確認"]
  up -.-> dim["後半の ALB Alarm の Dimension を更新"]
  dim -.-> chk
  chk --> exist["既存の ALARM 状態を確認"]
  exist --> on["通知を再有効化"]
  auto["停止・再開の自動化"] -.-> down
  auto -.-> on

  classDef mvp fill:#e8f5e9,stroke:#2e7d32
  classDef late fill:#fff8e1,stroke:#f9a825
  classDef fut fill:#eeeeee,stroke:#757575,stroke-dasharray: 5 5
  class pre,maint,drain,bak,rb2,mute,down,keep,up,chk,exist,on mvp
  class dim late
  class auto fut
```

## 14. SLI・SLO・Error Budget

承認済み意思決定 9 により、次のとおりとする。

| 項目 | 内容 |
|---|---|
| 可用性 SLI | 正常稼働時間 ÷ 予定稼働時間 |
| SLO | 99.5% |
| 測定期間 | 1か月単位 |
| 計画停止 | 母数から除外 |
| 予定外停止 | 障害時間に含める |
| 予定稼働時間 0 | 評価対象なし |
| Error Budget | 予定稼働時間の 0.5% |
| SLA | 一次開発では設定しない |

### 14.1 既存要件との整合

- NFR-AVL-001 の 99.5% と改善目標の位置付けに一致する。
- NFR-AVL-002 と RV-017 の、予定稼働時間を母数にする式、計画停止の除外、予定外停止の算入、1か月単位、0時間の月は評価しない扱いに一致する。
- RV-017 の式は正常稼働時間を「ヘルスチェックが成功していた時間」としている。本書もこれに合わせる。
- NFR-TBD-001 は意思決定済みであり、要件本文への反映は未完了である。

### 14.2 測定方法案

| 項目 | 案 | 状態 |
|---|---|---|
| 成功条件 | Next.js と FastAPI の両ターゲットが正常 | 未決。D6、D9 |
| 測定位置 | ALB の `HealthyHostCount` | 未決。D9 |
| 測定間隔 | 1分 | 未決。NFR-TBD-006 |
| 予定稼働時間の記録先 | SSM Parameter Store と S3 の履歴 | 未決。D4 |
| 欠損 | 未観測時間として別に記録し、正常時間に含めない | 扱いは D9 |

ALB のターゲットヘルスでは、DNS や ALB 自体への到達不能は測れない。DB の状態を含めるかはヘルスチェックの成功条件次第である。外部からの合成監視は費用を確認してから検討する。

### 14.3 集計

- 1分粒度のデータは 15日で 5分粒度に集約されるため、学習終了時などに正常時間、障害時間、未観測時間を集計して残す。
- 月の区切りは UTC を案とする。
- Error Budget の例は、予定稼働時間 20時間で 6分である。
- 未観測時間は無条件に正常としない。報告では正常、障害、未観測を分けて示す。
- SLO 未達だけを理由に MVP を不合格にしない。
- RTO、RPO、SLO は独立した指標として扱う。

## 15. OpenTelemetry・AWS X-Ray（将来拡張）

承認済み意思決定 10 により、MVP 後の監視強化・追加学習として段階導入する。

- OpenTelemetry SDK と自動計測
- Trace ID、Span ID
- W3C Trace Context
- AWS X-Ray
- 必要に応じた Collector と Sampling

従来の X-Ray SDK と Daemon は新規採用しない。公式には 2026-02-25 からメンテナンスモードであり、AWS は OpenTelemetry への移行を推奨している。

MVP では Request ID による追跡を使う。

| 識別子・記録 | 目的 | 区別 |
|---|---|---|
| Request ID | 1回の HTTP 要求の追跡 | 再送ごとに変わる |
| Trace ID / Span ID | 処理の流れの追跡 | 将来拡張 |
| Idempotency Key | 同一操作の再実行防止 | ログに出さない |
| Operation ID | 1業務操作の在庫履歴の関連付け | 再送でも変わらない |
| 監査ログ | 認証・認可操作の記録 | `audit_logs` |
| 在庫変更履歴 | 在庫数量の変化 | `inventory_movements` |

導入時は、トレース属性に秘密情報を含めないこと、費用、EC2 のメモリ使用量を確認する。

## 16. 障害対応と Severity

承認済み意思決定 11 により、SEV-1〜SEV-4 を採用する。各段階の定義は提案である。

| Severity | 定義案 | 例 |
|---|---|---|
| SEV-1 | サービス全体の停止、データ消失・不整合、秘密情報の漏洩 | 全体停止、在庫不整合 |
| SEV-2 | 主要機能の障害、復旧能力の低下 | バックアップ失敗、5xx の増加 |
| SEV-3 | 一部の性能低下や資源の逼迫 | CPU 高負荷 |
| SEV-4 | 軽微な事象や改善事項 | 応答時間の目標超過 |

Severity は影響の大きさである。Priority は対応の優先順位であり、GitHub Projects の Priority で管理する。両者は別に決める。

### 16.1 対応の流れ

1. 検知
2. 認知
3. 一次切り分け
4. 影響軽減
5. 復旧
6. 正常性・データ整合性確認
7. Postmortem

### 16.2 測定指標

| 指標 | 計算 |
|---|---|
| MTTD | 検知時刻 − 障害発生時刻 の平均 |
| MTTA | 認知時刻 − 検知時刻 の平均 |
| MTTR | サービス復旧時刻 − 障害発生時刻 の平均 |

発生時刻が不明な場合は推定値であることを記録する。訓練と実障害は分けて集計する。24時間対応や RTO 達成は保証しない。有人対応がない時間帯は NFR-TBD-005 のまま未決である。

## 17. Runbook・Postmortem

承認済み意思決定 12 により、Markdown と Mermaid を使う。以下は設計段階の手順案である。操作コマンドは構築後に検証してから確定する。

```mermaid
flowchart TB
  detect["通知または利用者の報告"] --> ack["認知して記録"]
  ack --> sev["Severity を判定"]
  sev --> kind{"事象の種類"}
  kind -->|"API 障害"| r1["RB-01 API 一次切り分け"]
  kind -->|"バックアップ失敗"| r2["RB-02 バックアップ失敗対応"]
  kind -->|"デプロイ失敗"| r3["RB-03 デプロイ失敗時の復旧"]
  kind -->|"監視・通知の障害"| r4["RB-04 監視・通知の障害"]
  kind -->|"データ不整合"| r5["RB-05 データ不整合対応"]
  r1 --> mit["影響軽減と復旧"]
  r2 --> mit
  r3 --> mit
  r4 --> mit
  r5 --> mit
  mit --> ver["正常性とデータ整合性を確認"]
  ver --> pm["Blameless Postmortem"]
  pm --> iss["GitHub Issues / Projects で改善管理"]
  later["後半の Alarm からの検知"] -.-> detect
  trace["Trace による調査"] -.-> r1

  classDef mvp fill:#e8f5e9,stroke:#2e7d32
  classDef late fill:#fff8e1,stroke:#f9a825
  classDef fut fill:#eeeeee,stroke:#757575,stroke-dasharray: 5 5
  class detect,ack,sev,kind,r1,r2,r3,r4,r5,mit,ver,pm,iss mvp
  class later late
  class trace fut
```

### RB-01 API 障害時の一次切り分け

1. 対象環境と発生時刻を確認する。
2. ALB 自身の 5xx か、ターゲットの 5xx かを分ける。
3. ターゲットヘルスと EC2 の Status Check を確認する。
4. `request_id` でアプリログを検索する。
5. RDS の状態と接続数を確認する。
6. 直前のデプロイがあれば RB-03 を確認する。
7. ネットワークが疑わしい場合はネットワーク設計 0.2 第14節の順で確認する。

### RB-02 バックアップ失敗時の対応

1. 失敗した段階と世代 ID を確認する。
2. 従来の保護世代が残っていることを確認する。
3. 空き容量、権限、接続、S3 への経路を確認する。
4. 原因を直して再実行する。
5. 成功と保護世代の更新を確認する。
6. 成功するまで計画停止へ進まない。

### RB-03 デプロイ失敗時の復旧

1. 対象環境への配布を止める。
2. 現行と直前の正常なイメージ Digest の組み合わせを確認する。
3. スキーマ変更を含むかを確認する。
4. アプリは直前の正常な組み合わせへ戻す。
5. DB の復旧が必要なら BD-018 に従う。
6. 正常性とデータ整合性を確認する。

### RB-04 監視・通知自体の障害

1. SNS の購読状態と試験通知を確認する。
2. NAT Gateway とログ送信経路を確認する。
3. CloudWatch Agent と Docker のログ送信を確認する。
4. バックアップ監視処理の実行状況を確認する。
5. Alarm の Dimension が現在のリソースと一致するか確認する。
6. 復旧まで手動で状態を確認する。

### RB-05 データ不整合時の対応

1. メンテナンス状態へ移し、新規更新を止める。
2. 影響範囲と発生時刻を確認する。
3. 在庫数量、履歴、受発注状態を照合する。
4. 結果不明の操作を自動再送しない。
5. 復元が必要なら BD-018 に従う。
6. 整合性確認と運用者承認の後に再開する。

### Postmortem

Blameless Postmortem を基本とする。記録項目案は、概要、影響、時系列、原因、検知と対応の評価、うまくいった点、改善点、改善 Issue である。BD-018 第17節の障害記録項目と合わせる。改善項目は GitHub Issues と Projects で管理する。

## 18. 監視テスト・CI/CD

承認済み意思決定 13 により、次のテストを設計する。すべて未実施である。

| ID | テスト | 実行場所 | 期待結果 | 関連要件 | 時期 |
|---|---|---|---|---|---|
| ML-T01 | JSON ログ形式検証 | CI | 必須項目と型が定義どおり | NFR-OPS-002 | MVP |
| ML-T02 | 秘密情報の非出力 | CI | 架空の秘密値がログに出ない | NFR-SEC-007、BD-014 | MVP |
| ML-T03 | Request ID による追跡 | CI | 応答ヘッダー、エラー応答、ログの値が一致する | NFR-OPS-002 | MVP |
| ML-T04 | Metric Filter の動作 | Staging | 対象ログだけがメトリクスになる | NFR-OPS-012 | 後半 |
| ML-T05 | SNS 単体通知 | Staging | 購読確認後に試験メールが届く | NFR-OPS-007、011 | MVP |
| ML-T06 | Alarm から SNS への連携 | Staging | `SetAlarmState` で状態を変えると通知される | NFR-OPS-007、011、003〜006、012 | MVP は MON-003A/B を採用した場合。後半は MON-101〜109 |
| ML-T07 | 閾値、評価期間、欠損値の判定 | Staging | 境界値と欠損時の状態が設定どおり | NFR-OPS-003〜006、012 | 後半 |
| ML-T08 | バックアップ失敗通知 | Staging | 失敗のたびに通知され、停止へ進まない | NFR-OPS-007、NFR-REC-005 | MVP |
| ML-T09 | バックアップ未取得通知 | CI と Staging | 期限超過で未実施通知。状態不明と監視停止も検知 | NFR-OPS-011 | MVP |
| ML-T10 | 計画停止時の通知抑制 | Staging | 対象通知が出ず、Budgets と CloudTrail は維持 | NFR-OPS-010 | MVP |
| ML-T11 | 起動後の監視再開 | Staging | ログとメトリクスが再開し、通知が有効になる | NFR-OPS-001、002、010 | MVP |
| ML-T12 | コンテナ停止等の障害シナリオ | ローカル・Staging | 異常を検知し、Runbook で復旧できる | NFR-AVL-005、NFR-OPS-006 | MVP は手順確認、後半は通知確認 |
| ML-T13 | ログ保存期間と分離 | Staging | ロググループごとの保持期間と環境分離が設定どおり | NFR-OPS-002、NFR-CICD-007 | MVP |
| ML-T14 | SLO 集計 | CI | 計画停止の除外、予定外停止の算入、0時間、欠損の扱いが正しい | NFR-AVL-001、002 | MVP |

### 18.1 通知テストの区別

| 種類 | 確認すること | 確認できないこと |
|---|---|---|
| SNS 単体通知 | Topic からメールが届く | Alarm の連携と評価 |
| Alarm 連携 | 状態遷移で通知される | 閾値評価の正しさ |
| 閾値評価 | 実際のデータで期待どおり遷移する | — |

`SetAlarmState` による状態変更は、次の評価までしか続かない。

### 18.2 CI と Staging

- CI は AWS に依存させず、AWS 停止中も実行できるようにする。NFR-CICD-001
- Lint、型チェック、自動テストの必須品質ゲートを維持する。NFR-CICD-006
- 後半の監視項目を MVP リリースの必須条件にしない。
- 実際の障害注入はローカルと Staging を基本とする。
- AWS FIS は将来拡張とする。
- ジョブ分割は BD-020、正式な RTM は BD-021 で決める。

```mermaid
flowchart LR
  pr["Pull Request"] --> ci["CI<br/>Lint・型チェック・自動テスト<br/>ML-T01〜T03、T09、T14"]
  ci -->|"失敗"| block["マージしない"]
  ci -->|"成功"| stg{"Staging は起動中か"}
  stg -->|"いいえ"| hold["デプロイを保留"]
  stg -->|"はい"| dep["Staging へデプロイ"]
  dep --> mvpT["MVP の監視テスト<br/>ML-T05、T06、T08〜T13"]
  mvpT -->|"失敗"| stop["Production へ進めない"]
  mvpT -->|"成功"| man["開発者の手動判断"]
  man --> prod["Production へデプロイ"]
  lateT["後半の監視テスト<br/>ML-T04、T06、T07、T12"] -.-> dep
  fis["AWS FIS"] -.-> lateT

  classDef mvp fill:#e8f5e9,stroke:#2e7d32
  classDef late fill:#fff8e1,stroke:#f9a825
  classDef fut fill:#eeeeee,stroke:#757575,stroke-dasharray: 5 5
  class pr,ci,block,stg,hold,dep,mvpT,stop,man,prod mvp
  class lateT late
  class fis fut
```

監視テストを毎回のデプロイで行うか、初回構築時と変更時に行うかは BD-020 で決める。

## 19. IAM・通信経路

以下は提案である。IAM 設計 0.3 の本文は更新しない。

| 主体 | 必要な操作案 | 制限 |
|---|---|---|
| EC2 Role（`awslogs`） | `logs:CreateLogStream`、`logs:PutLogEvents` | 自環境の対象ロググループ |
| EC2 Role（Agent、MVP） | 上記に加え、必要なら `logs:DescribeLogStreams` | 自環境の os と backup のロググループ |
| EC2 Role（Agent、後半） | `cloudwatch:PutMetricData` | `cloudwatch:namespace` 条件で `CWAgent` に限定 |
| EC2 Role（失敗通知） | `sns:Publish` | 自環境の Topic のみ |
| 保護更新・スナップショット作成の主体（失敗通知） | `sns:Publish` | 自環境の Topic のみ |
| 監視 Lambda（候補） | 稼働状態の読取、S3 取得記録の読取と一覧、RDS の参照、`sns:Publish`、自身のログ出力 | 読取専用。バックアップの変更・削除は不可 |
| Scheduler（候補） | `lambda:InvokeFunction` | 対象 Lambda のみ |
| 運用者 | 稼働状態の記録、Alarm アクションの有効・無効、Alarm の更新 | 担当する Permission Set は未決 |

- `CloudWatchAgentServerPolicy` は `logs:CreateLogGroup`、`logs:PutRetentionPolicy`、X-Ray 権限などを含み、Resource が `*` である。初期は必要な操作だけの限定ポリシーにする案とする。
- Agent が限定ポリシーで動作するかは構築時に検証する。
- ロググループの作成と保持期間の設定は構築担当が行う。
- SNS Topic のポリシーで、CloudWatch Alarm からの発行を許可する。
- SNS の暗号化方式は未決である。

通信経路:

| 通信 | 経路 |
|---|---|
| EC2 → CloudWatch Logs、CloudWatch Metrics、SNS | NAT Gateway 経由の HTTPS 443 |
| EC2 → S3 | S3 Gateway Endpoint |
| 監視 Lambda → AWS API | VPC 外から AWS の公開エンドポイント |
| ALB → EC2 | 3000 と 8000。ヘルスチェックを含む |

## 20. コスト管理

承認済み意思決定 14 により、既存 FinOps 方針を継承する。

- 税込月額 5,000円以内、予備費 500円、通常計画上限 4,500円
- 予算通知 50%、80%、100%
- 学習開始時と終了時の費用確認
- 2週間ごとの予算見直し
- Project、Environment、Owner タグ
- 監視追加前の費用見積もり

### 20.1 費用要素

東京リージョンの単価である。CloudWatch はコスト設計 0.1、その他は 2026-12-29 に確認した価格表による。

| 要素 | 単価 | 備考 |
|---|---|---|
| CloudWatch Logs 取り込み | 0.76 USD/GB | Standard |
| CloudWatch Logs 保存 | 0.033 USD/GB-月 | 停止中も残る |
| 標準 Alarm | 0.10 USD/アラームメトリクス-月 | Metric Math は使用メトリクス数分 |
| カスタムメトリクス | 0.30 USD/メトリクス-月 | Agent、Metric Filter |
| SNS API | 100万件まで無料、以後 100万件 0.50 USD | |
| SNS メール | 1,000件まで無料、以後 10万件 2.00 USD | |
| Lambda | 100万リクエスト 0.20 USD、0.0000166667 USD/GB-秒 | 無料枠あり |
| EventBridge Scheduler | 1,400万回まで無料、以後 100万回 1.25 USD | |
| Parameter Store 標準 | 追加料金なし | |
| NAT Gateway データ処理 | 0.062 USD/GB | ログ送信分 |

CloudWatch にはログ 5GB、カスタムメトリクス 10個、標準 Alarm 10個などの無料枠がある。コスト設計 0.1 に合わせ、無料枠には依存しない。

### 20.2 試算

為替は 150円/USD の仮定である。

| 区分 | 仮定 | 税別の目安 |
|---|---|---|
| 既存見積の CloudWatch | 1環境、ログ 1GB、Alarm 3個 | 約 164円 |
| バックアップ監視の実行 | 2環境、1時間ごと、128MB、2秒 | 無料枠を除いても 1円未満 |
| MON-003A/B | 2環境、各 2 Alarm | 約 60円 |
| 後半の追加 | 1環境、Alarm 10個、カスタムメトリクス 5個 | 約 375円 |
| 後半の追加（2環境） | 上記の 2倍 | 約 750円 |

第10節の後半 Alarm は、MON-107 の Metric Math と MON-108 の 2ターゲットグループを数えると 1環境あたり 11メトリクスになる。この場合は 1環境あたり約 15円増える。

環境設計 0.1 の両環境月 20時間の試算は税込約 3,514円である。後半の追加を足すと通常計画上限 4,500円に近づく。未計上費用があるため、予算内とは断定しない。

### 20.3 停止中に残る費用

- CloudWatch Logs の保存
- 残した Alarm
- バックアップ監視処理の定期実行
- 稼働状態と SLO 集計の保存

### 20.4 予算を超える場合の見直し案

- OS ログの収集対象と優先度を絞る
- ヘルスチェック要求のログを減らす
- カスタムメトリクスと Dimension を減らす
- 後半の Alarm を優先度順に導入する
- 30日への延長を見送る

MVP必須のログ保存とバックアップ通知は削らない。

## 21. 既存設計との差分・変更管理・引継ぎ

### 21.1 既存設計との差分

| 対象 | 差分 | 扱い |
|---|---|---|
| スコープ 0.4 NFR-OPS-010 | 「MVPで有効なヘルスチェック通知」とあるが、NFR-OPS-006 は後半。NFR 本文と RV-055 は MVP の対象を NFR-OPS-007 と 011 とする | NFR 本文に従う。表現の修正は変更管理 |
| NFR-SEC-010 と BD-014 | 在庫履歴以外の監査は後半だが、BD-014 は監査を設計済み | D10 |
| BD-003 0.3 | SNS が採用一覧に無い。Lambda は将来候補 | SNS は変更管理。Lambda は D1 |
| BD-005、BD-008 | ALB は学習終了時に削除される | 起動時に Alarm の Dimension を更新 |
| BD-012 | ヘルスチェック用エンドポイントが無い | D6 と変更管理 |
| BD-007 | Docker ログのローテーション前提 | `awslogs` のキャッシュ設定で対応する案 |
| BD-007 | Agent によるメモリ・ディスク監視を初期から想定 | 段階導入に合わせる |
| BD-006 | ログ権限が `CreateLogStream` と `PutLogEvents` のみ | 第19節の追加権限を変更管理 |
| BD-008 | 予備費とタグが未決表記 | 予備費は #73、タグは BD-CHANGE-008 |
| BD-018、ADR-006 | BD-CHANGE-007 が未起票の記載 | #73 で参照更新 |
| メンテナンス時の HTTP 契約 | 5xx なら監視件数に混ざる | #73 と連携 |

### 21.2 変更管理 Issue 候補

起票は行わない。起票時に最新の Issue 一覧で番号の重複を確認する。

| 項目 | 候補 |
|---|---|
| 件名 | BD-CHANGE-008：監視・ログ設計に伴う関連設計書の更新 |
| 目的 | BD-019 の決定事項を関連する要件・設計書へ反映する |
| 期限 | BD-022 まで |
| 関連 Issue | #36、#54、#66、#73 |

| 対象ファイル | 更新内容の候補 |
|---|---|
| `non-functional-requirements.md` | NFR-TBD-001、005、009 の状態。ログ 14日と 30日の関係 |
| `scope.md` | NFR-OPS-010 の表現 |
| `aws-service-selection.md` | SNS と、採用する場合の独立監視サービス |
| `system-architecture.md` | 通知と独立監視の構成 |
| `iam-security-design.md` | 監視用権限、運用者の Alarm 操作 |
| `network-design.md` | ヘルスチェック設定 |
| `compute-storage-design.md` | Agent の段階導入、ログ出力、監視項目 |
| `aws-cost-design.md` | 監視費用、タグ |
| `environment-design.md` | サービス別ロググループ、SNS Topic |
| `api-design.md`、`openapi.yaml` | ヘルスチェック、ログ項目 |
| `backup-recovery-design.md` | 通知と監視状態への参照 |

既存 Issue との分担:

| Issue | 分担 |
|---|---|
| #54 BD-CHANGE-001 | CloudWatch Agent の通信経路と権限の確認は #54 と調整する |
| #66 BD-CHANGE-004 | 認証監査テーブルとセッションは #66 |
| #71 BD-CHANGE-006 | 重複なし |
| #73 BD-CHANGE-007 | 予算・予備費、メンテナンス契約、バックアップ関連は #73 |

### 21.3 ADR 候補

ADR-007 として、バックアップ監視を EC2 から独立させる方式を候補にする。D1 が未決のため、今回は作成しない。既存 ADR は参照にとどめる。

### 21.4 引継ぎ

| 引継ぎ先 | 内容 |
|---|---|
| BD-020 / #37 | 監視テストの CI 組込み、デプロイ失敗時の復旧、Alarm の Dimension 更新 |
| BD-021 / #38 | ML-T01〜T14 と正式 RTM |
| BD-022 / #39 | 要件との突合、未決の担当と時期 |
| BD-023 / #40 | 監視を含む費用上限 |
| BD-024 / #41 | 起動・停止時の監視確認 |
| BD-025 / #42 | バックアップ失敗・未実施通知の確認 |
| 運用設計 | NFR-TBD-002、005、006、018、Runbook の具体化 |

## 22. 未決事項・完了条件

### 22.1 既存 TBD

担当はプロジェクト責任者である。

| ID | 内容 | 判定 | 理由 | 決定予定 |
|---|---|---|---|---|
| NFR-TBD-001 | 稼働率の母数 | 解消可能 | 意思決定 9 で予定稼働時間に決定。本文反映は未完了 | BD-022 まで |
| NFR-TBD-002 | 予定稼働時間の曜日と時刻 | 未決 | 今回の決定に含まれない | 運用開始前 |
| NFR-TBD-005 | 通知先、有人対応がない時間、再実行回数 | 部分解消 | 通知先は開発者メールに決定。残りは未決 | 運用設計 |
| NFR-TBD-006 | ヘルスチェックの間隔 | 未決 | 1分は候補 | 運用設計 |
| NFR-TBD-009 | 監査ログの範囲と保存期間 | 部分解消 | 認証・認可監査 90日は決定。他の範囲と導入時期は未決 | BD-022 まで |
| NFR-TBD-018 | API 応答時間の監視間隔 | 未決 | 5分は候補 | 運用設計 |
| BD-005-TBD-002 | VPC Flow Logs と Reachability Analyzer | 未決 | 今回の決定に含まれない | 構築前 |
| BD-005-TBD-003 | ALB ヘルスチェックのパス、間隔、成功条件 | 未決 | D6 | 構築前 |
| BD-006-TBD-007 | Session Manager のログ保存と KMS | 未決 | 今回の決定に含まれない | 構築前 |
| BD-006-TBD-008 | CloudTrail 証跡の保存先 | 未決 | D11 | 構築前 |
| BD-006-TBD-012 | ロググループ名 | 未決 | 名称案のみ | 構築前 |
| BD-007-TBD-007 | S3 バケット名と監査ログ用 S3 のバージョニング | 未決 | 保存対象が未決 | 構築前 |
| BD-008-TBD-005 | コスト管理用タグ | 部分解消 | タグの種類は決定。値と適用方法は未決 | 構築前 |
| BD-012-TBD-006 | 冪等性の残詳細（期限削除など） | 未決 | 今回の決定に含まれない | 詳細設計前 |
| BD-013-TBD-009 | 監査ログの置き場 | 解消可能 | BD-014 と意思決定 4 で PostgreSQL | BD-022 まで |
| BD-014-TBD-002 | 失効セッションの保持日数 | 未決 | 今回の決定に含まれない | 公開前 |
| BD-004-TBD-003 | Next.js サーバー側から FastAPI への経路 | 未決 | Request ID の連携に影響 | 実装前 |

### 22.2 追加意思決定事項

| ID | 内容 | 提案 | 決定予定 |
|---|---|---|---|
| D1 | バックアップ未実施の独立監視方式 | EventBridge Scheduler + VPC 外 Lambda | BD-019 レビュー |
| D2 | バックアップの実行予定と監視間隔 | 20時間程度で取得、1時間ごとに監視 | BD-019 レビュー |
| D3 | バックアップ再試行 | 最大 2回、5分間隔、その後は運用者 | BD-019 レビュー |
| D4 | 予定稼働・計画停止の記録先 | SSM Parameter Store と S3 の履歴 | BD-019 レビュー |
| D5 | EC2 CPU の評価 | 5分平均を近似として許容 | 後半の導入前 |
| D6 | ヘルスチェックの間隔・パス・成功条件 | 間隔 1分。パスと DB 確認は API 契約と合わせる | 構築前 |
| D7 | API 応答時間とディスクの評価 | 5分集計、5分平均 | 後半の導入前 |
| D8 | 5xx の判定 | 2種類を区別して保持し、合計で判定 | 後半の導入前 |
| D9 | SLO の測定位置と欠損 | ALB ターゲットヘルス。欠損は未観測 | BD-019 レビュー |
| D10 | 認証・認可監査の導入時期 | MVP か後半かを判断 | BD-022 まで |
| D11 | CloudTrail の保存先 | 初期はイベント履歴 | 構築前 |
| D12 | 有人対応がない時間帯 | 学習時間外を対応保証外とする | 運用開始前 |

その他の未決:

以下の担当はプロジェクト責任者とし、構築前または該当機能の導入前に決める。

- Alarm の評価条件と重要度の正式値
- RDS メモリの換算方法、NFR-OPS-012 の通知要否
- 監視 Lambda を採用する場合の Lambda ロググループ名
- CPU クレジットと DB 接続数の閾値
- 503 `OPERATION_IN_PROGRESS` の 5xx 集計上の扱い
- ログ送信モード、SNS の暗号化
- 稼働開始直後のバックアップ期限の数え方
- 未実施通知の繰り返し方
- ログ 30日への延長時期

### 22.3 要件トレーサビリティ

| 要件 ID | 適用 | 設計箇所 | テスト |
|---|---|---|---|
| NFR-OPS-001 | MVP必須 | 第13節 | ML-T11 |
| NFR-OPS-002 | MVP必須。30日は改善目標 | 第8節、第9節 | ML-T01、T03、T13 |
| NFR-OPS-003 | 一次開発後半 | 第10節 MON-101〜104 | ML-T07 |
| NFR-OPS-004 | 一次開発後半 | 第10節 MON-105、106 | ML-T07 |
| NFR-OPS-005 | 一次開発後半 | 第10節 MON-107 | ML-T07、T12 |
| NFR-OPS-006 | 一次開発後半 | 第10節 MON-108 | ML-T07、T12 |
| NFR-OPS-007 | MVP必須 | 第12節 MON-001 | ML-T05、T08 |
| NFR-OPS-008 | MVP必須 | 第20節 | 費用確認 |
| NFR-OPS-009 | MVP必須 | 第3節 | 文書確認 |
| NFR-OPS-010 | MVP必須 | 第13節 | ML-T10 |
| NFR-OPS-011 | MVP必須 | 第12節 MON-002 | ML-T09 |
| NFR-OPS-012 | 一次開発後半 | 第10節 MON-109 | ML-T04、T07 |
| NFR-AVL-001、002 | 改善目標 | 第14節 | ML-T14 |
| NFR-AVL-004 | MVP必須 | 第11節、第16節 | 文書確認 |
| NFR-AVL-005 | 手順は MVP必須 | 第16節、第17節 | ML-T12 |
| NFR-PER-005 | 改善目標 | 第10.7節 | ML-T04 |
| NFR-REC-001、003、005 | MVP必須 | 第12節、第13節 | ML-T08、T09 |
| NFR-REC-007 | MVP必須 | RB-03 | BD-020 |
| NFR-SEC-005 | MVP必須 | 第19節 | 構築時確認 |
| NFR-SEC-007 | MVP必須 | 第8.4節 | ML-T02 |
| NFR-SEC-010 | 在庫履歴は MVP。他は後半 | 第9.3節 | BD-014 のテスト |
| NFR-CICD-001、006 | MVP必須 | 第18節 | BD-020 |
| NFR-CICD-007 | MVP必須 | 第9.2節 | ML-T13 |
| NFR-CST-001〜003 | MVP必須 | 第20節 | 費用確認 |

### 22.4 残存リスク

既存リスク ID を維持し、新しい ID は付けない。

| 関連 | 内容 |
|---|---|
| R-002 | 監視費用と停止中の残存費用 |
| R-004 | 後半の監視を MVP に入れることによる範囲拡大 |
| R-006 | ログへの秘密情報出力、監視権限の過剰付与 |
| R-011 | 単一サーバー障害と有人対応の不在 |
| R-012 | 監視処理の停止によるバックアップ未実施の見逃し |
| R-014 | 関連文書への反映遅れ |

### 22.5 完了条件

| 完了条件 | 本書での対応 |
|---|---|
| スコープ第9節の MVP必須と後半が一致する | 第4節、第22.3節 |
| 15項目の意思決定を反映 | 第3.2節 |
| 監視項目と Alarm 設定を確認できる | 第6節、第10節 |
| バックアップ失敗と未取得を区別 | 第12節 |
| 計画停止と予定外停止を区別 | 第13節、第14節 |
| 未決事項と変更管理対象を明示 | 第21節、第22節 |

本書は Draft である。監視テストと AWS 上の検証は未実施である。

## 23. 公式参考資料

| 資料 | 参照先 |
|---|---|
| EC2 の監視 | https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/manage-detailed-monitoring.html |
| EC2 メトリクス | https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/viewing_metrics_with_cloudwatch.html |
| RDS メトリクス | https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-metrics.html |
| RDS の監視 | https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/monitoring-cloudwatch.html |
| RDS イベント | https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_Events.Messages.html |
| ALB メトリクス | https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-cloudwatch-metrics.html |
| ALB ヘルスチェック | https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html |
| EBS メトリクス | https://docs.aws.amazon.com/ebs/latest/userguide/using_cloudwatch_ebs.html |
| CloudWatch の概念 | https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/cloudwatch_concepts.html |
| CloudWatch Alarm | https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/AlarmThatSendsEmail.html |
| 欠損データ | https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarms-and-missing-data.html |
| Metric Math | https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/using-metric-math.html |
| Namespace による権限制限 | https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/iam-cw-condition-keys-namespace.html |
| パーセンタイルと低サンプル | https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/percentiles-with-low-samples.html |
| CloudWatch Agent 設定 | https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch-Agent-Configuration-File-Details.html |
| CloudWatch Agent メトリクス | https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/metrics-collected-by-CloudWatch-agent.html |
| CloudWatchAgentServerPolicy | https://docs.aws.amazon.com/aws-managed-policy/latest/reference/CloudWatchAgentServerPolicy.html |
| ロググループ | https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/Working-with-log-groups-and-streams.html |
| Metric Filter | https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/MonitoringLogData.html |
| Docker awslogs | https://docs.docker.com/engine/logging/drivers/awslogs/ |
| Docker dual logging | https://docs.docker.com/engine/logging/dual-logging/ |
| Docker ログ設定 | https://docs.docker.com/engine/logging/configure/ |
| Lambda メトリクス | https://docs.aws.amazon.com/lambda/latest/dg/monitoring-metrics-types.html |
| Parameter Store | https://docs.aws.amazon.com/systems-manager/latest/userguide/parameter-store-advanced-parameters.html |
| X-Ray SDK のサポート | https://docs.aws.amazon.com/xray/latest/devguide/xray-sdk-daemon-timeline.html |
| CloudWatch 料金 | https://aws.amazon.com/cloudwatch/pricing/ |
| SNS 料金 | https://aws.amazon.com/sns/pricing/ |
| Lambda 料金 | https://aws.amazon.com/lambda/pricing/ |
| EventBridge 料金 | https://aws.amazon.com/eventbridge/pricing/ |

確認日は 2026-12-29 である。構築前に再確認する。
