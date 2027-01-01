"""Descriptive evidence-quality diagnostics; not a truth or abuse score."""
from dataclasses import dataclass
from datetime import datetime
from math import exp2
from typing import Iterable, Literal


@dataclass(frozen=True)
class EvidenceQuality:
    vote_count: int
    distinct_voter_tokens: int
    freshness_weight: float
    temporal_effective_sample_size: float
    independence_status: Literal["unverified"] = "unverified"


def calculate_evidence_quality(
    votes: Iterable[tuple[str, datetime]],
    *,
    point_type: Literal["event", "permanent"],
    now: datetime,
) -> EvidenceQuality:
    """Summarize current votes without claiming that browser tokens are people.

    Kish effective sample size describes concentration introduced by temporal
    weights only. It does not measure social independence or Sybil resistance.
    """
    if now.utcoffset() is None:
        raise ValueError("now must be timezone aware")
    if point_type not in ("event", "permanent"):
        raise ValueError("unknown point type")

    half_life = 7200 if point_type == "event" else 30 * 86400
    weights: list[float] = []
    voters: set[str] = set()
    for voter_hash, voted_at in votes:
        if not voter_hash or voted_at.utcoffset() is None:
            raise ValueError("invalid vote evidence")
        age = max(0.0, (now - voted_at).total_seconds())
        weights.append(exp2(-age / half_life))
        voters.add(voter_hash)

    count = len(weights)
    weight_sum = sum(weights)
    squared_weight_sum = sum(weight * weight for weight in weights)
    effective_n = (weight_sum * weight_sum / squared_weight_sum
                   if squared_weight_sum else 0.0)
    return EvidenceQuality(
        vote_count=count,
        distinct_voter_tokens=len(voters),
        freshness_weight=weight_sum / count if count else 0.0,
        temporal_effective_sample_size=effective_n,
    )
