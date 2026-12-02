"""
AI providers. Each provider can do two things only:
    read_image(bytes, mime)  -> dict (JSON with exercise fields + 'text')
    transcribe(bytes, mime)  -> str  (what was said)

The AI output is treated as UNTRUSTED DATA: we only read JSON fields / text
from it and never run it as code.

Author: Abdullah Salman (231100208) - CS301
"""
import base64
import json
import re

from . import config

IMAGE_PROMPT = """You are an OCR assistant for a numerical-methods course.
Read the math exercise in this image (printed or handwritten).
Return ONLY a JSON object, no explanation, with these keys (use null if not present):
{
 "text": "the exercise exactly as written, in plain text",
 "method": one of ["bisection","false_position","newton","secant","fixed_point",
            "gauss","lu","jacobi","gauss_seidel","lagrange","newton_divided",
            "trapezoidal","simpson13","simpson38","romberg","finite_diff",
            "euler","heun","rk4"] or null,
 "expression": "the function in Python-like syntax using x (and y for ODEs), use ^ for powers, e.g. x^3 - x - 2",
 "a": number, "b": number, "x0": number, "x1": number, "y0": number,
 "tol": number, "n": integer, "h": number, "x_end": number, "x_eval": number,
 "matrix": [[...],[...]], "vector": [...], "x_points": [...], "y_points": [...],
 "notes": ["anything unclear or ambiguous"]
}
For an integral from a to b, put the integrand in "expression" and the limits in a and b.
Do NOT solve the exercise."""

AUDIO_PROMPT = ("Transcribe this audio of a math exercise exactly as spoken, in English words "
                "(for example 'x cubed minus x minus two'). If the speaker uses Arabic, translate it into the "
                "same kind of English math words (bilingual support). Return only the transcript.")


class ProviderError(RuntimeError):
    pass


def _parse_json(text):
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        raise ProviderError("The AI model did not return JSON. Please use typed input or edit manually.")
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError as e:
        raise ProviderError(f"Bad JSON from AI model: {e}")


# ------------------------------------------------------------------ Gemini
class GeminiProvider:
    name = "Google Gemini"
    external = True

    def __init__(self, api_key=None, model=None):
        self.api_key = api_key or config.get("GEMINI_API_KEY") or config.get("GOOGLE_API_KEY")
        self.model = model or config.GEMINI_MODEL
        if not self.api_key:
            raise ProviderError("GEMINI_API_KEY is not set (see README -> Configuration)")
        from google import genai
        self._genai = genai
        self.client = genai.Client(api_key=self.api_key)

    def _ask(self, prompt, data, mime):
        from google.genai import types
        resp = self.client.models.generate_content(
            model=self.model,
            contents=[types.Part.from_bytes(data=data, mime_type=mime), prompt],
        )
        return resp.text

    def read_image(self, data, mime="image/png"):
        return _parse_json(self._ask(IMAGE_PROMPT, data, mime))

    def transcribe(self, data, mime="audio/wav"):
        return (self._ask(AUDIO_PROMPT, data, mime) or "").strip()


# ------------------------------------------------------------------ OpenAI
class OpenAIProvider:
    name = "OpenAI (GPT-4o + Whisper)"
    external = True

    def __init__(self, api_key=None):
        self.api_key = api_key or config.get("OPENAI_API_KEY")
        if not self.api_key:
            raise ProviderError("OPENAI_API_KEY is not set (see README -> Configuration)")
        from openai import OpenAI
        self.client = OpenAI(api_key=self.api_key)

    def read_image(self, data, mime="image/png"):
        b64 = base64.b64encode(data).decode()
        resp = self.client.chat.completions.create(
            model=config.OPENAI_VISION_MODEL,
            response_format={"type": "json_object"},
            messages=[{"role": "user", "content": [
                {"type": "text", "text": IMAGE_PROMPT},
                {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}},
            ]}],
        )
        return _parse_json(resp.choices[0].message.content)

    def transcribe(self, data, mime="audio/wav"):
        ext = {"audio/wav": "wav", "audio/x-wav": "wav", "audio/mpeg": "mp3", "audio/mp3": "mp3",
               "audio/webm": "webm", "audio/ogg": "ogg", "audio/m4a": "m4a", "audio/mp4": "m4a"}.get(mime, "wav")
        resp = self.client.audio.transcriptions.create(
            model=config.OPENAI_STT_MODEL, file=(f"audio.{ext}", data),
            prompt="Math exercise: bisection, Newton, Simpson, x squared, x cubed, tolerance, interval.",
        )
        return resp.text.strip()


# ------------------------------------------------------------------ Local (offline)
class LocalProvider:
    """Offline: Tesseract OCR for printed images, openai-whisper (local) for audio.
    Both are optional installs. Weaker on handwriting/math notation."""
    name = "Local (Tesseract + Whisper, offline)"
    external = False

    def read_image(self, data, mime="image/png"):
        try:
            import io
            import pytesseract
            from PIL import Image
        except ImportError:
            raise ProviderError("Install pytesseract + Pillow and the tesseract program for offline OCR")
        text = pytesseract.image_to_string(Image.open(io.BytesIO(data)))
        return {"text": text}       # fields are extracted later by our own parser

    def transcribe(self, data, mime="audio/wav"):
        import tempfile
        with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
            tmp.write(data)
            tmp.flush()
            try:
                from faster_whisper import WhisperModel      # lighter, no PyTorch
                model = WhisperModel("base.en", device="cpu", compute_type="int8")
                segs, _ = model.transcribe(tmp.name, language="en",
                                           initial_prompt="Math exercise: bisection, Newton, Simpson, x squared, tolerance.")
                return " ".join(s.text.strip() for s in segs)
            except ImportError:
                pass
            try:
                import whisper
            except ImportError:
                raise ProviderError("Install faster-whisper (or openai-whisper) for offline speech-to-text")
            return whisper.load_model("base").transcribe(tmp.name, language="en")["text"].strip()


# ------------------------------------------------------------------ Mock (tests / demo without key)
class MockProvider:
    """Returns pre-defined answers. Used by unit tests (no network)."""
    name = "Mock"
    external = False

    def __init__(self, image_json=None, transcript=""):
        self.image_json = image_json or {}
        self.transcript = transcript

    def read_image(self, data, mime="image/png"):
        return dict(self.image_json)

    def transcribe(self, data, mime="audio/wav"):
        return self.transcript


def get_provider(name=None):
    name = (name or config.PROVIDER).lower()
    if name == "gemini":
        return GeminiProvider()
    if name == "openai":
        return OpenAIProvider()
    if name == "local":
        return LocalProvider()
    raise ProviderError(f"Unknown AI provider '{name}'")
