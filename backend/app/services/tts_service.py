import asyncio
import logging
import os
import tempfile

from app.config import settings

logger = logging.getLogger(__name__)


_LANG_VOICE_MAP = {
    "en": "en-US-AriaNeural",
    "en-US": "en-US-AriaNeural",
    "en-GB": "en-GB-SoniaNeural",
    "en-AU": "en-AU-NatashaNeural",
    "en-IN": "en-IN-NeerjaNeural",
    "es": "es-ES-ElviraNeural",
    "fr": "fr-FR-DeniseNeural",
    "de": "de-DE-KatjaNeural",
    "it": "it-IT-ElsaNeural",
    "pt": "pt-BR-FranciscaNeural",
    "hi": "hi-IN-SwaraNeural",
    "ja": "ja-JP-NanamiNeural",
    "ko": "ko-KR-SunHiNeural",
    "zh": "zh-CN-XiaoxiaoNeural",
}


async def _synthesize_edge(text: str, lang: str = "en") -> bytes:
    import edge_tts

    voice = _LANG_VOICE_MAP.get(lang, settings.tts_voice)
    communicate = edge_tts.Communicate(text=text, voice=voice)
    buffer = bytearray()
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            buffer.extend(chunk["data"])
    if not buffer:
        raise RuntimeError("edge-tts returned no audio data")
    return bytes(buffer)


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


async def synthesize(text: str, lang: str = "en") -> bytes:
    """Synthesize text to audio bytes. Tries preferred engine first, falls back to pyttsx3."""
    preferred = settings.tts_engine

    if preferred == "edge":
        try:
            return await _synthesize_edge(text, lang)
        except Exception as e:
            logger.warning(f"edge-tts failed ({e}), falling back to pyttsx3")
            return await asyncio.to_thread(_synthesize_pyttsx3, text)
    elif preferred == "pyttsx3":
        return await asyncio.to_thread(_synthesize_pyttsx3, text)
    else:
        raise ValueError(f"Unknown TTS engine: {preferred}")
