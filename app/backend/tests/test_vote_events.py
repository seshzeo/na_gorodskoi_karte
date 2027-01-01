from unittest.mock import MagicMock
from app.backend.services.vote_events import record_vote_event
from app.backend.models.vote_event import VoteEvent


def test_record_vote_event_in_session():
    db = MagicMock()
    record_vote_event(db, 3, "a" * 64, 1)
    event = db.add.call_args.args[0]
    assert isinstance(event, VoteEvent)
    assert (event.point_id, event.voter_hash, event.value) == (3, "a" * 64, 1)
    db.commit.assert_not_called()


def test_removal_is_recorded_as_null():
    db = MagicMock()
    record_vote_event(db, 3, "a" * 64, None)
    assert db.add.call_args.args[0].value is None
