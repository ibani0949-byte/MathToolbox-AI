"""
Numerical differentiation with finite differences.
Author: Abdullah Salman (231100208) - CS301
"""
from .expr import make_function
from .result import Result


def _as_func(f):
    return make_function(f) if isinstance(f, str) else f


def forward_diff(f, x, h=0.1):
    f = _as_func(f)
    return (f(x + h) - f(x)) / h


def backward_diff(f, x, h=0.1):
    f = _as_func(f)
    return (f(x) - f(x - h)) / h


def central_diff(f, x, h=0.1):
    f = _as_func(f)
    return (f(x + h) - f(x - h)) / (2 * h)


def second_central_diff(f, x, h=0.1):
    f = _as_func(f)
    return (f(x + h) - 2 * f(x) + f(x - h)) / h ** 2


def derivative(f, x, h=0.1, exact=None):
    """Compute all three first-derivative formulas and show them in a table."""
    f = _as_func(f)
    x, h = float(x), float(h)
    res = Result("Finite Differences")
    rows = [
        ("Forward  (f(x+h)-f(x))/h", forward_diff(f, x, h), "O(h)"),
        ("Backward (f(x)-f(x-h))/h", backward_diff(f, x, h), "O(h)"),
        ("Central  (f(x+h)-f(x-h))/2h", central_diff(f, x, h), "O(h^2)"),
    ]
    for name, val, order in rows:
        row = {"formula": name, "f'(x)": val, "order": order}
        if exact is not None:
            row["abs error"] = abs(val - exact)
        res.table.append(row)
    res.value = rows[2][1]
    res.extra["second_derivative"] = second_central_diff(f, x, h)
    res.steps.append(f"x = {x}, h = {h}")
    res.steps.append(f"Best estimate (central): f'({x}) ≈ {res.value:.8g}")
    res.steps.append(f"Second derivative (central): f''({x}) ≈ {res.extra['second_derivative']:.8g}")
    return res
