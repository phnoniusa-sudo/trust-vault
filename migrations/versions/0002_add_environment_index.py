"""Backward-compatible migration adding environment column and index on event_type."""
from __future__ import annotations

from alembic import op
import sqlalchemy as sa

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("audit_chain") as batch_op:
        batch_op.add_column(sa.Column("environment", sa.Text, nullable=False, server_default="production"))
    op.create_index("ix_audit_chain_event_type", "audit_chain", ["event_type"])


def downgrade() -> None:
    op.drop_index("ix_audit_chain_event_type", table_name="audit_chain")
    with op.batch_alter_table("audit_chain") as batch_op:
        batch_op.drop_column("environment")
