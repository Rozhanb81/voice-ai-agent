"""Core agent: speech-to-text + LLM with a tool-calling loop."""
import json

from openai import OpenAI

from . import config
from .tools import TOOL_SCHEMAS, run_tool

SYSTEM_PROMPT = (
    "Du bist ein freundlicher Sprachassistent. Antworte kurz (1-3 Sätze) und natürlich, "
    "ohne Markdown, Listen oder Emojis, denn deine Antwort wird laut vorgelesen. "
    "Nutze die verfügbaren Tools, wenn sie helfen."
)


class VoiceAgent:
    def __init__(self, client=None, max_steps: int = 5):
        self.client = client or OpenAI(api_key=config.API_KEY, base_url=config.BASE_URL)
        self.max_steps = max_steps
        self.messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    def transcribe(self, wav_bytes: bytes) -> str:
        """Speech -> text with Whisper."""
        result = self.client.audio.transcriptions.create(
            model=config.STT_MODEL,
            file=("speech.wav", wav_bytes),
            language=config.LANGUAGE,
        )
        return result.text.strip()

    def reply(self, user_text: str) -> str:
        """Send the user's text to the LLM and run tools until it gives a final answer."""
        self.messages.append({"role": "user", "content": user_text})

        for _ in range(self.max_steps):
            response = self.client.chat.completions.create(
                model=config.LLM_MODEL,
                messages=self.messages,
                tools=TOOL_SCHEMAS,
            )
            msg = response.choices[0].message

            if not msg.tool_calls:  # final answer
                answer = (msg.content or "").strip()
                self.messages.append({"role": "assistant", "content": answer})
                return answer

            self.messages.append({
                "role": "assistant",
                "content": msg.content or "",
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {"name": tc.function.name, "arguments": tc.function.arguments},
                    }
                    for tc in msg.tool_calls
                ],
            })
            for tc in msg.tool_calls:
                args = json.loads(tc.function.arguments or "{}")
                result = run_tool(tc.function.name, args)
                print(f"   [tool] {tc.function.name}({args}) -> {result}")
                self.messages.append({"role": "tool", "tool_call_id": tc.id, "content": result})

        return "Entschuldigung, das konnte ich gerade nicht beantworten."
