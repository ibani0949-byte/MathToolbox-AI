"""
Voice input: recorded / uploaded audio -> transcript -> Exercise.
Speech-to-text is done by the AI provider; turning the words into math
("x cubed minus two") is done by OUR parser (math_parser.spoken_to_math).

Author: Abdullah Salman (231100208) - CS301
"""
from .math_parser import parse_exercise
from .providers import get_provider
from . import config

ALLOWED_TYPES = {"audio/wav", "audio/x-wav", "audio/mpeg", "audio/mp3", "audio/webm",
                 "audio/ogg", "audio/m4a", "audio/mp4", "audio/x-m4a"}


def check_audio(data, mime):
    if len(data) > config.MAX_UPLOAD_MB * 1024 * 1024:
        raise ValueError(f"Audio is larger than {config.MAX_UPLOAD_MB} MB")
    if len(data) < 100:
        raise ValueError("Audio file is empty")
    if mime not in ALLOWED_TYPES:
        raise ValueError(f"Unsupported audio type '{mime}' (use wav, mp3, m4a, ogg or webm)")
    return mime


def transcribe(data, mime="audio/wav", provider=None, consent=False):
    check_audio(data, mime)
    provider = provider or get_provider()
    if getattr(provider, "external", False) and not consent:
        raise PermissionError("User permission is required before sending the recording to an external AI service")
    return provider.transcribe(data, mime)


def voice_to_exercise(data, mime="audio/wav", provider=None, consent=False):
    text = transcribe(data, mime, provider, consent)
    if not text:
        raise ValueError("No speech was recognized")
    return parse_exercise(text, source="voice", spoken=True)
