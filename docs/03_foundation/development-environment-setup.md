# INF-001 開発環境構築・再現手順

- Version: 0.1 / Status: Draft（STEP 5最終レビュー待ち）
- Date: 2026-12-31 JST
- 対象: Windows PowerShell / Docker Desktop WSL2 Linuxコンテナ。詳細版・digestは[版一覧](development-versions.md)、実測は[検証記録](inf-001-verification.md)、管理は[Issue #89](https://github.com/YuyaK0409/Inventory-Management--System/issues/89)。

## 1. ホストの事前確認・導入

既存環境・Dockerのcontextごとの資産・他プロジェクトへの影響を先に確認する。既存Python 3.13やDocker資産を削除・Factory Resetしない。インストーラ・提供元・版を公式資料で照合し、責任者判断のもとで個別更新・再起動する。指定版が入手不可の場合は停止し、無断で代替版を選ばない。以下は導入・再現用の手順であり、この文書自体を新規端末で通し実行した記録ではない。

~~~powershell
Get-CimInstance Win32_OperatingSystem | Select-Object Caption, Version, BuildNumber, OSArchitecture
wsl --version
wsl -l -v
winget --version
docker context ls
docker ps -a
docker images
docker volume ls
~~~

- Git: [Git for Windows公式](https://git-scm.com/download/win) の指定版を導入しgit --versionで確認。
- uv: [公式インストール](https://docs.astral.sh/uv/getting-started/installation/) に従いWinGetの指定パッケージを確認して導入。入手元・版の照合を先行する。
- Node: [公式配布アーカイブ](https://nodejs.org/en/download/archive/v24.24.0) のWindows x64版を導入。npm通常CLIが同梱版と異なる場合はwhere.exe npm / Get-Command npm -All、同梱・ユーザー領域のpackage.jsonを比較する。変更が必要な場合に限りprefixを確認し責任者承認のもとユーザー側npmを指定版に更新する。他グローバル依存/PATHは不要に変えない。
- Docker: [Windows導入要件](https://docs.docker.com/desktop/setup/install/windows-install/) と[リリースノート](https://docs.docker.com/desktop/release-notes/)を確認し、指定Desktop版へ個別更新。Docker Desktop起動後、desktop-linuxとWSL2でLinux Engine接続を確認する。

~~~powershell
winget show --id astral-sh.uv -e --version 0.14.0 --source winget
winget install --id astral-sh.uv -e --version 0.14.0 --source winget
~~~

PowerShellを再起動し、通常CPythonを追加して版を確認する。

~~~powershell
git --version
uv --version
python --version
uv python install 3.14.11
uv run --no-project --python 3.14.11 python --version
node --version
npm --version
docker version
docker compose version
wsl -l -v
~~~

## 2. Windows一時プロジェクトでの検証用lock生成・再現

本節は製品リポジトリではなく専用一時フォルダ用。エラー・版不一致・監査検出時は停止する。初回生成はその時点のレジストリ解決に依存するため、過去のlockと同じハッシュになる保証はない。再現性の検査は**同一lockの前後一致**と既存lockからのクリーンインストールで行う。正式な製品lockはINF-003/004で生成・コミットし再検証する。既存検証lockの全文はリポジトリに提供されていないため、ハッシュと実測結果のみ記録する。

### Python

~~~powershell
$pythonPath = Join-Path $env:TEMP "inf001-python-smoke-$([guid]::NewGuid().ToString('N'))"
New-Item -ItemType Directory -Path $pythonPath -ErrorAction Stop
Set-Location -LiteralPath $pythonPath -ErrorAction Stop
uv init --bare --python 3.14.11
Get-Content pyproject.toml
uv add --no-sync "fastapi==0.170.8" "pydantic==2.14.4" "sqlalchemy==2.1.10" "alembic==1.20.1" "psycopg[binary]==3.3.11"
uv lock
Get-FileHash uv.lock
uv sync --locked --python 3.14.11
uv run --locked --python 3.14.11 python -c "import fastapi, pydantic, sqlalchemy, alembic, psycopg; print(fastapi.__version__, pydantic.__version__, sqlalchemy.__version__, alembic.__version__, psycopg.__version__); print('PASS')"
uv lock --check
uvx --python 3.14.11 pip-audit@2.10.1 --version
uvx --python 3.14.11 pip-audit@2.10.1 --strict --path ".venv\Lib\site-packages"
$LASTEXITCODE
Get-FileHash uv.lock
~~~

期待: 5ライブラリの版一覧一致、PASS、監査既知脆弱性0、終了コード0、lock前後ハッシュ一致。uv 0.14.0では初期化時に --no-vcs を付けるとエラーになるため使用しない。

### Node / Next.js

~~~powershell
$nextPath = Join-Path $env:TEMP "inf001-next-smoke-$([guid]::NewGuid().ToString('N'))"
New-Item -ItemType Directory -Path $nextPath -ErrorAction Stop
Set-Location -LiteralPath $nextPath -ErrorAction Stop
npm init -y
npm install --save-exact next@16.5.3 react@19.3.0 react-dom@19.3.0
npm ls --depth=0
Get-FileHash package-lock.json
npm ci
npm ls --depth=0
.\node_modules\.bin\next.cmd --version
npm audit --omit=dev
$LASTEXITCODE
Get-FileHash package-lock.json
~~~

期待: Node v24.24.0/npm 11.21.3、3直接依存の版・CLI一致、npm ci成功、監査既知脆弱性0、終了コード0、同一lock前後一致。Next.jsアプリ本体のビルドはINF-004。

## 3. Linuxコンテナでの検証

Docker Desktopの起動確認後に公式イメージを取得。以下は学習用ローカル実行で、AWS・CD操作は含まない。タグで取得した参照のdigestが[版一覧](development-versions.md)と不一致の場合は停止し、責任者確認を行う。実行時に固定digestを指定する。既存データ削除や永続DB作成はしない。

~~~powershell
docker run --rm docker.io/library/hello-world:latest
docker pull docker.io/library/postgres:17.12
docker pull docker.io/library/python:3.14.11-slim
docker pull docker.io/library/node:24.24.0-slim
docker image inspect docker.io/library/postgres:17.12 --format '{{json .RepoDigests}}'
docker image inspect docker.io/library/python:3.14.11-slim --format '{{json .RepoDigests}}'
docker image inspect docker.io/library/node:24.24.0-slim --format '{{json .RepoDigests}}'
docker image inspect docker.io/library/python:3.14.11-slim --format '{{.Os}}/{{.Architecture}}'
docker image inspect docker.io/library/node:24.24.0-slim --format '{{.Os}}/{{.Architecture}}'
docker image inspect docker.io/library/postgres:17.12 --format '{{.Os}}/{{.Architecture}}'
docker run --rm --network none --entrypoint postgres docker.io/library/postgres@sha256:00bac32e99d4924150fa2a55aa5ae7ef0cea493b04f9484af55219ca20152a57 --version
~~~

PostgreSQLのOS/arch inspectは再現手順として追記した確認で、元の実測ログでは未提示。hello-world:latestは単発疎通の例外。

### Python Linux

先ほどの $pythonPath に以下の内容の linux_smoke.py をASCIIまたはUTF-8で保存する（実施時はPowerShell here-stringとSet-Contentで作成）。

~~~python
import sys
import fastapi
import pydantic
import sqlalchemy
import alembic
import psycopg

print("Python:", sys.version)
print("FastAPI:", fastapi.__version__)
print("Pydantic:", pydantic.__version__)
print("SQLAlchemy:", sqlalchemy.__version__)
print("Alembic:", alembic.__version__)
print("Psycopg:", psycopg.__version__)
assert sys.version_info[:3] == (3, 14, 11)
assert fastapi.__version__ == "0.170.8"
assert pydantic.__version__ == "2.14.4"
assert sqlalchemy.__version__ == "2.1.10"
assert alembic.__version__ == "1.20.1"
assert psycopg.__version__ == "3.3.11"
print("PASS")
~~~

~~~powershell
$pythonImage = "docker.io/library/python@sha256:6d1ef73b35eb9aa9e2e268517bc82e2e8ec7a74dbac397b46c70b020331084d0"
docker run --rm --network none $pythonImage python --version
Get-FileHash "$pythonPath\uv.lock"
docker run --rm --mount "type=bind,source=$pythonPath,target=/source,readonly" $pythonImage sh -c 'set -eu; python -m pip install uv==0.14.0; uv --version; mkdir -p /tmp/smoke; cp /source/pyproject.toml /source/uv.lock /tmp/smoke/; cd /tmp/smoke; sha256sum uv.lock; uv sync --locked --python /usr/local/bin/python; uv run --locked --python /usr/local/bin/python python /source/linux_smoke.py; uv lock --check; sha256sum uv.lock'
$LASTEXITCODE
Get-FileHash "$pythonPath\uv.lock"
docker run --rm --mount "type=bind,source=$pythonPath,target=/source,readonly" $pythonImage sh -c 'set -eu; python -m pip install uv==0.14.0; mkdir -p /tmp/smoke; cp /source/pyproject.toml /source/uv.lock /tmp/smoke/; cd /tmp/smoke; uv sync --locked --python /usr/local/bin/python; uvx --python /usr/local/bin/python pip-audit@2.10.1 --strict --path /tmp/smoke/.venv/lib/python3.14/site-packages; sha256sum uv.lock'
$LASTEXITCODE
~~~

### Node / Next.js Linux

~~~powershell
$nodeImage = "docker.io/library/node@sha256:57701ab7c5e907b8a28c043c4ae5dad66156fc2016bc05602f07d688cf2c0202"
docker run --rm --network none $nodeImage node --version
docker run --rm --network none $nodeImage npm --version
Get-FileHash "$nextPath\package-lock.json"
docker run --rm --mount "type=bind,source=$nextPath,target=/source,readonly" $nodeImage sh -c 'set -eu; node --version; npm --version; mkdir -p /tmp/smoke; cp /source/package.json /source/package-lock.json /tmp/smoke/; cd /tmp/smoke; sha256sum package-lock.json; npm ci; npm ls --depth=0; ./node_modules/.bin/next --version; npm audit --omit=dev; sha256sum package-lock.json'
$LASTEXITCODE
Get-FileHash "$nextPath\package-lock.json"
~~~

Windowsの一時フォルダはread-onlyで共有し、lockと設定をコンテナ内へコピーしてLinux依存をインストール。コンテナは --rm で終了時に除去され、取得イメージは保持する。依存取得・監査はネットワークを使用する。pip root警告は使い捨てコンテナ内のツール導入に限る。製品は非root、必要権限のみ。脆弱性が検出された場合は自動修正せず、議論・承認・再検査する。GitHub公開記録に個人パス・認証情報・秘密を含めない。
