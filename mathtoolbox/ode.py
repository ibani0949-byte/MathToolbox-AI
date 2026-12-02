"""
Ordinary differential equations  y' = f(x, y),  y(x0) = y0
Euler, Heun (improved Euler), Runge-Kutta 4.
Author: Abdullah Salman (231100208) - CS301
"""
from .expr import make_function
from .result import Result


def _as_func(f):
    return make_function(f, ("x", "y")) if isinstance(f, str) else f


def _steps(x0, x_end, h):
    n = round((x_end - x0) / h)
    if n <= 0:
        raise ValueError("x_end must be larger than x0 and h > 0")
    return n


def euler(f, x0, y0, h, x_end):
    f = _as_func(f)
    x, y = float(x0), float(y0)
    n = _steps(x, x_end, h)
    res = Result("Euler's Method")
    res.table.append({"n": 0, "x_n": x, "y_n": y})
    for i in range(1, n + 1):
        y = y + h * f(x, y)
        x = x0 + i * h
        res.table.append({"n": i, "x_n": x, "y_n": y})
    res.value = y
    res.iterations = n
    res.steps.append("y_{n+1} = y_n + h f(x_n, y_n)")
    return res


def heun(f, x0, y0, h, x_end):
    f = _as_func(f)
    x, y = float(x0), float(y0)
    n = _steps(x, x_end, h)
    res = Result("Heun's Method (Improved Euler)")
    res.table.append({"n": 0, "x_n": x, "y_n": y})
    for i in range(1, n + 1):
        k1 = f(x, y)
        k2 = f(x + h, y + h * k1)
        y = y + h / 2 * (k1 + k2)
        x = x0 + i * h
        res.table.append({"n": i, "x_n": x, "k1": k1, "k2": k2, "y_n": y})
    res.value = y
    res.iterations = n
    res.steps.append("y_{n+1} = y_n + h/2 (k1 + k2)")
    return res


def rk4(f, x0, y0, h, x_end):
    f = _as_func(f)
    x, y = float(x0), float(y0)
    n = _steps(x, x_end, h)
    res = Result("Runge-Kutta 4th Order")
    res.table.append({"n": 0, "x_n": x, "y_n": y})
    for i in range(1, n + 1):
        k1 = f(x, y)
        k2 = f(x + h / 2, y + h / 2 * k1)
        k3 = f(x + h / 2, y + h / 2 * k2)
        k4 = f(x + h, y + h * k3)
        y = y + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        x = x0 + i * h
        res.table.append({"n": i, "x_n": x, "k1": k1, "k2": k2, "k3": k3, "k4": k4, "y_n": y})
    res.value = y
    res.iterations = n
    res.steps.append("y_{n+1} = y_n + h/6 (k1 + 2k2 + 2k3 + k4)")
    return res
