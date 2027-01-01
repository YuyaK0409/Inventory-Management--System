"""Explicit PostgreSQL URLs and bounded, read-only readiness checks."""

import os

from psycopg import AsyncConnection
from sqlalchemy import URL, make_url


def database_url(variable: str = "DATABASE_URL") -> URL:
    """Do not fall back to SQLite, implicit credentials or a default server."""
    try:
        url = make_url(os.environ.get(variable, ""))
    except Exception:  # noqa: BLE001 - do not expose a malformed credential URL
        raise ValueError("PostgreSQL configuration is invalid") from None
    if (
        url.drivername != "postgresql+psycopg"
        or not url.host
        or not url.database
        or not url.username
        or url.password is None
        or not url.port
    ):
        raise ValueError("Explicit PostgreSQL connection configuration is required")
    return url


async def database_ready() -> bool:
    """Use a fresh real connection; never cache success or expose DB diagnostics."""
    url = database_url().set(drivername="postgresql")
    async with (
        await AsyncConnection.connect(
            url.render_as_string(hide_password=False),
            connect_timeout=2,
            options="-c statement_timeout=1000",
            autocommit=True,
        ) as connection,
        connection.cursor() as cursor,
    ):
        await cursor.execute("SELECT 1")
        return await cursor.fetchone() == (1,)
