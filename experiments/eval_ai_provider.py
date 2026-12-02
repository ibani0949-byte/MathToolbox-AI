"""
Recognition-quality test with the REAL AI provider (Gemini / OpenAI).
Needs an API key in .env. Sends the sample images/audio (our own test files only).

    python experiments/eval_ai_provider.py            # uses AI_PROVIDER from .env
    python experiments/eval_ai_provider.py openai

Writes experiments/results/e7_ai_provider.csv  (add the table to the report).
"""
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import numpy as np
import pandas as pd

from mathtoolbox import solve
from mathtoolbox.ai_input.providers import get_provider
from mathtoolbox.ai_input.image_input import image_to_exercise
from mathtoolbox.ai_input.voice_input import voice_to_exercise
from mathtoolbox.ai_input.validation import validate

ROOT_X = 1.5213797068045676
IMAGES = {
    "printed_simpson.png": ("simpson13", 8 / 3),
    "printed_bisection.png": ("bisection", ROOT_X),
    "printed_gauss.png": ("gauss", [2, 3, -1]),
    "printed_rk4.png": ("rk4", 2 * math.e - 2),
    "handwritten_trapezoid.png": ("trapezoidal", 2.75),
    "handwritten_newton.png": ("newton", math.sqrt(2)),
}
AUDIO = {
    "voice_bisection.wav": ("bisection", ROOT_X),
    "voice_newton.wav": ("newton", math.sqrt(2)),
    "voice_simpson.wav": ("simpson13", 8 / 3),
    "voice_ambiguous.wav": ("bisection", None),
    "voice_unsupported.wav": (None, None),
}


def check(ex, method, answer):
    rep = validate(ex)
    ok = False
    if rep.ok and answer is not None:
        try:
            ok = bool(np.allclose(solve(ex).value, answer, atol=1e-2))
        except Exception:
            pass
    return ex.method == method, rep.ok, ok, "; ".join(ex.notes + rep.errors + rep.missing)[:100]


def main():
    provider = get_provider(sys.argv[1] if len(sys.argv) > 1 else None)
    print("Provider:", provider.name)
    rows = []
    for name, (m, ans) in IMAGES.items():
        try:
            ex = image_to_exercise((ROOT / "samples/images" / name).read_bytes(), "image/png", provider, consent=True)
            mo, solv, corr, prob = check(ex, m, ans)
            rows.append({"input": name, "recognized": ex.raw_text.replace("\n", " | "), "expression": ex.expression,
                         "method ok": mo, "solvable": solv, "correct": corr, "problems": prob})
        except Exception as e:
            rows.append({"input": name, "problems": f"ERROR {e}"})
    for name, (m, ans) in AUDIO.items():
        try:
            ex = voice_to_exercise((ROOT / "samples/audio" / name).read_bytes(), "audio/wav", provider, consent=True)
            mo, solv, corr, prob = check(ex, m, ans)
            rows.append({"input": name, "recognized": ex.raw_text, "expression": ex.expression,
                         "method ok": mo, "solvable": solv, "correct": corr, "problems": prob})
        except Exception as e:
            rows.append({"input": name, "problems": f"ERROR {e}"})
    df = pd.DataFrame(rows)
    out = ROOT / "experiments/results/e7_ai_provider.csv"
    df.to_csv(out, index=False)
    print(df.to_string())
    print("saved", out)


if __name__ == "__main__":
    main()
