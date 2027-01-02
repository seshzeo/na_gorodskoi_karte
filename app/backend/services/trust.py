"""Time-decayed Beta-style evidence score."""
from dataclasses import dataclass
from datetime import datetime
from math import exp2
from typing import Iterable, Literal

@dataclass(frozen=True)
class TrustResult:
    probability: float
    positive_weight: float
    negative_weight: float
    vote_count: int
    effective_votes: float

def calculate_trust(votes: Iterable[tuple[int, datetime]], *,
                    point_type: Literal["event", "permanent"], now: datetime) -> TrustResult:
    if now.utcoffset() is None:
        raise ValueError("now must be timezone aware")
    if point_type not in ("event", "permanent"):
        raise ValueError("unknown point type")
    half_life = 7200 if point_type == "event" else 30 * 86400
    positive = negative = 0.0
    count = 0
    for value, voted_at in votes:
        if value not in (-1, 1) or voted_at.utcoffset() is None:
            raise ValueError("invalid vote")
        age = max(0.0, (now - voted_at).total_seconds())
        weight = exp2(-age / half_life)
        if value == 1:
            positive += weight
        else:
            negative += weight
        count += 1
    return TrustResult((1.0 + positive) / (2.0 + positive + negative),
                       positive, negative, count, positive + negative)
