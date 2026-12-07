# 🎙️ Voice AI Agent

A simple voice assistant in Python: you speak, it understands, thinks, uses tools and answers out loud.

```mermaid
flowchart LR
    A[🎤 Microphone] --> B[Whisper<br/>Speech-to-Text]
    B --> C[LLM<br/>Llama 3.3]
    C -- function calling --> D[🔧 Tools]
    D --> C
    C --> E[🔊 Text-to-Speech]
```

## Features

- **Speech-to-Text** with Whisper
- **LLM agent** with conversation memory and a **tool-calling loop**
- **Tools:** current date/time, save notes, read notes
- **Text-to-Speech** offline with `pyttsx3`
- Works with **any OpenAI-compatible API** (Groq free tier by default, or OpenAI)
- `--text` mode to test without a microphone
- Unit tests with a mocked LLM + GitHub Actions CI

## Quick start

```bash
git clone https://github.com/<your-username>/voice-ai-agent.git
cd voice-ai-agent
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env          # then add your free API key from https://console.groq.com/keys
python -m voice_agent         # voice mode
python -m voice_agent --text  # keyboard mode
```

Say **"Tschüss"** to quit.

## Example

```
Du: Wie spät ist es?
   [tool] get_current_time({}) -> Montag, 07.12.2026, 19:30 Uhr
Agent: Es ist 19:30 Uhr am Montag.

Du: Merk dir, dass ich morgen die Bewerbung abschicke.
   [tool] save_note({'text': 'Morgen die Bewerbung abschicken'}) -> Notiz gespeichert (1 insgesamt).
Agent: Alles klar, ich habe es notiert.
```

## Project structure

```
voice_agent/
├── agent.py    # STT + LLM + tool-calling loop
├── tools.py    # tool functions + JSON schemas
├── audio.py    # microphone recording + text-to-speech
├── config.py   # settings from .env
└── main.py     # CLI
tests/          # pytest, no API key needed
```

## Adding a new tool

1. Write a Python function in `tools.py`.
2. Add it to `TOOLS` and describe it in `TOOL_SCHEMAS`.

The LLM decides on its own when to call it.

## Tests

```bash
pytest
```

## Ideas for next steps

- Wake word ("Hey Agent") instead of pressing Enter
- Streaming responses for lower latency
- More tools (weather, calendar, web search)
- Web UI with Gradio or Streamlit
