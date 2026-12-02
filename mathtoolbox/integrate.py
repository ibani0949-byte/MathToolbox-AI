"""
Numerical integration: Trapezoidal, Simpson 1/3, Simpson 3/8, Romberg.
Author: Abdullah Salman (231100208) - CS301
"""
from .expr import make_function
from .result import Result


def _as_func(f):
    return make_function(f) if isinstance(f, str) else f


def _nodes(f, a, b, n):
    h = (b - a) / n
    xs = [a + i * h for i in range(n + 1)]
    ys = [f(x) for x in xs]
    return h, xs, ys


def trapezoidal(f, a, b, n=4):
    f = _as_func(f)
    a, b, n = float(a), float(b), int(n)
    if n < 1:
        raise ValueError("n must be >= 1")
    h, xs, ys = _nodes(f, a, b, n)
    res = Result("Trapezoidal Rule")
    total = 0.0
    for i, (x, y) in enumerate(zip(xs, ys)):
        w = 1 if i in (0, n) else 2
        total += w * y
        res.table.append({"i": i, "x_i": x, "f(x_i)": y, "weight": w, "w*f": w * y})
    I = h / 2 * total
    res.value = I
    res.steps.append(f"h = (b-a)/n = ({b}-{a})/{n} = {h:.6g}")
    res.steps.append(f"I ≈ h/2 [f0 + 2(f1+...+f{n-1}) + f{n}] = {h/2:.6g} × {total:.6g} = {I:.8g}")
    # error estimate: compare with n/2 (Richardson)
    if n % 2 == 0:
        h2, _, ys2 = _nodes(f, a, b, n // 2)
        I2 = h2 / 2 * (ys2[0] + 2 * sum(ys2[1:-1]) + ys2[-1])
        res.error_estimate = abs(I - I2) / 3
        res.steps.append(f"Error estimate |I_n - I_n/2|/3 ≈ {res.error_estimate:.2e}")
    return res


def simpson13(f, a, b, n=4):
    f = _as_func(f)
    a, b, n = float(a), float(b), int(n)
    if n < 2 or n % 2 != 0:
        raise ValueError("Simpson's 1/3 rule needs an EVEN number of subintervals n")
    h, xs, ys = _nodes(f, a, b, n)
    res = Result("Simpson's 1/3 Rule")
    total = 0.0
    for i, (x, y) in enumerate(zip(xs, ys)):
        w = 1 if i in (0, n) else (4 if i % 2 == 1 else 2)
        total += w * y
        res.table.append({"i": i, "x_i": x, "f(x_i)": y, "weight": w, "w*f": w * y})
    I = h / 3 * total
    res.value = I
    res.steps.append(f"h = (b-a)/n = ({b:g}-{a:g})/{n} = {h:.6g}")
    res.steps.append("Weights: 1, 4, 2, 4, ..., 2, 4, 1")
    res.steps.append(f"I ≈ h/3 × Σ w_i f(x_i) = {h/3:.6g} × {total:.6g} = {I:.8g}")
    if n % 4 == 0:
        h2, _, ys2 = _nodes(f, a, b, n // 2)
        s2 = ys2[0] + ys2[-1] + sum((4 if i % 2 else 2) * ys2[i] for i in range(1, n // 2))
        I2 = h2 / 3 * s2
        res.error_estimate = abs(I - I2) / 15
        res.steps.append(f"Error estimate |I_n - I_n/2|/15 ≈ {res.error_estimate:.2e}")
    return res


def simpson38(f, a, b, n=3):
    f = _as_func(f)
    a, b, n = float(a), float(b), int(n)
    if n < 3 or n % 3 != 0:
        raise ValueError("Simpson's 3/8 rule needs n to be a multiple of 3")
    h, xs, ys = _nodes(f, a, b, n)
    res = Result("Simpson's 3/8 Rule")
    total = 0.0
    for i, (x, y) in enumerate(zip(xs, ys)):
        w = 1 if i in (0, n) else (2 if i % 3 == 0 else 3)
        total += w * y
        res.table.append({"i": i, "x_i": x, "f(x_i)": y, "weight": w, "w*f": w * y})
    I = 3 * h / 8 * total
    res.value = I
    res.steps.append(f"h = {h:.6g}; I ≈ 3h/8 × Σ w_i f(x_i) = {I:.8g}")
    return res


def romberg(f, a, b, levels=5):
    f = _as_func(f)
    a, b = float(a), float(b)
    R = [[0.0] * levels for _ in range(levels)]
    h = b - a
    R[0][0] = h / 2 * (f(a) + f(b))
    for i in range(1, levels):
        h /= 2
        R[i][0] = R[i - 1][0] / 2 + h * sum(f(a + (2 * k - 1) * h) for k in range(1, 2 ** (i - 1) + 1))
        for j in range(1, i + 1):
            R[i][j] = R[i][j - 1] + (R[i][j - 1] - R[i - 1][j - 1]) / (4 ** j - 1)
    res = Result("Romberg Integration", value=R[-1][-1])
    for i in range(levels):
        res.table.append({"level": i, **{f"R{i},{j}": R[i][j] for j in range(i + 1)}})
    res.error_estimate = abs(R[-1][-1] - R[-2][-2])
    return res
