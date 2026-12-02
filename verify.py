"""
Independent verification with SciPy / NumPy (used ONLY to check our answers,
never to produce them).
"""
import numpy as np

from mathtoolbox.expr import make_function


def scipy_check(ex):
    from scipy import integrate, optimize
    m = ex.method
    if m in ("bisection", "false_position", "newton", "secant"):
        f = make_function(ex.expression)
        if ex.a is not None and ex.b is not None:
            return optimize.brentq(f, ex.a, ex.b)
        return optimize.newton(f, ex.x0)
    if m == "fixed_point":
        g = make_function(ex.expression)
        return optimize.fixed_point(g, ex.x0)
    if m in ("trapezoidal", "simpson13", "simpson38", "romberg"):
        f = make_function(ex.expression)
        return integrate.quad(f, ex.a, ex.b)[0]
    if m in ("gauss", "lu", "jacobi", "gauss_seidel"):
        return np.linalg.solve(np.array(ex.matrix, float), np.array(ex.vector, float)).tolist()
    if m in ("lagrange", "newton_divided"):
        from scipy.interpolate import BarycentricInterpolator
        return float(BarycentricInterpolator(ex.x_points, ex.y_points)(ex.x_eval))
    if m in ("euler", "heun", "rk4"):
        f = make_function(ex.expression, ("x", "y"))
        sol = integrate.solve_ivp(lambda x, y: [f(x, y[0])], (ex.x0, ex.x_end), [ex.y0], rtol=1e-10, atol=1e-12)
        return float(sol.y[0][-1])
    if m == "finite_diff":
        f = make_function(ex.expression)
        h = 1e-5
        return (f(ex.x_eval + h) - f(ex.x_eval - h)) / (2 * h)
    return None
