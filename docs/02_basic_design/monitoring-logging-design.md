# 監視・ログ基本設計書

- 文書ID: BD-DOC-019
- 文書名: 監視・ログ基本設計書
- Version: 1.7
- Status: Approved（既承認維持、2026-12-30 STEP 9 関連改訂：ADR/TBD/参照の整合のみ。実試験・基本設計全体承認は別） ※2026-12-31 BD-023 最終意思決定A：本差分正式承認済み（構築実行は別）。
- タスクID: BD-019 / WBS 2.19 / [Issue #36](https://github.com/YuyaK0409/Inventory-Management--System/issues/36)
- 作成日: 2026-12-29
- 基準: [計画書](../00_project/project-plan.md) 1.3、[WBS](../00_project/wbs.md) 0.9、[リスク登録簿](../00_project/risk-register.md) 0.7、[スコープ](../01_requirements/scope.md) 0.5、[非機能要件](../01_requirements/non-functional-requirements.md) 1.0、[要件レビュー](../01_requirements/requirements-review.md) 0.4、[AWSサービス選定](aws-service-selection.md) 0.6、[システム構成](system-architecture.md) 0.6、[DB設計](database-design.md) 1.2、[認証・認可](authentication-authorization-design.md) 1.4、[納品完了・超過入庫](delivery-receipt-design.md) 1.1（以上、承認済みまたは Approved）
- 当初参照 Draft（履歴、現行承認状態は最新版一覧）: [ネットワーク](network-design.md) 0.2、[IAM・SG](iam-security-design.md) 0.3、[計算・ストレージ](compute-storage-design.md) 0.3、[コスト](aws-cost-design.md) 0.1、[環境](environment-design.md) 0.1、[在庫](inventory-design.md) 0.2、[API](api-design.md) 0.1、[OpenAPI](openapi.yaml)、[認証方式比較](authentication-comparison.md) 0.3、[バックアップ・復旧](backup-recovery-design.md) 0.2
- ADR: [ADR-001](../adr/ADR-001-inventory-movement-history.md)、[ADR-002](../adr/ADR-002-api-idempotency.md)、[ADR-003](../adr/ADR-003-openapi-contract.md)、[ADR-004](../adr/ADR-004-postgresql-session-authentication.md)、[ADR-006](../adr/ADR-006-backup-and-restore.md) は Accepted。[ADR-005](../adr/ADR-005-over-receipt-rejection.md)、[ADR-007](../adr/ADR-007-independent-backup-monitoring.md) は Accepted
- 変更管理: 関連文書の本文更新は未実施。BD-CHANGE-008（[#75](https://github.com/YuyaK0409/Inventory-Management--System/issues/75)）で管理する。第21節。既存の OPEN は [#54](https://github.com/YuyaK0409/Inventory-Management--System/issues/54)、[#66](https://github.com/YuyaK0409/Inventory-Management--System/issues/66)、[#71](https://github.com/YuyaK0409/Inventory-Management--System/issues/71)、[#73](https://github.com/YuyaK0409/Inventory-Management--System/issues/73)

本書は BD-019 の監視・ログ基本設計である。WBS と Issue #36 の完了条件は、スコープ第9節の MVP必須と一次開発後半の区分が一致することである。アプリケーション実装、監視スクリプト、IaC、AWS リソースの作成・起動・変更は対象外である。

文中の区分は次のとおりとする。

- 承認済み意思決定: 責任者が BD-019 の最終意思決定 15 項目、または追加意思決定 D1〜D14 として示した事項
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
| 0.2 | 2026-12-29 | 初回レビューを反映した。M-001 バックアップ未実施と RPO 超過の分離、M-002 計画停止状態と実リソース状態の突合、M-003 監視処理自体の正常性確認。m-001 SLO の測定範囲、m-002 欠損データと継続判定、m-003 認証・認可監査ログ。追加意思決定 D1〜D14 の反映。ADR-007 の追加。BD-CHANGE-008 の変更管理対象の整理。監視テスト ML-T15〜T25 の追加 |
| 1.0 | 2026-12-29 | 最終レビュー完了（Critical 0件、Major 0件、Minor 2件、D1〜D14 反映確認済み）。m-004 バックアップ監視フロー図の修正、m-005 MON-004 の RPO 判定の明確化。ADR-007 を Accepted に更新。BD-CHANGE-008（#75）へのリンクを追加。責任者承認により Approved |
| 1.5 | 2026-12-30 | BD-022 STEP 8-G：G-06〜09、猶予・5xx分類・SLO保存。責任者Aにより個別承認 |

## 2. 目的・対象範囲

| 項目 | 内容 |
|---|---|
| 目的 | MVP で有効にする通知と、一次開発後半へ送る通知を分け、ログ、監視、障害対応の方針を残す |
| 対象範囲 | Staging と Production のメトリクス、ログ、通知、バックアップ監視、計画停止、SLO、障害対応、監視テスト。Development はログ方針のみ |
| 対象外 | AWS 操作、実装、IaC、要件本文の更新、既存 TBD の独断解消 |
| 後続 | BD-020 CI/CD、BD-021 テスト方針・品質設計、BD-022 基本設計レビュー・承認、BD-023〜BD-025 AWS 先行検証 |
| 承認 | 2026-12-29 にプロジェクト責任者が承認した。残存 TBD は後続工程へ引き継ぐ |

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

### 3.3 承認済み追加意思決定

2026-12-29 に責任者が承認した追加意思決定である。実装と検証は未実施である。

| ID | 承認済み事項 | 本書での反映 | 残る事項 |
|---|---|---|---|
| D1 | EventBridge Scheduler と VPC 外 Lambda による、EC2 から独立したバックアップ監視 | 第12節、ADR-007 | サービス選定書への反映は BD-CHANGE-008 |
| D2 | 稼働中は 20時間ごとに取得を予定し、独立監視は 1時間ごと。取得予定の超過と RPO 24時間の超過を分ける | 第12.3節 | 実行主体、猶予時間 |
| D3 | 初回失敗後に 5分間隔で最大 2回自動再試行し、合計 3回。その後は運用者が対応。試行ごとに通知し、成功まで計画停止へ進まない | 第12.2節 | 保護更新の再試行方法 |
| D4 | 計画停止情報は SSM Parameter Store、稼働履歴は S3。記録と実リソース状態を突合する | 第13節 | 履歴の保存先と保存期間 |
| D5 | EC2 CPU は Basic Monitoring の 5分平均を近似値とする | 第10.3節 | NFR-OPS-003 との差は BD-CHANGE-008 |
| D6 | ALB ヘルスチェックは 1分間隔、3回連続失敗を基本とする。ALB の判定と Alarm の評価を区別する | 第10.6節 | BD-022 STEP 7-B A で決定済み。実設定・試験は構築後 |
| D7 | API 応答時間とディスク監視は 5分集計を基本とする | 第10.4節、第10.7節 | 低サンプル時の評価は後半の導入前 |
| D8 | 2種類の 5xx を個別に取得し、合計件数で判定する。Metric Math の欠損処理は検証対象 | 第10.5節 | 欠損処理の検証 |
| D9 | 初期 SLO は ALB ターゲットヘルスによる近似評価。欠損は正常扱いしない。将来は外形監視 | 第14節 | 外形監視の方式 |
| D10 | BD-014 の認証・認可監査ログを MVP に含める。その他の監査範囲は拡大しない | 第9.3節 | 要件本文への反映は BD-CHANGE-008 |
| D11 | CloudTrail は初期段階ではイベント履歴を使う。長期保存用の証跡は必要性と費用を評価して判断する | 第9.5節 | 証跡の採否 |
| D12 | 学習時間外の有人障害対応は保証しない。監視通知の実行時間と有人対応時間を区別する | 第16.3節 | 学習時間の具体的な曜日と時刻は NFR-TBD-002 |
| D13 | 監視処理自体の正常完了 Heartbeat、実行失敗、配信失敗を監視する。導入前に費用を評価する | 第12.6節、第20節 | Alarm 構成と再試行設定 |
| D14 | BD-CHANGE-008 を起票する。ADR-007 に独立バックアップ監視の意思決定を記録する | 第21節 | [#75](https://github.com/YuyaK0409/Inventory-Management--System/issues/75) として起票済み。関連文書への反映は未実施 |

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
| MVP必須 | NFR-SEC-010 のうち BD-014 の認証・認可監査ログ | D10で決定、スコープ0.5・NFR1.0に反映・個別承認済み。第9.3節 |
| MVPの改善目標 | ログ 30日、SLO 99.5%、RTO 4時間、API p95 500ms | 未達だけでは MVP を不合格にしない |
| 一次開発後半 | NFR-OPS-003 CPU・メモリ通知 | 第10節 |
| 一次開発後半 | NFR-OPS-004 ディスク通知 | 第10節 |
| 一次開発後半 | NFR-OPS-005 HTTP 5xx 通知 | 第10節 |
| 一次開発後半 | NFR-OPS-006 ヘルスチェック連続失敗通知 | 第10節 |
| 一次開発後半 | NFR-OPS-012 API 応答時間の常時監視 | 第10節 |
| 将来拡張 | OpenTelemetry、AWS X-Ray、AWS FIS、外形監視、監視・停止操作の自動化 | 第13節、第14節、第15節、第18節 |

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
    state["SSM Parameter Store<br/>現在の稼働状態・計画停止"]
    hist["S3 稼働履歴<br/>バックアップとは別の保存先"]
    logs["CloudWatch Logs<br/>環境・サービス別 14日"]
    metrics["CloudWatch Metrics<br/>標準 Metrics・Heartbeat"]
    sched["EventBridge Scheduler<br/>1時間ごと"]
    mon["VPC 外 Lambda<br/>独立バックアップ監視"]
    self["監視処理自体の Alarm<br/>Heartbeat・実行失敗・配信失敗"]
    sns["SNS Topic<br/>環境別"]
    later["後半の Alarm<br/>CPU・メモリ・ディスク<br/>5xx・ヘルス・応答時間"]
    future["OpenTelemetry / X-Ray<br/>将来拡張"]
  end
  mgmt["Management アカウント<br/>AWS Budgets"]
  trail["CloudTrail イベント履歴<br/>各アカウントの管理イベント 90日"]
  dev["開発者メール"]
  op["AWS 運用者"]

  alb --> ec2
  ec2 --- ebs
  ec2 --> rds
  ec2 -->|"Gateway Endpoint で daily/ へ保存"| s3
  op -->|"protected/ へ保護更新"| s3
  op -->|"状態を記録"| state
  op -->|"履歴を保存"| hist
  ec2 --> nat --> logs
  alb --> metrics
  ec2 --> metrics
  ebs --> metrics
  rds --> metrics
  ec2 -->|"NAT Gateway 経由で失敗通知"| sns
  sched -->|"非同期呼び出し"| mon
  state -->|"記録状態を読む"| mon
  s3 -->|"取得記録と保護世代を読む"| mon
  ec2 -->|"実状態を参照"| mon
  rds -->|"実状態とスナップショットを参照"| mon
  mon -->|"異常通知"| sns
  mon -->|"実行ログ"| logs
  mon -->|"Heartbeat"| metrics
  sched -->|"配信メトリクス"| metrics
  metrics --> self --> sns
  metrics -.-> later -.-> sns
  ec2 -.-> future
  sns --> dev
  mgmt --> dev

  classDef mvp fill:#e8f5e9,stroke:#2e7d32
  classDef late fill:#fff8e1,stroke:#f9a825
  classDef fut fill:#eeeeee,stroke:#757575,stroke-dasharray: 5 5
  class alb,ec2,ebs,rds,nat,s3,state,hist,logs,metrics,sched,mon,self,sns,mgmt,trail,dev,op mvp
  class later late
  class future fut
```

凡例: 緑は MVP、黄は一次開発後半、灰の破線は将来拡張である。以降の図も同じ凡例を使う。

- CloudWatch へのログ送信は NAT Gateway 経由である。S3 への通信は S3 Gateway Endpoint を使う。
- バックアップ監視は EC2 と VPC の外で動かし、NAT Gateway が無い状態でも状態を確認できるようにする。
- CloudTrail、AWS Budgets、独立バックアップ監視とその自己監視は計画停止中も維持する。

| サービス | 役割 |
|---|---|
| EventBridge Scheduler | 監視 Lambda を 1時間ごとに起動する |
| Lambda | 記録状態、実リソース状態、バックアップ状態を確認して判定する |
| SSM Parameter Store | 現在の稼働状態と計画停止情報を保持する |
| S3 | バックアップ世代と取得記録を保持する。稼働履歴は別の保存先に置く |
| CloudWatch | ログとメトリクスを保持し、Alarm で状態を評価する |
| SNS | 環境別に開発者へメール通知する |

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
| 監視処理 | `Errors` | `AWS/Lambda` | `FunctionName` | Sum | 3600秒 | Lambda 内部の実行失敗 | MVP MON-003A |
| 監視処理 | `Invocations` | `AWS/Lambda` | `FunctionName` | Sum | 3600秒 | Lambda の呼び出し停止 | 候補 MON-003B |
| 監視処理 | `TargetErrorCount` | `AWS/Scheduler` | `ScheduleGroup` | Sum | 3600秒 | Scheduler から Lambda への配信失敗 | MVP MON-003C |
| 監視処理 | `InvocationDroppedCount` | `AWS/Scheduler` | `ScheduleGroup` | Sum | 3600秒 | 再試行上限後の破棄 | 参照のみ |
| 監視処理 | `MonitorHeartbeat`（名称案） | `Inventory/Monitor`（名称案） | なし | Sum | 3600秒 | 監視処理の正常完了 | MVP MON-003D |
| 通知 | `NumberOfNotificationsFailed` | `AWS/SNS` | `TopicName` | Sum | 3600秒 | SNS の配信失敗 | 候補 MON-003E |

- `CWAgent`、Metric Filter、Heartbeat のメトリクスはカスタムメトリクスであり、課金対象になり得る。
- Scheduler のメトリクスは `ScheduleGroup` 単位である。監視用のスケジュールグループを分ける案とする。
- Scheduler のメトリクスはベストエフォートで送られ、遅延や欠落があり得る。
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
- Next.js のサーバー側から FastAPI を呼ぶ場合は、応答の `X-Request-ID` を Next.js 側のログに記録する案とする。呼び出し経路は BD-004-TBD-003 決定済み：必要時Docker内部、ALB再経由なし。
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
  bak["EC2 上のバックアップ処理"]
  lgbk["CloudWatch Logs<br/>backup 14日"]
  lam["VPC 外の監視 Lambda"]
  lgm["CloudWatch Logs<br/>monitor 14日"]
  aud[("PostgreSQL audit_logs<br/>認証・認可監査 90日")]

  bak --> agent
  nat --> lgbk
  lam --> lgm
  api -->|"監査記録"| aud
  lgb -.-> mf
  api -.-> otel

  classDef mvp fill:#e8f5e9,stroke:#2e7d32
  classDef late fill:#fff8e1,stroke:#f9a825
  classDef fut fill:#eeeeee,stroke:#757575,stroke-dasharray: 5 5
  class next,api,drv,cache,nat,lgf,lgb,agent,lgo,bak,lgbk,lam,lgm,aud mvp
  class mf late
  class otel fut
```

- ロググループは事前に作成し、`awslogs-create-group` は既定の `false` のままとする。
- Docker デーモンは EC2 Instance Profile の認証情報を使う。長期アクセスキーは置かない。
- `awslogs` 使用時も Docker はローカルキャッシュを持つ。既定は 1コンテナあたり 20MB × 5ファイルである。計算・ストレージ設計 0.3 のローテーション方針は、`cache-max-size` と `cache-max-file` で満たす案とする。
- 送信モードの既定は `blocking` である。`non-blocking` はアプリの停止を避けられる一方、バッファ超過時にログを失い得る。採否は構築時に決める。
- Next.js やフレームワーク標準の出力が JSON でない場合の扱いは詳細設計で決める。
- Development では `awslogs` を使わず、ローカルの標準出力で確認する。
- バックアップ実行ログは CloudWatch Agent で送る案とする。実行主体の決定後に確定する。
- 監視 Lambda のログは Lambda から CloudWatch Logs へ直接送られ、NAT Gateway を経由しない。

## 9. 保存期間・環境分離・監査ログ

承認済み意思決定 4 により、次のとおりとする。

| 対象 | 保存先 | 保存期間 | 備考 |
|---|---|---|---|
| アプリケーションログ | CloudWatch Logs | 14日 | |
| OS ログ | CloudWatch Logs | 14日を基本 | |
| バックアップ実行ログ | CloudWatch Logs | 14日を基本 | 最終成功日時の正本にはしない |
| 監視処理ログ | CloudWatch Logs | 14日 | 監視 Lambda の実行ログ |
| 認証・認可監査ログ | PostgreSQL `audit_logs` | 90日 | BD-014 1.0。D10 で MVP に含める |
| 在庫変更履歴 | PostgreSQL `inventory_movements` | 業務データとして保持 | 削除 API は無い。90日の削除規則は適用しない |
| AWS 操作監査 | CloudTrail イベント履歴 | 90日 | D11。第9.5節 |
| 稼働履歴 | S3 | 未決 | D4。第13.1節 |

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
- D10 により、BD-014 で設計した認証・認可監査ログを MVP に含める。
- 旧スコープ0.4と旧NFRの記載は在庫履歴以外の監査ログを一次開発後半としていた。現在はスコープ0.5、NFR1.0で認証・認可監査をMVPとし、その他は後半。NFR-SEC-010、スコープ、RTM への本文反映は BD-CHANGE-008 で BD-022 までに行う。
- 認証・認可以外の操作監査の範囲は拡大しない。NFR-TBD-009 の残りは未決である。
- 期限切れの削除は専用の運用 Role で行う。

| 記録 | 保存先 | 保存期間 | 削除 |
|---|---|---|---|
| アプリケーションログ | CloudWatch Logs | 14日 | ロググループの保持期間で削除 |
| 認証・認可監査ログ | PostgreSQL `audit_logs` | 90日 | 専用の運用 Role が期限切れを削除 |
| 在庫変更履歴 | PostgreSQL `inventory_movements` | 業務データとして保持 | 監査ログの 90日削除規則を適用しない |

### 9.4 バックアップ状態の保持

最終成功日時と保護世代は、S3 `protected/` の取得記録と RDS スナップショットを正とする。CloudWatch ログが 14日で消えても判定できるようにする。

### 9.5 CloudTrail

D11 により、初期段階では CloudTrail のイベント履歴を使う。

| 項目 | 内容 |
|---|---|
| 取得対象 | 管理イベント。コンソール、CLI、SDK、API による操作 |
| 保存期間 | 過去 90日 |
| 費用 | イベント履歴の参照に CloudTrail の料金はかからない |
| 対象外 | データイベント、Insights イベント、ネットワークアクティビティイベント |
| 検索の制約 | 1回の検索は単一アカウント、単一リージョン。属性フィルターは 1つ |
| 組織 | Organizations 全体の集約はできない |
| ダウンロード | コンソールでは 1ファイル 20万イベントまで |

- S3 オブジェクト単位の読み書きはデータイベントであり、イベント履歴には残らない。
- 長期保存用の証跡は、必要性と費用を評価してから判断する。管理イベントの最初の 1コピーの S3 配信は追加料金なしだが、S3 の保管料は別にかかる。

## 10. アラーム一覧と評価条件

承認済み意思決定 5 により、既存 NFR の暫定閾値を維持する。評価条件のうち D5〜D8 で決めたものは承認済みである。NFR にも追加意思決定にも無い値は提案である。

### 10.1 アラームの目的と運用

対象環境はすべて Staging と Production である。通知先は各環境の SNS Topic である。重要度は提案である。

| Alarm ID | NFR ID | 目的 | 重要度案 | 導入時期 | 計画停止中の動作 | 検証方法 |
|---|---|---|---|---|---|---|
| MON-001 | NFR-OPS-007 | バックアップ失敗を試行ごとに通知 | SEV-2 | MVP | 停止前取得の成功後は取得処理が動かない | ML-T08 |
| MON-002 | NFR-OPS-011 | 予定バックアップの未実施を通知 | SEV-2 | MVP | 実停止を確認できた場合だけ抑制 | ML-T09 |
| MON-003A | NFR-OPS-007、011 | Lambda 内部の実行失敗を通知 | SEV-2 | MVP | 維持 | ML-T20 |
| MON-003B | NFR-OPS-007、011 | Lambda の呼び出し停止を通知 | SEV-2 | 候補 | 維持 | ML-T21 |
| MON-003C | NFR-OPS-007、011 | Scheduler の配信失敗を通知 | SEV-2 | MVP | 維持 | ML-T19 |
| MON-003D | NFR-OPS-007、011 | 正常完了 Heartbeat の欠落を通知 | SEV-2 | MVP | 維持 | ML-T21 |
| MON-003E | NFR-OPS-007、011 | SNS の配信失敗を確認 | SEV-2 | 候補 | 維持 | ML-T22 |
| MON-004 | NFR-REC-001、003 | 保護された論理バックアップを基準に RPO 24時間超過を通知 | SEV-1 | MVP | 実停止を確認できた場合だけ抑制 | ML-T15 |
| MON-005 | NFR-OPS-011、NFR-REC-002 | バックアップ情報の取得不能・保護世代の欠落を通知 | SEV-2 | MVP | 維持 | ML-T16 |
| MON-006 | NFR-OPS-001、010、NFR-CST-001 | 記録状態と実リソース状態の不一致、状態取得不能を通知 | SEV-2 | MVP | 維持 | ML-T18 |
| MON-101 | NFR-OPS-003 | EC2 CPU 高負荷 | SEV-3 | 一次開発後半 | 通知を抑制 | ML-T07 |
| MON-102 | NFR-OPS-003 | RDS CPU 高負荷 | SEV-3 | 一次開発後半 | 通知を抑制 | ML-T07 |
| MON-103 | NFR-OPS-003 | EC2 メモリ高負荷 | SEV-3 | 一次開発後半 | 通知を抑制 | ML-T07 |
| MON-104 | NFR-OPS-003 | RDS メモリ不足 | SEV-3 | 一次開発後半 | 通知を抑制 | ML-T07 |
| MON-105 | NFR-OPS-004 | EC2 ディスク逼迫 | SEV-3 | 一次開発後半 | 通知を抑制 | ML-T07 |
| MON-106 | NFR-OPS-004 | RDS ストレージ逼迫 | SEV-2 | 一次開発後半 | 通知を抑制 | ML-T07 |
| MON-107 | NFR-OPS-005 | HTTP 5xx の増加 | SEV-2 | 一次開発後半 | 通知を抑制 | ML-T07、ML-T12 |
| MON-108 | NFR-OPS-006 | ヘルスチェック連続失敗 | SEV-1 | 一次開発後半 | 通知を抑制 | ML-T07、ML-T12 |
| MON-109 | NFR-OPS-012 | API 応答時間の悪化 | SEV-4 | 一次開発後半 | 通知を抑制 | ML-T04、ML-T07 |

MON-003A、003C、003D は D13 に対応する。MON-003B と MON-003E は追加候補であり、自己監視の Alarm 構成は導入前の費用評価で決める。MON-004〜006 は M-001 と M-002 に対応する。

### 10.2 アラームの評価設定案

| Alarm ID | Metric | Statistic | Threshold | 比較演算子 | Period | Evaluation Periods | Datapoints to Alarm | Treat Missing Data |
|---|---|---|---|---|---|---|---|---|
| MON-001 | 失敗イベントを SNS へ直接発行 | 対象外 | 失敗 1回 | 対象外 | 対象外 | 対象外 | 対象外 | 対象外 |
| MON-002 | 監視 Lambda の判定 | 対象外 | 取得予定時刻 + 猶予時間 | 対象外 | 1時間ごと | 対象外 | 対象外 | MON-005 で扱う |
| MON-003A | `AWS/Lambda` `Errors` | Sum | 1 | >= | 3600秒 | 1 | 1 | notBreaching |
| MON-003B | `AWS/Lambda` `Invocations` | Sum | 1 | < | 3600秒 | 2 | 2 | breaching |
| MON-003C | `AWS/Scheduler` `TargetErrorCount` | Sum | 1 | >= | 3600秒 | 1 | 1 | notBreaching |
| MON-003D | `MonitorHeartbeat` | Sum | 1 | < | 3600秒 | 2 | 2 | breaching |
| MON-003E | `AWS/SNS` `NumberOfNotificationsFailed` | Sum | 1 | >= | 3600秒 | 1 | 1 | notBreaching |
| MON-004 | 監視 Lambda の判定 | 対象外 | 取得データ時点から 24時間超 | 対象外 | 1時間ごと | 対象外 | 対象外 | MON-005 で扱う |
| MON-005 | 監視 Lambda の判定 | 対象外 | 読取失敗または保護世代の欠落 | 対象外 | 1時間ごと | 対象外 | 対象外 | 対象外 |
| MON-006 | 監視 Lambda の判定 | 対象外 | 第13.2節の不一致 | 対象外 | 1時間ごと | 対象外 | 対象外 | 対象外 |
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

D5 により、EC2 CPU は Basic Monitoring の 5分平均を近似値として採用する。NFR-OPS-003 の 5分間連続超過との差は BD-CHANGE-008 で管理する。近似で不足する場合の代替は、Agent による 1分間隔の CPU 取得または Detailed Monitoring である。

RDS `FreeableMemory` は `MemAvailable` に相当する。`db.t4g.micro` の 1 GiB を基準にすると 20% は約 205 MiB である。換算方法は未決である。

### 10.4 ディスク

NFR-OPS-004 は 80% 以上で通知すると定めるが、評価期間は定めていない。D7 により 5分集計を基本とする。統計は Average を案とする。

RDS は `FreeStorageSpace` を使う。初期 20 GiB なら 20% は 4 GiB である。ストレージ自動拡張で割当容量が変わった場合は閾値を見直す。

### 10.5 HTTP 5xx

- `HTTPCode_ELB_5XX_Count` は ALB 自身が返した 5xx である。
- `HTTPCode_Target_5XX_Count` はターゲットが返した 5xx である。
- 両者は別々に参照できるようにする。
- D8 により、両者を個別に取得し、Metric Math の合計件数で判定する。別々に 5件で判定すると、3件と 3件の合計 6件を見逃す。
- 合計式では欠損を `FILL(m, 0)` で 0 に補う案とする。メトリクスの到着が遅れると最新の点が 0 で埋まることがあるため、欠損処理は ML-T24 の検証対象とする。
- 合計に使う 2つのメトリクスは、どちらも `LoadBalancer` の Dimension でそろえる。
- 全体の5xx件数は維持し、アプリログとRequest ID等を突合して予期しない5xx、503 MAINTENANCE_MODE（計画メンテナンス）、503 OPERATION_IN_PROGRESS（競合等）を識別する。一律除外しない。計画停止の通知抑制は実停止確認時のみ。後半5件/5分の通知と正常負荷試験の予期しない5xx 0件は別判定（STEP 8-G A）。

### 10.6 ヘルスチェック

ALB のターゲット判定と CloudWatch Alarm の評価は別である。

| 層 | 設定 | 意味 | 状態 |
|---|---|---|---|
| ALB | `HealthCheckIntervalSeconds` 60 | 約 1分ごとに確認する | D6 で承認 |
| ALB | `UnhealthyThresholdCount` 3 | 3回連続失敗で異常と判定する | D6 で承認 |
| ALB | Next.js /health、FastAPI /api/v1/health、Matcher 200 | FastAPI は DB 接続確認を含む | BD-022 STEP 7-B A |
| ALB | `HealthCheckTimeoutSeconds` 5 | 無応答を失敗とする | BD-022 STEP 7-B A |
| ALB | `HealthyThresholdCount` 2 | 異常から2回連続成功で復帰 | BD-022 STEP 7-B A |
| Alarm | `HealthyHostCount` < 1 を 1回 | ALB が異常と判定した時点で通知する | 提案 |

ALB のヘルスチェックは MVP から SLO の測定に使う。MON-108 の Alarm は一次開発後半である。Alarm 側でも 3回連続にすると、検知がさらに遅れる。そのため Alarm は 1回で判定する案とする。

- Next.js と FastAPI のターゲットグループごとに Alarm を置く案とする。
- ターゲットがすべて異常な場合、ALB は fail open となり通信を流し続ける。
- ターゲットの登録が外れると `HealthyHostCount` は減るが、`UnHealthyHostCount` は増えない。このため `HealthyHostCount` を使う。
- ヘルスチェック設定は BD-005-TBD-003 / BD-022 STEP 7-B A で決定済み。FastAPI の OpenAPI 0.2.2 と API 設計を参照する。FastAPI は実際の PostgreSQL 接続を短い読取専用クエリ（例 SELECT 1）で確認し、接続不能・タイムアウト時は503を返す。DBアクセスは5秒未満に収まるよう制限し、具体的な接続・クエリの予算配分は詳細設計で確認する。Next.js は自プロセスの応答可否を判定する。認証不要の読み取り専用運用エンドポイントで、Cookie・CSRF・セッション・業務データの参照・更新を行わず、秘密情報・障害原因詳細を応答しない。
- NFR-TBD-006 は D6 と BD-022 STEP 7-B A で決定、要件本文へ反映済み。

### 10.7 API 応答時間

- NFR-PER-005 の対象は、商品、在庫、受注、発注の参照と 1件更新である。
- ALB の `TargetResponseTime` は、ターゲットが応答ヘッダーを送り始めるまでの秒数であり、対象操作を絞れない。補助として参照する。
- 判定には、対象操作の `http_request` ログから Metric Filter で `duration_ms` を取り出す案を使う。
- Metric Filter に既定値 0 を設定しない。0 が混ざると p95 が下がる。
- `request_id` や `route` を Dimension にしない。Dimension の値ごとにカスタムメトリクスが増える。
- D7 により集計間隔は 5分を基本とする。NFR-TBD-018 の要件本文への反映は未完了である。
- NFR-OPS-012 は監視を求める要件である。通知まで行うかは未決である。

低サンプル時の評価方法は、一次開発後半の導入前に確定する。以下は候補である。

- CloudWatch は p95 について、評価期間のサンプルが 200件未満の場合を低サンプルとして扱える。
- 低サンプル時は評価しない設定（`ignore`）を案とする。
- `SampleCount` を併記し、サンプル不足の期間は参考値とする。
- データが無い期間は notBreaching とする。これは応答時間が良好だったことを意味しない。
- 学習時の利用量では 5分に 200件へ届かない可能性が高い。その場合の代替評価も導入前に決める。

### 10.8 評価期間と欠損データ

| 設定 | 意味 |
|---|---|
| Period | 1つのデータ点を集計する長さ |
| Evaluation Periods | 評価に使うデータ点の数 |
| Datapoints to Alarm | そのうち閾値を超えた点がいくつあれば ALARM にするか |
| Treat Missing Data | 不足したデータ点の扱い |

| 設定 | 意味 | 本書での用途案 |
|---|---|---|
| `missing` | 評価範囲がすべて欠損なら INSUFFICIENT_DATA | CPU、メモリ、ディスク |
| `notBreaching` | 欠損を正常扱い | エラー件数、応答時間 |
| `breaching` | 欠損を異常扱い | ヘルス状態、Heartbeat、呼び出し停止 |
| `ignore` | 現在の状態を維持 | 採用しない |

公式制約:

- 既定の sliding evaluation window では、CloudWatch は Evaluation Periods より多いデータ点を取得しようとする。この範囲を評価範囲という。
- 一部が欠損していても、評価範囲内の実データが Evaluation Periods 以上あれば、過去の実データを含めて評価する。このとき Treat Missing Data は使われない。
- 実データが不足する場合だけ、不足分を Treat Missing Data で補う。
- メトリクスが止まった後も、最後のデータがしばらく再評価されることがある。
- wall clock evaluation window では、指定した期間分だけを取得する。どちらを使うかは構築時に決める。

このため、Evaluation Periods と Datapoints to Alarm を同じ値にしても、厳密な連続超過の判定にはならない。たとえば 5回中 5回の設定でも、途中の欠損を飛ばして過去の超過点が数えられることがある。Heartbeat の欠落検知も、評価範囲の分だけ遅れることがある。

境界値、欠損、遅延データは ML-T07 と ML-T24 で検証する。

`breaching` を使う MON-108 は、計画停止中に通知を抑制する。MON-003B と MON-003D は、計画停止中も監視処理を動かし続けるため維持する。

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
  src["CloudWatch Metrics"] --> self["監視処理自体の Alarm<br/>MON-003A〜E<br/>計画停止中も維持"]
  self -->|"状態遷移"| sns["環境別 SNS Topic"]
  fail["バックアップ失敗イベント"] -->|"試行ごとに直接発行 MON-001"| sns
  mon["監視 Lambda"] --> judge{"実停止を確認した<br/>計画停止中か"}
  judge -->|"いいえ"| sns
  judge -->|"はい"| hold["MON-002・004 だけ抑制"]
  mon -->|"MON-005・006 は常に通知"| sns
  src -.-> later["後半の Alarm<br/>MON-101〜109"]
  later -.-> act{"通知アクションは有効か"}
  act -.->|"有効"| sns
  act -.->|"計画停止で抑制"| rec["状態だけ記録"]
  sns --> mail["開発者メール"]
  mail --> rb["Runbook を参照して対応"]
  future["通知の自動振り分け・自動化"] -.-> sns

  classDef mvp fill:#e8f5e9,stroke:#2e7d32
  classDef late fill:#fff8e1,stroke:#f9a825
  classDef fut fill:#eeeeee,stroke:#757575,stroke-dasharray: 5 5
  class src,self,judge,sns,hold,fail,mon,mail,rb mvp
  class later,act,rec late
  class future fut
```

CloudWatch Alarm は状態が変わったときにだけアクションを実行する。ALARM 状態が続いても再通知されない。

## 12. バックアップ監視

承認済み意思決定 7 により、バックアップ監視は MVP必須とする。D1 により、EventBridge Scheduler と VPC 外 Lambda で EC2 から独立して監視する。判断の経緯は [ADR-007](../adr/ADR-007-independent-backup-monitoring.md) に記録する。

### 12.1 監視対象と判定の分離

| 判定 | ID | 条件 | 要件 |
|---|---|---|---|
| バックアップ実行失敗 | MON-001 | 取得、保存、ハッシュ確認、保護更新、スナップショット作成のいずれかが失敗した | NFR-OPS-007 |
| 予定バックアップの未実施・期限超過 | MON-002 | 取得予定時刻と猶予時間を過ぎても新しい正常世代が無い | NFR-OPS-011 |
| RPO 24時間超過 | MON-004 | 保護された最新の正常な論理バックアップの取得データ時点から 24時間を超えた | NFR-REC-001、003 |
| バックアップ情報取得不能 | MON-005 | 取得記録、保護世代、スナップショット情報を読めない、または保護世代が欠落している | NFR-OPS-011、NFR-REC-002 |

4つの判定は独立して行う。失敗が続いている場合でも、予定超過と RPO 超過はそれぞれ通知する。

| 対象 | 失敗の検知 | 状態の確認 |
|---|---|---|
| `pg_dump` と `daily/` 保存 | 実行処理のエラー | 取得記録の結果とハッシュ確認 |
| `protected/` への保護更新 | コピー・保存確認のエラー | 保護世代の Version ID と取得記録 |
| RDS 手動スナップショット | 作成要求のエラー、状態が `available` にならない | スナップショットの状態 |
| RDS 自動バックアップ | バックアップ無効化や異常状態 | `LatestRestorableTime` の遅れを参考にする |

### 12.2 失敗通知と再試行

D3 により、次のとおりとする。

| 試行 | 実行 | 失敗時 |
|---|---|---|
| 1回目 | 初回実行 | 通知し、5分後に再試行 |
| 2回目 | 自動再試行 1回目 | 通知し、5分後に再試行 |
| 3回目 | 自動再試行 2回目 | 通知し、運用者へ引き継ぐ |
| 以降 | 運用者が原因を調査して再実行 | 成功するまで対応する |

- 自動実行は合計 3回までとする。無制限の自動リトライは行わない。
- 失敗した試行ごとに SNS へ直接発行する。Alarm の状態遷移だけには依存しない。
- 成功を確認するまで通常の計画停止へ進まない。NFR-REC-005
- 通知には世代 ID、試行回数、失敗した段階、バックアップ区分を含める。
- RDS のイベント一覧には、通常の RDS for PostgreSQL のスナップショット作成失敗を直接示すイベントが見当たらない。手動スナップショットは、作成を要求した処理が API エラーと状態を確認して通知する案とする。
- 失敗通知の発行自体に失敗した場合は、実行ログに残し、MON-002 で予定超過として検知する。
- 自動取得・再試行は決定済み。取得主体と保護更新主体を分離し、具体的な実行主体・保護更新の再試行方式は構築前に責任者が確定する。

### 12.3 取得予定と RPO

D2 により、稼働中は 20時間ごとにバックアップ取得を予定し、独立監視は 1時間ごとに実行する。

基準時刻は、正常なバックアップの取得データ時点とする。

| 時刻 | 判定での扱い |
|---|---|
| 取得データ時点 | 判定の基準。`pg_dump` が一貫読み取りを開始した時点 |
| バックアップ終了時刻 | 使わない |
| S3 保存確認時刻 | 使わない |
| RDS `LatestRestorableTime` | 参考値 |

| 期限 | 計算 | 超過時 |
|---|---|---|
| 取得予定時刻 | 取得データ時点 + 20時間 | 猶予時間の後に MON-002 |
| RPO 上限 | 取得データ時点 + 24時間 | MON-004 |

- 取得予定を過ぎた時点で未実施を検知し、24時間の RPO 上限まで待たない。
- 取得処理中の誤通知を避けるため、取得予定時刻の後に猶予時間を置く案とする。猶予時間の具体値は構築前に責任者が実測で決定する。取得・保護更新の所要時間と5分間隔最大2回の再試行を含め、予定20h＋猶予＋監視最大約1h＋処理/通知遅延が24h未満となるようにする。満たせないときは取得間隔・処理方式を見直し、上限後の通知を許容しない。
- 監視は 1時間ごとなので、検知は期限から最大で約 1時間遅れる。
- 20時間ごとの定期取得・限定再試行は自動実行（BD-018 1.0）。主体・スケジューラ・権限・保護更新の再試行方式は責任者が構築前に確定。停止中に取得目的で自動起動しない。
- 稼働が 20時間未満の場合は、停止前バックアップで停止時点のデータを残す。

MON-004 は、`protected/` に保護された論理バックアップの取得データ時点を基準とする保守的な RPO 超過監視である。RDS 自動バックアップや PITR でより新しい時点へ戻せる場合でも、論理バックアップが 24時間を超えれば通知する。

実際の RPO 達成可否は、RDS 自動バックアップ、PITR、手動スナップショット、論理バックアップなど利用可能な復旧手段と、BD-018 の復元テストで確認する。RPO 24時間を MVP必須の品質条件とする扱いは変えない。

### 12.4 定期バックアップと停止前バックアップ

| 区分 | 契機 | 成功の条件 |
|---|---|---|
| 定期 | 稼働中の取得予定時刻 | `pg_dump` の取得、`daily/` 保存、ハッシュ確認、`protected/` への保護更新 |
| 停止前 | 計画停止の前 | 上記に加え、RDS 手動スナップショットが `available` であること |

- 取得記録に区分を持たせる案とする。BD-018 の取得記録項目への追加は BD-CHANGE-008 で扱う。
- 停止前バックアップは、メンテナンス状態で新規更新を拒否し、実行中処理の完了を確認した後に取得する。
- 停止前バックアップの成功は、その停止操作のために取得した世代で確認する。以前の定期バックアップでは代用しない。

### 12.5 正常世代の確認

BD-018 の保護方針に合わせ、次をすべて満たす世代を正常世代とする。

1. 取得記録の結果が成功である。
2. `daily/` への保存とハッシュ確認が記録されている。
3. 同じ世代 ID のダンプと取得記録が `protected/` に保存されている。
4. 取得記録に記載された `protected/` の Version ID のオブジェクトが存在する。

- 監視 Lambda は Version ID を指定して存在を確認する。
- 監視 Lambda が毎回ダンプ全体を読んでハッシュを再計算するかは未決である。取得時と保護更新時のハッシュ確認結果を取得記録で確認する案とする。
- `daily/` だけにあり `protected/` に無い世代は、正常世代に数えない。
- 保護世代が複数ある場合は、取得データ時点が最も新しい正常世代を判定に使う。
- 監視 Lambda は読取専用である。取得、保護更新、復元、削除の権限は持たない。
- ここでの確認は取得成功の確認である。実際に復元できるかは、BD-018 の実復元試験で検証する。

### 12.6 監視処理自体の正常性

D13 により、監視処理自体を次のように分けて監視する。

| 対象 | 監視方法 | ID |
|---|---|---|
| Scheduler から Lambda への配信失敗 | `AWS/Scheduler` `TargetErrorCount`。破棄は `InvocationDroppedCount` で確認 | MON-003C |
| Lambda 内部の実行失敗 | `AWS/Lambda` `Errors` | MON-003A |
| Lambda の呼び出し停止 | `AWS/Lambda` `Invocations` | MON-003B（候補） |
| 正常完了 Heartbeat の欠落 | `MonitorHeartbeat` | MON-003D |
| SNS への通知失敗 | 発行失敗は Lambda の失敗として扱う。配信失敗は `NumberOfNotificationsFailed` | MON-003E（候補） |

`Invocations` は Lambda が呼び出された回数であり、失敗した呼び出しも含む。呼び出しがあったことだけでは、監視が正常に完了したとは言えない。スロットリングされた呼び出しは `Invocations` にも `Errors` にも数えられない。

Heartbeat は、次がすべて終わった後にだけ出す。

1. 記録状態、実リソース状態、バックアップ状態の確認
2. 判定処理
3. 必要な通知の SNS への発行

| 状況 | Heartbeat | 扱い |
|---|---|---|
| 監視対象が正常で、処理が完了した | 出す | 正常 |
| 監視対象に異常があり、通知まで完了した | 出す | 監視対象の異常として通知する |
| 情報取得不能を検知し、その通知まで完了した | 出す | MON-005 として通知する |
| 処理が例外やタイムアウトで止まった | 出さない | MON-003A、MON-003D |
| SNS への発行に失敗した | 出さない | 例外として終了し、MON-003A で検知する |

- Heartbeat の出力方法は、`PutMetricData` または Embedded Metric Format を候補とする。
- SNS への発行成功は、メールが届いたことを保証しない。
- 同じ SNS Topic 自体に障害があると、自己監視の通知も届かない。学習開始時に購読状態と Alarm 状態を確認する。

再試行の区別:

| 層 | 対象 | 仕様 |
|---|---|---|
| Scheduler の再試行 | Lambda の呼び出し API への配信失敗 | `MaximumRetryAttempts` 0〜185、`MaximumEventAgeInSeconds` 60〜86400秒 |
| Lambda の非同期再試行 | Lambda 内部のエラー | 既定で 2回。1分後と 2分後。スロットリングなどは最大 6時間 |

- Scheduler は Lambda を非同期で呼び出す。Scheduler 側の配信成功は、Lambda の処理完了を意味しない。
- 再試行が次の定時実行と重ならないよう、両方の上限を明示的に設定する。正式値は未決である。
- 同じイベントが重複して届くことがあるため、監視処理は重複実行を許容する作りにする。
- 失敗イベントの保存先として、Scheduler の SQS DLQ、Lambda の DLQ または失敗時 Destination を候補にする。採否と設定値は費用と運用方法を確認して決める。

### 12.7 判定規則

| 状態 | 判定 |
|---|---|
| 稼働中で取得予定時刻前 | 正常 |
| 稼働中で取得予定時刻と猶予時間を超過 | MON-002 |
| 稼働中で取得データ時点から 24時間超 | MON-004 |
| バックアップ情報を取得できない | MON-005 |
| 計画停止かつ実停止を確認 | MON-002 と MON-004 を抑制。保護世代の確認と MON-005 は維持 |

- 記録状態と実状態の突合（MON-006）と、バックアップ情報の確認（MON-005）は両方行う。一方で異常があっても、もう一方の確認を続ける。
- MON-002 と MON-004 は、それぞれ独立して判定する。
- 稼働予定だが停止中の場合も、予定外停止として MON-002 と MON-004 の判定を続ける案とする。
- 計画停止だが稼働中の場合は、MON-006 に加えて MON-002 と MON-004 も判定する案とする。

同じ異常を毎回通知するか、間隔を空けるかは未決である。

### 12.8 長期計画停止後の再開

BD-018 第16節は、長期計画停止中に業務更新が無い場合を通常稼働中の RPO 検証と分けている。再開時は次を確認する。

1. 停止前に取得した正常世代が `protected/` に存在し、Version ID と取得記録が一致する。
2. 停止前の RDS 手動スナップショットが `available` である。
3. 停止中に業務データが更新されていない。

停止中の更新有無の確認方法は未決である。候補は、稼働履歴と CloudTrail イベント履歴による起動記録の確認、停止前と再開時の業務データの照合である。

起動時刻を起点に RPO の期限を単純にリセットしない。取得データ時点の記録は書き換えない。

| 案 | 内容 | 評価 |
|---|---|---|
| A（第一候補） | 業務の書き込みを再開する前に新しいバックアップを取得し、その取得データ時点から次の期限を数える | 基準が明確。再開時に取得の手間が増える |
| B | 更新が無いと確認できた停止期間だけを経過時間から除く | 取得は不要。停止期間の記録と検証が複雑になる |

採否は未決である。確認できない場合は業務を再開せず、RB-02 または RB-05 で対応する。

```mermaid
flowchart TB
  run["バックアップを取得"] --> daily["daily/ へ保存しハッシュ確認"]
  daily --> save["別権限で protected/ へ保護更新"]
  save --> ok{"全段階が成功したか"}
  run -->|"失敗"| failN["MON-001 を試行ごとに通知"]
  daily -->|"失敗"| failN
  ok -->|"いいえ"| failN
  failN --> retry{"合計 3回未満か"}
  retry -->|"はい"| wait["5分待って再試行"]
  wait --> run
  retry -->|"いいえ"| hand["運用者が調査し成功まで対応<br/>計画停止へ進まない"]
  ok -->|"はい"| gen["正常世代<br/>protected/ の取得記録と Version ID"]

  sched["EventBridge Scheduler<br/>1時間ごと"] --> lam["VPC 外 Lambda"]
  ps["Parameter Store"] -->|"記録状態"| lam
  aws["EC2・RDS などの実状態"] -->|"参照"| lam
  gen -->|"保護世代の情報"| lam
  lam --> st{"記録と実状態は一致か"}
  st -->|"不一致または取得不能"| mis["MON-006 を通知"]
  st -->|"一致"| read{"バックアップ情報と<br/>保護世代は正常か"}
  mis --> read
  read -->|"いいえ"| unk["MON-005 を通知"]
  read -->|"はい"| stop{"計画停止かつ<br/>実停止を確認したか"}
  stop -->|"はい"| skip["MON-002・004 を抑制"]
  stop -->|"いいえ"| due{"取得予定を超過したか"}
  stop -->|"いいえ"| rpo{"論理バックアップの取得データ時点から<br/>24時間を超過したか"}
  due -->|"はい"| miss["MON-002 を通知"]
  rpo -->|"はい"| rpoN["MON-004 を通知"]
  due -->|"いいえ"| done["必要な判定と通知が完了"]
  rpo -->|"いいえ"| done
  miss --> done
  rpoN --> done
  skip --> done
  unk --> done
  done --> hb["Heartbeat を出力"]
  hb --> self["自己監視 Alarm<br/>MON-003A〜E"]
  sched -.->|"配信メトリクス"| self
  auto["バックアップ運用の追加自動化"] -.-> run

  classDef mvp fill:#e8f5e9,stroke:#2e7d32
  classDef fut fill:#eeeeee,stroke:#757575,stroke-dasharray: 5 5
  class run,daily,save,ok,failN,retry,wait,hand,gen,sched,lam,ps,aws,st,mis,read,unk,stop,skip,due,rpo,miss,rpoN,done,hb,self mvp
  class auto fut
```

## 13. 計画停止と監視再開

承認済み意思決定 8 により、次の順で行う。初期は手動操作とし、後から自動化する。D4 により、計画停止情報は SSM Parameter Store、稼働履歴は S3 で管理する。

### 13.1 記録

| 保存先 | 内容 |
|---|---|
| SSM Parameter Store | 現在の状態、状態の開始時刻、予定稼働時間、停止前世代 ID、記録時刻、記録者 |
| S3 稼働履歴 | 状態遷移の履歴、予定稼働時間、計画停止、SLO 集計 |

- Parameter Store は標準パラメータを使う案とする。標準パラメータは 4 KB までである。
- 稼働履歴は `daily/` と `protected/` から分けた保存先に置く。別バケットにするか別プレフィックスにするか、保存期間とあわせて未決である。
- 予定稼働時間と計画停止は事前に記録する。
- 計画停止を事後に登録して予定外停止を隠さない。記録時刻が停止開始より後のものは予定外停止として扱う案とする。
- 予定稼働時間の曜日と時刻は NFR-TBD-002 のまま未決である。
- 記録の更新は AWS 運用者が行う。監視 Lambda は読み取りだけとする。

### 13.2 記録状態と実リソース状態の突合

監視 Lambda は、Parameter Store の記録と EC2、RDS、ALB、NAT Gateway の実状態を毎回突合する。

| 状態 | 記録 | 実状態 | 扱い |
|---|---|---|---|
| 稼働予定かつ稼働中 | 稼働中 | EC2 と RDS が稼働 | 通常のバックアップ監視 |
| 稼働予定だが停止中 | 稼働中 | EC2 または RDS が停止 | MON-006。予定外停止として扱う |
| 計画停止かつ停止中 | 計画停止 | EC2 と RDS が停止し、ALB と NAT Gateway が無い | MON-002、004 を抑制 |
| 計画停止だが稼働中 | 計画停止 | いずれかが稼働または残存 | MON-006 |
| 状態取得不能 | 読めない、または実状態を参照できない | 不明 | MON-006 として通知 |

| 検知対象 | 確認方法 |
|---|---|
| EC2 の停止失敗 | 計画停止中に EC2 が `running` のまま |
| RDS の意図しない自動再起動 | 計画停止中に RDS が `available` |
| 停止忘れ | 予定終了時刻を過ぎても稼働中 |
| 計画停止情報の不整合 | 記録の欠落、時刻の矛盾、停止前世代 ID の不一致 |
| 状態情報の取得不能 | Parameter Store や AWS API の読取失敗 |

遷移状態:

| 遷移状態 | 意味 | 猶予時間内の扱い |
|---|---|---|
| 起動中 | リソースを起動・再作成している | 不一致通知を待つ |
| 停止準備中 | メンテナンス状態で停止前バックアップを取得している | 通常のバックアップ監視を続ける |
| 停止処理中 | 停止前バックアップ成功後にリソースを停止・削除している | 不一致通知を待つ |

- 遷移状態が猶予時間を過ぎたら MON-006 を通知する。猶予時間は未決である。
- 停止処理中と計画停止へ移れるのは、停止前バックアップの成功を確認した後だけとする。
- 停止忘れの判定時間は未決である。
- 計画停止という記録だけを理由に、すべての異常通知を抑制しない。

### 13.3 停止手順

1. 予定稼働時間と計画停止を事前に記録する。
2. 記録状態を停止準備中にする。
3. メンテナンス状態へ移し、新規更新を拒否する。
4. 実行中処理の完了を確認する。
5. 停止前バックアップを取得し、成功を確認する。
6. 記録状態を停止処理中にし、停止前世代 ID を記録する。
7. 後半の Alarm を導入している場合は、対象通知を抑制する。
8. RDS と EC2 を停止する。
9. ALB と NAT Gateway を削除し、不要な Elastic IP を解放する。
10. 実状態を確認してから、記録状態を計画停止にする。
11. 残存料金の対象を確認する。

### 13.4 再開手順

1. 予定稼働時間を事前に記録する。
2. 停止前の正常世代を確認する。
3. 記録状態を起動中にする。
4. NAT Gateway、RDS、EC2、ALB を起動または再作成する。
5. 停止中に業務データが更新されていないことを確認する。
6. 後半の ALB Alarm を導入している場合は、再作成した ALB に合わせて Dimension を更新する。SLO 集計に使う Dimension も更新する。
7. ログ送信、メトリクス、ヘルス状態を確認する。
8. 既存の ALARM 状態を確認する。
9. 記録状態を稼働中にし、通知を再有効化する。
10. ALARM のまま残っているものがあれば対応する。
11. 第12.8節の確認を終えてから業務を再開する。

Alarm は状態が変わったときにだけ通知するため、再有効化の前から ALARM だったものは再通知されない。手順 8 と 10 で必ず確認する。

### 13.5 停止中の扱い

| 対象 | 計画停止中 |
|---|---|
| MON-002、MON-004 | 実停止を確認できた場合だけ抑制する |
| MON-005、MON-006 | 維持する |
| MON-003A〜E | 維持する |
| MON-101〜109 | 導入後に抑制する |
| 独立バックアップ監視 | 維持する |
| AWS Budgets | 維持する |
| CloudTrail | 維持する |
| CloudWatch Logs の保持 | 維持する |
| RDS 自動再起動の確認 | 6日以内の確認を維持する |

すべてのアラームを無条件に停止しない。計画停止中のバックアップ未取得は、稼働中の未取得と区別する。NFR-OPS-010 の現行記載との差は BD-CHANGE-008 で管理する。

```mermaid
flowchart TB
  pre["予定稼働時間と計画停止を事前記録"] --> prep["停止準備中を記録"]
  prep --> maint["メンテナンス状態で新規更新を拒否"]
  maint --> drain["実行中処理の完了を確認"]
  drain --> bak{"停止前バックアップは成功したか"}
  bak -->|"いいえ"| rb2["RB-02 バックアップ失敗対応"]
  rb2 --> bak
  bak -->|"はい"| stopping["停止処理中を記録"]
  stopping -.-> mute["後半の Alarm 通知を抑制"]
  stopping --> down["RDS・EC2 を停止<br/>ALB・NAT Gateway を削除"]
  mute -.-> down
  down --> real{"実状態は停止しているか"}
  real -->|"いいえ"| fix["停止失敗を調査"]
  real -->|"はい"| stopped["計画停止を記録"]
  stopped --> keep["Budgets・CloudTrail・独立監視は維持"]
  keep --> up["次回の予定稼働と停止前世代を確認し<br/>起動中を記録して起動"]
  up --> chk["ログ・メトリクス・ヘルスを確認"]
  up -.-> dim["後半の ALB Alarm の Dimension を更新"]
  dim -.-> chk
  chk --> exist["既存の ALARM 状態を確認"]
  exist --> on["稼働中を記録し通知を再有効化"]
  on --> resume["第12.8節の確認後に業務再開"]
  auto["停止・再開の自動化"] -.-> down
  auto -.-> on

  classDef mvp fill:#e8f5e9,stroke:#2e7d32
  classDef late fill:#fff8e1,stroke:#f9a825
  classDef fut fill:#eeeeee,stroke:#757575,stroke-dasharray: 5 5
  class pre,prep,maint,drain,bak,rb2,stopping,down,real,fix,stopped,keep,up,chk,exist,on,resume mvp
  class mute,dim late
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
- NFR-TBD-001はNFR1.0へ反映済み。

### 14.2 測定方法

D9 により、初期の SLO は ALB ターゲットヘルスによる近似評価とする。

| 項目 | 内容 | 状態 |
|---|---|---|
| 測定位置 | ALB の `HealthyHostCount` | D9 で承認 |
| 測定間隔 | 1分 | D6 に合わせる |
| 成功条件 | Next.js と FastAPI の両ターゲットが正常 | D9 の近似評価。個別ターゲット設定は BD-022 STEP 7-B A で確定 |
| 予定稼働時間の記録先 | SSM Parameter Store と S3 の稼働履歴 | D4 で承認 |
| 欠損 | 未観測時間として別に記録し、正常時間に含めない | D9 で承認 |

ALB ターゲットヘルスはシステム可用性の近似指標であり、利用者視点の可用性を完全には保証しない。

- DNS の障害や、利用者から ALB までの到達不能は測れない。
- FastAPI の DB 接続確認を含むが、業務データの整合性や全クエリの成功を保証しない。
- ヘルスチェックが成功していても、個別の業務 API が失敗している場合がある。
- 将来は外形監視へ拡張する。方式と費用は導入時に判断する。

### 14.3 集計

| 区分 | 内容 |
|---|---|
| 予定稼働時間 | 事前に記録した稼働予定の時間。計画停止を除く |
| 正常稼働時間 | 予定稼働時間のうち、ヘルスチェックが成功していた時間 |
| 障害時間 | 予定稼働時間のうち、ヘルスチェックが失敗していた時間と予定外停止 |
| 未観測時間 | 予定稼働時間のうち、測定データが無い時間 |

- 正常稼働時間、障害時間、未観測時間の合計が予定稼働時間になるように集計する。
- 可用性 SLI の分子は正常稼働時間だけとする。未観測時間は分子に含めない。
- 1分粒度のデータは 15日で 5分粒度に集約されるため、学習終了時および定期的に、1分データが失われる前に4区分を集計してS3の稼働履歴に残す。学習間隔が長くても集計できること、重複/欠損/予定外停止を正しく処理できることをML-T14で検証する。具体的な周期・保存期間・費用・実行主体は構築前に責任者が確定する。
- 月の区切りはUTCで統一する（STEP 8-G A）。
- Error Budget の例は、予定稼働時間 20時間で 6分である。
- 予定稼働時間が 0 の月は評価対象外とする。
- 99.5% は改善目標であり、MVP 必須品質とは区別する。SLO 未達だけを理由に MVP を不合格にしない。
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

発生時刻が不明な場合は推定値であることを記録する。訓練と実障害は分けて集計する。24時間対応や RTO 達成は保証しない。

### 16.3 監視通知と有人対応の時間

D12 により、学習時間外の有人障害対応は保証しない。

| 項目 | 時間 |
|---|---|
| 独立バックアップ監視とその自己監視 | 常時。計画停止中も動く |
| アプリケーション系の監視 | 稼働中 |
| 有人障害対応 | 学習時間内を基本とする |
| 学習時間外に届いた通知 | 次に対応できる時点で確認する |

通知が送られる時間と、人が対応する時間は別である。学習時間外の障害は RTO の保証対象にしない。NFR-AVL-004。学習時間の具体的な曜日と時刻は NFR-TBD-002 のまま未決である。

## 17. Runbook・Postmortem

承認済み意思決定 12 により、Markdown と Mermaid を使う。以下は設計段階の手順案である。操作コマンドは構築後に検証してから確定する。

```mermaid
flowchart TB
  detect["通知または利用者の報告"] --> when{"学習時間内か"}
  when -->|"はい"| ack["認知して記録"]
  when -->|"いいえ"| later2["次に対応できる時点で確認<br/>有人対応は保証しない"]
  later2 --> ack
  ack --> sev["Severity を判定"]
  sev --> kind{"事象の種類"}
  kind -->|"API 障害"| r1["RB-01 API 一次切り分け"]
  kind -->|"バックアップ失敗・未実施・RPO 超過"| r2["RB-02 バックアップ失敗対応"]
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
  class detect,when,later2,ack,sev,kind,r1,r2,r3,r4,r5,mit,ver,pm,iss mvp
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

1. 失敗、予定未実施、RPO 超過、情報取得不能のどれかを確認する。
2. 失敗した段階、試行回数、世代 ID を確認する。
3. 従来の保護世代が残っていることを確認する。
4. 空き容量、権限、接続、S3 への経路を確認する。
5. 原因を直して再実行する。
6. 成功と保護世代の更新を確認する。
7. 成功するまで計画停止へ進まない。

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
4. Scheduler の配信、Lambda の実行、Heartbeat を順に確認する。
5. Parameter Store の記録と実リソース状態を確認する。
6. Alarm の Dimension が現在のリソースと一致するか確認する。
7. 復旧まで手動で状態を確認する。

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
| ML-T06 | Alarm から SNS への連携 | Staging | `SetAlarmState` で状態を変えると通知される | NFR-OPS-007、011、003〜006、012 | MVP は自己監視 Alarm。後半は MON-101〜109 |
| ML-T07 | 閾値、評価期間、欠損値の判定 | Staging | 境界値・欠損、全5xx件数と503原因分類が設定どおり | NFR-OPS-003〜006、012 | 後半 |
| ML-T08 | バックアップ失敗通知と再試行上限 | CI と Staging | 連続失敗で 5分間隔に再試行し、合計 3回で止まる。試行ごとに通知され、停止へ進まない | NFR-OPS-007、NFR-REC-005 | MVP |
| ML-T09 | 予定バックアップ未実施通知 | CI と Staging | 取得予定と猶予時間を過ぎると、監視/通知遅延込みで24時間前にMON-002が出る。実測で満たせない場合は取得方式を見直す | NFR-OPS-011 | MVP |
| ML-T10 | 計画停止時の通知抑制 | CI と Staging | 実停止時だけ MON-002、004 が抑制され、Budgets、CloudTrail、独立監視は維持される | NFR-OPS-010 | MVP |
| ML-T11 | 起動後の監視再開 | Staging | ログとメトリクスが再開し、通知が有効になる | NFR-OPS-001、002、010 | MVP |
| ML-T12 | コンテナ停止等の障害シナリオ | ローカル・Staging | コンテナ停止、DB接続失敗、5秒無応答・非200で異常を検知し、3回連続失敗/2回連続成功の復帰を検証。Runbookで復旧できる | NFR-AVL-005、NFR-OPS-006 | MVP は手順確認、後半は通知確認 |
| ML-T13 | ログ保存期間と分離 | Staging | ロググループごとの保持期間と環境分離が設定どおり | NFR-OPS-002、NFR-CICD-007 | MVP |
| ML-T14 | SLO 集計 | CI | 計画停止の除外、予定外停止の算入、0時間、4区分の集計が正しい。未観測時間は正常に含まれない。UTC月境界、長期未学習、定期保存・欠損・重複を検証 | NFR-AVL-001、002 | MVP |
| ML-T15 | RPO 超過 | CI | 取得データ時点から 24時間超で MON-004。終了時刻や保存確認時刻では判定しない | NFR-REC-001、003 | MVP |
| ML-T16 | 保護世代の存在確認 | CI と Staging | Version ID の欠落、`daily/` のみの世代、読取失敗を正常世代と扱わない | NFR-REC-002、004、NFR-OPS-011 | MVP |
| ML-T17 | 長期計画停止後の再開 | CI と Staging | 停止前世代と更新有無を確認し、起動時刻だけで期限をリセットしない | NFR-REC-001、003、005 | MVP |
| ML-T18 | 記録状態と実リソース状態の不一致 | CI と Staging | 5状態を判定し、遷移中は猶予後に通知する | NFR-OPS-001、010、NFR-CST-001 | MVP |
| ML-T19 | Scheduler 配信失敗 | Staging | 配信失敗が MON-003C で検知される | NFR-OPS-011 | MVP |
| ML-T20 | Lambda 実行失敗 | CI と Staging | 例外時に Heartbeat が出ず、MON-003A で検知される | NFR-OPS-011 | MVP |
| ML-T21 | Heartbeat 欠落 | CI と Staging | 正常完了時だけ Heartbeat が出る。欠落で MON-003D が通知される | NFR-OPS-011 | MVP |
| ML-T22 | SNS 通知失敗 | CI と Staging | 発行失敗で Heartbeat が出ず、実行失敗として検知される | NFR-OPS-007、011 | MVP |
| ML-T23 | 再開時に残る ALARM 状態 | Staging | 再有効化前の確認で残存 ALARM を見つけられる | NFR-OPS-010 | MVP と後半 |
| ML-T24 | 欠損データと遅延データ | Staging | 欠損、遅延、Metric Math の `FILL` の挙動を確認する | NFR-OPS-003〜006、011 | MVP は自己監視。後半は MON-101〜109 |
| ML-T25 | 認証・認可監査ログの保存 | CI | 監査記録が `audit_logs` に残り、90日の削除が在庫変更履歴に及ばない | NFR-SEC-010 | MVP（D10） |

ML-T25 は BD-014-TV-061〜065 を参照し、削除規則の適用範囲を補う。CI と Staging の両方で行うテストは、CI で判定ロジックを、Staging で実際の AWS サービスとの連携を確認する。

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
  pr["Pull Request"] --> ci["CI<br/>Lint・型チェック・自動テスト<br/>ML-T01〜T03、T08〜T10、T14〜T18、T20〜T22、T25"]
  ci -->|"失敗"| block["マージしない"]
  ci -->|"成功"| stg{"Staging は起動中か"}
  stg -->|"いいえ"| hold["デプロイを保留"]
  stg -->|"はい"| dep["Staging へデプロイ"]
  dep --> mvpT["MVP の監視テスト<br/>ML-T05、T06、T08〜T13、T16〜T24"]
  mvpT -->|"失敗"| stop["Production へ進めない"]
  mvpT -->|"成功"| man["開発者の手動判断"]
  man --> prod["Production へデプロイ"]
  lateT["後半の監視テスト<br/>ML-T04、T06、T07、T12、T23、T24"] -.-> dep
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
| 監視 Lambda | `ssm:GetParameter`、S3 取得記録の `s3:GetObjectVersion` と一覧、EC2・RDS・ALB・NAT Gateway の参照、`sns:Publish`、自身のログ出力 | 状態とバックアップは読取専用。変更・削除は不可 |
| 監視 Lambda（Heartbeat） | `PutMetricData` を使う場合のみ `cloudwatch:PutMetricData` | 監視用 Namespace に限定 |
| Scheduler | `lambda:InvokeFunction` | 対象 Lambda のみ |
| Scheduler・Lambda（DLQ 採用時） | `sqs:SendMessage` | 対象キューのみ |
| 運用者 | Parameter Store の更新、稼働履歴の保存、Alarm アクションの有効・無効、Alarm の更新 | 担当する Permission Set は未決 |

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

旧東京参考単価（比較履歴）。CloudWatch はコスト設計 0.1、その他は 2026-12-29 時点の記録。現行の暫定組織試算はBD-023を正とし、全件公式東京再照合は構築前。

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
| CloudWatch API リクエスト | 0.01 USD/1,000件 | `PutMetricData` など |
| S3 Standard | 0.025 USD/GB-月 | 稼働履歴 |
| S3 PUT / GET | 0.0047 USD/1,000件、0.0037 USD/10,000件 | |
| SQS 標準 | 0.40 USD/100万リクエスト | DLQ を採用する場合 |
| CloudTrail イベント履歴 | 追加料金なし | |
| NAT Gateway データ処理 | 0.062 USD/GB | ログ送信分 |

CloudWatch にはログ 5GB、カスタムメトリクス 10個、標準 Alarm 10個などの無料枠がある。コスト設計 0.1 に合わせ、無料枠には依存しない。

### 20.2 試算

為替は 150円/USD の仮定である。

| 区分 | 仮定 | 税別の目安 |
|---|---|---|
| 既存見積の CloudWatch | 1環境、ログ 1GB、Alarm 3個 | 約 164円 |
| Lambda の実行 | 2環境、1時間ごと、128MB、2秒 | 約 1円 |
| EventBridge Scheduler | 2環境、月約 1,460回 | 1円未満 |
| 監視 Lambda のログ | 2環境、月 10MB | 約 1円 |
| S3 の確認と稼働履歴 | 2環境、毎時数件の読取と少量の履歴 | 数円 |
| SNS | 少量の通知 | 1円未満 |
| SQS DLQ（候補） | 失敗時のみ | 1円未満 |
| 自己監視（基本） | 1環境、Heartbeat 1個、Alarm 3個 | 約 90円 |
| 自己監視（基本、2環境） | 上記の 2倍 | 約 180円 |
| 自己監視（候補込み、2環境） | 1環境、Heartbeat 1個、Alarm 5個 | 約 240円 |
| 後半の追加 | 1環境、Alarm 10個、カスタムメトリクス 5個 | 約 375円 |
| 後半の追加（2環境） | 上記の 2倍 | 約 750円 |

第10節の後半 Alarm は、MON-107 の Metric Math と MON-108 の 2ターゲットグループを数えると 1環境あたり 11メトリクスになる。この場合は 1環境あたり約 15円増える。

| 組み合わせ | 税込の目安 |
|---|---:|
| 環境設計 0.1 の両環境月 20時間 | 約 3,514円 |
| 上記 + 独立監視と自己監視 | 約 3,720〜3,790円 |
| 上記 + 後半の追加 | 約 4,580〜4,650円 |

- 既存見積には 1環境あたり Alarm 3個が含まれている。これを自己監視に充てられれば追加分は減るが、ここでは別に計上した。
- 後半の監視まで加えると、通常計画上限 4,500円を超える可能性がある。
- 自己監視の Alarm 構成は、D13 に従い導入前に費用を評価して決める。
- 未計上費用があるため、予算内とは断定しない。無料枠には依存しない。

### 20.3 停止中に残る費用

- CloudWatch Logs の保存
- 残した Alarm
- バックアップ監視処理の定期実行
- Heartbeat のカスタムメトリクスと自己監視 Alarm
- 稼働履歴と SLO 集計の保存

### 20.4 予算を超える場合の見直し案

- OS ログの収集対象と優先度を絞る
- ヘルスチェック要求のログを減らす
- カスタムメトリクスと Dimension を減らす
- 自己監視は D13 の 3項目を基本とし、候補の Alarm は必要性を見て追加する
- 後半の Alarm を優先度順に導入する
- 30日への延長を見送る

MVP必須のログ保存とバックアップ通知は削らない。

## 21. 既存設計との差分・変更管理・引継ぎ

### 21.1 既存設計との差分

| 対象 | 差分 | 扱い |
|---|---|---|
| NFR-OPS-003 | 5分間連続超過に対し、EC2 CPU は 5分平均で近似する | BD-CHANGE-008 |
| NFR-OPS-010 | スコープは「MVPで有効なヘルスチェック通知」、NFR 本文は計画停止の記録がある時間に有効な通知を出さないとする。本書は実停止時の対象通知だけを抑制する | BD-CHANGE-008 |
| NFR-SEC-010、スコープ | 在庫履歴以外の監査は後半。D10 で認証・認可監査ログを MVP に含める | BD-CHANGE-008 |
| BD-003 0.3 | SNS、EventBridge Scheduler、Parameter Store が採用一覧に無い。Lambda は将来候補 | BD-CHANGE-008 |
| BD-005、BD-008 | ALB は学習終了時に削除される | 起動時に Alarm の Dimension を更新 |
| BD-012（旧版） | ヘルスチェック用エンドポイントが無かった | BD-022 STEP 7-BでOpenAPI 0.2.2へ反映、実試験は後続 |
| BD-007 | Docker ログのローテーション前提 | `awslogs` のキャッシュ設定で対応する案 |
| BD-007 | Agent によるメモリ・ディスク監視を初期から想定 | 段階導入に合わせる |
| BD-006 | ログ権限が `CreateLogStream` と `PutLogEvents` のみ | 第19節の追加権限を変更管理 |
| BD-008 | 予備費とタグが未決表記 | 予備費は #73、タグは BD-CHANGE-008 |
| BD-018 0.2 | 取得間隔は 24時間以内。取得記録に定期・停止前の区分が無い。再実行回数と通知先が未決表記 | BD-CHANGE-008 |
| BD-018、ADR-006 | BD-CHANGE-007 が未起票の記載 | #73 で参照更新 |
| メンテナンス時の HTTP 契約 | 5xx なら監視件数に混ざる | #73 と連携 |

### 21.2 変更管理 Issue

D14 により、BD-CHANGE-008 を [#75](https://github.com/YuyaK0409/Inventory-Management--System/issues/75) として起票した。

| 項目 | 内容 |
|---|---|
| Issue | [#75](https://github.com/YuyaK0409/Inventory-Management--System/issues/75) |
| 件名 | BD-CHANGE-008：監視・ログ設計に伴う関連設計書の更新 |
| 目的 | BD-019 で確定した監視・ログ方針を関連する要件・設計書へ反映する |
| 期限 | BD-022 まで |
| 管理情報 | Phase 2、Priority High、Status Backlog |
| 関連 Issue・PR | #36、#39、#54、#66、#71、#73、PR #74 |

| # | 作業内容 | 主な対象ファイル |
|---|---|---|
| 1 | NFR-OPS-003 の CPU 評価条件との差分 | `non-functional-requirements.md` |
| 2 | NFR-OPS-010 の計画停止時の通知制御 | `non-functional-requirements.md`、`scope.md` |
| 3 | NFR-SEC-010 の認証・認可監査ログの MVP 適用 | `non-functional-requirements.md`、`scope.md`、`authentication-authorization-design.md`、`authentication-test-cases.md` |
| 4 | 解消・部分解消した既存 TBD | 各 TBD の記載元 |
| 5 | Lambda、EventBridge Scheduler、SNS、Parameter Store のサービス選定 | `aws-service-selection.md` |
| 6 | 監視全体構成 | `system-architecture.md`、`environment-design.md` |
| 7 | 監視用 IAM Role と最小権限 | `iam-security-design.md` |
| 8 | ALB ヘルスチェック | `network-design.md` |
| 9 | CloudWatch ログと監視設計 | `compute-storage-design.md`、`environment-design.md` |
| 10 | 追加監視の費用見積もりとタグ | `aws-cost-design.md` |
| 11 | API 設計・OpenAPI との整合 | `api-design.md`、`openapi.yaml` |
| 12 | バックアップ・復旧設計との整合 | `backup-recovery-design.md` |

完了条件:

- 承認済み意思決定が関連文書に反映されている。
- 関連文書間の矛盾が解消されている。
- 残る未決事項に担当者と対応予定工程がある。
- 認証・認可監査ログ以外の監査範囲を拡大していない。

既存 Issue との分担:

| Issue | 分担 |
|---|---|
| #54 BD-CHANGE-001 | CloudWatch Agent の通信経路と権限の確認は #54。追加する監視権限は #54 と調整する |
| #66 BD-CHANGE-004 | 監査テーブルの DB 設計反映は #66。MVP 適用時期は BD-CHANGE-008 |
| #71 BD-CHANGE-006 | 超過入庫は #71 |
| #73 BD-CHANGE-007 | バックアップ用 IAM、保護世代、メンテナンス状態の API 影響、予備費は #73 |

### 21.3 ADR

[ADR-007](../adr/ADR-007-independent-backup-monitoring.md) に独立バックアップ監視の意思決定を記録した。Status は Accepted である。実装と検証は未実施である。

### 21.4 引継ぎ

| 引継ぎ先 | 内容 |
|---|---|
| BD-020 / #37 | 監視テストの CI 組込み、デプロイ失敗時の復旧、Alarm の Dimension 更新 |
| BD-021 / #38 | ML-T01〜T25 と正式 RTM。認証・認可監査ログの MVP 適用 |
| BD-022 / #39 | 要件との突合、BD-CHANGE-008（#75）、未決の担当と時期 |
| BD-023 / #40 | 独立監視と自己監視を含む費用上限 |
| BD-024 / #41 | 起動・停止時の状態記録と実状態の突合 |
| BD-025 / #42 | バックアップ失敗、未実施、RPO 超過の通知確認 |
| 運用設計 | NFR-TBD-002、Runbook の具体化 |

## 22. 未決事項・完了条件

### 22.1 既存 TBD

担当はプロジェクト責任者である。解消可能と判定したものも、記載元の本文反映は未完了である。

| ID | 内容 | 判定 | 理由 | 決定予定 |
|---|---|---|---|---|
| NFR-TBD-001 | 稼働率の母数 | 決定済み | NFR1.0、予定稼働時間 | 反映済み |
| NFR-TBD-002 | 予定稼働時間の曜日と時刻 | 未決 | 今回の決定に含まれない | 運用開始前 |
| NFR-TBD-005 | 通知先、有人対応、再試行 | 決定済み | 環境別SNS、5分間隔最大2回、学習時間外有人保証なし | 実通知先は構築前 |
| NFR-TBD-006 | ヘルスチェック間隔 | 決定済み | STEP 7-B A、NFR1.0 | Phase 5実設定 |
| NFR-TBD-009 | 監査ログ | 部分解消 | 認証認可90日、アプリ14日、30日改善目標 | 残範囲は後半 |
| NFR-TBD-018 | API応答時間監視間隔 | 決定済み | NFR1.0、5分集計 | 低サンプル評価は導入前 |
| BD-003-TBD-001 | 短時間稼働の取得 | 決定済み | 停止前取得必須 | 構築前手順・試験 |
| BD-005-TBD-002 | VPC Flow Logs と Reachability Analyzer | 決定済み STEP 8-C A | 必要時検討・BD-023費用確認、常時利用は改善工程 | 利用前 |
| BD-005-TBD-003 | ALB ヘルスチェック設定 | 意思決定済み | BD-022 STEP 7-B A | Phase 5 実設定・試験 |
| BD-006-TBD-007 | Session Manager のログ保存と KMS | 未決 | 今回の決定に含まれない | 構築前 |
| BD-006-TBD-008 | CloudTrail 証跡の保存先 | 決定済み | D11 で初期はイベント履歴 | 構築前実設定確認 |
| BD-006-TBD-012 | ロググループ名 | 未決 | 名称案のみ | 構築前 |
| BD-007-TBD-007 | S3 バケット名と監査ログ用 S3 のバージョニング | 未決 | 保存対象が未決 | 構築前 |
| BD-008-TBD-005 | コスト管理用タグ | 部分解消 | タグの種類は決定。値と適用方法は未決 | 構築前 |
| BD-012-TBD-006 | 冪等性の残詳細（期限削除など） | 未決 | 今回の決定に含まれない | 詳細設計前 |
| BD-013-TBD-009 | 監査ログの置き場 | 決定済み | BD-014 と意思決定4でPostgreSQL・90日 | 実装/実試験別 |
| BD-014-TBD-002 | 失効セッション保持 | 決定済み | STEP 8-E 実効失効後7日 | 実装/公開前試験 |
| BD-004-TBD-003 | Next.js サーバー側から FastAPI への経路 | 決定済み STEP 8-C A | Docker内部・Request ID連携、認証情報の記録禁止 | 実装前詳細 |

### 22.2 残存する未決事項

担当はプロジェクト責任者である。

| ID | 内容 | 提案 | 決定予定 |
|---|---|---|---|
| BD-019-TBD-001 | 定期取得・再試行の実行主体 | 自動方式、取得/保護更新/削除権限分離決定済み。具体的主体は未決 | 構築前 |
| BD-019-TBD-002 | 予定超過通知猶予 | RPO上限前通知の条件決定済み。具体値は実測 | 構築前 |
| BD-019-TBD-003 | 長期停止後の再開時の期限の数え方 | 業務再開前に新しいバックアップを取得する | 構築前 |
| BD-019-TBD-004 | 停止中に業務データが更新されていないことの確認方法 | 起動記録と業務データの照合 | 構築前 |
| BD-019-TBD-005 | 遷移状態の猶予時間と停止忘れの判定時間 | 実測後に決める | 構築時 |
| BD-019-TBD-006 | 同じ異常の再通知間隔 | 初回通知後は間隔を空ける | 構築前 |
| BD-019-TBD-007 | Scheduler と Lambda の再試行設定、DLQ の採否 | 次の定時実行と重ならない上限 | 構築前 |
| BD-019-TBD-008 | Heartbeat の出力方法と自己監視 Alarm の構成 | D13 の 3項目を基本とする | 導入前の費用評価 |
| BD-019-TBD-009 | S3稼働履歴 | 定期集計と永続保存、UTC決定済み。名前/期間/費用は未決 | 構築前 |
| BD-019-TBD-010 | ヘルスチェック設定 | BD-022 STEP 7-B A 決定済み、API契約と整合 | Phase 5 試験 |
| BD-019-TBD-011 | 低サンプル時の応答時間評価 | 第10.7節の候補 | 後半の導入前 |
| BD-019-TBD-012 | 監視 Lambda によるハッシュ再計算の要否 | 取得記録の確認結果を使う | 構築前 |
| BD-019-TBD-013 | CloudTrail の長期保存用証跡の採否 | 必要性と費用を評価する | 必要時 |

その他の未決は、構築前または該当機能の導入前に決める。

- Alarm の評価条件と重要度の正式値
- RDS メモリの換算方法、NFR-OPS-012 の通知要否
- 監視 Lambda のロググループ名
- CPU クレジットと DB 接続数の閾値
- 503の原因別分類はSTEP 8-G決定済み。具体的ログ突合手順は導入前
- ログ送信モード、SNS の暗号化
- ログ 30日への延長時期

### 22.3 要件トレーサビリティ

| 要件 ID | 適用 | 設計箇所 | テスト |
|---|---|---|---|
| NFR-OPS-001 | MVP必須 | 第13節 | ML-T11、T18 |
| NFR-OPS-002 | MVP必須。30日は改善目標 | 第8節、第9節 | ML-T01、T03、T13 |
| NFR-OPS-003 | 一次開発後半 | 第10.3節 MON-101〜104 | ML-T07、T24 |
| NFR-OPS-004 | 一次開発後半 | 第10.4節 MON-105、106 | ML-T07、T24 |
| NFR-OPS-005 | 一次開発後半 | 第10.5節 MON-107 | ML-T07、T12、T24 |
| NFR-OPS-006 | 一次開発後半 | 第10.6節 MON-108 | ML-T07、T12、T24 |
| NFR-OPS-007 | MVP必須 | 第12.2節 MON-001 | ML-T05、T08、T22 |
| NFR-OPS-008 | MVP必須 | 第20.3節 | 費用確認 |
| NFR-OPS-009 | MVP必須 | 第3節 | 文書確認 |
| NFR-OPS-010 | MVP必須 | 第13.2節、第13.5節 | ML-T10、T18、T23 |
| NFR-OPS-011 | MVP必須 | 第12.3節、第12.6節 MON-002、003A〜E、005 | ML-T06、T09、T16、T19〜T22、T24 |
| NFR-OPS-012 | 一次開発後半 | 第10.7節 MON-109 | ML-T04、T07 |
| NFR-AVL-001、002 | 改善目標 | 第14節 | ML-T14 |
| NFR-AVL-004 | MVP必須 | 第11節、第16.3節 | 文書確認 |
| NFR-AVL-005 | 手順は MVP必須 | 第16節、第17節 | ML-T12 |
| NFR-PER-005 | 改善目標 | 第10.7節 | ML-T04 |
| NFR-REC-001、003 | MVP必須 | 第12.3節、第12.8節 MON-004 | ML-T15、T17 |
| NFR-REC-002、004 | MVP必須 | 第12.5節 MON-005 | ML-T16 |
| NFR-REC-005 | MVP必須 | 第12.2節、第13.3節 | ML-T08、T17 |
| NFR-REC-007 | MVP必須 | RB-03 | BD-020 |
| NFR-SEC-005 | MVP必須 | 第19節 | 構築時確認 |
| NFR-SEC-007 | MVP必須 | 第8.4節 | ML-T02 |
| NFR-SEC-010 | 在庫履歴は MVP。認証・認可監査は D10 で MVP に含める判断。他は後半 | 第9.3節 | ML-T25、BD-014-TV-061〜065 |
| NFR-CICD-001、006 | MVP必須 | 第18.2節 | BD-020 |
| NFR-CICD-007 | MVP必須 | 第9.2節 | ML-T13 |
| NFR-CST-001〜003 | MVP必須 | 第13.2節、第20節 | ML-T18、費用確認 |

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

SNS Topic 自体の障害では通知が届かない。学習開始時の確認で補う。

### 22.5 完了条件

| 完了条件 | 本書での対応 |
|---|---|
| スコープ第9節の MVP必須と後半が一致する | 第4節、第22.3節。NFR-SEC-010 の差は BD-CHANGE-008 |
| 15項目の意思決定と D1〜D14 を反映 | 第3.2節、第3.3節 |
| 監視項目と Alarm 設定を確認できる | 第6節、第10節 |
| バックアップ失敗、未実施、RPO 超過、取得不能を区別 | 第12節 |
| 計画停止と予定外停止を区別 | 第13節、第14節 |
| 未決事項と変更管理対象を明示 | 第21節、第22節 |

旧版1.0の承認履歴を維持し、現行1.5もSTEP 8-G責任者Aで個別Approved。残存 TBD は後続工程へ引き継ぐ。AWS 構築、監視テスト、AWS 上の検証は未実施である。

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
| Scheduler から Lambda の呼び出し | https://docs.aws.amazon.com/lambda/latest/dg/with-eventbridge-scheduler.html |
| Scheduler メトリクス | https://docs.aws.amazon.com/scheduler/latest/UserGuide/monitoring-cloudwatch.html |
| Scheduler の再試行 | https://docs.aws.amazon.com/scheduler/latest/APIReference/API_RetryPolicy.html |
| Scheduler の DLQ | https://docs.aws.amazon.com/scheduler/latest/UserGuide/configuring-schedule-dlq.html |
| Lambda の非同期再試行 | https://docs.aws.amazon.com/lambda/latest/dg/invocation-async-error-handling.html |
| Lambda の Destination と DLQ | https://docs.aws.amazon.com/lambda/latest/dg/invocation-async-retain-records.html |
| Embedded Metric Format | https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch_Embedded_Metric_Format.html |
| SNS メトリクス | https://docs.aws.amazon.com/sns/latest/dg/sns-monitoring-using-cloudwatch.html |
| CloudTrail イベント履歴 | https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html |
| Parameter Store | https://docs.aws.amazon.com/systems-manager/latest/userguide/parameter-store-advanced-parameters.html |
| X-Ray SDK のサポート | https://docs.aws.amazon.com/xray/latest/devguide/xray-sdk-daemon-timeline.html |
| CloudWatch 料金 | https://aws.amazon.com/cloudwatch/pricing/ |
| SNS 料金 | https://aws.amazon.com/sns/pricing/ |
| Lambda 料金 | https://aws.amazon.com/lambda/pricing/ |
| EventBridge 料金 | https://aws.amazon.com/eventbridge/pricing/ |
| SQS 料金 | https://aws.amazon.com/sqs/pricing/ |

確認日は 2026-12-29 である。構築前に再確認する。

## BD-022 STEP 7-B（1.1-draft）

旧版1.0の監視方針は承認済み。本差分は責任者決定の反映。MVPのALBヘルス測定と後半のMON-108通知の区別を維持し、実試験は未実施。

## BD-022 STEP 8-B 要件照合（1.2-draft）

NFR1.0・スコープ0.5の承認済みD2/D3/D9/D10/D13等の記載と整合。必須の正常負荷試験での予期しないHTTP 5xx 0件（NFR-PER-001、STEP 8-B A）と、後半の5xx通知しきい値（NFR-OPS-005、5件/5分）は別判定であり、通知のMVP範囲を変更しない。当時の監視設計はDraft、設定・実行・費用は後続。

現行参照版は[基本設計レビュー記録の文書一覧](basic-design-review.md)を正とする。旧版の参照・承認履歴は当時の記録。本文の追加差分は個別承認待ち（Draft）。

## BD-022 STEP 8-C（1.3-draft）

ブラウザは同一オリジンの相対パス `/api/v1/*`、ALB は `/api/*` を FastAPI に振り分け、パス変換しない。必要な Next.js サーバー側通信は Docker Compose 内部ネットワークのサービス名（例 `http://backend:8000/api/v1`）を実行時設定で利用し、ALB を再経由しない。Cookie・CSRF・Origin/Referer・認証認可・no-store・Request ID の既決条件を維持し、認証情報は必要なものだけ伝達、ログに出さず、利用者別応答を共有キャッシュしない。具体的な呼出箇所・転送ヘッダー・設定名は実装前に確定（STEP 8-C A）。

VPC Flow Logs と Reachability Analyzer は初期の障害調査・疎通検証に必要な場合のみ利用を検討し、常時利用はインフラ改善工程へ回す。使用前に BD-023 で追加費用を確認し責任者が承認。既存の必須監視・疎通確認は維持する（STEP 8-C A）。

Session Manager 通常運用は Run As による限定 OS ユーザー（sudo・Docker ソケット・秘密参照・制御変更不可）。構築・緊急復旧時のみ InfraAdmin が管理者権限を使用し、対象・理由・証跡を記録。ユーザーが存在しない場合は拒否し、通常運用の ssm-user fallback は許容しない。Run As タグ/設定・権限昇格拒否・復旧経路を構築前に確認（BD-006-TBD-013、STEP 8-C A）。

Session Managerログ保管先・KMSの詳細はBD-006-TBD-007として構築前に責任者が判断し、認証認可90日・アプリ14日・独立監視継続を維持する。

## BD-022 STEP 8-E（2026-12-30）

認証認可監査90日、アプリログ14日、30日は改善候補。CLI実行主体・理由・環境の監査、秘密非出力。日次削除の失敗監視、保存期間は認証設計1.2に合わせる。

## BD-022 STEP 8-G（2026-12-30）

G-06〜09、D02/D05/D06/D09/D10 A反映。全5xx件数を維持、原因別分類、MON-002猶予条件とMON-004別判定、UTC定期集計S3保存。ML-T07/09/14/15/24で確認する。具体値・低サンプル評価・Session Managerログ/KMS・監視費用は責任者が従来の期限で決定。実試験なし。現行参照版は[レビュー記録](basic-design-review.md)。

## BD-022 STEP 9（2026-12-30）

既承認仕様の本文・要件ID・API契約・テスト実行状態は維持。ADR-001〜008は個別Accepted。過去のDraft/Proposedの記載、当初の版や起票前の記録は当時の履歴。現行参照は[基本設計レビュー記録](basic-design-review.md)、未決と実設定・実試験の区分は[設計指摘登録簿](design-issue-register.md)を正とする。

## BD-023 STEP 7（1.7）

BD-023 STEP 1〜6 責任者Aを反映（2026-12-31、STEP 7、責任者最終Aで正式承認）。既承認版・業務要件の承認履歴を維持し、BD-023差分を正式承認。詳細は [BD-023 検証手順と費用上限](aws-verification-plan.md)。通常4,500円到達時は追加裁量作業見合わせ、5,000円到達時は新規構築・通常起動No-Go。要求上限は税込5,000円以内のまま。Budgets通知は50/80/100%、90%は運用判定のみ。安全停止・保護費用は強制停止で切らない。最新東京公式単価の全件照合/実設定/実請求/実試験未完了、構築は別承認。
§20の旧試算は履歴。開始/終了・稼働中1hごと/費用増操作前に費用確認。独立監視1h・MON-003必須/005/006・CloudTrail/Budgets維持、MON-002/004は実停止確認条件のみ抑制。遷移猶予/停止忘れ/実設定は構築前TBD。RDS6日以内確認・自動再起動検知時書込み閉鎖・再停止判断。
