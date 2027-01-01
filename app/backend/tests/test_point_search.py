from sqlalchemy import select
from sqlalchemy.dialects import postgresql
from app.backend.models.point import Point
from app.backend.repositories.points import _apply_point_filters


def test_search_escapes_wildcards_and_uses_both_fields():
    query = _apply_point_filters(select(Point.id), bbox=None, category_ids=None,
                                 event_after=None, event_before=None, search="50%_\\")
    compiled = query.compile(dialect=postgresql.dialect())
    assert "ILIKE" in str(compiled)
    assert "title" in str(compiled) and "description" in str(compiled)
    assert "%50\\%\\_\\\\%" in compiled.params.values()
