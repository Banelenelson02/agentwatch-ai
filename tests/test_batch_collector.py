import uuid
from unittest.mock import Mock

import pytest

from src.collectors import batch_collector as collector


@pytest.fixture
def mock_capture(monkeypatch):

    def fake_capture(prompt, agent_id, session_id, model):
        return {
            "event_id": str(uuid.uuid4()),
            "agent_id": agent_id,
            "session_id": session_id,
            "model_id": model,
            "status": "success",
        }

    mock = Mock(side_effect=fake_capture)

    monkeypatch.setattr(
        collector,
        "capture_event",
        mock,
    )

    return mock


def test_batch_event_count(mock_capture):
    prompts = ["Python", "SQL", "Docker"]

    events = collector.collect_batch(
        prompts,
        agent_id="education_agent",
    )

    assert len(events) == 3
    assert mock_capture.call_count == 3


def test_shared_session_id(mock_capture):
    events = collector.collect_batch(
        ["Python", "SQL", "Docker"],
        agent_id="education_agent",
    )

    session_ids = {
        event["session_id"]
        for event in events
    }

    assert len(session_ids) == 1


def test_separate_batch_sessions(mock_capture):
    first_batch = collector.collect_batch(
        ["Python"],
        agent_id="education_agent",
    )

    second_batch = collector.collect_batch(
        ["SQL"],
        agent_id="education_agent",
    )

    assert (
        first_batch[0]["session_id"]
        != second_batch[0]["session_id"]
    )


def test_unique_event_ids(mock_capture):
    events = collector.collect_batch(
        ["Python", "SQL", "Docker"],
        agent_id="education_agent",
    )

    event_ids = {
        event["event_id"]
        for event in events
    }

    assert len(event_ids) == len(events)


def test_batch_continues_after_failure(monkeypatch):
    mock = Mock(
        side_effect=[
            {"status": "success"},
            {
                "status": "failure",
                "error_code": "timeout",
            },
            {"status": "success"},
        ]
    )

    monkeypatch.setattr(
        collector,
        "capture_event",
        mock,
    )

    events = collector.collect_batch(
        ["Python", "SQL", "Docker"],
        agent_id="education_agent",
    )

    assert len(events) == 3

    assert events[0]["status"] == "success"
    assert events[1]["status"] == "failure"
    assert events[2]["status"] == "success"

    assert mock.call_count == 3


def test_empty_batch(mock_capture):
    events = collector.collect_batch(
        [],
        agent_id="education_agent",
    )

    assert events == []

    mock_capture.assert_not_called()


def test_custom_model(mock_capture):
    events = collector.collect_batch(
        ["Python"],
        agent_id="education_agent",
        model="gemma3:1b",
    )

    assert events[0]["model_id"] == "gemma3:1b"

    assert (
        mock_capture.call_args.kwargs["model"]
        == "gemma3:1b"
    )