from datetime import datetime, timedelta, timezone
import pytest
from app.backend.services.trust import calculate_trust
from app.backend.services.point_votes import voter_hash, new_voter_token
from app.backend.schemas.trust import VoteWrite
from pydantic import ValidationError

NOW = datetime(2026, 1, 1, tzinfo=timezone.utc)

def test_prior_and_decay():
    assert calculate_trust([], point_type="event", now=NOW).probability == 0.5
    result = calculate_trust([(1, NOW), (-1, NOW-timedelta(hours=2))], point_type="event", now=NOW)
    assert result.probability == pytest.approx(2/3.5)
    assert result.effective_votes == pytest.approx(1.5)
    assert result.vote_count == 2

def test_permanent_and_future():
    result = calculate_trust([(1, NOW-timedelta(days=30)), (1, NOW+timedelta(days=1))],
                             point_type="permanent", now=NOW)
    assert result.positive_weight == pytest.approx(1.5)

def test_invalid_inputs():
    with pytest.raises(ValueError):
        calculate_trust([], point_type="event", now=NOW.replace(tzinfo=None))
    with pytest.raises(ValueError):
        calculate_trust([(0, NOW)], point_type="event", now=NOW)
    with pytest.raises(ValueError):
        calculate_trust([(1, NOW.replace(tzinfo=None))], point_type="event", now=NOW)
    with pytest.raises(ValueError):
        calculate_trust([], point_type="bad", now=NOW)
    with pytest.raises(ValidationError):
        VoteWrite(value=0)

def test_token_hash():
    token = new_voter_token()
    assert voter_hash(token) and voter_hash(token) != token
    assert voter_hash("invalid") is None
    assert voter_hash(None) is None
