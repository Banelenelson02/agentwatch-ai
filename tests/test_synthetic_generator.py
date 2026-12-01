from datetime import datetime, timedelta

from src.generators.synthetic_generator import generate_events


def test_event_count():
    events = generate_events(100)
    assert len(events) == 100


def test_reproducibility():
    first = generate_events(100, 42)
    second = generate_events(100, 42)

    assert first == second


def test_different_seeds():
    first = generate_events(100, 42)
    second = generate_events(100, 99)

    assert first != second


def test_unique_event_ids():
    events = generate_events(100)

    event_ids = [event["event_id"] for event in events]

    assert len(set(event_ids)) == len(events)


def test_token_counts():
    events = generate_events(100)

    for event in events:
        for field in ["input_tokens", "output_tokens"]:
            value = event[field]

            assert value is None or value >= 0


def test_utc_timestamps():
    events = generate_events(100)

    for event in events:
        timestamp = datetime.fromisoformat(event["timestamp"])

        assert timestamp.utcoffset() == timedelta(0)


def test_failed_requests():
    events = generate_events(100, 42)

    failed_events = [event for event in events if event["status"] == "failure"]

    assert len(failed_events) > 0

    for event in failed_events:
        assert event["error_code"] is not None
        assert event["output_tokens"] is None
