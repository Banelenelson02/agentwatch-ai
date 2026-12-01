from copy import deepcopy

from src.generators.synthetic_generator import generate_events


def generate_dirty_events(count=100, seed=42):
    if count < 5:
        raise ValueError("At least 5 events are required")

    events = generate_events(count, seed)

    # Duplicate an existing event
    duplicate_event = deepcopy(events[0])

    # Create a record with negative tokens
    events[1]["input_tokens"] = -50

    # Remove a required field
    del events[2]["agent_id"]

    # Introduce an invalid timestamp
    events[3]["timestamp"] = "invalid-date"

    # Introduce an unsupported schema version
    events[4]["schema_version"] = 999

    # Add the duplicate to the dataset
    events.append(duplicate_event)

    return events


if __name__ == "__main__":
    events = generate_dirty_events()

    print("Total records:", len(events))
    print("Deliberately invalid records: 4")
    print("Deliberate duplicate records: 1")
