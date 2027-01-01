"""Explicit local Docker smoke; never uses a supplied database or AWS."""

import os
import re
import secrets
import subprocess
import sys
import time
from http.client import HTTPConnection
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import UUID, uuid4

from fastapi.testclient import TestClient
from sqlalchemy import URL, Engine, create_engine, inspect, text

from app.core.loop import new_selector_loop
from app.db.connection import LIBPQ_ENV_PREFIX
from app.main import create_app

IMAGE = (
    "docker.io/library/postgres@sha256:"
    "00bac32e99d4924150fa2a55aa5ae7ef0cea493b04f9484af55219ca20152a57"
)


class SmokeFailure(RuntimeError):
    """Only fixed, secret-free diagnostic messages."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SmokeFailure(message)


def docker(*args: str, env: dict[str, str] | None = None) -> str:
    result = subprocess.run(
        ["docker", *args], check=False, capture_output=True, text=True, env=env, timeout=90
    )
    require(result.returncode == 0, f"Docker {args[0]} failed (diagnostics suppressed)")
    return result.stdout.strip()


def migration(url: URL, *args: str, succeeds: bool = True) -> None:
    env = os.environ.copy()
    env["MIGRATION_DATABASE_URL"] = url.render_as_string(hide_password=False)
    result = subprocess.run(
        [sys.executable, "-m", "alembic", *args],
        check=False,
        capture_output=True,
        text=True,
        env=env,
        timeout=20,
    )
    require((result.returncode == 0) == succeeds, f"Migration {' '.join(args)} unexpected exit")
    require(
        url.password is not None and url.password not in result.stdout + result.stderr,
        "Migration exposed credential",
    )
    if succeeds and args == ("current",):
        require(
            any(line.strip() == "0001_baseline (head)" for line in result.stdout.splitlines()),
            "Migration current did not report the expected head",
        )
    print(f"PASS migration {' '.join(args)}: expected {'success' if succeeds else 'failure'}")


def health(url: URL, expected: int) -> None:
    os.environ["DATABASE_URL"] = url.render_as_string(hide_password=False)
    with TestClient(create_app(), backend_options={"loop_factory": new_selector_loop}) as client:
        start = time.monotonic()
        response = client.get("/api/v1/health")
        elapsed = time.monotonic() - start
    require(response.status_code == expected, f"Expected health {expected}")
    require(elapsed < 5, "Health exceeded 5 seconds")
    require(response.content == b"", "Health response body not empty")
    require(response.headers.get("cache-control") == "no-store", "Cache contract failed")
    require("set-cookie" not in response.headers, "Unexpected session cookie")
    require(UUID(response.headers["x-request-id"]).version == 4, "Invalid Request ID")
    print(f"PASS real PostgreSQL health {expected}: {elapsed:.3f}s")


def assert_baseline(engine: Engine) -> None:
    with engine.connect() as conn:
        require(inspect(conn).get_table_names() == ["alembic_version"], "Unexpected schema")
        require(
            conn.scalar(text("SELECT version_num FROM alembic_version")) == "0001_baseline",
            "Incorrect revision",
        )
        require(
            conn.scalar(text("SELECT count(*) FROM alembic_version")) == 1,
            "Unexpected revision count",
        )


def live_http(url: URL) -> None:
    """Real Uvicorn process on an OS-assigned loopback port, not TestClient."""
    env = os.environ.copy()
    env["DATABASE_URL"] = url.render_as_string(hide_password=False)
    with TemporaryDirectory(prefix="inf005-http-") as directory:
        log_path = Path(directory) / "server.log"
        with log_path.open("wb") as log:
            process = subprocess.Popen(
                [
                    sys.executable,
                    "-m",
                    "uvicorn",
                    "app.main:app",
                    "--host",
                    "127.0.0.1",
                    "--port",
                    "0",
                    "--loop",
                    "app.core.loop:new_selector_loop",
                ],
                stdout=log,
                stderr=subprocess.STDOUT,
                env=env,
            )
            try:
                deadline = time.monotonic() + 15
                while True:
                    require(process.poll() is None, "Uvicorn exited before readiness")
                    output = log_path.read_text(encoding="utf-8", errors="replace")
                    match = re.search(r"Uvicorn running on http://127\.0\.0\.1:(\d+)", output)
                    if match:
                        port = int(match[1])
                        break
                    require(time.monotonic() < deadline, "Uvicorn startup timed out")
                    time.sleep(0.1)
                connection = HTTPConnection("127.0.0.1", port, timeout=5)
                try:
                    start = time.monotonic()
                    connection.request("GET", "/api/v1/health")
                    response = connection.getresponse()
                    body = response.read()
                    elapsed = time.monotonic() - start
                    require(response.status == 200 and body == b"", "Live HTTP health failed")
                    require(elapsed < 5, "Live HTTP health exceeded 5 seconds")
                    require(
                        response.getheader("Cache-Control") == "no-store", "Live cache contract"
                    )
                    require(response.getheader("Set-Cookie") is None, "Live health issued cookie")
                    require(
                        UUID(response.getheader("X-Request-ID") or "").version == 4,
                        "Live request ID invalid",
                    )
                    print(f"PASS real Uvicorn + PostgreSQL HTTP 200: {elapsed:.3f}s")
                finally:
                    connection.close()
            finally:
                if process.poll() is None:
                    process.terminate()
                    try:
                        process.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.wait(timeout=5)
        require(process.poll() is not None, "Uvicorn still running")
    print("PASS temporary Uvicorn stopped")


def checks(url: URL) -> None:
    engine = create_engine(url, hide_parameters=True, connect_args={"connect_timeout": 2})
    try:
        with engine.connect() as conn:
            require(
                str(conn.scalar(text("SHOW server_version_num"))) == "170012", "Wrong DB version"
            )
            require(inspect(conn).get_table_names() == [], "Expected empty database")
        print("PASS PostgreSQL 17.12 / empty DB")
        migration(url, "upgrade", "head")
        assert_baseline(engine)
        migration(url, "current")
        migration(url, "upgrade", "head")
        assert_baseline(engine)
        migration(url, "upgrade", "not_a_revision", succeeds=False)
        assert_baseline(engine)
        wrong = url.set(password=secrets.token_hex(24))
        migration(wrong, "upgrade", "head", succeeds=False)
        assert_baseline(engine)
        print("PASS migration schema and history unchanged after repeat and failures")
        health(url, 200)
        live_http(url)
        health(wrong, 503)
        health(url, 200)
    finally:
        engine.dispose()


OWNER_LABEL = "local.inf005.run"


def owned_ids(token: str) -> list[str]:
    rows = docker(
        "ps",
        "-a",
        "--no-trunc",
        "--filter",
        f"label={OWNER_LABEL}={token}",
        "--format",
        "{{.ID}}",
    ).splitlines()
    require(len(rows) <= 1, "Ambiguous temporary container; no cleanup attempted")
    require(
        all(re.fullmatch(r"[a-f0-9]{64}", row) for row in rows),
        "Invalid temporary container identity",
    )
    return rows


def cleanup(token: str) -> None:
    for cid in owned_ids(token):
        paused = docker("inspect", "--format", "{{.State.Paused}}", cid)
        if paused == "true":
            docker("unpause", cid)
        else:
            require(paused == "false", "Unknown temporary container pause state")
        state = docker("inspect", "--format", "{{.State.Status}}", cid)
        if state == "running":
            docker("stop", "--time", "5", cid)
        elif state in {"created", "exited", "dead"}:
            # The unique label and full ID above identify only this disposable run.
            docker("rm", "-v", cid)
        else:
            raise SmokeFailure("Unexpected temporary container state; inspect manually")
    require(not owned_ids(token), "Temporary container remains")
    print("PASS temporary container stopped and removed")


def run() -> None:
    # Never use Docker on an unexpected context; no remote daemon or cloud DB.
    require(
        not os.environ.get("DOCKER_HOST") and not os.environ.get("DOCKER_CONTEXT"),
        "Unset Docker endpoint overrides",
    )
    require(docker("context", "show") == "desktop-linux", "Use local Docker Desktop context")
    require(
        docker("context", "inspect", "desktop-linux", "--format", "{{.Endpoints.docker.Host}}")
        == "npipe:////./pipe/dockerDesktopLinuxEngine",
        "Expected local Windows Docker Desktop named pipe",
    )
    require(
        docker("info", "--format", "{{.OSType}}/{{.Architecture}}")
        in {"linux/x86_64", "linux/amd64"},
        "Expected Linux amd64 Docker",
    )
    docker("pull", IMAGE)
    require(
        docker("image", "inspect", IMAGE, "--format", "{{.Os}}/{{.Architecture}}") == "linux/amd64",
        "Wrong image platform",
    )
    # Script process only: no ambient libpq defaults may change the target.
    for key in tuple(os.environ):
        if key.upper().startswith(LIBPQ_ENV_PREFIX):
            os.environ.pop(key)
    token = uuid4().hex
    name = f"inf005-{token}"
    print(f"Temporary container: {name}; ownership label {OWNER_LABEL}={token}")
    env = os.environ.copy()
    password = secrets.token_hex(24)
    env["POSTGRES_PASSWORD"] = password
    old_url = os.environ.get("DATABASE_URL")
    try:
        cid = docker(
            "run",
            "-d",
            "--rm",
            "--name",
            name,
            "--label",
            f"{OWNER_LABEL}={token}",
            "-p",
            "127.0.0.1::5432",
            "-e",
            "POSTGRES_PASSWORD",
            "-e",
            "POSTGRES_USER=inf005",
            "-e",
            "POSTGRES_DB=inf005",
            IMAGE,
            env=env,
        )
        require(owned_ids(token) == [cid], "Temporary container ownership mismatch")
        port_binding = docker("port", cid, "5432/tcp")
        require(
            port_binding.startswith("127.0.0.1:") and "\n" not in port_binding,
            "Unexpected DB port binding",
        )
        url = URL.create(
            "postgresql+psycopg",
            username="inf005",
            password=password,
            host="127.0.0.1",
            port=int(port_binding.split(":")[1]),
            database="inf005",
        )
        deadline = time.monotonic() + 60
        while True:
            result = subprocess.run(
                [
                    "docker",
                    "exec",
                    cid,
                    "pg_isready",
                    "-U",
                    "inf005",
                    "-d",
                    "inf005",
                    "-h",
                    "127.0.0.1",
                ],
                check=False,
                capture_output=True,
                timeout=10,
            )
            if result.returncode == 0:
                break
            require(time.monotonic() < deadline, "PostgreSQL startup timed out")
            time.sleep(0.5)
        checks(url)
        docker("pause", cid)
        try:
            health(url, 503)
        finally:
            docker("unpause", cid)
        health(url, 200)
    finally:
        try:
            cleanup(token)
        finally:
            if old_url is None:
                os.environ.pop("DATABASE_URL", None)
            else:
                os.environ["DATABASE_URL"] = old_url
    try:
        health(url, 503)
    finally:
        if old_url is None:
            os.environ.pop("DATABASE_URL", None)
        else:
            os.environ["DATABASE_URL"] = old_url


if __name__ == "__main__":
    try:
        run()
    except KeyboardInterrupt:
        print("FAIL local smoke interrupted; verify temporary-container cleanup", file=sys.stderr)
        sys.exit(1)
    except SmokeFailure as error:
        print(f"FAIL: {error}", file=sys.stderr)
        sys.exit(1)
    except Exception:  # noqa: BLE001 - do not leak driver or subprocess credentials
        print("FAIL local smoke; diagnose locally without exposing secrets", file=sys.stderr)
        sys.exit(1)
    print("PASS INF-005 real DB smoke")
