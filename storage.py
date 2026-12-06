"""Local JSON persistence for StudyMate tasks and notes."""

import json
from pathlib import Path

DATA_FILE = Path(__file__).with_name("studymate_data.json")


def load_data():
    """Load saved tasks and notes."""
    try:
        raw = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        return {"tasks": raw.get("tasks", []), "notes": raw.get("notes", [])}
    except (OSError, json.JSONDecodeError):
        return {"tasks": [], "notes": []}


def save_data(data):
    """Save user content beside the app so it remains available offline."""
    DATA_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")
