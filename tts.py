"""Text-to-speech via gTTS (Google Translate's TTS endpoint) -- no API
key or credentials required, just network access. Chosen over a local
synthesis engine (pyttsx3/espeak) because those need a system-level
binary installed, which this project can't assume is available in
every deployment environment.
"""
from __future__ import annotations

from gtts import gTTS


def synthesize(text: str, out_path: str, lang: str = "en") -> None:
    if not text.strip():
        raise ValueError("cannot synthesize empty text")
    gTTS(text=text, lang=lang).save(out_path)
