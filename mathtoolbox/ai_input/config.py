"""
Configuration. Secrets are NEVER hard-coded: they come from environment
variables or a local .env file (which is in .gitignore).

    AI_PROVIDER     = gemini | openai | local      (default: gemini)
    GEMINI_API_KEY  = ...
    GEMINI_MODEL    = gemini-2.5-flash
    OPENAI_API_KEY  = ...
    OPENAI_VISION_MODEL = gpt-4o-mini
    OPENAI_STT_MODEL    = whisper-1
"""
import os
from pathlib import Path


def _load_dotenv():
    env = Path(__file__).resolve().parents[2] / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


_load_dotenv()


def get(name, default=None):
    return os.environ.get(name, default)


PROVIDER = get("AI_PROVIDER", "gemini").lower()
GEMINI_MODEL = get("GEMINI_MODEL", "gemini-2.5-flash")
OPENAI_VISION_MODEL = get("OPENAI_VISION_MODEL", "gpt-4o-mini")
OPENAI_STT_MODEL = get("OPENAI_STT_MODEL", "whisper-1")
MAX_UPLOAD_MB = 10
