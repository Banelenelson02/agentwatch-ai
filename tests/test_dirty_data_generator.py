from collections import Counter

import pytest

from src.generators.dirty_data_generator import generate_dirty_events


def test_dirty_event_count():
    events = generate_dirty_events(100)

    assert len(events) == 101


def test_duplicate_event():
    events = generate_dirty_events(100)

    event_ids = [event["event_id"] for event in events]

    counts = Counter(event_ids)

    assert len(event_ids) - len(counts) == 1
    assert events[0] == events[-1]


def test_negative_tokens():
    events = generate_dirty_events()

    assert events[1]["input_tokens"] == -50


def test_missing_agent_id():
    events = generate_dirty_events()

    assert "agent_id" not in events[2]


def test_invalid_timestamp():
    events = generate_dirty_events()

    assert events[3]["timestamp"] == "invalid-date"


def test_unsupported_schema():
    events = generate_dirty_events()

    assert events[4]["schema_version"] == 999


def test_invalid_count():
    with pytest.raises(ValueError):
        generate_dirty_events(3)
