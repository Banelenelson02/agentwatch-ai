import time
import uuid
from datetime import UTC, datetime

import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
DEFAULT_MODEL = "qwen2.5:0.5b"


def collect_telemetry(
    prompt: str,
    model: str = DEFAULT_MODEL,
) -> dict:
    """
    Send a prompt to Ollama and return
    the raw AI response and telemetry.
    """

    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
    }

    response = requests.post(
        OLLAMA_URL,
        json=payload,
        timeout=60,
    )

    response.raise_for_status()

    return response.json()


def normalize_telemetry(
    response: dict,
    agent_id: str,
    session_id: str,
) -> dict:
    """
    Convert a successful Ollama response into
    the standard AgentWatch telemetry schema.
    """

    if not isinstance(response, dict):
        raise TypeError("Expected a JSON object")

    if response.get("done") is not True:
        raise ValueError("Ollama response is incomplete")

    timestamp = datetime.fromisoformat(response["created_at"])

    if timestamp.tzinfo is None:
        raise ValueError("Timestamp must include a timezone")

    for field in (
        "prompt_eval_count",
        "eval_count",
        "total_duration",
    ):
        value = response[field]

        if type(value) is not int or value < 0:
            raise ValueError(f"Invalid metric: {field}")

    if not isinstance(response["model"], str) or not response["model"]:
        raise ValueError("Invalid model identifier")

    return {
        "event_id": str(uuid.uuid4()),
        "event_type": "agent_response",
        "schema_version": 1,
        "agent_id": agent_id,
        "session_id": session_id,
        "model_id": response["model"],
        "provider": "ollama",
        "prompt_version": "v1",
        "timestamp": timestamp.astimezone(UTC).isoformat(),
        "input_tokens": response["prompt_eval_count"],
        "output_tokens": response["eval_count"],
        "latency_ms": round(
            response["total_duration"] / 1_000_000
        ),
        "status": "success",
        "error_code": None,
        "source": "real",
    }


def create_failure_event(
    agent_id: str,
    session_id: str,
    model: str,
    error_code: str,
    latency_ms: int,
) -> dict:
    """
    Create a telemetry event for a failed AI request.
    """

    return {
        "event_id": str(uuid.uuid4()),
        "event_type": "agent_response",
        "schema_version": 1,
        "agent_id": agent_id,
        "session_id": session_id,
        "model_id": model,
        "provider": "ollama",
        "prompt_version": "v1",
        "timestamp": datetime.now(UTC).isoformat(),
        "input_tokens": None,
        "output_tokens": None,
        "latency_ms": latency_ms,
        "status": "failure",
        "error_code": error_code,
        "source": "real",
    }


def capture_event(
    prompt: str,
    agent_id: str,
    session_id: str,
    model: str = DEFAULT_MODEL,
) -> dict:
    """
    Capture successful and failed AI requests
    using consistent end-to-end latency measurements.
    """

    start_time = time.perf_counter()

    try:
        response = collect_telemetry(prompt, model)

        event = normalize_telemetry(
            response,
            agent_id,
            session_id,
        )

        event["latency_ms"] = round(
            (time.perf_counter() - start_time) * 1000
        )

        return event

    except requests.exceptions.Timeout:
        error_code = "timeout"

    except requests.exceptions.ConnectionError:
        error_code = "connection_error"

    except requests.exceptions.HTTPError as error:
        if (
            error.response is not None
            and error.response.status_code == 404
        ):
            error_code = "model_unavailable"
        else:
            error_code = "http_error"

    except requests.exceptions.JSONDecodeError:
        error_code = "invalid_response"

    except requests.exceptions.RequestException:
        error_code = "request_error"

    except (ValueError, KeyError, TypeError):
        error_code = "invalid_response"

    latency_ms = round(
        (time.perf_counter() - start_time) * 1000
    )

    return create_failure_event(
        agent_id,
        session_id,
        model,
        error_code,
        latency_ms,
    )