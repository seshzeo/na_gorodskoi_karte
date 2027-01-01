"""Anonymous point votes.
Revision ID: 0008_point_votes
Revises: 0007_point_types
"""
from alembic import op
import sqlalchemy as sa
revision = "0008_point_votes"
down_revision = "0007_point_types"
branch_labels = None
depends_on = None

def upgrade():
    op.create_table("point_votes",
        sa.Column("point_id", sa.Integer(), sa.ForeignKey("points.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("voter_hash", sa.String(64), primary_key=True),
        sa.Column("value", sa.Integer(), nullable=False),
        sa.Column("voted_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("value IN (-1, 1)", name="ck_point_votes_value"))
    op.create_index("ix_point_votes_point_id", "point_votes", ["point_id"])

def downgrade():
    op.drop_index("ix_point_votes_point_id", table_name="point_votes")
    op.drop_table("point_votes")
