import json
from pathlib import Path


def write_jsonl(events, file_path):
    path = Path(file_path)

    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("x", encoding="utf-8") as file:
        for event in events:
            json_record = json.dumps(event)
            file.write(json_record + "\n")

    return path
