# MathToolbox-AI 🧮

A Python toolkit for the **CS301 numerical methods**. You can type an exercise, upload a photo of it, or say it out loud.
The AI only **reads** the exercise. You check and edit what it read, and then **our own numerical code** solves it
and shows the steps, a table, plots, and an error estimate.

| | |
|---|---|
| **Student** | Abdullah Salman |
| **Student ID** | 231100208 |
| **Course** | CS 301 – Applied Math for Computing |
| **College** | Jeddah International College |

---

## Features

| Area | Methods (implemented by hand in `mathtoolbox/`) |
|---|---|
| Nonlinear equations | Bisection, False Position, Newton–Raphson, Secant, Fixed-Point |
| Linear systems | Gaussian elimination (partial pivoting), LU (Doolittle), Jacobi, Gauss–Seidel, matrix ops, determinant |
| Interpolation | Lagrange, Newton divided differences |
| Integration | Trapezoidal, Simpson 1/3, Simpson 3/8, Romberg |
| Differentiation | Forward / backward / central differences, second derivative |
| ODEs | Euler, Heun (improved Euler), Runge–Kutta 4 |
| Error analysis | absolute/relative error, significant digits, observed convergence order, bisection iteration bound |

**Input channels**

1. **Text**: type the exercise in normal words, e.g. `Solve x^3 - x - 2 = 0 on [1, 2] using bisection, tol = 0.001`.
2. **Image**: upload or take a photo of a printed or handwritten exercise (JPG/PNG). A vision model (Gemini or GPT-4o) reads it.
3. **Voice**: record or upload audio. Speech-to-text writes down what you said, and our parser turns phrases like
   "x cubed minus two" into `x^3 - 2`. If you speak Arabic, Gemini translates it to English first.

**Workflow:** Acquire → Recognize → **Confirm/edit** → Validate → Solve (our code) → Explain (steps, table, plots, error, SciPy check, export).

## Installation

```bash
git clone https://github.com/ibani0949-byte/MathToolbox-AI.git
cd MathToolbox-AI
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Configuration (AI keys)

Copy `.env.example` to `.env` and fill it in. The `.env` file is in `.gitignore`, so your key is never committed.

```
AI_PROVIDER=gemini            # gemini | openai | local
GEMINI_API_KEY=your-key       # free key: https://aistudio.google.com/apikey
```

* **gemini** (default): `gemini-2.5-flash` reads both images and audio. The free tier is enough for this project.
* **openai**: `gpt-4o-mini` reads images and `whisper-1` handles speech. This is a paid option that costs a few cents for the whole demo.
* **local**: Tesseract OCR and faster-whisper. Runs offline and free, but it is weaker on math notation (see experiment E6).
  To use it, install `pip install pytesseract faster-whisper` and the `tesseract` program.

If no key is set, **typed input still works**.

## Run

```bash
streamlit run app.py                     # GUI
pytest -q                                # 90 tests
python experiments/run_experiments.py    # experiments E1-E6 -> experiments/results/
python experiments/eval_ai_provider.py   # E7: recognition quality with your real AI key
python samples/make_samples.py           # regenerate sample images / audio
```

## Supported input (scope of recognition)

* **Expressions:** `+ - * / ^`, brackets, implicit multiplication (`2x`, `x(x+1)`), `sin cos tan asin acos atan sinh cosh tanh exp log ln log10 sqrt abs`,
  the constants `pi` and `e`, the variable `x` (plus `y` for ODEs), and the symbols `²`, `³` and `∫`.
* **Matrices:** `[[2,1],[1,3]]`, `[2 1; 1 3]`, or equations such as `2x + y - z = 8` (up to the 4 unknowns x, y, z, w).
* **Data points:** `(1,1), (2,4), (3,9)` or `x = [..] y = [..]`.
* **Spoken math:** "plus, minus, times, over / divided by, squared, cubed, to the power of, to the fourth, square root of, sine of,
  open/close bracket, point" and number words ("zero point zero zero one", "twenty five").
* **Unsupported input** (for example "what is the weather") gets a clear message, and nothing is solved.

## Safety and privacy

* We **never** use `eval()` or `exec()`, and we never run code that comes from an AI. Expressions are parsed with `ast`, checked against a white-list
  (numbers, + − × ÷ ^, x/y and the functions above), and evaluated by our own tree walker. See `mathtoolbox/expr.py` and `tests/test_safety.py`.
* AI replies are treated as **data**. We only copy known JSON fields, check them, and show them to the user to edit.
* Uploaded files are untrusted. We check their size (10 MB max) and their real type (PNG/JPG magic bytes, allowed audio types).
* Images and recordings are sent to an external AI service **only after the user ticks the permission box**. The app stores nothing.

## Repository structure

```
mathtoolbox/
  __init__.py  expr.py  result.py  solver.py  plotting.py
  linear.py  roots.py  interp.py  integrate.py  differentiate.py  ode.py  errors.py
  ai_input/
    image_input.py  voice_input.py  math_parser.py  validation.py  providers.py  config.py
app.py            # Streamlit GUI
verify.py         # SciPy cross-check (verification only)
notebooks/        # numerical demos
samples/          # sample exercise images and audio (+ generator script)
tests/            # numerical, safety, image/voice interpretation, GUI
experiments/      # convergence, error, runtime and recognition experiments
docs/             # report and presentation
```

## Costs

Gemini's free tier is enough. With OpenAI the cost is about $0.0002 per image (gpt-4o-mini) and $0.006 per minute of audio (whisper-1),
so the whole demo costs less than $0.05.
