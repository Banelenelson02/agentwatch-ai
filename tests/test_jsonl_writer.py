import json

import pytest

from src.generators.synthetic_generator import generate_events
from src.storage.jsonl_writer import write_jsonl


def test_file_creation(tmp_path):
    events = generate_events(10)
    file_path = tmp_path / "events.jsonl"

    write_jsonl(events, file_path)

    assert file_path.exists()


def test_saved_records(tmp_path):
    events = generate_events(10)
    file_path = tmp_path / "events.jsonl"

    write_jsonl(events, file_path)

    with file_path.open(encoding="utf-8") as file:
        saved_events = [json.loads(line) for line in file]

    assert saved_events == events


def test_overwrite_protection(tmp_path):
    events = generate_events(10)
    file_path = tmp_path / "events.jsonl"

    write_jsonl(events, file_path)

    original_content = file_path.read_bytes()

    with pytest.raises(FileExistsError):
        write_jsonl(events, file_path)

    assert file_path.read_bytes() == original_content
