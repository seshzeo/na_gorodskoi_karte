from datetime import datetime
from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column
from app.backend.models.base import Base

class PointVote(Base):
    __tablename__ = "point_votes"
    __table_args__ = (
        CheckConstraint("value IN (-1, 1)", name="ck_point_votes_value"),
        Index("ix_point_votes_point_id", "point_id"),
    )
    point_id: Mapped[int] = mapped_column(ForeignKey("points.id", ondelete="CASCADE"), primary_key=True)
    voter_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    value: Mapped[int] = mapped_column(Integer, nullable=False)
    voted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
