"""Windows local Docker Desktop Compose smoke; no AWS or existing project changes."""

import hashlib
import json
import os
import re
import secrets
import socket
import subprocess
import sys
import tempfile
import time
from collections.abc import Callable, Mapping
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


def health(path: str, expected: int, *, backend: bool = False) -> str | None:
    start = time.monotonic()
    connection = HTTPConnection("127.0.0.1", 3000, timeout=5)
    try:
        connection.request("GET", path)
        result = connection.getresponse()
        require(result.status == expected, f"{path}: unexpected status {result.status}")
        require(result.read() == b"", f"{path}: body is not empty")
        require(
            result.getheader("Cache-Control") == "no-store", f"{path}: cache policy"
        )
        require(result.getheader("Set-Cookie") is None, f"{path}: unexpected cookie")
        request_id = None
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
        return request_id
    finally:
        connection.close()


def validate_environment(environ: Mapping[str, str]) -> None:
    require(
        not any(
            key.upper()
            in {
                SECRET_NAME,
                "DATABASE_URL",
                "MIGRATION_DATABASE_URL",
                "BACKEND_INTERNAL_ORIGIN",
            }
            or key.upper().startswith(("COMPOSE_", "DOCKER_", "NEXT_PUBLIC_"))
            for key in environ
        ),
        "Remove ambient application settings and Docker/Compose overrides",
    )


def validate_env_file(path: Path) -> str:
    require(
        path.is_file() and not path.is_symlink(),
        "A regular local .env file is required",
    )
    try:
        lines = path.read_text(encoding="ascii").splitlines()
    except (OSError, UnicodeError):
        raise SmokeFailure("Cannot read local .env as ASCII") from None
    entries = [
        line for line in lines if line.strip() and not line.lstrip().startswith("#")
    ]
    require(
        len(entries) == 1
        and re.fullmatch(r"INF006_DB_PASSWORD=[0-9a-fA-F]{64}", entries[0]) is not None,
        "Local .env must contain exactly one 64-character hexadecimal INF006_DB_PASSWORD",
    )

    return entries[0].split("=", 1)[1]


def validate_rendered_config(raw: str, password: str) -> None:
    """Check effective local Compose settings without emitting raw config or secrets."""
    try:
        config = json.loads(raw)
        services = config["services"]
        db, backend, frontend = (
            services[name] for name in ("db", "backend", "frontend")
        )
        url = f"postgresql+psycopg://inventory:{password}@db:5432/inventory"
        valid = (
            set(services) == {"db", "backend", "frontend"}
            and db["environment"]
            == {
                "POSTGRES_USER": "inventory",
                "POSTGRES_DB": "inventory",
                "POSTGRES_PASSWORD": password,
            }
            and backend["environment"]
            == {
                "DATABASE_URL": url,
                "MIGRATION_DATABASE_URL": url,
            }
            and frontend["environment"]
            == {"BACKEND_INTERNAL_ORIGIN": "http://backend:8000"}
            and all(
                not service.get("network_mode") for service in (db, backend, frontend)
            )
            and set(db["networks"]) == {"database"}
            and set(backend["networks"]) == {"application", "database"}
            and set(frontend["networks"]) == {"application"}
            and set(config["networks"]) == {"application", "database"}
            and config["networks"]["application"].get("internal", False) is False
            and config["networks"]["database"]["internal"] is True
            and all(
                network.get("external", False) is False
                for network in config["networks"].values()
            )
            and not db.get("ports")
            and not backend.get("ports")
            and len(frontend["ports"]) == 1
            and frontend["ports"][0]["host_ip"] == "127.0.0.1"
            and frontend["ports"][0]["target"] == 3000
            and str(frontend["ports"][0]["published"]) == "3000"
            and frontend["ports"][0].get("protocol", "tcp") == "tcp"
        )
    except (ValueError, KeyError, TypeError, AttributeError, IndexError):
        raise SmokeFailure("Invalid effective local Compose configuration") from None
    require(valid, "Effective local Compose configuration violates INF-007 contract")


def check_compose_config(compose: list[str], env_file: Path) -> None:
    password = validate_env_file(env_file)
    validate_rendered_config(
        command(compose + ["config", "--format", "json"], "local configuration"),
        password,
    )


