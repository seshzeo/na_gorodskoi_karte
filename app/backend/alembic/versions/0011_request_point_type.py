"""Allow permanent place requests."""
from alembic import op
import sqlalchemy as sa

revision = "0011_request_point_type"
down_revision = "0010_vote_events"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("point_requests", sa.Column("point_type", sa.String(20), nullable=False, server_default="event"))
    op.alter_column("point_requests", "event_at", existing_type=sa.DateTime(timezone=True), nullable=True)
    op.create_check_constraint("ck_request_type_event_at", "point_requests",
        "(point_type = 'event' AND event_at IS NOT NULL) OR (point_type = 'permanent' AND event_at IS NULL)")


def downgrade():
    op.execute("UPDATE point_requests SET event_at = created_at WHERE event_at IS NULL")
    op.drop_constraint("ck_request_type_event_at", "point_requests", type_="check")
    op.alter_column("point_requests", "event_at", existing_type=sa.DateTime(timezone=True), nullable=False)
    op.drop_column("point_requests", "point_type")
