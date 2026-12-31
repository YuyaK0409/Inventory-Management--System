# INF-001 開発環境構築・再現手順

- Version: 0.2 / Status: Approved（2026-12-31 JST・責任者STEP 5全5件A、修正HEAD f544cbcdc0477c19f1261db284587aa1b8a926f5 の静的再検証合格。修正版手順の静的承認、実行済みとの意味ではない）
- Date: 2026-12-31 JST
- 対象: Windows PowerShell / Docker Desktop WSL2 Linuxコンテナ。詳細版・digestは[版一覧](development-versions.md)、実測は[検証記録](inf-001-verification.md)、管理は[Issue #89](https://github.com/YuyaK0409/Inventory-Management--System/issues/89)。

## 0. 共通実行・合否判定（STEP 5 R01/R02）

Windows PowerShell 5.1互換。初めに次の関数を同一PowerShellセッションで定義する（ターミナルを再起動した場合は再定義）。<https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_automatic_variables?view=powershell-5.1> の通り、外部コマンドの終了コードを実行直後に確認する。以後の検証ブロックは先頭の & { から末尾の } までまとめて実行し、例外が発生したら次ブロックへ進まない。ブロック内の失敗は throw で中断し、成功出力だけを合格条件としない。

~~~powershell
function Invoke-CheckedNative {
    param([string]$Command, [string[]]$Arguments)
    & $Command @Arguments
    $exitCode = $LASTEXITCODE
    if ($exitCode -ne 0) {
        throw "Native command failed: $Command (exit $exitCode)"
    }
}

function Assert-Equal {
    param([string]$Actual, [string]$Expected, [string]$Label)
    if ($Actual -cne $Expected) {
        throw "$Label mismatch. Expected=$Expected Actual=$Actual"
    }
}

function Assert-ImageDigest {
    param([string]$Tag, [string]$Digest)
    $json = (Invoke-CheckedNative 'docker' @('image','inspect',$Tag,'--format','{{json .RepoDigests}}') | Out-String).Trim()
    $matched = @($json | ConvertFrom-Json | Where-Object { $_ -like "*@$Digest" })
    if ($matched.Count -eq 0) { throw "Digest mismatch: $Tag" }
}
~~~

- PowerShellのcmdletエラーは各ブロック内で ErrorActionPreference = Stop、外部コマンドは全てInvoke-CheckedNativeで非0を即時中断。コマンド未検出・版不一致・ハッシュ不一致・監査検出・ネットワーク失敗も不合格として次へ進まない。
- 以下は最終レビューで誤合格防止を強化した再現手順であり、修正版全体を本人PCで再実行した実測ではない。元の実測結果・ハッシュは[検証記録](inf-001-verification.md)に維持する。

## 1. ホストの事前確認・導入

既存環境・Dockerのcontextごとの資産・他プロジェクトへの影響を先に確認する。既存Python 3.13やDocker資産を削除・Factory Resetしない。インストーラ・提供元・版を公式資料で照合し、責任者判断のもとで個別更新・再起動する。指定版が入手不可の場合は停止し、無断で代替版を選ばない。

~~~powershell
& {
    $ErrorActionPreference = 'Stop'
    Get-CimInstance Win32_OperatingSystem | Select-Object Caption, Version, BuildNumber, OSArchitecture
    Invoke-CheckedNative 'wsl' @('--version')
    Invoke-CheckedNative 'wsl' @('-l','-v')
    Invoke-CheckedNative 'winget' @('--version')
    # Docker Desktop起動後、対象context・既存資産を確認
    Invoke-CheckedNative 'docker' @('context','ls')
    Invoke-CheckedNative 'docker' @('ps','-a')
    Invoke-CheckedNative 'docker' @('images')
    Invoke-CheckedNative 'docker' @('volume','ls')
}
~~~

- Git: [Git for Windows公式](https://git-scm.com/download/win) の指定版を導入。
- uv: [公式インストール](https://docs.astral.sh/uv/getting-started/installation/) に従いWinGetの指定パッケージ・提供元を確認して導入。
- Node: [公式配布アーカイブ](https://nodejs.org/en/download/archive/v24.24.0) のWindows x64版を導入。npm通常CLIが同梱版と異なる場合はwhere.exe npm / Get-Command npm -All、同梱・ユーザー領域のpackage.jsonを比較する（読み取り確認コマンドも非0なら停止）。変更が必要な場合に限りprefixを確認し責任者承認のもとユーザー側npmを指定版に更新する。他グローバル依存/PATHは不要に変えない。
- Docker: [Windows導入要件](https://docs.docker.com/desktop/setup/install/windows-install/) と[リリースノート](https://docs.docker.com/desktop/release-notes/)を確認し、指定Desktop版へ個別更新。Docker Desktop起動後、desktop-linuxとWSL2でLinux Engine接続を確認する。

~~~powershell
& {
    $ErrorActionPreference = 'Stop'
    Invoke-CheckedNative 'winget' @('show','--id','astral-sh.uv','-e','--version','0.14.0','--source','winget')
    # 提供元・版が一致することを確認してから、次の行を実行
}
~~~

~~~powershell
& {
    $ErrorActionPreference = 'Stop'
    Invoke-CheckedNative 'winget' @('install','--id','astral-sh.uv','-e','--version','0.14.0','--source','winget')
}
~~~

PowerShellを再起動し、共通関数を再定義した上で通常CPythonを追加し版を確認する。

~~~powershell
& {
    $ErrorActionPreference = 'Stop'
    Assert-Equal ((Invoke-CheckedNative 'git' @('--version') | Out-String).Trim()) 'git version 2.56.1.windows.2' 'Git'
    $uvVersion = (Invoke-CheckedNative 'uv' @('--version') | Out-String).Trim()
    if ($uvVersion -notmatch '^uv 0\.14\.0(?:\s|$)') { throw "uv version mismatch: $uvVersion" }
    Invoke-CheckedNative 'python' @('--version') # 既存Pythonは保持
    Invoke-CheckedNative 'uv' @('python','install','3.14.11')
    Assert-Equal ((Invoke-CheckedNative 'uv' @('run','--no-project','--python','3.14.11','python','--version') | Out-String).Trim()) 'Python 3.14.11' 'CPython'
    Assert-Equal ((Invoke-CheckedNative 'node' @('--version') | Out-String).Trim()) 'v24.24.0' 'Node'
    Assert-Equal ((Invoke-CheckedNative 'npm.cmd' @('--version') | Out-String).Trim()) '11.21.3' 'npm'
    Invoke-CheckedNative 'docker' @('version')
    Invoke-CheckedNative 'docker' @('compose','version')
    Invoke-CheckedNative 'wsl' @('-l','-v')
}
~~~

Docker Desktop/Engine/Compose、OS/WSL、通常Pythonの出力は[版一覧](development-versions.md)と目視照合し、差異があれば責任者判断まで停止する。OS等は実測基準であり無条件のダウングレードはしない。

## 2. Windows一時プロジェクトでの検証用lock生成・再現

本節は製品リポジトリではなく専用一時フォルダ用。初回生成はレジストリ解決に依存するため、過去のlockと同じハッシュになる保証はない。再現性は**同一lockの前後一致**と既存lockからのクリーンインストールで検査する。正式な製品lockはINF-003/004で生成・コミットし再検証する。既存検証lockの全文はリポジトリに提供されていないため、ハッシュと実測結果のみ記録する。

### Python

まず専用一時フォルダのパスをセッション変数に保持し、下記の共通Python検証スクリプトを python_smoke.py として保存する。

~~~powershell
$pythonPath = Join-Path $env:TEMP "inf001-python-smoke-$([guid]::NewGuid().ToString('N'))"
& {
    $ErrorActionPreference = 'Stop'
    New-Item -ItemType Directory -Path $pythonPath -ErrorAction Stop | Out-Null
}
~~~

~~~python
import sys
import fastapi
import pydantic
import sqlalchemy
import alembic
import psycopg

actual = (
    sys.version_info[:3],
    fastapi.__version__,
    pydantic.__version__,
    sqlalchemy.__version__,
    alembic.__version__,
    psycopg.__version__,
)
expected = ((3, 14, 11), "0.170.8", "2.14.4", "2.1.10", "1.20.1", "3.3.11")
print(actual)
if actual != expected:
    raise SystemExit(f"Version mismatch: {actual!r} != {expected!r}")
print("PASS")
~~~

同一スクリプトをWindows/Linuxで使用する。例外（非0）時は合格表示しない。

~~~powershell
& {
    $ErrorActionPreference = 'Stop'
    Set-Location -LiteralPath $pythonPath -ErrorAction Stop
    Get-Item python_smoke.py -ErrorAction Stop | Out-Null
    Invoke-CheckedNative 'uv' @('init','--bare','--python','3.14.11')
    Get-Content pyproject.toml
    Invoke-CheckedNative 'uv' @('add','--no-sync','fastapi==0.170.8','pydantic==2.14.4','sqlalchemy==2.1.10','alembic==1.20.1','psycopg[binary]==3.3.11')
    Invoke-CheckedNative 'uv' @('lock')
    $before = (Get-FileHash uv.lock -Algorithm SHA256).Hash
    Invoke-CheckedNative 'uv' @('sync','--locked','--python','3.14.11')
    Invoke-CheckedNative 'uv' @('run','--locked','--python','3.14.11','python','python_smoke.py')
    Invoke-CheckedNative 'uv' @('lock','--check')
    $auditVersion = (Invoke-CheckedNative 'uvx' @('--python','3.14.11','pip-audit@2.10.1','--version') | Out-String).Trim()
    Assert-Equal $auditVersion 'pip-audit 2.10.1' 'pip-audit'
    Invoke-CheckedNative 'uvx' @('--python','3.14.11','pip-audit@2.10.1','--strict','--path','.venv\Lib\site-packages')
    $after = (Get-FileHash uv.lock -Algorithm SHA256).Hash
    Assert-Equal $after $before 'uv.lock SHA256'
    Write-Output "Windows Python lock SHA256: $after"
}
~~~

uv 0.14.0では初期化時に --no-vcs を付けるとエラーになるため使用しない。監査結果0件・バージョン一致・同一lock SHA256が合格条件。

### Node / Next.js

専用一時フォルダを作成し、以下のNode検証スクリプトを node_smoke.cjs として保存する。各packageの実インストール版を比較する（OS依存の一時依存数の一致は要求しない）。

~~~powershell
$nextPath = Join-Path $env:TEMP "inf001-next-smoke-$([guid]::NewGuid().ToString('N'))"
& {
    $ErrorActionPreference = 'Stop'
    New-Item -ItemType Directory -Path $nextPath -ErrorAction Stop | Out-Null
}
~~~

~~~javascript
const expected = {
  next: "16.5.3",
  react: "19.3.0",
  "react-dom": "19.3.0",
};
for (const [name, version] of Object.entries(expected)) {
  const actual = require("./node_modules/" + name + "/package.json").version;
  console.log(name, actual);
  if (actual !== version) throw new Error(name + " version mismatch: " + actual);
}
console.log("PASS");
~~~

~~~powershell
& {
    $ErrorActionPreference = 'Stop'
    Set-Location -LiteralPath $nextPath -ErrorAction Stop
    Get-Item node_smoke.cjs -ErrorAction Stop | Out-Null
    Assert-Equal ((Invoke-CheckedNative 'node' @('--version') | Out-String).Trim()) 'v24.24.0' 'Node'
    Assert-Equal ((Invoke-CheckedNative 'npm.cmd' @('--version') | Out-String).Trim()) '11.21.3' 'npm'
    Invoke-CheckedNative 'npm.cmd' @('init','-y')
    Invoke-CheckedNative 'npm.cmd' @('install','--save-exact','next@16.5.3','react@19.3.0','react-dom@19.3.0')
    Invoke-CheckedNative 'npm.cmd' @('ls','--depth=0')
    $before = (Get-FileHash package-lock.json -Algorithm SHA256).Hash
    Invoke-CheckedNative 'npm.cmd' @('ci')
    Invoke-CheckedNative 'npm.cmd' @('ls','--depth=0')
    Invoke-CheckedNative 'node' @('node_smoke.cjs')
    Assert-Equal ((Invoke-CheckedNative '.\node_modules\.bin\next.cmd' @('--version') | Out-String).Trim()) 'Next.js v16.5.3' 'Next CLI'
    Invoke-CheckedNative 'npm.cmd' @('audit','--omit=dev')
    $after = (Get-FileHash package-lock.json -Algorithm SHA256).Hash
    Assert-Equal $after $before 'package-lock.json SHA256'
    Write-Output "Windows Node lock SHA256: $after"
}
~~~

合格条件はNode/npm・3直接依存・CLI版一致、npm ci成功、既知脆弱性0、lock前後一致。Next.jsアプリ本体のビルドはINF-004。

## 3. Linuxコンテナでの検証

Docker Desktopの起動確認後に公式イメージを取得。以下は学習用ローカル実行で、AWS・CD操作は含まない。タグで取得した参照のdigestが[版一覧](development-versions.md)と不一致の場合は停止し、責任者確認を行う。実行時に固定digestを指定する。既存データ削除や永続DB作成はしない。

~~~powershell
& {
    $ErrorActionPreference = 'Stop'
    Invoke-CheckedNative 'docker' @('run','--rm','docker.io/library/hello-world:latest')
    Invoke-CheckedNative 'docker' @('pull','docker.io/library/postgres:17.12')
    Invoke-CheckedNative 'docker' @('pull','docker.io/library/python:3.14.11-slim')
    Invoke-CheckedNative 'docker' @('pull','docker.io/library/node:24.24.0-slim')
    Assert-ImageDigest 'docker.io/library/postgres:17.12' 'sha256:00bac32e99d4924150fa2a55aa5ae7ef0cea493b04f9484af55219ca20152a57'
    Assert-ImageDigest 'docker.io/library/python:3.14.11-slim' 'sha256:6d1ef73b35eb9aa9e2e268517bc82e2e8ec7a74dbac397b46c70b020331084d0'
    Assert-ImageDigest 'docker.io/library/node:24.24.0-slim' 'sha256:57701ab7c5e907b8a28c043c4ae5dad66156fc2016bc05602f07d688cf2c0202'
    foreach ($tag in @('docker.io/library/python:3.14.11-slim','docker.io/library/node:24.24.0-slim','docker.io/library/postgres:17.12')) {
        $arch = (Invoke-CheckedNative 'docker' @('image','inspect',$tag,'--format','{{.Os}}/{{.Architecture}}') | Out-String).Trim()
        Assert-Equal $arch 'linux/amd64' $tag
    }
    $pg = (Invoke-CheckedNative 'docker' @('run','--rm','--network','none','--entrypoint','postgres','docker.io/library/postgres@sha256:00bac32e99d4924150fa2a55aa5ae7ef0cea493b04f9484af55219ca20152a57','--version') | Out-String).Trim()
    if ($pg -notmatch '^postgres \(PostgreSQL\) 17\.12(?:\s|$)') { throw "PostgreSQL version mismatch: $pg" }
}
~~~

PostgreSQLのOS/arch inspectは再現手順として追加した確認で元の実測ログでは未提示。承認済み引継ぎ先INF-005で明示確認し、実DB・migrationも判定する。hello-world:latestは単発疎通の例外。

### Python Linux

上記Windowsと同じ python_smoke.py を使用。Linuxシェルは set -eu と sha256sum -c で途中失敗・lock変更を停止。Windows側lockも前後照合する。

~~~powershell
$pythonImage = "docker.io/library/python@sha256:6d1ef73b35eb9aa9e2e268517bc82e2e8ec7a74dbac397b46c70b020331084d0"
& {
    $ErrorActionPreference = 'Stop'
    Get-Item "$pythonPath\pyproject.toml","$pythonPath\uv.lock","$pythonPath\python_smoke.py" -ErrorAction Stop | Out-Null
    Assert-Equal ((Invoke-CheckedNative 'docker' @('run','--rm','--network','none',$pythonImage,'python','--version') | Out-String).Trim()) 'Python 3.14.11' 'Linux Python'
    $before = (Get-FileHash "$pythonPath\uv.lock" -Algorithm SHA256).Hash
    $cmd = 'set -eu; python -m pip install uv==0.14.0; uv --version; mkdir -p /tmp/smoke; cp /source/pyproject.toml /source/uv.lock /tmp/smoke/; cd /tmp/smoke; sha256sum uv.lock > /tmp/uv.lock.sha256; cat /tmp/uv.lock.sha256; grep -F $EXPECTED_LOCK_SHA /tmp/uv.lock.sha256; uv sync --locked --python /usr/local/bin/python; uv run --locked --python /usr/local/bin/python python /source/python_smoke.py; uv lock --check; sha256sum -c /tmp/uv.lock.sha256; uvx --python /usr/local/bin/python pip-audit@2.10.1 --strict --path /tmp/smoke/.venv/lib/python3.14/site-packages; sha256sum -c /tmp/uv.lock.sha256'
    Invoke-CheckedNative 'docker' @('run','--rm','--mount',"type=bind,source=$pythonPath,target=/source,readonly",'--env',"EXPECTED_LOCK_SHA=$($before.ToLowerInvariant())",$pythonImage,'sh','-c',$cmd)
    $after = (Get-FileHash "$pythonPath\uv.lock" -Algorithm SHA256).Hash
    Assert-Equal $after $before 'Windows uv.lock SHA256'
}
~~~

### Node / Next.js Linux

同一 node_smoke.cjs をコンテナ内へコピーして版を判定。CLI版もgrepで完全一致確認し、途中失敗なら set -eu で停止する。

~~~powershell
$nodeImage = "docker.io/library/node@sha256:57701ab7c5e907b8a28c043c4ae5dad66156fc2016bc05602f07d688cf2c0202"
& {
    $ErrorActionPreference = 'Stop'
    Get-Item "$nextPath\package.json","$nextPath\package-lock.json","$nextPath\node_smoke.cjs" -ErrorAction Stop | Out-Null
    Assert-Equal ((Invoke-CheckedNative 'docker' @('run','--rm','--network','none',$nodeImage,'node','--version') | Out-String).Trim()) 'v24.24.0' 'Linux Node'
    Assert-Equal ((Invoke-CheckedNative 'docker' @('run','--rm','--network','none',$nodeImage,'npm','--version') | Out-String).Trim()) '11.21.3' 'Linux npm'
    $before = (Get-FileHash "$nextPath\package-lock.json" -Algorithm SHA256).Hash
    $cmd = 'set -eu; mkdir -p /tmp/smoke; cp /source/package.json /source/package-lock.json /source/node_smoke.cjs /tmp/smoke/; cd /tmp/smoke; sha256sum package-lock.json > /tmp/package-lock.sha256; cat /tmp/package-lock.sha256; grep -F $EXPECTED_LOCK_SHA /tmp/package-lock.sha256; npm ci; npm ls --depth=0; node node_smoke.cjs; ./node_modules/.bin/next --version > /tmp/next.version; cat /tmp/next.version; grep -Fx Next.js\ v16.5.3 /tmp/next.version; npm audit --omit=dev; sha256sum -c /tmp/package-lock.sha256'
    Invoke-CheckedNative 'docker' @('run','--rm','--mount',"type=bind,source=$nextPath,target=/source,readonly",'--env',"EXPECTED_LOCK_SHA=$($before.ToLowerInvariant())",$nodeImage,'sh','-c',$cmd)
    $after = (Get-FileHash "$nextPath\package-lock.json" -Algorithm SHA256).Hash
    Assert-Equal $after $before 'Windows package-lock SHA256'
}
~~~

Windowsの一時フォルダはread-onlyで共有し、lockと設定をコンテナ内へコピーしてLinux依存をインストール。コンテナは --rm で終了時に除去され、取得イメージは保持する。依存取得・監査はネットワークを使用する。pip root警告は使い捨てコンテナ内のツール導入に限る。製品は非root、必要権限のみ。脆弱性が検出された場合は自動修正せず、議論・承認・再検査する。GitHub公開記録に個人パス・認証情報・秘密を含めない。

## 改訂履歴

| 版 | 内容 |
|---|---|
| 0.1 | STEP 4：実測に基づく環境構築・再現手順案 |
| 0.2 | STEP 5 A：外部コマンド終了コード、共通版判定、lock SHA256、digest不一致の停止処理を明記。修正版の実行結果とは区別 |
