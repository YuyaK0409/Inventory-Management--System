# INF-003 FastAPI開発基盤の検証記録

- Version: 0.2 Approved（2027-01-01 JST）
- 管理: [Issue #91](https://github.com/YuyaK0409/Inventory-Management--System/issues/91)
- Base: `b604aaac5746429f73eb504d3a42985d1dc35efb`（INF-002マージ後のmain）
- 検証対象: STEP 3実装差分。最終対象SHA・リモートblob照合はPR記録を正とする。
- 参照: [構築計画](foundation-plan.md)、[開発バージョン](development-versions.md)、[開発ルール](development-rules.md)、[ADR-010](../adr/ADR-010-development-quality-foundation.md)、[設計OpenAPI](../02_basic_design/openapi.yaml)、[API設計](../02_basic_design/api-design.md)。

## 意思決定と実装範囲

責任者STEP 2全6件A：モジュラーモノリス最小構成、INF-001具体版と正規lock、既承認health契約、Uvicorn開発起動、初期品質検証、専用ブランチ/Draft PR管理。本実装はAWS非依存部分に限定。DB未構築時503。正常はテスト用依存差し替えのみ。実DBの確認・接続/クエリ予算・キャンセル/タイムアウト実証はINF-005/006。asyncio timeout 4秒は協調的async probeの初期ガードであり、実DB5秒未満保証ではない。例外は安全側に倒し本文・秘密情報を返さない。BLE001はhealthの当該行だけ理由付きで除外。他のLintは無効化しない。汎用500初期処理は最小Problem形式で詳細を公開せずサーバー生成Request IDを付与。認証・入力/業務エラーの正式統一は後続実装。

## 依存と環境

検証環境：隔離Linux/amd64、uv 0.14.0、通常CPython 3.14.11。INF-001のFastAPI 0.170.8 / Pydantic 2.14.4 / SQLAlchemy 2.1.10 / Alembic 1.20.1 / Psycopg[binary] 3.3.11を維持。追加候補はPyPIの公開メタデータで版・対応Pythonを確認し、Uvicorn 0.58.0、Ruff 0.17.8、mypy 2.5.0、pytest 9.2.0、HTTPX 0.29.0を直接依存として固定。2027-01-01 JST時点の解決・実行・監査結果に基づくSTEP 3候補で、最終承認はSTEP 5。正式品質ルールはINF-008、他の承認済み版を上書きしない。

正式製品lock（新規生成・PyPI）SHA256:
`2e7b709584cb2d5d71802430f8b57ef39e1aabbdafed8ca339484270329c9dc0`（生成→初回クリーン同期→検査→再確認で一致）。37パッケージ解決、Linuxで34パッケージインストール。OS条件付き依存あり。検証用一時lockではない。

## STEP 3 初期検証

| ID | コマンド・観点（backend/、Linux） | 期待 | 実結果 |
|---|---|---|---|
| V01 | uv lock / uv sync --locked --python 3.14.11 / uv lock --check | 依存解決・lock維持 | Pass、SHA256一致 |
| V02 | uv run --locked ruff check app tests | 違反0 | 初回BLE001指摘、理由付き局所対応後Pass |
| V03 | uv run --locked ruff format --check app tests | 整形差分0 | 初回1ファイル指摘、整形後9/9 Pass |
| V04 | uv run --locked mypy app tests | 型エラー0 | Pass、9 source files |
| V05 | uv run --locked python -m pytest -q | 基本契約全成功 | Pass、9件。HTTPX/TestClient非推奨警告1件（下記） |
| V06 | uv run --locked python -m compileall -q app tests | 構文検査成功 | Pass |
| V07 | Uvicorn実プロセスをloopbackの空きポートで起動、HTTP GET | 未構築503/空本文/no-store/UUID/Cookieなし、docs/OpenAPI JSON 200 | Pass、起動/応答/停止確認。Swagger UIのブラウザ表示は未検証 |
| V08 | uv tool run --python 3.14.11 --from pip-audit==2.10.1 pip-audit --strict --path .venv/lib/python3.14/site-packages | 既知脆弱性なし・終了0 | Pass、No known vulnerabilities found（当時のインストール済みruntime/dev依存に限定） |

V05内訳：未構成503、正常代替200、異常代替503、例外503、短縮したtimeoutで503、Request ID一意/入力値無視、404 Request ID、生成health schemaの応答・ヘッダー、汎用500最小Problemの計9件。実設計の全37操作比較・実DBの試験ではない。V07の成功はプロセスのHTTP起動のみであり、ALB readiness成功ではない。

## 未実施・引継ぎ

| 項目 | 状態・理由 | 解消先 |
|---|---|---|
| Windows/Cursor実機と正式lockのWindows再現 | Not Run（隔離Linuxのみ） | INF-003 STEP 4で責任者実行 |
| HTTPX/TestClient非推奨警告 | pytest成功、StarletteDeprecationWarning 1件。警告非抑制、httpx2無断導入なし | STEP 4/5レビュー、INF-008で互換性と対応決定 |
| 実DB／接続不能/実遅延／5秒未満 | Not Run（DB未構成） | INF-005/006 |
| コンテナ、環境変数、正式品質ゲート | Not Run（未構築） | INF-006/007/008 |
| 全操作のOpenAPI・生成型、業務/実認証 | Not Run（未実装） | INF-011、Phase 4 |
| CI＋正式秘密・履歴／イメージスキャン | Not Run（未構築） | INF-014/015/016 |
| 本番公開・AWS・契約変更・CD | 対象外 | 別承認 |

F02限定移行期間：適用可能検証の失敗・必須未実施・証跡不足・レビュー未解消はマージ不可。未検証をPassにしない。責任者レビュー・成果物正式承認・mainマージ・Issue Closeは未実施。WBS・RTM・既承認ADR/設計正本は変更しない。

## STEP 4 Windows実測・レビュー（2027-01-01 JST）

対象HEAD `3d64d35e147f6528bf552fa623db58f4ecb481e0`。責任者提供のPowerShell出力と確認回答に基づく。Windows/x86_64、uv 0.14.0 / Python 3.14.11、専用clone。

| ID | Windows実測 | 判定 |
|---|---|---|
| W01 | 対象ブランチ/HEAD一致、git status空、Python位置・版一致 | Pass |
| W02 | uv sync --locked 37解決/36 install、lock --check、生成・同期前後のSHA256全値一致 | Pass |
| W03 | Uvicorn loopback:8000起動、/docs・/openapi.json 200、責任者Swagger UI視認・停止確認済み | Pass |
| W04 | GET health 503、空本文（Content-Length 0）、no-store、UUID、Set-Cookieなし | Pass（未構成時応答のみ） |
| W05 | Ruff違反0、format9/9、mypy9/9、pytest9/9・0.65s、警告1件 | Pass（フォルダ外実行エラーはbackend移動後に解消） |
| W06 | pip-audit 2.10.1 --strict、既知脆弱性0・終了0、compileall終了0 | Pass |
| W07 | 最終lock --check成功、HEAD同一、git status空、ハッシュ表示は省略。初期・同期後の全SHA256がLinuxと一致 | Pass（最終表示の全値は未提示） |

Cursor/EditorConfigの動作自体は未確認。Git改行・正規lockとCursor機能検証は別。R01再現：隔離Linux実Uvicornで架空診断文字列を未処理例外として注入し、HTTP500本文非出力Pass、サーバーログ非出力Fail。実秘密なし。R02: Linux/Windows双方のHTTPX/TestClient非推奨警告。R03: 起動・作業ディレクトリ・失敗停止・証跡明確化。R04: DB未構成503、正規設計と生成schema分離、未実施を後続へ引継ぎ。レビュー詳細は[PR #108 STEP 4](https://github.com/YuyaK0409/Inventory-Management--System/pull/108#issuecomment-8272310886)。

## STEP 5 修正・再検証（2027-01-01 JST）

責任者全5件A：①例外ログを安全化、②現行HTTPX/TestClient維持・警告非抑制でINF-008へ、③Windows実測と手順統合、④残存事項を既存後続へ、⑤修正再検証合格なら成果物・具体版の正式承認。責任者がSwagger UI画面表示・開発サーバー停止を確認済みと回答。

| 指摘 | 修正 |
|---|---|
| R01 | 純ASGIのHTTP境界でRequest IDを生成し応答前の未処理例外を捕捉。固定Problem 500・相関ID・no-storeだけ返し、元例外をUvicornに再送出せず安全な固定ログ。応答開始後は二重応答せず、原例外連鎖を非表示にして安全な例外で中断。非HTTP・キャンセルは握りつぶさない。試験専用ルートで実Uvicornのレスポンス・ログを回帰検証。通常のHTTPエラー/health契約を維持。 |
| R02 | 依存固定を保持。警告1件を残し、正式品質基盤INF-008で互換性・対応を再判断。 |
| R03 | READMEにrepo/backend位置、対象SHA確認、コマンド終了コードで停止、lock全値表示、開発限定・停止確認、Windows/ Linux実績・未確認の区別。 |
| R04 | DB/Compose/正式品質/契約/セキュリティ/CIを後続へ引継ぎ。設計OpenAPI、RTM、WBS、ADR-010変更なし。 |

隔離 Linux/x86_64、uv 0.14.0 / CPython 3.14.11、修正後の新規venvで以下を実測。対象リモートSHAはPR再検証記録を正とする。

| ID | 検証 | 実結果 |
|---|---|---|
| S01 | uv sync --locked --python 3.14.11 / uv lock --check | Pass、37解決/34 install、lock SHA256元値と一致 |
| S02 | uv run --locked ruff check app tests / ruff format --check app tests | Pass、10/10整形 |
| S03 | uv run --locked mypy app tests | Pass、10 source files |
| S04 | uv run --locked python -m pytest -q | Pass、11件。既存9件（500/ログ検査強化）＋実Uvicorn回帰1件＋応答開始後ASGI試験1件。警告1件（HTTPX/TestClient） |
| S05 | uv run --locked python -m compileall -q app tests | Pass |
| S06 | 実Uvicornの試験用500ルート・架空診断値 | Pass、固定500/相関ID/no-store、本文および実プロセスログに架空診断値なし、安全な相関ログあり |
| S07 | 応答開始後の試験ASGIエラー | Pass、二重HTTP開始なし、元例外文字列なし、安全な中断と相関ログ |
| S08 | 実Uvicorn loopback起動、health503/空本文/no-store/UUID/Cookieなし、docs/OpenAPI JSON 200＋UUID、停止 | Pass |
| S09 | pip-audit 2.10.1 --strict（新規venvのruntime/dev） | Pass、既知脆弱性0・終了0 |
| S10 | uv.lock全SHA256・差分範囲・関連文書・リモートblob照合 | lock SHA256 `2e7b709584cb2d5d71802430f8b57ef39e1aabbdafed8ca339484270329c9dc0` 不変。差分・照合結果はPR記録を参照。 |

Windowsの実測はSTEP 4の修正前HEAD。修正後のコードと追加2テストはLinuxで再検証し、Windowsでの再実行はNot Run（責任者PCで次回実行、INF-008への引継ぎ）。実DB接続なし。S06/S07は初期HTTP境界のみで、アクセスログの包括的なマスキング・非HTTP・本番ストリーミング/業務例外は後続。各後続工程で未実施を合格扱いしない。CI未構築F02限定であり、本番品質ゲート終了・リリースGoではない。

### 残存事項・解消工程（STEP 5）

| 項目 | 状態・対応 |
|---|---|
| Windows Swagger UI・停止 | STEP 4対象HEADで責任者確認済み |
| 修正後Windowsの再実行、Cursor/EditorConfig実動作 | Not Run、責任者PC次回・INF-008（Windows初期版のlock・実行結果はPass） |
| HTTPX/TestClient警告 | Linux/Windows初期版およびLinux修正版で1件、現行版維持、警告非抑制。INF-008に対応判断を引継ぎ |
| DB実接続・接続失敗・実タイムアウト・5秒未満 | Not Run、INF-005/006 |
| 開発環境・docs制御・Compose・環境変数 | Not Run、INF-006/007 |
| 正式テスト品質、実DB結合、契約・生成型 | Not Run、INF-008/010/011 |
| 証跡管理・CI・正式スキャン・ゲート | Not Run、INF-013/014/015/016 |
| 包括的業務エラー・ログマスキング/監視/実認証・AWS・CD | 後続実装・別承認 |

## STEP 5 正式承認（2027-01-01 JST）

責任者STEP 5全5件Aにより、R01〜R04を修正・引継ぎし、修正HEAD `0eafbafb623e023ca25f6f49c6141229bd328724` の適用可能Linuxクリーン再検証（S01〜S10、11/11テスト、実Uvicorn内の架空診断値の本文・ログ非出力、応答開始後の安全な中断）合格、PR差分15/15・ローカル検証済みblob SHA15/15一致・main不変を確認した。よってINF-003の開発基盤成果物（コード、正式lock、初期品質設定、README、検証記録）と固定具体版を正式承認。本承認はこの修正コミットおよび承認文書追記差分の範囲とし、最終HEAD照合はPR #108の承認記録を正とする。[技術バージョン一覧](development-versions.md)のINF-003追記を参照。Windows修正前実機検証と責任者Swagger UI/停止確認はPass、修正後Windows再実行はNot Runと明示（次回責任者PC・INF-008）。HTTPX警告は承認済み引継ぎ、未構築実DB/契約統合/CI等はNot Run。既承認の基盤計画・設計正本・RTM・ADR/WBS変更なし、Phase 3全体/Phase 4移行やリリース承認ではない。F02限定運用、個別マージ承認・Issue Closeは別途。PR Draft、Issue Open、実績・終了日未確定、main/保護設定/AWS/契約変更/CDなし。
