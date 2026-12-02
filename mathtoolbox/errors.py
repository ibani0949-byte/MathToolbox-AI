"""
Error analysis helpers.
Author: Abdullah Salman (231100208) - CS301
"""
import math


def absolute_error(approx, exact):
    return abs(approx - exact)


def relative_error(approx, exact):
    if exact == 0:
        raise ZeroDivisionError("exact value is 0")
    return abs(approx - exact) / abs(exact)


def percent_error(approx, exact):
    return 100 * relative_error(approx, exact)


def significant_digits(approx, exact):
    """number of correct significant digits (approx.)"""
    rel = relative_error(approx, exact)
    if rel == 0:
        return 16
    return max(0, int(math.floor(-math.log10(2 * rel))))


def convergence_order(errors):
    """Estimate order p from consecutive errors: p ≈ log(e_{n+1}/e_n) / log(e_n/e_{n-1})"""
    p = []
    for i in range(2, len(errors)):
        e0, e1, e2 = errors[i - 2], errors[i - 1], errors[i]
        if min(e0, e1, e2) <= 0 or e1 == e0:
            continue
        p.append(math.log(e2 / e1) / math.log(e1 / e0))
    return p


def observed_order_from_h(errors, hs):
    """For integration/ODE: order from errors at step sizes h."""
    out = []
    for i in range(1, len(errors)):
        if errors[i] > 0 and errors[i - 1] > 0:
            out.append(math.log(errors[i - 1] / errors[i]) / math.log(hs[i - 1] / hs[i]))
    return out


def bisection_iterations_needed(a, b, tol):
    """n >= log2((b-a)/tol)"""
    return math.ceil(math.log2((b - a) / tol))
