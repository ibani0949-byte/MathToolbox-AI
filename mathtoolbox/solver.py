"""
Connects a structured Exercise to the right numerical method.
The AI never solves anything; it only fills an Exercise. This file calls OUR code.

Author: Abdullah Salman (231100208) - CS301
"""
from dataclasses import dataclass, field, asdict

from . import roots, linear, interp, integrate, differentiate, ode

# method key -> info. "params" are the fields the method needs.
METHODS = {
    # roots
    "bisection":      {"name": "Bisection", "category": "roots", "params": ["expression", "a", "b", "tol"]},
    "false_position": {"name": "False Position", "category": "roots", "params": ["expression", "a", "b", "tol"]},
    "newton":         {"name": "Newton-Raphson", "category": "roots", "params": ["expression", "x0", "tol"]},
    "secant":         {"name": "Secant", "category": "roots", "params": ["expression", "x0", "x1", "tol"]},
    "fixed_point":    {"name": "Fixed-Point (x = g(x))", "category": "roots", "params": ["expression", "x0", "tol"]},
    # linear
    "gauss":          {"name": "Gaussian Elimination", "category": "linear", "params": ["matrix", "vector"]},
    "lu":             {"name": "LU Decomposition", "category": "linear", "params": ["matrix", "vector"]},
    "jacobi":         {"name": "Jacobi", "category": "linear", "params": ["matrix", "vector", "tol"]},
    "gauss_seidel":   {"name": "Gauss-Seidel", "category": "linear", "params": ["matrix", "vector", "tol"]},
    # interpolation
    "lagrange":       {"name": "Lagrange Interpolation", "category": "interpolation", "params": ["x_points", "y_points", "x_eval"]},
    "newton_divided": {"name": "Newton Divided Differences", "category": "interpolation", "params": ["x_points", "y_points", "x_eval"]},
    # integration
    "trapezoidal":    {"name": "Trapezoidal Rule", "category": "integration", "params": ["expression", "a", "b", "n"]},
    "simpson13":      {"name": "Simpson's 1/3", "category": "integration", "params": ["expression", "a", "b", "n"]},
    "simpson38":      {"name": "Simpson's 3/8", "category": "integration", "params": ["expression", "a", "b", "n"]},
    "romberg":        {"name": "Romberg", "category": "integration", "params": ["expression", "a", "b"]},
    # differentiation
    "finite_diff":    {"name": "Finite Differences", "category": "differentiation", "params": ["expression", "x_eval", "h"]},
    # ODE
    "euler":          {"name": "Euler", "category": "ode", "params": ["expression", "x0", "y0", "h", "x_end"]},
    "heun":           {"name": "Heun (Improved Euler)", "category": "ode", "params": ["expression", "x0", "y0", "h", "x_end"]},
    "rk4":            {"name": "Runge-Kutta 4", "category": "ode", "params": ["expression", "x0", "y0", "h", "x_end"]},
}

DEFAULT_METHOD = {
    "roots": "bisection", "linear": "gauss", "interpolation": "lagrange",
    "integration": "simpson13", "differentiation": "finite_diff", "ode": "rk4",
}


@dataclass
class Exercise:
    """Structured, editable exercise (what the user confirms before solving)."""
    method: str = None
    expression: str = None      # f(x), g(x) or f(x, y) for ODE
    a: float = None
    b: float = None
    x0: float = None
    x1: float = None
    y0: float = None
    tol: float = None
    n: int = None
    h: float = None
    x_end: float = None
    x_eval: float = None
    matrix: list = None
    vector: list = None
    x_points: list = None
    y_points: list = None
    source: str = "text"            # text / image / voice
    raw_text: str = ""              # transcript or OCR text
    notes: list = field(default_factory=list)   # ambiguity notes from the parser/AI
    method_suggested_by: str = None  # "user", "parser", "ai"

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, d):
        keys = cls.__dataclass_fields__.keys()
        return cls(**{k: v for k, v in d.items() if k in keys})

    def category(self):
        return METHODS[self.method]["category"] if self.method in METHODS else None


def solve(ex: Exercise):
    """Run the student-implemented algorithm for a validated exercise."""
    m = ex.method
    tol = ex.tol if ex.tol is not None else 1e-6
    if m == "bisection":
        return roots.bisection(ex.expression, ex.a, ex.b, tol)
    if m == "false_position":
        return roots.false_position(ex.expression, ex.a, ex.b, tol)
    if m == "newton":
        return roots.newton(ex.expression, ex.x0, tol=tol)
    if m == "secant":
        return roots.secant(ex.expression, ex.x0, ex.x1, tol)
    if m == "fixed_point":
        return roots.fixed_point(ex.expression, ex.x0, tol)
    if m == "gauss":
        return linear.gaussian_elimination(ex.matrix, ex.vector)
    if m == "lu":
        return linear.lu_solve(ex.matrix, ex.vector)
    if m == "jacobi":
        return linear.jacobi(ex.matrix, ex.vector, tol=tol)
    if m == "gauss_seidel":
        return linear.gauss_seidel(ex.matrix, ex.vector, tol=tol)
    if m == "lagrange":
        return interp.lagrange(ex.x_points, ex.y_points, ex.x_eval)
    if m == "newton_divided":
        return interp.newton_divided(ex.x_points, ex.y_points, ex.x_eval)
    if m == "trapezoidal":
        return integrate.trapezoidal(ex.expression, ex.a, ex.b, ex.n)
    if m == "simpson13":
        return integrate.simpson13(ex.expression, ex.a, ex.b, ex.n)
    if m == "simpson38":
        return integrate.simpson38(ex.expression, ex.a, ex.b, ex.n)
    if m == "romberg":
        return integrate.romberg(ex.expression, ex.a, ex.b)
    if m == "finite_diff":
        return differentiate.derivative(ex.expression, ex.x_eval, ex.h or 0.1)
    if m == "euler":
        return ode.euler(ex.expression, ex.x0, ex.y0, ex.h, ex.x_end)
    if m == "heun":
        return ode.heun(ex.expression, ex.x0, ex.y0, ex.h, ex.x_end)
    if m == "rk4":
        return ode.rk4(ex.expression, ex.x0, ex.y0, ex.h, ex.x_end)
    raise ValueError(f"Unknown method '{m}'")
