import random
import uuid
from datetime import UTC, datetime, timedelta


def generate_event(rng, index, seed, start_time):
    event_id = uuid.uuid5(uuid.NAMESPACE_URL, f"agentwatch:v2:{seed}:event:{index}")

    session_id = uuid.uuid5(uuid.NAMESPACE_URL, f"agentwatch:v2:{seed}:session:{index}")

    agent_id = rng.choice(["travel_agent", "shopping_agent", "support_agent"])

    model_id = rng.choice(["qwen3:0.6b", "gemma3:1b", "llama3.2:1b"])

    outcome = rng.choices(
        ["success", "timeout", "connection_error", "model_unavailable"],
        weights=[90, 5, 3, 2],
        k=1,
    )[0]

    input_tokens = rng.randint(50, 500)
    output_tokens = rng.randint(20, 300)
    latency_ms = rng.randint(200, 5000)

    if outcome == "success":
        status = "success"
        error_code = None
    else:
        status = "failure"
        error_code = outcome
        output_tokens = None

        if outcome == "timeout":
            latency_ms = 30000

        if outcome in ["connection_error", "model_unavailable"]:
            input_tokens = None

    return {
        "event_id": str(event_id),
        "event_type": "agent_response",
        "schema_version": 1,
        "agent_id": agent_id,
        "session_id": str(session_id),
        "model_id": model_id,
        "provider": "ollama",
        "prompt_version": "v1",
        "timestamp": (start_time + timedelta(seconds=index)).isoformat(),
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "latency_ms": latency_ms,
        "status": status,
        "error_code": error_code,
        "source": "synthetic",
    }


def generate_events(count=100, seed=42):
    rng = random.Random(seed)

    start_time = datetime(2026, 12, 1, 10, 0, 0, tzinfo=UTC)

    events = []

    for index in range(count):
        event = generate_event(rng, index, seed, start_time)
        events.append(event)

    return events


if __name__ == "__main__":
    events = generate_events(100, 42)

    print("Total events:", len(events))

    successful = sum(e["status"] == "success" for e in events)

    failed = sum(e["status"] == "failure" for e in events)

    print("Successful requests:", successful)
    print("Failed requests:", failed)
