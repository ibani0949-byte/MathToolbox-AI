"""
Root finding methods (nonlinear equations f(x) = 0).
Bisection, False position (Regula Falsi), Newton-Raphson, Secant, Fixed-point.

Each function takes f either as a python function or a string like 'x^3 - x - 2'.
Author: Abdullah Salman (231100208) - CS301
"""
from .expr import make_function, derivative_text
from .result import Result


def _as_func(f):
    return make_function(f) if isinstance(f, str) else f


def bisection(f, a, b, tol=1e-6, max_iter=100):
    f = _as_func(f)
    a, b = float(a), float(b)
    fa, fb = f(a), f(b)
    if fa * fb > 0:
        raise ValueError(f"No sign change: f({a}) = {fa:.6g} and f({b}) = {fb:.6g} have the same sign")
    res = Result("Bisection")
    if fa == 0:
        res.value = a; return res
    if fb == 0:
        res.value = b; return res
    res.steps.append(f"f(a) = {fa:.6g}, f(b) = {fb:.6g} -> sign change, a root exists in [{a}, {b}]")
    c = a
    for i in range(1, max_iter + 1):
        c = (a + b) / 2
        fc = f(c)
        err = (b - a) / 2
        res.table.append({"iter": i, "a": a, "b": b, "c": c, "f(c)": fc, "error": err})
        if fc == 0 or err < tol:
            res.iterations = i
            break
        if fa * fc < 0:
            b, fb = c, fc
        else:
            a, fa = c, fc
    else:
        res.iterations = max_iter
        res.converged = False
        res.warnings.append("Maximum iterations reached before tolerance")
    res.value = c
    res.error_estimate = res.table[-1]["error"]
    res.steps.append(f"c = (a+b)/2 is repeated until (b-a)/2 < {tol}")
    res.steps.append(f"Root ≈ {c:.8f} after {res.iterations} iterations")
    return res


def false_position(f, a, b, tol=1e-6, max_iter=100):
    f = _as_func(f)
    a, b = float(a), float(b)
    fa, fb = f(a), f(b)
    if fa * fb > 0:
        raise ValueError("No sign change in [a, b]")
    res = Result("False Position")
    c_old = a
    for i in range(1, max_iter + 1):
        c = b - fb * (b - a) / (fb - fa)
        fc = f(c)
        err = abs(c - c_old)
        res.table.append({"iter": i, "a": a, "b": b, "c": c, "f(c)": fc, "error": err})
        if abs(fc) < tol or (i > 1 and err < tol):
            res.iterations = i
            break
        if fa * fc < 0:
            b, fb = c, fc
        else:
            a, fa = c, fc
        c_old = c
    else:
        res.iterations = max_iter
        res.converged = False
        res.warnings.append("Maximum iterations reached")
    res.value = c
    res.error_estimate = res.table[-1]["error"]
    res.steps.append("c = b - f(b)(b-a)/(f(b)-f(a))")
    return res


def newton(f, x0, df=None, tol=1e-6, max_iter=50):
    """Newton-Raphson. If df is not given we get it with sympy (from the string)
    or with a central difference."""
    res = Result("Newton-Raphson")
    if df is None and isinstance(f, str):
        dtext = derivative_text(f)
        df = make_function(dtext)
        res.steps.append(f"f'(x) = {dtext}")
    f = _as_func(f)
    if df is None:
        h = 1e-6
        df = lambda x: (f(x + h) - f(x - h)) / (2 * h)
        res.steps.append("f'(x) approximated with a central difference")
    else:
        df = _as_func(df)
    x = float(x0)
    for i in range(1, max_iter + 1):
        fx, dfx = f(x), df(x)
        if dfx == 0:
            raise ZeroDivisionError(f"f'(x) = 0 at x = {x}, Newton cannot continue")
        x_new = x - fx / dfx
        err = abs(x_new - x)
        res.table.append({"iter": i, "x_n": x, "f(x_n)": fx, "f'(x_n)": dfx, "x_n+1": x_new, "error": err})
        x = x_new
        if err < tol:
            res.iterations = i
            break
    else:
        res.iterations = max_iter
        res.converged = False
        res.warnings.append("Newton did not converge (try another x0)")
    res.value = x
    res.error_estimate = res.table[-1]["error"]
    res.steps.append("x_{n+1} = x_n - f(x_n)/f'(x_n)")
    return res


def secant(f, x0, x1, tol=1e-6, max_iter=50):
    f = _as_func(f)
    x0, x1 = float(x0), float(x1)
    res = Result("Secant")
    for i in range(1, max_iter + 1):
        f0, f1 = f(x0), f(x1)
        if f1 == f0:
            raise ZeroDivisionError("f(x1) = f(x0), secant cannot continue")
        x2 = x1 - f1 * (x1 - x0) / (f1 - f0)
        err = abs(x2 - x1)
        res.table.append({"iter": i, "x_n-1": x0, "x_n": x1, "x_n+1": x2, "f(x_n+1)": f(x2), "error": err})
        x0, x1 = x1, x2
        if err < tol:
            res.iterations = i
            break
    else:
        res.iterations = max_iter
        res.converged = False
        res.warnings.append("Secant did not converge")
    res.value = x1
    res.error_estimate = res.table[-1]["error"]
    res.steps.append("x_{n+1} = x_n - f(x_n)(x_n - x_{n-1}) / (f(x_n) - f(x_{n-1}))")
    return res


def fixed_point(g, x0, tol=1e-6, max_iter=100):
    """Solve x = g(x)."""
    g = _as_func(g)
    x = float(x0)
    res = Result("Fixed-Point Iteration")
    for i in range(1, max_iter + 1):
        x_new = g(x)
        err = abs(x_new - x)
        res.table.append({"iter": i, "x_n": x, "g(x_n)": x_new, "error": err})
        x = x_new
        if err < tol:
            res.iterations = i
            break
        if abs(x) > 1e12:
            res.converged = False
            res.warnings.append("Iteration is diverging (|g'(x)| > 1?)")
            res.iterations = i
            break
    else:
        res.iterations = max_iter
        res.converged = False
        res.warnings.append("Maximum iterations reached")
    res.value = x
    res.error_estimate = res.table[-1]["error"]
    res.steps.append("x_{n+1} = g(x_n)")
    return res
