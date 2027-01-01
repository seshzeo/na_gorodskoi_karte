from datetime import datetime
from sqlalchemy import BigInteger, CheckConstraint, DateTime, ForeignKey, Index, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column
from app.backend.models.base import Base


class VoteEvent(Base):
    __tablename__ = "vote_events"
    __table_args__ = (
        CheckConstraint("value IS NULL OR value IN (-1, 1)", name="ck_vote_events_value"),
        Index("ix_vote_events_voter_time", "voter_hash", "created_at"),
        Index("ix_vote_events_point_time", "point_id", "created_at"),
    )
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    point_id: Mapped[int] = mapped_column(ForeignKey("points.id", ondelete="CASCADE"), nullable=False)
    voter_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    # NULL denotes a removal request; repeated requests are intentionally recorded.
    value: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
