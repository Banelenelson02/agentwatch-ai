import uuid

from src.collectors.ollama_collector import (
    DEFAULT_MODEL,
    capture_event,
)


def collect_batch(
    prompts: list[str],
    agent_id: str,
    model: str = DEFAULT_MODEL,
) -> list[dict]:
    """
    Collect telemetry for multiple AI requests
    within a single session.
    """

    session_id = str(uuid.uuid4())
    events = []

    for prompt in prompts:
        event = capture_event(
            prompt=prompt,
            agent_id=agent_id,
            session_id=session_id,
            model=model,
        )

        events.append(event)

    return events
