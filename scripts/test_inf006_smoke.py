"""Local guard and cleanup regressions; no Docker calls."""

import json
from pathlib import Path

import pytest
from inf006_smoke import (
    SmokeFailure,
    create_env_file,
    guarded_cleanup,
    validate_env_file,
    validate_environment,
    validate_rendered_config,
)


@pytest.mark.parametrize(
    "key",
    [
        "DOCKER_HOST",
        "docker_config",
        "COMPOSE_FILE",
        "compose_profiles",
        "INF006_DB_PASSWORD",
        "DATABASE_URL",
        "MIGRATION_DATABASE_URL",
        "backend_internal_origin",
        "NEXT_PUBLIC_CONFIG",
    ],
)
def test_environment_override_rejected(key: str) -> None:
    with pytest.raises(SmokeFailure, match="Remove ambient"):
        validate_environment({key: "fixture"})
    validate_environment({"PATH": "fixture"})


@pytest.mark.parametrize(
    "content",
    [
        "",
        "INF006_DB_PASSWORD=too-short",
        "INF006_DB_PASSWORD=" + "z" * 64,
        "INF006_DB_PASSWORD=" + "a" * 64 + "\nINF006_DB_PASSWORD=" + "b" * 64,
        "INF006_DB_PASSWORD=" + "a" * 64 + "\nCOMPOSE_FILE=elsewhere",
        "INF006_DB_PASSWORD=" + "a" * 64 + " ",
    ],
)
def test_secret_format_rejected_without_value(tmp_path: Path, content: str) -> None:
    path = tmp_path / ".env"
    path.write_text(content, encoding="ascii")
    with pytest.raises(SmokeFailure, match="exactly one 64-character"):
        validate_env_file(path)


def test_generated_file_and_no_overwrite(tmp_path: Path) -> None:
    path = tmp_path / ".env"
    create_env_file(path)
    validate_env_file(path)
    before = path.read_bytes()
    with pytest.raises(SmokeFailure, match="not overwritten"):
        create_env_file(path)
    assert path.read_bytes() == before


def test_cleanup_failure_preserves_primary_error(
    capsys: pytest.CaptureFixture[str],
) -> None:
    def fail() -> None:
        raise SmokeFailure("primary")

    def cleanup() -> None:
        raise SmokeFailure("cleanup")

    with pytest.raises(SmokeFailure, match="primary"):
        guarded_cleanup(fail, cleanup)
    assert "FAIL cleanup after primary failure" in capsys.readouterr().err


def test_cleanup_failure_after_success_is_failure() -> None:
    def cleanup() -> None:
        raise SmokeFailure("cleanup")

    with pytest.raises(SmokeFailure, match="cleanup"):
        guarded_cleanup(lambda: None, cleanup)


def rendered_fixture() -> dict[str, dict[str, dict[str, object]]]:
    password = "a" * 64
    url = f"postgresql+psycopg://inventory:{password}@db:5432/inventory"
    return {
        "services": {
            "db": {
                "environment": {
                    "POSTGRES_USER": "inventory",
                    "POSTGRES_DB": "inventory",
                    "POSTGRES_PASSWORD": password,
                },
                "networks": {"database": None},
            },
            "backend": {
                "environment": {"DATABASE_URL": url, "MIGRATION_DATABASE_URL": url},
                "networks": {"database": None, "application": None},
            },
            "frontend": {
                "environment": {"BACKEND_INTERNAL_ORIGIN": "http://backend:8000"},
                "networks": {"application": None},
                "ports": [
                    {
                        "host_ip": "127.0.0.1",
                        "target": 3000,
                        "published": "3000",
                        "protocol": "tcp",
                    }
                ],
            },
        },
        "networks": {"application": {}, "database": {"internal": True}},
    }


def test_effective_compose_configuration() -> None:
    validate_rendered_config(json.dumps(rendered_fixture()), "a" * 64)


