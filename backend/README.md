# Backend

INF-003で FastAPI の初期基盤を構築します。業務API・認証・実DB・Docker・正式CIは未構築です。

## 起動・停止

Windows PowerShell / Cursor のリポジトリルートから実行します。INF-001の指定版（uv 0.14.0、CPython 3.14.11）を用います。各ネイティブコマンドの終了コードを確認し、失敗したら次へ進まないでください。

```powershell
Set-Location backend
uv --version
uv python find 3.14.11
uv sync --locked --python 3.14.11
uv run --locked uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

別の PowerShell で `curl.exe -i http://127.0.0.1:8000/api/v1/health` を実行します。DB未構築の初期状態では **503、空本文、Cache-Control: no-store、X-Request-ID（UUID）** が期待結果です。503を運用readiness合格とはみなしません。ブラウザで `http://127.0.0.1:8000/docs` を開くと開発用Swagger UI、`/openapi.json` で実装生成スキーマを確認できます。設計正本は [OpenAPI](../docs/02_basic_design/openapi.yaml) であり上書きしません。Ctrl+Cで開発サーバーを停止します。外部公開・本番のdocs制御はINF-006/007以降の環境設計で管理します。

## 初期検証

```powershell
uv lock --check
uv run --locked ruff check app tests
uv run --locked ruff format --check app tests
uv run --locked mypy app tests
uv run --locked python -m pytest -q
uv run --locked python -m compileall -q app tests
uvx --python 3.14.11 pip-audit@2.10.1 --strict --path ".venv\Lib\site-packages"
```

Linuxでは監査パスを `.venv/lib/python3.14/site-packages` とします。同期前後の `uv.lock` SHA256が一致すること、必須コマンドが終了コード0となることを確認します。テスト用の依存差し替えで200を確認し、実DBの成功はINF-005/006で検証します。

## 構成・制約

- app/main.py：アプリ起点、app/api/v1：バージョン付きルーティング、app/core：共通処理。
- tests/：初期health契約テスト。migrations/：INF-005で整備。
- pyproject.toml / uv.lock / .python-version：正規依存・Python固定。実環境設定や秘密値はコミットしない。
- 本基盤のテストは製品の業務・認証・実DB・SLOの合格を意味しない。Ruff/mypy/pytestの正式品質ゲートはINF-008、契約統合はINF-011、CIはINF-014で構築。

参照：[開発ルール](../docs/03_foundation/development-rules.md)、[技術バージョン一覧](../docs/03_foundation/development-versions.md)、[INF-003検証記録](../docs/03_foundation/inf-003-verification.md)。
