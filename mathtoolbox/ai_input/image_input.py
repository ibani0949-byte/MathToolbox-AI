"""
Image input: JPG/PNG of a printed or handwritten exercise -> Exercise.

Author: Abdullah Salman (231100208) - CS301
"""
from .math_parser import exercise_from_ai_json, parse_exercise
from .providers import get_provider
from . import config

ALLOWED_TYPES = {"image/png", "image/jpeg", "image/jpg"}
MAGIC = {b"\x89PNG": "image/png", b"\xff\xd8\xff": "image/jpeg"}


def check_image(data, mime):
    """Uploaded media is untrusted: check size and real file type (magic bytes)."""
    if len(data) > config.MAX_UPLOAD_MB * 1024 * 1024:
        raise ValueError(f"Image is larger than {config.MAX_UPLOAD_MB} MB")
    real = next((m for sig, m in MAGIC.items() if data.startswith(sig)), None)
    if real is None:
        raise ValueError("File is not a valid PNG or JPG image")
    return real


def image_to_exercise(data, mime="image/png", provider=None, consent=False):
    """consent must be True before the image is sent to an external AI service."""
    mime = check_image(data, mime)
    provider = provider or get_provider()
    if getattr(provider, "external", False) and not consent:
        raise PermissionError("User permission is required before sending the image to an external AI service")
    result = provider.read_image(data, mime)
    text = result.get("text") or ""
    ex = exercise_from_ai_json(result, source="image", raw_text=text)
    # fill gaps with our own rule-based parser on the recognized text
    if text:
        backup = parse_exercise(text, source="image")
        for field in ("expression", "a", "b", "x0", "x1", "y0", "tol", "n", "h", "x_end", "x_eval",
                      "matrix", "vector", "x_points", "y_points"):
            if getattr(ex, field) in (None, []) and getattr(backup, field) not in (None, []):
                setattr(ex, field, getattr(backup, field))
        if not ex.method and backup.method:
            ex.method, ex.method_suggested_by = backup.method, "parser"
    return ex
