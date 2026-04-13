import io
import logging
import tempfile
import os

from app.config import settings

logger = logging.getLogger(__name__)


def _synthesize_gtts(text: str, lang: str = "en") -> bytes:
    from gtts import gTTS

    tts = gTTS(text=text, lang=lang, slow=False)
    buffer = io.BytesIO()
    tts.write_to_fp(buffer)
    buffer.seek(0)
    return buffer.read()


def _synthesize_pyttsx3(text: str) -> bytes:
    import pyttsx3

    engine = pyttsx3.init()
    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
        tmp_path = f.name
    engine.save_to_file(text, tmp_path)
    engine.runAndWait()
    with open(tmp_path, "rb") as f:
        audio_bytes = f.read()
    os.unlink(tmp_path)
    return audio_bytes


def synthesize(text: str, lang: str = "en") -> bytes:
    """Synthesize text to audio bytes. Tries preferred engine first, falls back to pyttsx3."""
    preferred = settings.tts_engine

    if preferred == "gtts":
        try:
            return _synthesize_gtts(text, lang)
        except Exception as e:
            logger.warning(f"gTTS failed ({e}), falling back to pyttsx3")
            return _synthesize_pyttsx3(text)
    elif preferred == "pyttsx3":
        return _synthesize_pyttsx3(text)
    else:
        raise ValueError(f"Unknown TTS engine: {preferred}")
