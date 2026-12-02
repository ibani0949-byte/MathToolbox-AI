"""
Validation step (workflow step 4): check syntax and method prerequisites
BEFORE solving, and list missing values to ask the user for.

Author: Abdullah Salman (231100208) - CS301
"""
from ..solver import METHODS, Exercise
from ..expr import make_function, ExpressionError, variables_in

FIELD_LABELS = {
    "expression": "function / expression", "a": "a (left end)", "b": "b (right end)",
    "x0": "x0 (initial value)", "x1": "x1 (second guess)", "y0": "y0 = y(x0)",
    "tol": "tolerance", "n": "n (number of subintervals)", "h": "h (step size)",
    "x_end": "x_end (final x)", "x_eval": "x (point to evaluate)", "matrix": "matrix A",
    "vector": "vector b", "x_points": "x data points", "y_points": "y data points",
}
OPTIONAL = {"tol", "h"}   # these have defaults


class ValidationReport:
    def __init__(self):
        self.errors = []     # must fix before solving
        self.missing = []    # values to ask the user
        self.warnings = []   # can still solve

    @property
    def ok(self):
        return not self.errors and not self.missing

    def __repr__(self):
        return f"ValidationReport(ok={self.ok}, errors={self.errors}, missing={self.missing}, warnings={self.warnings})"


def validate(ex: Exercise) -> ValidationReport:
    rep = ValidationReport()
    if not ex.method:
        rep.errors.append("Unsupported or unrecognized exercise: no numerical method could be identified. "
                          "Please choose a method or rephrase the exercise.")
        return rep
    if ex.method not in METHODS:
        rep.errors.append(f"Method '{ex.method}' is not supported")
        return rep
    info = METHODS[ex.method]
    cat = info["category"]

    # 1) missing values
    for p in info["params"]:
        v = getattr(ex, p)
        if (v is None or v == [] or v == "") and p not in OPTIONAL:
            rep.missing.append(FIELD_LABELS.get(p, p))
    if rep.missing:
        return rep

    # 2) expression syntax (safe parser - no eval)
    f = None
    if "expression" in info["params"]:
        variables = ("x", "y") if cat == "ode" else ("x",)
        try:
            f = make_function(ex.expression, variables)
            used = variables_in(ex.expression)
            if cat != "ode" and "x" not in used:
                rep.warnings.append("The expression does not contain x (it is constant)")
        except ExpressionError as e:
            rep.errors.append(f"Expression error: {e}")
            return rep

    # 3) method prerequisites
    try:
        if ex.tol is not None and ex.tol <= 0:
            rep.errors.append("Tolerance must be positive")
        if ex.method in ("bisection", "false_position"):
            if ex.a >= ex.b:
                rep.errors.append("Interval must satisfy a < b")
            else:
                fa, fb = f(ex.a), f(ex.b)
                if fa * fb > 0:
                    rep.errors.append(f"No sign change: f({ex.a:g}) = {fa:.4g} and f({ex.b:g}) = {fb:.4g} have the same sign. "
                                      "Choose another interval.")
        if ex.method in ("trapezoidal", "simpson13", "simpson38"):
            if ex.a >= ex.b:
                rep.warnings.append("a > b: the integral will be negative")
            if ex.n < 1:
                rep.errors.append("n must be a positive integer")
            if ex.method == "simpson13" and ex.n % 2 != 0:
                rep.errors.append(f"Simpson's 1/3 rule needs an even n (got n = {ex.n}). Try n = {ex.n + 1}.")
            if ex.method == "simpson38" and ex.n % 3 != 0:
                rep.errors.append(f"Simpson's 3/8 rule needs n to be a multiple of 3 (got n = {ex.n}).")
            # check function is defined on the nodes
            if ex.n >= 1 and not rep.errors:
                h = (ex.b - ex.a) / ex.n
                for i in range(ex.n + 1):
                    try:
                        f(ex.a + i * h)
                    except (ValueError, ZeroDivisionError, OverflowError):
                        rep.errors.append(f"f is not defined at x = {ex.a + i*h:g}")
                        break
        if ex.method == "newton":
            pass  # derivative checked during solving
        if ex.method == "secant" and ex.x0 == ex.x1:
            rep.errors.append("x0 and x1 must be different")
        if cat == "linear":
            A, b = ex.matrix, ex.vector
            n = len(A)
            if any(len(r) != n for r in A):
                rep.errors.append(f"Matrix must be square (got {n} rows with lengths {[len(r) for r in A]})")
            elif len(b) != n:
                rep.errors.append(f"Vector b must have {n} entries (got {len(b)})")
            elif ex.method in ("jacobi", "gauss_seidel"):
                if any(A[i][i] == 0 for i in range(n)):
                    rep.errors.append("Zero on the diagonal: Jacobi/Gauss-Seidel cannot be used")
                elif not all(abs(A[i][i]) >= sum(abs(A[i][j]) for j in range(n) if j != i) for i in range(n)):
                    rep.warnings.append("Matrix is not diagonally dominant: convergence is not guaranteed")
        if cat == "interpolation":
            if len(ex.x_points) != len(ex.y_points):
                rep.errors.append("Number of x and y points must match")
            elif len(set(ex.x_points)) != len(ex.x_points):
                rep.errors.append("x points must be distinct")
            elif not (min(ex.x_points) <= ex.x_eval <= max(ex.x_points)):
                rep.warnings.append("x is outside the data range: this is extrapolation (less accurate)")
        if cat == "ode":
            if ex.h <= 0:
                rep.errors.append("Step size h must be positive")
            elif ex.x_end <= ex.x0:
                rep.errors.append("x_end must be larger than x0")
            elif abs(round((ex.x_end - ex.x0) / ex.h) * ex.h - (ex.x_end - ex.x0)) > 1e-9:
                rep.warnings.append("(x_end - x0) is not a multiple of h; the last step is rounded")
        if ex.method == "finite_diff" and ex.h is not None and ex.h <= 0:
            rep.errors.append("h must be positive")
    except (ValueError, ZeroDivisionError, OverflowError, TypeError) as e:
        rep.errors.append(f"Could not evaluate: {e}")
    return rep
