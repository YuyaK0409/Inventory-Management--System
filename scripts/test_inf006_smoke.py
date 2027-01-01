"""Local guard and cleanup regressions; no Docker calls."""

from pathlib import Path

import pytest
from inf006_smoke import (
    SmokeFailure,
    create_env_file,
    guarded_cleanup,
    validate_env_file,
    validate_environment,
)


@pytest.mark.parametrize(
    "key",
    ["DOCKER_HOST", "docker_config", "COMPOSE_FILE", "compose_profiles", "INF006_DB_PASSWORD"],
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


def test_cleanup_failure_preserves_primary_error(capsys: pytest.CaptureFixture[str]) -> None:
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