def check_local_engine() -> None:
    require(
        sys.platform == "win32", "Run only on the approved Windows local Docker Desktop"
    )
    validate_environment(os.environ)
    endpoint = command(
        [
            "docker",
            "context",
            "inspect",
            "desktop-linux",
            "--format",
            "{{.Endpoints.docker.Host}}",
        ],
        "context",
    )
    require(
        endpoint.lower() == "npipe:////./pipe/dockerdesktoplinuxengine",
        "Docker endpoint is not the approved local named pipe",
    )
    platform = command(
        CONTEXT + ["info", "--format", "{{.OSType}}/{{.Architecture}}"], "engine"
    )
    require(platform in {"linux/x86_64", "linux/amd64"}, "Unexpected Docker platform")


def compose_command(project: str, env_file: Path) -> list[str]:
    validate_environment(os.environ)
    validate_env_file(env_file)
    require(
        re.fullmatch(r"[a-z0-9][a-z0-9-]+", project) is not None, "Invalid project name"
    )
    return CONTEXT + [
        "compose",
        "--project-name",
        project,
        "--env-file",
        str(env_file),
        "-f",
        str(ROOT / "compose.yaml"),
    ]


def project_containers(project: str) -> str:
    return command(
        CONTEXT
        + ["ps", "-aq", "--filter", f"label=com.docker.compose.project={project}"],
        "project container check",
    )


def project_networks(project: str) -> str:
    return command(
        CONTEXT
        + [
            "network",
            "ls",
            "-q",
            "--filter",
            f"label=com.docker.compose.project={project}",
        ],
        "project network check",
    )


def verify_volume(project: str) -> None:
    require(
        command(
            CONTEXT
            + [
                "volume",
                "inspect",
                "--format",
                '{{index .Labels "com.docker.compose.project"}}',
                f"{project}_db-data",
            ],
            "volume ownership",
        )
        == project,
        "Named volume not retained",
    )


def ensure_unused_project(project: str) -> None:
    require(not project_containers(project), "Project container collision")
    require(not project_networks(project), "Project network collision")
    require(
        not command(
            CONTEXT + ["volume", "ls", "-q", "--filter", f"name=^{project}_db-data$"],
            "volume check",
        ),
        "Project volume collision",
    )


def create_env_file(path: Path) -> None:
    # Never overwrite existing credentials, including symlinks.
    try:
        with path.open("x", encoding="ascii") as file:
            file.write(f"{SECRET_NAME}={secrets.token_hex(32)}\n")
    except OSError:
        raise SmokeFailure(
            "Cannot create new local .env; existing file is not overwritten"
        ) from None


def local_run(action: str) -> None:
    """Supported guarded everyday workflow, separate from disposable smoke projects."""
    check_local_engine()
    env_file = ROOT / ".env"
    # Isolate clones by normalized absolute path; do not adopt the old generic project.
    project = (
        "inventory-local-"
        + hashlib.sha256(os.path.normcase(str(ROOT)).encode("utf-8")).hexdigest()[:16]
    )
    if action == "init":
        ensure_unused_project(project)
        create_env_file(env_file)
        print("PASS local-only .env generated; no services started")
        return
    compose = compose_command(project, env_file)
    # Every operation checks the same file/context; never allow arbitrary Compose args.
    check_compose_config(compose, env_file)
    actions = {
        "up": (["up", "-d", "--build", "--wait", "--wait-timeout", "120"], 900),
        "migrate": (["exec", "-T", "backend", "alembic", "upgrade", "head"], 120),
        "down": (["down"], 120),
    }
    args, timeout = actions[action]
    command(compose + args, f"local {action}", timeout)
    if action == "down":
        require(not project_containers(project), "Local containers remain")
        require(not project_networks(project), "Local networks remain")
    print(f"PASS local {action}; project: {project}; volume is never deleted")


def guarded_cleanup(
    action: Callable[[], None],
    cleanup: Callable[[], None],
    *,
    preflight: Callable[[], None] | None = None,
) -> None:
    # A rejected configuration never reaches resource creation or cleanup.
    if preflight is not None:
        preflight()
    try:
        action()
    except BaseException:
        # Preserve the original failure even if teardown also fails.
        try:
            cleanup()
        except BaseException:  # noqa: BLE001 - preserve primary failure during teardown
            print(
                "FAIL cleanup after primary failure; inspect only the named project",
                file=sys.stderr,
            )
        raise
    else:
        cleanup()


