"""Windows local Docker Desktop Compose smoke; no AWS or existing project changes."""

import json
import os
import secrets
import socket
import subprocess
import sys
import tempfile
import time
from http.client import HTTPConnection
from pathlib import Path
from typing import cast
from uuid import UUID, uuid4

ROOT = Path(__file__).resolve().parents[1]
CONTEXT = ["docker", "--context", "desktop-linux"]
PROJECT = f"inf006-{uuid4().hex}"
SECRET_NAME = "INF006_DB_PASSWORD"


class SmokeFailure(RuntimeError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SmokeFailure(message)


def command(args: list[str], label: str, timeout: int = 120) -> str:
    # Compose inspect/config/logs can contain local credentials. Never print raw output.
    result = subprocess.run(
        args,
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        check=False,
    )
    require(result.returncode == 0, f"{label}: exit {result.returncode}")
    return result.stdout.strip()


def health(path: str, expected: int, *, backend: bool = False) -> None:
    start = time.monotonic()
    connection = HTTPConnection("127.0.0.1", 3000, timeout=5)
    try:
        connection.request("GET", path)
        result = connection.getresponse()
        require(result.status == expected, f"{path}: unexpected status {result.status}")
        require(result.read() == b"", f"{path}: body is not empty")
        require(result.getheader("Cache-Control") == "no-store", f"{path}: cache policy")
        require(result.getheader("Set-Cookie") is None, f"{path}: unexpected cookie")
        if backend:
            request_id = result.getheader("X-Request-ID")
            require(bool(request_id), f"{path}: missing request ID")
            try:
                UUID(request_id or "")
            except ValueError:
                raise SmokeFailure(f"{path}: invalid request ID") from None
        elapsed = time.monotonic() - start
        require(elapsed < 5, f"{path}: response exceeded five seconds")
        print(f"PASS {path} {expected}: {elapsed:.3f}s")
    finally:
        connection.close()


def run() -> None:
    require(sys.platform == "win32", "Run only on the approved Windows local Docker Desktop")
    require(SECRET_NAME not in os.environ, "Remove the ambient INF006_DB_PASSWORD for this test")
    require(
        not any(
            k in os.environ
            for k in (
                "DOCKER_HOST",
                "DOCKER_CONTEXT",
                "DOCKER_TLS_VERIFY",
                "DOCKER_CERT_PATH",
                "COMPOSE_FILE",
                "COMPOSE_PROJECT_NAME",
                "COMPOSE_ENV_FILES",
                "COMPOSE_PROFILES",
            )
        ),
        "Remove ambient Docker/Compose overrides for this test",
    )
    endpoint = command(
        ["docker", "context", "inspect", "desktop-linux", "--format", "{{.Endpoints.docker.Host}}"],
        "context",
    )
    require(
        endpoint.lower() == "npipe:////./pipe/dockerdesktoplinuxengine",
        "Docker endpoint is not the approved local named pipe",
    )
    platform = command(CONTEXT + ["info", "--format", "{{.OSType}}/{{.Architecture}}"], "engine")
    require(platform in {"linux/x86_64", "linux/amd64"}, "Unexpected Docker platform")
    # An existing listener must never be used or stopped.
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 3000))
    require(
        not command(
            CONTEXT + ["ps", "-aq", "--filter", f"label=com.docker.compose.project={PROJECT}"],
            "project check",
        ),
        "Project collision",
    )
    volume = f"{PROJECT}_db-data"
    require(
        not command(
            CONTEXT + ["volume", "ls", "-q", "--filter", f"name=^{volume}$"], "volume check"
        ),
        "Volume collision",
    )
    print(f"Temporary Compose project: {PROJECT}; retained volume: {volume}")
    with tempfile.TemporaryDirectory(prefix="inf006-") as temp:
        env_file = Path(temp) / ".env"
        env_file.write_text(f"{SECRET_NAME}={secrets.token_hex(32)}\n", encoding="ascii")
        compose = CONTEXT + [
            "compose",
            "--project-name",
            PROJECT,
            "--env-file",
            str(env_file),
            "-f",
            str(ROOT / "compose.yaml"),
        ]

        def dc(args: list[str], label: str, timeout: int = 120) -> str:
            return command(compose + args, label, timeout)

        def inspect_ports(service: str) -> dict[str, list[dict[str, str]] | None]:
            cid = dc(["ps", "-q", service], "service ID")
            require(bool(cid), f"{service}: missing container")
            result = json.loads(
                command(
                    CONTEXT + ["inspect", "--format", "{{json .NetworkSettings.Ports}}", cid],
                    "port inspect",
                )
            )
            require(isinstance(result, dict), f"{service}: invalid port inspection")
            return cast(dict[str, list[dict[str, str]] | None], result)

        def verify_ports() -> None:
            require(not any((inspect_ports("db") or {}).values()), "DB host port is published")
            require(
                not any((inspect_ports("backend") or {}).values()), "API host port is published"
            )
            bindings = (inspect_ports("frontend") or {}).get("3000/tcp")
            require(
                bindings == [{"HostIp": "127.0.0.1", "HostPort": "3000"}],
                "Frontend port is not loopback-only",
            )
            print("PASS DB and API unpublished; frontend loopback only")

        try:
            dc(["config", "--quiet"], "Compose configuration")
            print("PASS Compose configuration")
            dc(["up", "-d", "--build", "--wait", "--wait-timeout", "120"], "clean start", 900)
            print("PASS three services built and healthy")
            for service, args, expected in [
                ("backend", ["python", "--version"], "Python 3.14.11"),
                ("backend", ["uv", "--version"], "uv 0.14.0"),
                ("frontend", ["node", "--version"], "v24.24.0"),
                ("frontend", ["npm", "--version"], "11.21.3"),
                ("db", ["postgres", "--version"], "postgres (PostgreSQL) 17.12"),
            ]:
                observed = dc(["exec", "-T", service, *args], f"{service} version")
                require(
                    observed == expected or observed.startswith(expected + " "),
                    f"{service}: unexpected version",
                )
            print("PASS container runtime versions")
            verify_ports()
            health("/health", 200)
            health("/api/v1/health", 200, backend=True)
            dc(["exec", "-T", "backend", "alembic", "upgrade", "head"], "explicit upgrade")
            current = dc(["exec", "-T", "backend", "alembic", "current"], "current revision")
            require("0001_baseline (head)" in current, "Unexpected baseline revision")
            print("PASS explicit migration")
            dc(["stop", "db"], "DB stop")
            health("/health", 200)
            health("/api/v1/health", 503, backend=True)
            dc(["up", "-d", "--wait", "--wait-timeout", "120"], "DB recovery", 180)
            health("/api/v1/health", 200, backend=True)
            dc(["down"], "normal down")
            require(
                not command(
                    CONTEXT
                    + ["ps", "-aq", "--filter", f"label=com.docker.compose.project={PROJECT}"],
                    "down check",
                ),
                "Containers remain after down",
            )
            require(
                command(
                    CONTEXT
                    + [
                        "volume",
                        "inspect",
                        "--format",
                        '{{index .Labels "com.docker.compose.project"}}',
                        volume,
                    ],
                    "volume ownership",
                )
                == PROJECT,
                "Named volume not retained",
            )
            print("PASS normal down and volume retained")
            dc(["up", "-d", "--wait", "--wait-timeout", "120"], "restart", 180)
            current = dc(["exec", "-T", "backend", "alembic", "current"], "persistent revision")
            require("0001_baseline (head)" in current, "Migration history lost")
            health("/api/v1/health", 200, backend=True)
            verify_ports()
            print("PASS migration revision persisted after down/up")
        finally:
            # No volume or image deletion; only the randomly named project is stopped.
            dc(["down"], "final down")
            require(
                not command(
                    CONTEXT
                    + ["ps", "-aq", "--filter", f"label=com.docker.compose.project={PROJECT}"],
                    "final container check",
                ),
                "Project containers remain",
            )
            print("PASS temporary project stopped and removed; volume retained")
    print("PASS INF-006 Compose smoke")


if __name__ == "__main__":
    try:
        run()
    except (SmokeFailure, OSError, subprocess.TimeoutExpired, ValueError) as exc:
        # Never print subprocess arguments, environment, or raw output.
        print(
            f"FAIL {exc}" if isinstance(exc, SmokeFailure) else f"FAIL {type(exc).__name__}",
            file=sys.stderr,
        )
        sys.exit(1)
