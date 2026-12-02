"""
Plots for the results (matplotlib).
Author: Abdullah Salman (231100208) - CS301
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from .expr import make_function
from .solver import METHODS


def _f_vec(expr, xs, variables=("x",)):
    f = make_function(expr, variables)
    out = []
    for x in xs:
        try:
            out.append(f(x))
        except (ValueError, ZeroDivisionError, OverflowError):
            out.append(np.nan)
    return np.array(out, dtype=float)


def plot_result(ex, res):
    """Return a list of matplotlib figures suitable for the exercise."""
    cat = METHODS[ex.method]["category"]
    figs = []
    if cat == "roots":
        root = res.value
        if ex.a is not None and ex.b is not None:
            lo, hi = ex.a, ex.b
        else:
            span = max(1.0, abs(root - (ex.x0 or root)) * 2)
            lo, hi = root - span, root + span
        pad = 0.2 * (hi - lo)
        xs = np.linspace(lo - pad, hi + pad, 400)
        fig, ax = plt.subplots(figsize=(6, 3.6))
        ax.plot(xs, _f_vec(ex.expression, xs), label=f"f(x) = {ex.expression}")
        ax.axhline(0, color="gray", lw=0.8)
        ax.plot([root], [0], "o", color="crimson", label=f"root ≈ {root:.6f}")
        ax.set_xlabel("x"); ax.set_ylabel("f(x)"); ax.legend(); ax.grid(alpha=0.3)
        ax.set_title(res.method)
        figs.append(fig)
        errs = [r["error"] for r in res.table if r.get("error", 0) > 0]
        if len(errs) > 1:
            fig2, ax2 = plt.subplots(figsize=(6, 3.2))
            ax2.semilogy(range(1, len(errs) + 1), errs, "o-")
            ax2.set_xlabel("iteration"); ax2.set_ylabel("error (log scale)")
            ax2.set_title("Convergence"); ax2.grid(alpha=0.3, which="both")
            figs.append(fig2)
    elif cat == "integration":
        xs = np.linspace(ex.a, ex.b, 400)
        fig, ax = plt.subplots(figsize=(6, 3.6))
        ax.plot(xs, _f_vec(ex.expression, xs), label=f"f(x) = {ex.expression}")
        if ex.n:
            nodes = np.linspace(ex.a, ex.b, ex.n + 1)
            vals = _f_vec(ex.expression, nodes)
            if ex.method == "trapezoidal":
                ax.fill_between(nodes, vals, alpha=0.3, label="trapezoids")
            else:
                ax.fill_between(xs, _f_vec(ex.expression, xs), alpha=0.25, label="area")
            ax.plot(nodes, vals, "o", color="crimson", label="nodes x_i")
        ax.set_title(f"{res.method}: I ≈ {res.value:.6f}")
        ax.legend(); ax.grid(alpha=0.3)
        figs.append(fig)
    elif cat == "interpolation":
        xs = np.linspace(min(ex.x_points + [ex.x_eval]), max(ex.x_points + [ex.x_eval]), 300)
        from .interp import lagrange
        ys = [lagrange(ex.x_points, ex.y_points, x).value for x in xs]
        fig, ax = plt.subplots(figsize=(6, 3.6))
        ax.plot(xs, ys, label="interpolating polynomial")
        ax.plot(ex.x_points, ex.y_points, "s", label="data")
        ax.plot([ex.x_eval], [res.value], "o", color="crimson", label=f"P({ex.x_eval:g}) = {res.value:.5g}")
        ax.legend(); ax.grid(alpha=0.3); ax.set_title(res.method)
        figs.append(fig)
    elif cat == "ode":
        xs = [r["x_n"] for r in res.table]
        ys = [r["y_n"] for r in res.table]
        fig, ax = plt.subplots(figsize=(6, 3.6))
        ax.plot(xs, ys, "o-", label=res.method)
        ax.set_xlabel("x"); ax.set_ylabel("y"); ax.legend(); ax.grid(alpha=0.3)
        ax.set_title(f"y' = {ex.expression}")
        figs.append(fig)
    elif cat == "differentiation":
        h = ex.h or 0.1
        xs = np.linspace(ex.x_eval - 5 * h, ex.x_eval + 5 * h, 200)
        ys = _f_vec(ex.expression, xs)
        y0 = make_function(ex.expression)(ex.x_eval)
        fig, ax = plt.subplots(figsize=(6, 3.6))
        ax.plot(xs, ys, label="f(x)")
        ax.plot(xs, y0 + res.value * (xs - ex.x_eval), "--", label=f"tangent, slope ≈ {res.value:.5g}")
        ax.plot([ex.x_eval], [y0], "o", color="crimson")
        ax.legend(); ax.grid(alpha=0.3); ax.set_title(res.method)
        figs.append(fig)
    elif cat == "linear" and res.table and "iter" in res.table[0]:
        fig, ax = plt.subplots(figsize=(6, 3.2))
        ax.semilogy([r["iter"] for r in res.table], [max(r["error"], 1e-18) for r in res.table], "o-")
        ax.set_xlabel("iteration"); ax.set_ylabel("max change"); ax.grid(alpha=0.3, which="both")
        ax.set_title(f"{res.method} convergence")
        figs.append(fig)
    for f in figs:
        f.tight_layout()
    return figs