DIRECT_HEALTH = """import sys,time
from http.client import HTTPConnection
from uuid import UUID
start=time.monotonic()
c=HTTPConnection('127.0.0.1',8000,timeout=5)
try:
    c.request('GET','/api/v1/health')
    r=c.getresponse()
    assert r.status==int(sys.argv[1])
    assert r.read()==b'' and r.getheader('Cache-Control')=='no-store'
    assert r.getheader('Set-Cookie') is None
    UUID(r.getheader('X-Request-ID') or '')
    elapsed=time.monotonic()-start
    assert elapsed<5
    print(f'{elapsed:.3f}')
finally:
    c.close()
"""


def run() -> None:
    check_local_engine()
    # An existing listener must never be used or stopped.
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 3000))
    ensure_unused_project(PROJECT)
    volume = f"{PROJECT}_db-data"
    print(f"Temporary Compose project: {PROJECT}; retained volume: {volume}")
    with tempfile.TemporaryDirectory(prefix="inf006-") as temp:
        env_file = Path(temp) / ".env"
        create_env_file(env_file)
        compose = compose_command(PROJECT, env_file)
        print("PASS local-only configuration guard")

        def dc(args: list[str], label: str, timeout: int = 120) -> str:
            return command(compose + args, label, timeout)

        def inspect_ports(service: str) -> dict[str, list[dict[str, str]] | None]:
            cid = dc(["ps", "-q", service], "service ID")
            require(bool(cid), f"{service}: missing container")
            result = json.loads(
                command(
                    CONTEXT
                    + ["inspect", "--format", "{{json .NetworkSettings.Ports}}", cid],
                    "port inspect",
                )
            )
            require(isinstance(result, dict), f"{service}: invalid port inspection")
            return cast(dict[str, list[dict[str, str]] | None], result)

        def verify_ports() -> None:
            require(
                not any((inspect_ports("db") or {}).values()),
                "DB host port is published",
            )
            require(
                not any((inspect_ports("backend") or {}).values()),
                "API host port is published",
            )
            bindings = (inspect_ports("frontend") or {}).get("3000/tcp")
            require(
                bindings == [{"HostIp": "127.0.0.1", "HostPort": "3000"}],
                "Frontend port is not loopback-only",
            )
            print("PASS DB and API unpublished; frontend loopback only")

        def verify_topology() -> None:
            expected = {
                "db": {f"{PROJECT}_database"},
                "backend": {f"{PROJECT}_application", f"{PROJECT}_database"},
                "frontend": {f"{PROJECT}_application"},
            }
            for service, networks in expected.items():
                cid = dc(["ps", "-q", service], "network service ID")
                require(bool(cid), f"{service}: missing container")
                observed = json.loads(
                    command(
                        CONTEXT
                        + [
                            "inspect",
                            "--format",
                            "{{json .NetworkSettings.Networks}}",
                            cid,
                        ],
                        "network membership",
                    )
                )
                require(
                    isinstance(observed, dict) and set(observed) == networks,
                    f"{service}: unexpected network membership",
                )
            for name, internal in (("database", "true"), ("application", "false")):
                observed_internal = command(
                    CONTEXT
                    + [
                        "network",
                        "inspect",
                        "--format",
                        "{{.Internal}}",
                        f"{PROJECT}_{name}",
                    ],
                    "network internal flag",
                )
                require(
                    observed_internal == internal, "Unexpected network internal flag"
                )
                require(
                    command(
                        CONTEXT
                        + [
                            "network",
                            "inspect",
                            "--format",
                            '{{index .Labels "com.docker.compose.project"}}',
                            f"{PROJECT}_{name}",
                        ],
                        "network ownership",
                    )
                    == PROJECT,
                    "Unexpected network ownership",
                )
            for service, args, expected_uid in (
                ("backend", ["python", "-c", "import os; print(os.getuid())"], "10001"),
                ("frontend", ["node", "-p", "process.getuid()"], "1000"),
            ):
                require(
                    dc(["exec", "-T", service, *args], "runtime uid") == expected_uid,
                    f"{service}: unexpected runtime UID",
                )
            print("PASS actual network separation and non-root application UIDs")

        def direct_health(expected: int) -> None:
            observed = dc(
                ["exec", "-T", "backend", "python", "-c", DIRECT_HEALTH, str(expected)],
                "direct backend health",
            )
            require(
                re.fullmatch(r"[0-9]+\.[0-9]{3}", observed) is not None,
                "Invalid direct health timing",
            )
            require(float(observed) < 5, "Direct health exceeded five seconds")
            print(f"PASS direct FastAPI readiness {expected}: {observed}s")

        def proxy_health(expected: int, source: str) -> None:
            request_id = health("/api/v1/health", expected, backend=True)
            require(request_id is not None, "Proxy request ID missing")
            marker = f"INF006_HEALTH source={source} status={expected} request_id={request_id}"
            for _ in range(10):
                logs = dc(
                    ["logs", "--no-color", "--tail", "100", "frontend"],
                    "proxy correlation",
                )
                if any(line.strip().endswith(marker) for line in logs.splitlines()):
                    print(f"PASS correlated proxy {source} {expected}")
                    return
                time.sleep(0.2)
            raise SmokeFailure("Proxy response source not corroborated by request ID")

        def preflight() -> None:
            check_compose_config(compose, env_file)
            print("PASS Compose configuration")

        def action() -> None:
            dc(
                ["up", "-d", "--build", "--wait", "--wait-timeout", "120"],
                "clean start",
                900,
            )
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
            verify_topology()
            direct_health(200)
            health("/health", 200)
            proxy_health(200, "upstream")
            dc(
                ["exec", "-T", "backend", "alembic", "upgrade", "head"],
                "explicit upgrade",
            )
            current = dc(
                ["exec", "-T", "backend", "alembic", "current"], "current revision"
            )
            require("0001_baseline (head)" in current, "Unexpected baseline revision")
            print("PASS explicit migration")
            dc(["stop", "db"], "DB stop")
            direct_health(503)
            health("/health", 200)
            proxy_health(503, "upstream")
            dc(["up", "-d", "--wait", "--wait-timeout", "120"], "DB recovery", 180)
            direct_health(200)
            proxy_health(200, "upstream")
            dc(["stop", "backend"], "backend stop")
            health("/health", 200)
            proxy_health(503, "fallback")
            dc(["up", "-d", "--wait", "--wait-timeout", "120"], "backend recovery", 180)
            proxy_health(200, "upstream")
            dc(["down"], "normal down")
            require(not project_containers(PROJECT), "Containers remain after down")
            require(not project_networks(PROJECT), "Networks remain after down")
            verify_volume(PROJECT)
            print("PASS normal down and volume retained")
            dc(["up", "-d", "--wait", "--wait-timeout", "120"], "restart", 180)
            current = dc(
                ["exec", "-T", "backend", "alembic", "current"], "persistent revision"
            )
            require("0001_baseline (head)" in current, "Migration history lost")
            proxy_health(200, "upstream")
            verify_ports()
            verify_topology()
            print("PASS migration revision persisted after down/up")

        def cleanup() -> None:
            # Independent checks even if compose down itself fails.
            failed = False
            try:
                dc(["down"], "final down")
            except (SmokeFailure, OSError, subprocess.TimeoutExpired):
                failed = True
                print("FAIL final down", file=sys.stderr)
            for check, name in (
                (project_containers, "containers"),
                (project_networks, "networks"),
            ):
                try:
                    require(not check(PROJECT), f"Project {name} remain")
                except (SmokeFailure, OSError, subprocess.TimeoutExpired):
                    failed = True
                    print(f"FAIL final {name} check", file=sys.stderr)
            require(not failed, "Cleanup incomplete; inspect only the named project")
            print(
                "PASS temporary project containers and networks removed; no volume deletion"
            )

        guarded_cleanup(action, cleanup, preflight=preflight)
        verify_volume(PROJECT)
        print("PASS test volume retained; one-time credential discarded on exit")
    print("PASS INF-006 Compose smoke")


if __name__ == "__main__":
    try:
        if len(sys.argv) == 1:
            run()
        elif (
            len(sys.argv) == 3
            and sys.argv[1] == "--local"
            and sys.argv[2] in {"init", "up", "migrate", "down"}
        ):
            local_run(sys.argv[2])
        else:
            raise SmokeFailure("Usage: inf006_smoke.py [--local init|up|migrate|down]")
    except (
        SmokeFailure,
        OSError,
        subprocess.TimeoutExpired,
        ValueError,
        KeyboardInterrupt,
    ) as exc:
        # Never print subprocess arguments, environment, or raw output.
        print(
            f"FAIL {exc}"
            if isinstance(exc, SmokeFailure)
            else f"FAIL {type(exc).__name__}",
            file=sys.stderr,
        )
        sys.exit(1)
