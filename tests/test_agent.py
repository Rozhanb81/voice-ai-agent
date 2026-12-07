"""Tests run without an API key or microphone (the LLM is mocked)."""
import json
from types import SimpleNamespace

from voice_agent import config, tools
from voice_agent.agent import VoiceAgent


def test_notes_roundtrip(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "NOTES_FILE", str(tmp_path / "notes.json"))
    assert tools.list_notes() == "Keine Notizen vorhanden."
    tools.save_note("Milch kaufen")
    assert "Milch kaufen" in tools.list_notes()


def test_unknown_tool():
    assert "Unbekanntes Tool" in tools.run_tool("does_not_exist", {})


def _message(content=None, tool_calls=None):
    return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=content, tool_calls=tool_calls))])


class FakeLLM:
    """First asks to call save_note, then returns a final answer."""

    def __init__(self):
        call = SimpleNamespace(
            id="call_1",
            function=SimpleNamespace(name="save_note", arguments=json.dumps({"text": "Bewerbung abschicken"})),
        )
        self.responses = [_message(tool_calls=[call]), _message(content="Ich habe es notiert.")]
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

    def create(self, **kwargs):
        return self.responses.pop(0)


def test_agent_runs_tool_then_answers(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "NOTES_FILE", str(tmp_path / "notes.json"))
    agent = VoiceAgent(client=FakeLLM())

    answer = agent.reply("Merk dir: Bewerbung abschicken")

    assert answer == "Ich habe es notiert."
    assert "Bewerbung abschicken" in tools.list_notes()
    assert agent.messages[-2]["role"] == "tool"