@pytest.mark.parametrize(
    ("service", "key", "value"),
    [
        ("db", "ports", [{"target": 5432}]),
        ("backend", "ports", [{"target": 8000}]),
        ("backend", "environment", {"DATABASE_URL": "secret-fixture"}),
        ("frontend", "environment", {"NEXT_PUBLIC_SECRET": "secret-fixture"}),
        ("frontend", "environment", {"BACKEND_INTERNAL_ORIGIN": "http://other:8000"}),
        ("frontend", "networks", {"application": None, "database": None}),
        (
            "frontend",
            "ports",
            [{"host_ip": "0.0.0.0", "target": 3000, "published": "3000"}],
        ),
        ("frontend", "network_mode", "host"),
    ],
)
def test_effective_config_rejects_mismatch(
    service: str, key: str, value: object
) -> None:
    config = rendered_fixture()
    config["services"][service][key] = value
    with pytest.raises(SmokeFailure) as exc:
        validate_rendered_config(json.dumps(config), "a" * 64)
    assert "secret-fixture" not in str(exc.value)
    assert "a" * 64 not in str(exc.value)


def test_effective_config_rejects_noninternal_database() -> None:
    config = rendered_fixture()
    config["networks"]["database"]["internal"] = False
    with pytest.raises(SmokeFailure):
        validate_rendered_config(json.dumps(config), "a" * 64)


@pytest.mark.parametrize("raw", ["secret-fixture", "null", "{}", "[]"])
def test_invalid_rendered_config_is_redacted(raw: str) -> None:
    with pytest.raises(
        SmokeFailure, match="Invalid effective local Compose configuration"
    ) as exc:
        validate_rendered_config(raw, "a" * 64)
    assert "secret-fixture" not in str(exc.value)


@pytest.mark.parametrize(
    ("network", "key", "value"),
    [
        ("application", "internal", True),
        ("application", "external", True),
        ("database", "external", True),
    ],
)
def test_network_attributes_rejected(network: str, key: str, value: object) -> None:
    config = rendered_fixture()
    config["networks"][network][key] = value
    with pytest.raises(SmokeFailure):
        validate_rendered_config(json.dumps(config), "a" * 64)


def test_unexpected_network_rejected() -> None:
    config = rendered_fixture()
    config["networks"]["other"] = {}
    with pytest.raises(SmokeFailure):
        validate_rendered_config(json.dumps(config), "a" * 64)


def test_preflight_failure_never_runs_action_or_cleanup() -> None:
    def reject() -> None:
        raise SmokeFailure("preflight rejected")

    def forbidden() -> None:
        pytest.fail("No resource action or cleanup before preflight succeeds")

    with pytest.raises(SmokeFailure, match="preflight rejected"):
        guarded_cleanup(forbidden, forbidden, preflight=reject)


def test_preflight_precedes_action_and_cleanup() -> None:
    calls: list[str] = []
    guarded_cleanup(
        lambda: calls.append("action"),
        lambda: calls.append("cleanup"),
        preflight=lambda: calls.append("preflight"),
    )
    assert calls == ["preflight", "action", "cleanup"]


@pytest.mark.parametrize("service", ["backend", "frontend"])
def test_dockerignore_secret_exclusions(service: str) -> None:
    root = Path(__file__).resolve().parents[1]
    rules = (root / service / ".dockerignore").read_text(encoding="utf-8").splitlines()
    expected = {
        "**/.env*",
        "**/*.pem",
        "**/*.key",
        "**/secrets",
        "**/secrets/**",
        "**/credentials",
        "**/credentials/**",
        "**/credentials.json",
        "**/.aws",
        "**/.aws/**",
        "**/.ssh",
        "**/.ssh/**",
        "**/.secrets",
        "**/.secrets/**",
        "**/.npmrc",
        "**/.pypirc",
        "**/.netrc",
        "**/.git-credentials",
        "**/*.p12",
        "**/*.pfx",
        "**/*.jks",
        "**/*.ppk",
        "**/*.p8",
        "**/*.kdbx",
        "**/id_rsa",
        "**/id_ed25519",
        "**/id_ecdsa",
        "**/id_dsa",
        "**/.pgpass",
        "**/pgpass.conf",
    }
    assert expected <= set(rules)
    # Exclusions must follow every allow-list rule; no later negation can reinclude them.
    last_allow = max(i for i, line in enumerate(rules) if line.startswith("!"))
    assert all(rules.index(rule) > last_allow for rule in expected)
