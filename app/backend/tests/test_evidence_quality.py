from datetime import datetime, timedelta, timezone

import pytest

from app.backend.services.evidence_quality import calculate_evidence_quality


NOW = datetime(2027, 1, 2, 12, 0, tzinfo=timezone.utc)


def test_evidence_quality_reports_sample_and_temporal_weighting():
    result = calculate_evidence_quality(
        [NOW, NOW - timedelta(hours=2)],
        point_type="event",
        now=NOW,
    )

    assert result.vote_count == 2
    assert result.freshness_weight == pytest.approx(0.75)
    assert result.temporal_effective_sample_size == pytest.approx(1.8)
    assert result.temporal_effective_sample_size_ratio == pytest.approx(0.9)
    assert result.independence_status == "unverified"


def test_temporal_effective_sample_size_reflects_vote_age_concentration():
    result = calculate_evidence_quality(
        [NOW, NOW - timedelta(minutes=5)],
        point_type="event",
        now=NOW,
    )

    assert result.vote_count == 2
    assert result.temporal_effective_sample_size_ratio < 1


def test_empty_evidence_has_zero_diagnostics():
    result = calculate_evidence_quality([], point_type="permanent", now=NOW)

    assert result.vote_count == 0
    assert result.freshness_weight == 0
    assert result.temporal_effective_sample_size == 0
    assert result.temporal_effective_sample_size_ratio == 0


def test_permanent_points_decay_more_slowly_than_events():
    vote = [NOW - timedelta(hours=24)]
    event = calculate_evidence_quality(vote, point_type="event", now=NOW)
    permanent = calculate_evidence_quality(vote, point_type="permanent", now=NOW)

    assert permanent.freshness_weight > event.freshness_weight


def test_evidence_quality_rejects_naive_datetime():
    with pytest.raises(ValueError, match="invalid vote evidence"):
        calculate_evidence_quality(
            [datetime(2027, 1, 2)],
            point_type="event",
            now=NOW,
        )


def test_evidence_quality_rejects_unknown_point_type():
    with pytest.raises(ValueError, match="unknown point type"):
        calculate_evidence_quality([], point_type="temporary", now=NOW)
