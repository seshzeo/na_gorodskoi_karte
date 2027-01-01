"""Add shared vote action rate limits.
Revision ID: 0009_vote_rate_limits
Revises: 0008_point_votes
"""
from alembic import op
import sqlalchemy as sa
revision = "0009_vote_rate_limits"
down_revision = "0008_point_votes"
branch_labels = None
depends_on = None

def upgrade():
    op.create_table("vote_rate_limits",
        sa.Column("voter_hash", sa.String(64), primary_key=True),
        sa.Column("window_start", sa.DateTime(timezone=True), nullable=False),
        sa.Column("actions", sa.Integer(), nullable=False),
        sa.CheckConstraint("actions > 0", name="ck_vote_rate_limits_actions"))
    op.create_index("ix_vote_rate_limits_window_start", "vote_rate_limits", ["window_start"])

def downgrade():
    op.drop_index("ix_vote_rate_limits_window_start", table_name="vote_rate_limits")
    op.drop_table("vote_rate_limits")
