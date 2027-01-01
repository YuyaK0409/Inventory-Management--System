"""Explicit local Docker smoke; never uses a supplied database or AWS."""

import os
import secrets
import subprocess
import sys
import time
from uuid import UUID, uuid4

from fastapi.testclient import TestClient
from sqlalchemy import URL, create_engine, inspect, text

from app.core.loop import new_selector_loop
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
        with engine.connect() as conn:
            require(inspect(conn).get_table_names() == ["alembic_version"], "Unexpected schema")
            require(
                conn.scalar(text("SELECT version_num FROM alembic_version")) == "0001_baseline",
                "Incorrect revision",
            )
        migration(url, "current")
        migration(url, "upgrade", "head")
        migration(url, "upgrade", "not_a_revision", succeeds=False)
        with engine.connect() as conn:
            require(
                conn.scalar(text("SELECT version_num FROM alembic_version")) == "0001_baseline",
                "Revision changed on failure",
            )
        wrong = url.set(password=secrets.token_hex(24))
        migration(wrong, "upgrade", "head", succeeds=False)
        health(url, 200)
        health(wrong, 503)
        health(url, 200)
    finally:
        engine.dispose()


def run() -> None:
    # Never use Docker on an unexpected context; no remote daemon or cloud DB.
    require(docker("context", "show") == "desktop-linux", "Use local Docker Desktop context")
    require(
        docker("context", "inspect", "desktop-linux", "--format", "{{.Endpoints.docker.Host}}")
        == "npipe:////./pipe/dockerDesktopLinuxEngine",
        "Expected local Windows Docker Desktop named pipe",
    )
    require(
        not os.environ.get("DOCKER_HOST") and not os.environ.get("DOCKER_CONTEXT"),
        "Unset Docker endpoint overrides",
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
    name = f"inf005-{uuid4().hex}"
    env = os.environ.copy()
    password = secrets.token_hex(24)
    env["POSTGRES_PASSWORD"] = password
    cid = docker(
        "run",
        "-d",
        "--rm",
        "--name",
        name,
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
    old_url = os.environ.get("DATABASE_URL")
    try:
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
            docker("stop", "--time", "5", cid)
            require(
                not docker("ps", "-a", "--filter", f"id={cid}", "--format", "{{.ID}}"),
                "Temporary container remains",
            )
            print("PASS temporary container stopped and removed")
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
    except SmokeFailure as error:
        print(f"FAIL: {error}", file=sys.stderr)
        sys.exit(1)
    except Exception:  # noqa: BLE001 - do not leak driver or subprocess credentials
        print("FAIL local smoke; diagnose locally without exposing secrets", file=sys.stderr)
        sys.exit(1)
    print("PASS INF-005 real DB smoke")
