# INF-001 検証・意思決定記録

- Version: 0.2 / Status: Approved（2026-12-31 JST・責任者STEP 5全5件A、修正HEAD f544cbcdc0477c19f1261db284587aa1b8a926f5 の静的再検証合格。本タスク成果物の承認のみ）
- Date: 2026-12-31 JST
- 対象: [Issue #89](https://github.com/YuyaK0409/Inventory-Management--System/issues/89)、[版一覧](development-versions.md)、[再現手順](development-environment-setup.md)、[Phase 3計画](foundation-plan.md)、[ADR-010](../adr/ADR-010-development-quality-foundation.md)
- WBS 3.1 / Estimate 1.6h / Actual・開始終了日は未確定。作業ブランチをmainから分離し、Issue Openのままレビューする。

## 責任者の意思決定

| STEP | 選択 | 決定 |
|---|---|---|
| 2-1 | A | 承認済み主要系列を維持、互換性・セキュリティ検証済み具体版を固定 |
| 2-2 | A | Windows/PowerShell/Cursor、Docker Desktop WSL2 Linux amd64 |
| 2-3 | A | uv/Python3.14追加、既存3.13保持、Git/Node/Docker段階更新 |
| 2-4 | A | lock・具体版・digest・再現証跡管理 |
| 4-1 | A | 検証済み版採用、以後の更新は変更管理 |
| 4-2 | A | 技術版一覧、環境構築手順、検証記録をGitHub管理 |
| 4-3 | A | 未実装製品検査・正式lock・コンテナ検査を該当INFで引継ぎ |
| 4-4 | A | 専用ブランチ・文書・コミット・Push・PR・静的再検証承認 |
| 5-1 | A | 外部コマンド終了コード非0なら即時中断 |
| 5-2 | A | バージョン・同一lock SHA256の一致を明示判定、不一致なら失敗 |
| 5-3 | A | 一時証跡維持、正式lockはINF-003/004、証跡管理はINF-013 |
| 5-4 | A | PostgreSQL実接続/イメージ検査等を承認済み後続INFへ引継ぎ |
| 5-5 | A | 修正・再検証合格後、新規3文書・既存3文書の今回差分を正式承認（マージ/Issue Close除外） |

## 検証対象・証跡

2026-12-31 JST、学習者本人のWindows PowerShell出力を確認し、公開可能な概要をIssue #89のSTEP 1〜3-6に逐次保存。手順失敗も履歴に残す。AIは本人のPC上で直接コマンドを実行していない。基盤・製品リポジトリ未構築のため一時プロジェクトと公式イメージの検証対象をlockハッシュ/イメージdigest/具体版で識別する（製品コミットSHAは対象外）。この文書PRの対象HEAD SHA・差分・静的検証結果はコミット後のPRコメントとIssueに記録する。元のコマンド出力は本人のチャット提示、個人情報を除いた概要をIssueと本書に保存。生ログ全文の別保管や再閲覧実証は未確認、正式テスト証跡管理はINF-013。

## ホスト・互換性実測（STEP 1〜3）

| ID | 検査・期待 | 実測結果 | 判定 |
|---|---|---|---|
| H01 | OS/WSL/WinGet確認 | Windows 11 Home 64-bit Build 26300、WSL 2.3.26.0 kernel 5.15.167.4-1、Ubuntu/docker-desktop WSL2、WinGet 1.30.320 | PASS |
| H02 | Git、uv、Python旧版保持と新規版 | Git 2.56.1.windows.2、uv 0.14.0、通常Python 3.13.14、uv管理3.14.11 | PASS |
| H03 | Node/npm通常CLI | Node v24.24.0、npm 11.21.3（旧ユーザー側11.2.0との不一致解消） | PASS |
| H04 | Docker Engine接続・Compose版 | Desktop 4.103.0、Engine/CLI 29.10.2 API1.57、Compose 5.8.1、desktop-linux、client windows/amd64、server linux/amd64 | PASS |
| V01 | Docker hello-world起動 | pull・Hello from Docker!、amd64、Digest sha256:8c1bdbe92e92a6c632bd8ece95b3547a40c7607df1e44fd91f649a030a4abdd1 | PASS |
| V02 | PostgreSQL公式イメージ取得・版起動 | 17.12 (Debian 17.12-1.pgdg13+1) / RepoDigest一覧参照、--network noneで版実行 | PASS（DB接続対象外） |
| V03 | Windows Python指定依存解決・import | CPython 3.14.11、18 packages導入、FastAPI/Pydantic/SQLAlchemy/Alembic/Psycopgの指定5版一致、PASS | PASS |
| V04 | Node/Next依存制約とCLI | Next engines.node >=20.9.0、React peer ^19.0.0等、React DOM peer ^19.3.0、指定版解決とNext CLI 16.5.3 | PASS |
| V05-1 | Windows npm ci・lock不変 | 22 packages追加、23監査、Next/React/React DOM前後一致、npm audit --omit=dev 0件、同一SHA256 | PASS |
| V05-2 | Windows uv.lock・新規.venv・import・check | 19 packages resolve、18 install、5版一致、PASS、uv lock --check正常・同一SHA256 | PASS（初期化失敗から再試験） |
| V06 | Windows Python監査、lock不変 | pip-audit 2.10.1 strict指定.venv、No known vulnerabilities found、終了0、同一SHA256 | PASS |
| V07-1 | Linux Pythonイメージ取得/版/arch/digest | Python 3.14.11、linux/amd64、RepoDigest一覧参照 | PASS |
| V07-2 | Linux uv locked sync・import・lock一致 | uv 0.14.0、CPython 3.14.11、19 resolve/17 install、5版assert一致、PASS、lock --check、終了0、Linux/Windows前後同一SHA256 | PASS |
| V07-3 | Linux Node/npmイメージ取得/版/arch/digest | Node v24.24.0/npm11.21.3、linux/amd64、RepoDigest一覧参照 | PASS |
| V07-4 | Linux npm ci・CLI・監査・lock一致 | 23追加/24監査、直接依存3版一致、CLI16.5.3、npm audit 0件、終了0、Linux/Windows前後同一SHA256 | PASS |
| V07-5 | Linux Python依存監査・lock一致 | 19 resolve/17 install、pip-audit 2.10.1 strict指定.venv、No known vulnerabilities found、終了0、同一SHA256 | PASS |

## 証跡識別値

| 対象 | 実測 SHA256 / RepoDigest |
|---|---|
| 一時uv.lock（Windows/Linux） | 2C0B45058F2C79BD8CFD180E036970DF75F32EEFFAB311C62E58F46C129A4B1A |
| 一時package-lock.json（Windows/Linux） | 3ABF1FE38695F9B73DAA074531F2C6FFD8149CA5D008B12174B67F8B4C650DAA |
| Python 3.14.11-slim | sha256:6d1ef73b35eb9aa9e2e268517bc82e2e8ec7a74dbac397b46c70b020331084d0 |
| Node 24.24.0-slim | sha256:57701ab7c5e907b8a28c043c4ae5dad66156fc2016bc05602f07d688cf2c0202 |
| PostgreSQL 17.12 | sha256:00bac32e99d4924150fa2a55aa5ae7ef0cea493b04f9484af55219ca20152a57 |

Linux sha256sumとPowerShell Get-FileHashの16進大文字小文字の違いは同値。ロック全文は本人の一時フォルダ内で検証し未提供、製品lockをコミットしたとはしない。

## 指摘・再試験・制限

- Docker初回接続エラーはDesktop起動後解消。更新後4.103.0で再確認合格。
- npm旧版優先問題は実体照合後11.21.3で通常CLI再確認合格。npm 12更新通知は未承認majorのため不採用。
- uv init --bare --python 3.14.11 --no-vcs はuv 0.14.0で不正引数、後続pyproject/lock不在。--no-vcs削除し新規.venv・locked syncを再試験、V05-2合格。
- Python Windows18/Linux17の導入数差は実測一覧でtzdataのLinux未導入を確認。Node Windows22/Linux23の追加数差は実測記録、プラットフォーム依存等の可能性はあるが全内訳は未確認。直接版・lock・CLI合格を確認し、製品lockでINF-003/004再検証。
- pip root警告とpip/npm更新通知は一時コンテナでの検証中に発生。製品の非root・脆弱性・更新要件は別。
- 依存監査は当日の既知脆弱性に限定。公式イメージ全体、OS、DB接続、RDS対応、製品アプリのセキュリティを合格としない。

## 未実施・引継ぎ（責任者STEP 4 A）

| 未実施 / 残存事項 | 理由・再確認工程 | 担当 |
|---|---|---|
| 正式pyproject/uv.lock、型・health・実アプリ起動 | 未実装。INF-003/008 | 実装担当・責任者 |
| 正式package.json/package-lock、TypeScript版、strict・ビルド・health | 未実装。INF-004/009 | 実装担当・責任者 |
| PostgreSQL image OS/arch inspectの明示出力、実接続・マイグレーション・結合 | 現状は版バイナリのみ。INF-005/010 | 実装担当 |
| Compose構成、非root、DB非公開、環境設定 | 未作成。INF-006/007 | 実装担当 |
| 正式な証跡の保管・再閲覧、公開情報管理 | INF-013/016、本人の証跡保管先の実証 | 責任者/QA |
| CI、正式依存/コンテナ/秘密検査、SBOM/Provenance/attestation | 未構築。INF-014〜016で必須ゲート実証 | 実装担当/QA/責任者 |
| クリーン再構築・基盤受入、全体移行 | INF-017とPhase 2Bの別ゲート | 責任者 |
| 実績工数・開始終了日 | 未確定。完了処理時に本人確認、1.6hは見積のみ | 責任者 |

業務要件・RTM・設計OpenAPI、AWS設定・実検証・契約プラン・Phase 4移行は本タスク対象外。RTMの既存Not Run/N/Aを維持。AWS実行・契約変更・mainマージ・Issue Closeは未承認・未実施。完了条件は責任者最終レビューとPR静的再検証通過、別途マージ・完了処理の指示。INF-002は前提INF-001完了まで着手しない。

## STEP 5 最終横断レビュー・指摘対応（2026-12-31 JST）

レビュー対象HEAD `21f35f8cc393771047f80c0c5ce73b1e46ad34b0`、[PR #106レビュー](https://github.com/YuyaK0409/Inventory-Management--System/pull/106#issuecomment-8255535141)。責任者全5件A。旧実測・失敗履歴を維持し、以下は手順改善であって本人の再実行結果ではない。

| 指摘 | 反映内容 |
|---|---|
| R01 中 | Windows PowerShell 5.1用の外部コマンド終了コード即時確認、各必須検証のthrowによる中断、Linux set -eu |
| R02 中 | Windows/Linux共通Python・Node実依存版判定、CLI・digest照合、同一lock SHA256前後及びWindows/Linux間照合、不一致非0 |
| R03 低 | 一時lock全文/生ログ別保管は未確認。既存Issue/PR・hash証跡を保持、正式lock INF-003/004、保管・再閲覧実証 INF-013 |
| R04 低 | PostgreSQL OS/arch明示inspect・DB接続/migrationはINF-005、製品スキャンはINF-015。未実施はNot Run |
| R05 低 | 3新規文書・既存3文書の今回差分のみ正式承認、版履歴・対象SHA・コミット後静的検証はPRに記録。従前Approved/ADR-010 Accepted維持 |

修正版手順は静的検証対象。実際のWindows PowerShell・Docker・ネットワーク依存の通し実行は本人PC上で未実施であり、STEP 3実測と混同しない。F02初期文書PRの限定運用、CI未構築(Not Run)、正式製品lock・OS/イメージ/業務検査の未実施を維持。INF-002はINF-001完了・別途着手判断後。Actual/開始終了日は未確定、見積1.6h維持。

| 版 | 内容 |
|---|---|
| 0.1 | STEP 4 全4件A・本人実測、初回PR・静的検証 |
| 0.2 | STEP 5 全5件A・R01〜R05対応、承認対象差分と未実施を明示 |

## STEP 5 正式承認記録（2026-12-31 JST）

責任者のSTEP 5全5件Aにより、修正HEAD `f544cbcdc0477c19f1261db284587aa1b8a926f5`（PR #106）の再取得・6文書照合・変更範囲・main不変・版判定/lock/digest失敗条件の静的確認を通過。Python/Nodeの判定スクリプトは学習者環境ではなく検証用の模擬データで正常版合格・不一致拒否を確認し、Linuxシェル2断片は sh -n で構文合格。PowerShell実ランタイムは利用不可のため、修正版PowerShellおよびDocker・ネットワーク依存・監査の通し実行はNot Run。既存STEP 3本人実測の判定を変更しない。CI workflow未構築はNot Run（F02限定管理）。

| 承認対象 | 版・状態 |
|---|---|
| 技術バージョン一覧 | 0.2 Approved |
| 開発環境構築・再現手順 | 0.2 Approved |
| 検証・意思決定記録 | 0.2 Approved |
| 開発基盤構築計画 | 1.1 Approved（INF-001差分） |
| プロジェクト計画 | 1.8 Approved（INF-001差分） |
| ADR-010 | 既存Accepted維持、INF-001付記Approved |

旧承認履歴を維持し、承認後の最終HEAD取得照合はPRコメントとIssue #89へ記録する。WBS/RTM/OpenAPI/既承認環境設計/AGENTS・AWS制約・計画1.6h/実績未確定を変更しない。成果物承認は正式製品検証・Phase 3全体/Phase 4移行・mainマージ・Issue Closeの承認ではない。INF-001完了処理まではINF-002未着手。
