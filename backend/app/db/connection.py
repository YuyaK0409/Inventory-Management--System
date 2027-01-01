"""Explicit PostgreSQL URLs and bounded, read-only readiness checks."""

import os
import re

from psycopg import AsyncConnection
from sqlalchemy import URL, make_url

# Reject libpq environment overrides rather than silently connecting elsewhere.
# TLS/credential configuration for non-local deployments is a later task.
LIBPQ_ENV_PREFIX = "PG"


def database_url(variable: str = "DATABASE_URL") -> URL:
    """Do not fall back to SQLite, implicit credentials or a default server."""
    if any(key.upper().startswith(LIBPQ_ENV_PREFIX) for key in os.environ):
        raise ValueError("Explicit PostgreSQL configuration cannot use ambient PG variables")
    try:
        url = make_url(os.environ.get(variable, ""))
    except Exception:  # noqa: BLE001 - do not expose a malformed credential URL
        raise ValueError("PostgreSQL configuration is invalid") from None
    if (
        url.drivername != "postgresql+psycopg"
        or not url.host
        or re.fullmatch(r"[A-Za-z0-9_.:-]+", url.host) is None
        or not url.database
        or re.fullmatch(r"[A-Za-z0-9_.-]+", url.database) is None
        or not url.username
        or re.fullmatch(r"[A-Za-z0-9_.-]+", url.username) is None
        or not url.password
        or not url.password.strip()
        or url.port is None
        or not 1 <= url.port <= 65535
        or url.query
    ):
        raise ValueError("Explicit PostgreSQL connection configuration is required")
    return url


async def database_ready() -> bool:
    """Use a fresh real connection; never cache success or expose DB diagnostics."""
    url = database_url()
    async with (
        await AsyncConnection.connect(
            host=url.host,
            port=url.port,
            dbname=url.database,
            user=url.username,
            password=url.password,
            connect_timeout=2,
            options="-c statement_timeout=1000",
            autocommit=True,
        ) as connection,
        connection.cursor() as cursor,
    ):
        await cursor.execute("SELECT 1")
        return await cursor.fetchone() == (1,)
