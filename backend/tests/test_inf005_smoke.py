"""Local-only orchestration regression checks; fake Docker responses, no DB."""

import os
import socket
from collections.abc import Callable

import pytest
from sqlalchemy import URL

from scripts import inf005_smoke as smoke

CID = "a" * 64


@pytest.mark.parametrize("state", ["running", "created", "exited"])
def test_cleanup_only_owned_container(monkeypatch: pytest.MonkeyPatch, state: str) -> None:
    commands: list[tuple[str, ...]] = []
    remaining = CID

    def fake_docker(*args: str) -> str:
        nonlocal remaining
        commands.append(args)
        if args[0] == "ps":
            return remaining
        if args[0] == "inspect":
            assert args[-1] == CID
            return "false" if "Paused" in args[2] else state
        if args[0] in {"stop", "rm"}:
            assert args[-1] == CID
            remaining = ""
            return CID
        raise AssertionError("Unexpected Docker command")

    monkeypatch.setattr(smoke, "docker", fake_docker)
    smoke.cleanup("owned-token")
    assert any(command[0] == ("stop" if state == "running" else "rm") for command in commands)
    assert all(
        "label=local.inf005.run=owned-token" in command
        for command in commands
        if command[0] == "ps"
    )


def test_cleanup_refuses_ambiguous_ownership(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_docker(*args: str) -> str:
        assert args[0] == "ps"
        return CID + "\n" + "b" * 64

    monkeypatch.setattr(smoke, "docker", fake_docker)
    with pytest.raises(smoke.SmokeFailure, match="Ambiguous"):
        smoke.cleanup("owned-token")


def test_cleanup_after_run_error(monkeypatch: pytest.MonkeyPatch) -> None:
    cleaned: list[str] = []
    for key in tuple(os.environ):
        if key.upper().startswith("PG"):
            monkeypatch.delenv(key)

    def fake_docker(*args: str, env: dict[str, str] | None = None) -> str:
        if args[:2] == ("context", "show"):
            return "desktop-linux"
        if args[:2] == ("context", "inspect"):
            return "npipe:////./pipe/dockerDesktopLinuxEngine"
        if args[0] == "info":
            return "linux/amd64"
        if args[0] == "pull":
            return ""
        if args[:2] == ("image", "inspect"):
            return "linux/amd64"
        if args[0] == "run":
            assert env is not None and env.get("POSTGRES_PASSWORD")
            raise smoke.SmokeFailure("synthetic start failure")
        raise AssertionError("Unexpected Docker command")

    monkeypatch.delenv("DOCKER_CONTEXT", raising=False)
    monkeypatch.delenv("DOCKER_HOST", raising=False)
    monkeypatch.setattr(smoke, "docker", fake_docker)
    cleanup: Callable[[str], None] = cleaned.append
    monkeypatch.setattr(smoke, "cleanup", cleanup)
    with pytest.raises(smoke.SmokeFailure, match="synthetic start failure"):
        smoke.run()
    assert len(cleaned) == 1


def test_live_http_rejects_unready_server(monkeypatch: pytest.MonkeyPatch) -> None:
    for key in tuple(os.environ):
        if key.upper().startswith("PG"):
            monkeypatch.delenv(key)
    # Reserve a private unlistened loopback port, never connect to an existing DB.
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        url = URL.create(
            "postgresql+psycopg",
            username="dummy",
            password="dummy",
            host="127.0.0.1",
            port=sock.getsockname()[1],
            database="dummy",
        )
        with pytest.raises(smoke.SmokeFailure, match="Live HTTP health failed"):
            smoke.live_http(url)
