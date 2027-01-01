"""Record accepted vote actions for abuse review.
Revision ID: 0010_vote_events
Revises: 0009_vote_rate_limits
"""
from alembic import op
import sqlalchemy as sa

revision = "0010_vote_events"
down_revision = "0009_vote_rate_limits"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table("vote_events",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("point_id", sa.Integer(), sa.ForeignKey("points.id", ondelete="CASCADE"), nullable=False),
        sa.Column("voter_hash", sa.String(64), nullable=False),
        sa.Column("value", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("value IS NULL OR value IN (-1, 1)", name="ck_vote_events_value"))
    op.create_index("ix_vote_events_voter_time", "vote_events", ["voter_hash", "created_at"])
    op.create_index("ix_vote_events_point_time", "vote_events", ["point_id", "created_at"])


def downgrade():
    op.drop_index("ix_vote_events_point_time", table_name="vote_events")
    op.drop_index("ix_vote_events_voter_time", table_name="vote_events")
    op.drop_table("vote_events")
