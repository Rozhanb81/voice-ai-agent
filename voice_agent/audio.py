"""Microphone recording and text-to-speech."""
import io
import wave

import numpy as np
import sounddevice as sd
import pyttsx3


def record_until_enter(sample_rate: int) -> tuple[bytes, float]:
    """Record from the microphone until the user presses Enter. Returns (wav_bytes, seconds)."""
    frames = []

    def callback(indata, frame_count, time_info, status):
        frames.append(indata.copy())

    with sd.InputStream(samplerate=sample_rate, channels=1, dtype="int16", callback=callback):
        input("Aufnahme läuft ... Enter zum Stoppen ")

    audio = np.concatenate(frames) if frames else np.zeros((0, 1), dtype="int16")
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)  # int16
        wf.setframerate(sample_rate)
        wf.writeframes(audio.tobytes())
    return buf.getvalue(), len(audio) / sample_rate


class Speaker:
    """Offline text-to-speech (uses the voices installed on your OS)."""

    def __init__(self, language: str = "de"):
        self.engine = pyttsx3.init()
        for voice in self.engine.getProperty("voices"):
            info = f"{voice.id} {voice.name} {voice.languages}".lower()
            if language in info or "german" in info or "deutsch" in info:
                self.engine.setProperty("voice", voice.id)
                break
        self.engine.setProperty("rate", 175)

    def say(self, text: str) -> None:
        self.engine.say(text)
        self.engine.runAndWait()
