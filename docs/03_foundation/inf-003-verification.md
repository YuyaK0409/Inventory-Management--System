# INF-003 FastAPI開発基盤の検証記録

- Version: 0.1 Draft（2027-01-01 JST）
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
