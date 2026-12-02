"""
Reproducible experiments for the report.
  E1  root finding convergence (bisection / false position / secant / Newton)
  E2  integration error vs n (trapezoidal O(h^2), Simpson O(h^4))
  E3  ODE error vs h (Euler O(h), Heun O(h^2), RK4 O(h^4))
  E4  Jacobi vs Gauss-Seidel
  E5  runtime of Gaussian elimination vs matrix size
  E6  recognition quality: offline OCR (Tesseract) + our parser on the sample images,
      and speech transcripts -> our parser
Run:  python experiments/run_experiments.py      (results in experiments/results/)
"""
import json
import math
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import optimize

from mathtoolbox import roots, integrate, ode, linear, errors, solve
from mathtoolbox.ai_input.math_parser import parse_exercise
from mathtoolbox.ai_input.validation import validate

OUT = ROOT / "experiments" / "results"
OUT.mkdir(parents=True, exist_ok=True)
summary = {}


def save(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / name, dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------- E1
F = "x^3 - x - 2"
true_root = optimize.brentq(lambda x: x**3 - x - 2, 1, 2, xtol=1e-15)
runs = {
    "Bisection": roots.bisection(F, 1, 2, 1e-12),
    "False position": roots.false_position(F, 1, 2, 1e-12),
    "Secant": roots.secant(F, 1, 2, 1e-12),
    "Newton (x0=1.5)": roots.newton(F, 1.5, tol=1e-12),
}
fig, ax = plt.subplots(figsize=(6, 3.8))
rows = []
for name, r in runs.items():
    key = "c" if "c" in r.table[0] else ("x_n+1")
    errs = [abs(row[key] - true_root) for row in r.table]
    errs = [max(e, 1e-16) for e in errs]
    ax.semilogy(range(1, len(errs) + 1), errs, "o-", ms=3, label=name)
    order = errors.convergence_order([e for e in errs if e > 1e-15])
    rows.append({"method": name, "iterations": r.iterations, "root": r.value,
                 "abs error": abs(r.value - true_root),
                 "observed order": round(float(np.median(order)), 2) if order else None})
ax.set_xlabel("iteration"); ax.set_ylabel("|x_n - root|"); ax.grid(alpha=0.3, which="both")
ax.set_title("E1: convergence for x³ - x - 2 = 0"); ax.legend()
save(fig, "e1_roots_convergence.png")
pd.DataFrame(rows).to_csv(OUT / "e1_roots.csv", index=False)
summary["E1"] = rows

# ---------------------------------------------------------------- E2
exact = 1 - math.exp(-1) + 0  # ∫0^1 e^{-x} dx
exact = 1 - math.exp(-1)
ns = [2, 4, 8, 16, 32, 64, 128]
trap = [abs(integrate.trapezoidal("exp(-x)", 0, 1, n).value - exact) for n in ns]
simp = [abs(integrate.simpson13("exp(-x)", 0, 1, n).value - exact) for n in ns]
hs = [1 / n for n in ns]
fig, ax = plt.subplots(figsize=(6, 3.8))
ax.loglog(hs, trap, "o-", label="Trapezoidal")
ax.loglog(hs, simp, "s-", label="Simpson 1/3")
ax.set_xlabel("h"); ax.set_ylabel("absolute error"); ax.grid(alpha=0.3, which="both")
ax.set_title("E2: ∫₀¹ e^(-x) dx, error vs h"); ax.legend()
save(fig, "e2_integration_error.png")
e2 = pd.DataFrame({"n": ns, "h": hs, "trap error": trap, "simpson error": simp})
e2.to_csv(OUT / "e2_integration.csv", index=False)
summary["E2"] = {"trap order": float(np.mean(errors.observed_order_from_h(trap, hs))),
                 "simpson order": float(np.mean(errors.observed_order_from_h(simp[:5], hs[:5])))}

# ---------------------------------------------------------------- E3
exact_y1 = 2 * math.e - 2
hs3 = [0.2, 0.1, 0.05, 0.025, 0.0125]
res3 = {name: [abs(fn("x + y", 0, 1, h, 1).value - exact_y1) for h in hs3]
        for name, fn in [("Euler", ode.euler), ("Heun", ode.heun), ("RK4", ode.rk4)]}
fig, ax = plt.subplots(figsize=(6, 3.8))
for name, e in res3.items():
    ax.loglog(hs3, e, "o-", label=name)
ax.set_xlabel("h"); ax.set_ylabel("|y(1) error|"); ax.grid(alpha=0.3, which="both")
ax.set_title("E3: y' = x + y, y(0)=1, error at x = 1"); ax.legend()
save(fig, "e3_ode_error.png")
pd.DataFrame({"h": hs3, **res3}).to_csv(OUT / "e3_ode.csv", index=False)
summary["E3"] = {k: float(np.mean(errors.observed_order_from_h(v, hs3))) for k, v in res3.items()}

# ---------------------------------------------------------------- E4
A = [[10, -1, 2, 0], [-1, 11, -1, 3], [2, -1, 10, -1], [0, 3, -1, 8]]
b = [6, 25, -11, 15]
J = linear.jacobi(A, b, tol=1e-10)
GS = linear.gauss_seidel(A, b, tol=1e-10)
fig, ax = plt.subplots(figsize=(6, 3.4))
ax.semilogy([r["error"] for r in J.table], "o-", label=f"Jacobi ({J.iterations} it.)")
ax.semilogy([r["error"] for r in GS.table], "s-", label=f"Gauss-Seidel ({GS.iterations} it.)")
ax.set_xlabel("iteration"); ax.set_ylabel("max |x_k - x_k-1|"); ax.grid(alpha=0.3, which="both")
ax.set_title("E4: iterative linear solvers"); ax.legend()
save(fig, "e4_jacobi_vs_gs.png")
summary["E4"] = {"jacobi iterations": J.iterations, "gauss-seidel iterations": GS.iterations}

# ---------------------------------------------------------------- E5
random.seed(0)
sizes = [10, 20, 40, 80, 120]
times, resid = [], []
for n in sizes:
    M = [[random.uniform(-1, 1) + (n if i == j else 0) for j in range(n)] for i in range(n)]
    v = [random.uniform(-1, 1) for _ in range(n)]
    t0 = time.perf_counter()
    r = linear.gaussian_elimination(M, v)
    times.append(time.perf_counter() - t0)
    resid.append(r.error_estimate)
fig, ax = plt.subplots(figsize=(6, 3.4))
ax.loglog(sizes, times, "o-", label="measured")
ax.loglog(sizes, [times[-1] * (n / sizes[-1]) ** 3 for n in sizes], "--", label="O(n³) reference")
ax.set_xlabel("n"); ax.set_ylabel("time (s)"); ax.grid(alpha=0.3, which="both")
ax.set_title("E5: Gaussian elimination runtime"); ax.legend()
save(fig, "e5_gauss_runtime.png")
pd.DataFrame({"n": sizes, "time_s": times, "residual": resid}).to_csv(OUT / "e5_gauss.csv", index=False)
summary["E5"] = {"sizes": sizes, "times": times, "max residual": max(resid)}

# ---------------------------------------------------------------- E6 recognition
expected = {   # file: (method, correct answer)
    "printed_simpson": ("simpson13", 8 / 3),
    "printed_bisection": ("bisection", true_root),
    "printed_gauss": ("gauss", [2, 3, -1]),
    "printed_rk4": ("rk4", 2 * math.e - 2),
    "handwritten_trapezoid": ("trapezoidal", 2.75),
    "handwritten_newton": ("newton", math.sqrt(2)),
}


def is_correct(ex, rep, answer):
    if not rep.ok or answer is None:
        return False
    try:
        v = solve(ex).value
    except Exception:
        return False
    return bool(np.allclose(v, answer, atol=1e-2))
rec_rows = []
try:
    import pytesseract
    from PIL import Image
    for name, (m_exp, e_exp) in expected.items():
        text = pytesseract.image_to_string(Image.open(ROOT / "samples" / "images" / f"{name}.png")).strip()
        ex = parse_exercise(text, source="image")
        rep = validate(ex)
        rec_rows.append({"input": name + ".png", "channel": "image (Tesseract OCR)",
                         "recognized text": " | ".join(text.split("\n")).replace("||", "|"),
                         "method ok": ex.method == m_exp,
                         "solvable without edits": rep.ok,
                         "correct answer without edits": is_correct(ex, rep, m_exp and expected[name][1]),
                         "problems": "; ".join(rep.errors + rep.missing)[:90]})
except Exception as e:   # tesseract not installed
    print("OCR skipped:", e)

# typical speech-to-text outputs for the sample recordings (including real-world errors)
transcripts = {
    "voice_bisection.wav": ("Use bisection for x cubed minus x minus two, between one and two, tolerance 0.001.", "bisection", true_root),
    "voice_newton.wav": ("Use Newton's method for x squared minus two, starting at one.", "newton", math.sqrt(2)),
    "voice_simpson.wav": ("Simpson one third rule for x squared from zero to two with four subintervals.", "simpson13", 8 / 3),
    "voice_ambiguous.wav": ("Use bisection for x two minus three between one and two.", "bisection", math.sqrt(3)),
    "voice_unsupported.wav": ("What is the weather like in Jeddah today?", None, None),
    "(STT error) 'ex' for x": ("Use bisection for ex cubed minus ex minus two between one and two", "bisection", true_root),
}
for name, (tr, m_exp, ans) in transcripts.items():
    ex = parse_exercise(tr, source="voice", spoken=True)
    rep = validate(ex)
    rec_rows.append({"input": name, "channel": "voice (transcript -> parser)", "recognized text": tr,
                     "method ok": ex.method == m_exp, "solvable without edits": rep.ok,
                     "correct answer without edits": is_correct(ex, rep, ans),
                     "problems": "; ".join(ex.notes + rep.errors + rep.missing)[:90]})
pd.DataFrame(rec_rows).to_csv(OUT / "e6_recognition.csv", index=False)
summary["E6"] = rec_rows

(OUT / "summary.json").write_text(json.dumps(summary, indent=2, default=str))
print(json.dumps({k: v for k, v in summary.items() if k != "E6"}, indent=1, default=str))
print(pd.DataFrame(rec_rows)[["input", "method ok", "solvable without edits", "correct answer without edits", "problems"]].to_string())
