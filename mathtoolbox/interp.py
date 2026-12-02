"""
Interpolation: Lagrange and Newton divided differences.
Author: Abdullah Salman (231100208) - CS301
"""
from .result import Result


def _check(xs, ys):
    if len(xs) != len(ys):
        raise ValueError("x and y must have the same number of points")
    if len(xs) < 2:
        raise ValueError("Need at least 2 points")
    if len(set(xs)) != len(xs):
        raise ValueError("x values must be distinct")


def lagrange(xs, ys, x):
    _check(xs, ys)
    xs = list(map(float, xs)); ys = list(map(float, ys))
    n = len(xs)
    res = Result("Lagrange Interpolation")
    total = 0.0
    for i in range(n):
        L = 1.0
        for j in range(n):
            if j != i:
                L *= (x - xs[j]) / (xs[i] - xs[j])
        total += ys[i] * L
        res.table.append({"i": i, "x_i": xs[i], "y_i": ys[i], "L_i(x)": L, "y_i*L_i": ys[i] * L})
    res.value = total
    res.steps.append(f"P({x}) = Σ y_i L_i({x}) = {total:.8g}")
    res.steps.append(f"Polynomial degree ≤ {n-1}")
    return res


def divided_differences(xs, ys):
    """Returns the full divided-difference table (list of columns)."""
    _check(xs, ys)
    n = len(xs)
    table = [list(map(float, ys))]
    for k in range(1, n):
        prev = table[-1]
        col = [(prev[i + 1] - prev[i]) / (xs[i + k] - xs[i]) for i in range(n - k)]
        table.append(col)
    return table


def newton_divided(xs, ys, x):
    xs = list(map(float, xs))
    dd = divided_differences(xs, ys)
    coef = [col[0] for col in dd]
    n = len(xs)
    # evaluate with nested form
    value = coef[-1]
    for k in range(n - 2, -1, -1):
        value = value * (x - xs[k]) + coef[k]
    res = Result("Newton Divided Differences", value=value)
    for i in range(n):
        row = {"x_i": xs[i]}
        for k in range(n):
            if i < len(dd[k]):
                row[f"order {k}"] = dd[k][i]
        res.table.append(row)
    terms = [f"{coef[0]:.6g}"]
    for k in range(1, n):
        prod = "".join(f"(x-{xs[j]:g})" for j in range(k))
        terms.append(f"{coef[k]:+.6g}{prod}")
    res.steps.append("P(x) = " + " ".join(terms))
    res.steps.append(f"P({x}) = {value:.8g}")
    res.extra["coefficients"] = coef
    return res


def eval_poly_lagrange(xs, ys, points):
    """helper for plotting"""
    return [lagrange(xs, ys, p).value for p in points]
