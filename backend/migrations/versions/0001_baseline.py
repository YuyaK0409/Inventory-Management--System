"""Initial migration history; no business tables in INF-005."""

revision = "0001_baseline"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Alembic creates and records its own revision table."""


def downgrade() -> None:
    """No business objects to remove."""
