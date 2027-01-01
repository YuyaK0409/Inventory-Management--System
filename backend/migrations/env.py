"""Run migrations only with explicit, separately supplied connection settings."""

from alembic import context
from sqlalchemy import MetaData, create_engine, pool

from app.db.connection import database_url

target_metadata = MetaData()


def run_migrations_online() -> None:
    engine = create_engine(
        database_url("MIGRATION_DATABASE_URL"),
        poolclass=pool.NullPool,
        connect_args={"connect_timeout": 2},
        hide_parameters=True,
    )
    try:
        with engine.connect() as connection:
            context.configure(connection=connection, target_metadata=target_metadata)
            with context.begin_transaction():
                context.run_migrations()
    finally:
        engine.dispose()


# Do not print driver exceptions (they can contain connection details).
try:
    if context.is_offline_mode():
        raise RuntimeError("Offline migrations are not supported in INF-005")
    run_migrations_online()
except Exception:  # noqa: BLE001 - strip potentially sensitive driver diagnostics
    raise RuntimeError("Migration failed; inspect the configuration securely") from None
