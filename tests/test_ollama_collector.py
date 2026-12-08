from unittest.mock import Mock

import pytest
import requests

from src.collectors import ollama_collector as collector
from src.generators.synthetic_generator import generate_events


@pytest.fixture
def raw_response():
    return {
        "model": "qwen2.5:0.5b",
        "created_at": "2026-12-02T18:00:00Z",
        "response": "SQL is a query language.",
        "done": True,
        "prompt_eval_count": 34,
        "eval_count": 46,
        "total_duration": 817834792,
    }


def test_collect_telemetry(monkeypatch, raw_response):
    mock_response = Mock()
    mock_response.json.return_value = raw_response

    mock_post = Mock(return_value=mock_response)

    monkeypatch.setattr(
        collector.requests,
        "post",
        mock_post,
    )

    result = collector.collect_telemetry("What is SQL?")

    assert result == raw_response

    mock_post.assert_called_once_with(
        collector.OLLAMA_URL,
        json={
            "model": collector.DEFAULT_MODEL,
            "prompt": "What is SQL?",
            "stream": False,
        },
        timeout=60,
    )

    mock_response.raise_for_status.assert_called_once()


def test_normalize_telemetry(raw_response):
    event = collector.normalize_telemetry(
        raw_response,
        "database_agent",
        "session_001",
    )

    assert event["status"] == "success"
    assert event["source"] == "real"
    assert event["input_tokens"] == 34
    assert event["output_tokens"] == 46
    assert event["latency_ms"] == 818
    assert event["error_code"] is None


def test_schema_compatibility(raw_response):
    real = collector.normalize_telemetry(
        raw_response,
        "database_agent",
        "session_001",
    )

    synthetic = generate_events(1)[0]

    assert set(real) == set(synthetic)


def test_capture_success(monkeypatch, raw_response):
    monkeypatch.setattr(
        collector,
        "collect_telemetry",
        Mock(return_value=raw_response),
    )

    event = collector.capture_event(
        "What is SQL?",
        "database_agent",
        "session_001",
    )

    assert event["status"] == "success"
    assert event["latency_ms"] >= 0
    assert event["error_code"] is None


@pytest.mark.parametrize(
    "exception,error_code",
    [
        (requests.exceptions.Timeout(), "timeout"),
        (
            requests.exceptions.ConnectionError(),
            "connection_error",
        ),
    ],
)
def test_network_failure(monkeypatch, exception, error_code):
    monkeypatch.setattr(
        collector,
        "collect_telemetry",
        Mock(side_effect=exception),
    )

    event = collector.capture_event(
        "What is SQL?",
        "database_agent",
        "session_001",
    )

    assert event["status"] == "failure"
    assert event["error_code"] == error_code
    assert event["input_tokens"] is None
    assert event["output_tokens"] is None


@pytest.mark.parametrize(
    "status_code,error_code",
    [
        (404, "model_unavailable"),
        (500, "http_error"),
    ],
)
def test_http_failure(monkeypatch, status_code, error_code):
    response = requests.Response()
    response.status_code = status_code

    error = requests.exceptions.HTTPError(response=response)

    monkeypatch.setattr(
        collector,
        "collect_telemetry",
        Mock(side_effect=error),
    )

    event = collector.capture_event(
        "What is SQL?",
        "database_agent",
        "session_001",
    )

    assert event["status"] == "failure"
    assert event["error_code"] == error_code


@pytest.mark.parametrize(
    "field,value",
    [
        ("done", False),
        ("eval_count", -10),
        ("created_at", "invalid-date"),
        ("total_duration", "invalid-duration"),
    ],
)
def test_invalid_response(
    monkeypatch,
    raw_response,
    field,
    value,
):
    raw_response[field] = value

    monkeypatch.setattr(
        collector,
        "collect_telemetry",
        Mock(return_value=raw_response),
    )

    event = collector.capture_event(
        "What is SQL?",
        "database_agent",
        "session_001",
    )

    assert event["status"] == "failure"
    assert event["error_code"] == "invalid_response"


def test_success_end_to_end_latency(monkeypatch, raw_response):
    monkeypatch.setattr(
        collector,
        "collect_telemetry",
        Mock(return_value=raw_response),
    )

    monkeypatch.setattr(
        collector.time,
        "perf_counter",
        Mock(side_effect=[10.0, 12.5]),
    )

    event = collector.capture_event(
        "What is SQL?",
        "database_agent",
        "session_001",
    )

    assert event["status"] == "success"
    assert event["latency_ms"] == 2500


def test_failure_end_to_end_latency(monkeypatch):
    monkeypatch.setattr(
        collector,
        "collect_telemetry",
        Mock(side_effect=requests.exceptions.Timeout()),
    )

    monkeypatch.setattr(
        collector.time,
        "perf_counter",
        Mock(side_effect=[10.0, 15.0]),
    )

    event = collector.capture_event(
        "What is SQL?",
        "database_agent",
        "session_001",
    )

    assert event["status"] == "failure"
    assert event["latency_ms"] == 5000
    assert event["error_code"] == "timeout"
