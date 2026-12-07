"""Tools the agent can call (function calling)."""
import json
from datetime import datetime
from pathlib import Path

from . import config

WEEKDAYS = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]


def get_current_time() -> str:
    now = datetime.now()
    return f"{WEEKDAYS[now.weekday()]}, {now:%d.%m.%Y}, {now:%H:%M} Uhr"


def _load_notes() -> list[str]:
    path = Path(config.NOTES_FILE)
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def save_note(text: str) -> str:
    notes = _load_notes()
    notes.append(text)
    Path(config.NOTES_FILE).write_text(json.dumps(notes, ensure_ascii=False, indent=2), encoding="utf-8")
    return f"Notiz gespeichert ({len(notes)} insgesamt)."


def list_notes() -> str:
    notes = _load_notes()
    if not notes:
        return "Keine Notizen vorhanden."
    return "; ".join(f"{i}. {n}" for i, n in enumerate(notes, 1))


TOOLS = {
    "get_current_time": get_current_time,
    "save_note": save_note,
    "list_notes": list_notes,
}

TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Gibt das aktuelle Datum und die Uhrzeit zurück.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "save_note",
            "description": "Speichert eine Notiz oder Erinnerung für den Nutzer.",
            "parameters": {
                "type": "object",
                "properties": {"text": {"type": "string", "description": "Inhalt der Notiz"}},
                "required": ["text"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_notes",
            "description": "Liest alle gespeicherten Notizen vor.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
]


def run_tool(name: str, args: dict) -> str:
    func = TOOLS.get(name)
    if func is None:
        return f"Unbekanntes Tool: {name}"
    try:
        return func(**args)
    except Exception as exc:  # report errors back to the LLM instead of crashing
        return f"Fehler in {name}: {exc}"
