"""Numerical tests: compare with known exact answers and with SciPy/NumPy."""
import math

import numpy as np
import pytest
from scipy import integrate as sint, optimize

from mathtoolbox import roots, linear, interp, integrate, differentiate, ode, errors

F = "x^3 - x - 2"
ROOT = optimize.brentq(lambda x: x**3 - x - 2, 1, 2)


# ---------------- roots
@pytest.mark.parametrize("method,args", [
    (roots.bisection, (F, 1, 2, 1e-8)),
    (roots.false_position, (F, 1, 2, 1e-10)),
    (roots.secant, (F, 1, 2, 1e-10)),
])
def test_bracket_methods(method, args):
    assert abs(method(*args).value - ROOT) < 1e-7


def test_newton_with_sympy_derivative():
    r = roots.newton(F, 1.5, tol=1e-12)
    assert abs(r.value - ROOT) < 1e-10
    assert r.iterations <= 6   # quadratic convergence -> few iterations


def test_newton_python_function_numeric_derivative():
    r = roots.newton(lambda x: math.cos(x) - x, 1.0)
    assert abs(r.value - 0.7390851332151607) < 1e-8


def test_fixed_point():
    r = roots.fixed_point("(x + 2)^(1/3)", 1.5, tol=1e-10)
    assert abs(r.value - ROOT) < 1e-8


def test_bisection_no_sign_change():
    with pytest.raises(ValueError, match="sign"):
        roots.bisection("x^2 + 1", -1, 1)


def test_bisection_iteration_count_matches_theory():
    r = roots.bisection(F, 1, 2, 1e-3)
    assert r.iterations <= errors.bisection_iterations_needed(1, 2, 1e-3)


def test_newton_zero_derivative():
    with pytest.raises(ZeroDivisionError):
        roots.newton("x^2 - 1", 0)


def test_fixed_point_diverges():
    r = roots.fixed_point("x^2", 2, max_iter=50)
    assert not r.converged


# ---------------- linear
A = [[2, 1, -1], [-3, -1, 2], [-2, 1, 2]]
b = [8, -11, -3]


def test_gauss():
    x = linear.gaussian_elimination(A, b).value
    assert np.allclose(x, [2, 3, -1])


def test_gauss_needs_pivoting():
    A2 = [[0, 1], [1, 1]]
    assert np.allclose(linear.gaussian_elimination(A2, [1, 2]).value, [1, 1])
    with pytest.raises(ValueError):
        linear.gaussian_elimination(A2, [1, 2], pivoting=False)


def test_singular():
    with pytest.raises(ValueError, match="ingular"):
        linear.gaussian_elimination([[1, 2], [2, 4]], [1, 2])


def test_lu_matches_numpy():
    M = [[4, 3, 2], [2, 1, 3], [3, 2, 1]]
    v = [1, 2, 3]
    assert np.allclose(linear.lu_solve(M, v).value, np.linalg.solve(M, v))
    L, U = linear.lu_decomposition(M)
    assert np.allclose(np.array(L) @ np.array(U), M)


@pytest.mark.parametrize("solver", [linear.jacobi, linear.gauss_seidel])
def test_iterative(solver):
    M = [[10, -1, 2], [-1, 11, -1], [2, -1, 10]]
    v = [6, 25, -11]
    r = solver(M, v, tol=1e-10)
    assert np.allclose(r.value, np.linalg.solve(M, v), atol=1e-8)


def test_gauss_seidel_faster_than_jacobi():
    M = [[10, -1, 2], [-1, 11, -1], [2, -1, 10]]
    v = [6, 25, -11]
    assert linear.gauss_seidel(M, v, tol=1e-8).iterations < linear.jacobi(M, v, tol=1e-8).iterations


def test_matrix_ops():
    P = [[1, 2], [3, 4]]
    assert linear.mat_mul(P, [[1, 0], [0, 1]]) == P
    assert linear.transpose(P) == [[1, 3], [2, 4]]
    assert abs(linear.determinant(P) + 2) < 1e-12
    with pytest.raises(ValueError):
        linear.mat_mul(P, [[1, 2, 3]])


# ---------------- interpolation
def test_lagrange_and_newton_exact_for_polynomial():
    xs, ys = [0, 1, 2, 3], [1, 2, 9, 28]          # y = x^3 + 1
    assert abs(interp.lagrange(xs, ys, 1.5).value - (1.5**3 + 1)) < 1e-12
    assert abs(interp.newton_divided(xs, ys, 1.5).value - (1.5**3 + 1)) < 1e-12


def test_interp_duplicate_x():
    with pytest.raises(ValueError):
        interp.lagrange([1, 1], [2, 3], 1.5)


# ---------------- integration
def test_simpson_exact_for_cubic():
    assert abs(integrate.simpson13("x^3", 0, 2, 2).value - 4) < 1e-12


def test_simpson_example_from_assignment():
    r = integrate.simpson13("x^2", 0, 2, 4)
    assert abs(r.value - 8 / 3) < 1e-12
    assert [row["weight"] for row in r.table] == [1, 4, 2, 4, 1]


def test_simpson_odd_n():
    with pytest.raises(ValueError, match="EVEN"):
        integrate.simpson13("x^2", 0, 2, 3)


@pytest.mark.parametrize("rule,n,tol", [
    (integrate.trapezoidal, 100, 1e-4), (integrate.simpson13, 20, 1e-7), (integrate.simpson38, 21, 1e-7),
])
def test_rules_vs_scipy(rule, n, tol):
    ref = sint.quad(lambda x: math.exp(-x * x), 0, 1)[0]
    assert abs(rule("exp(-x^2)", 0, 1, n).value - ref) < tol


def test_romberg():
    assert abs(integrate.romberg("sin(x)", 0, math.pi, 6).value - 2) < 1e-9


# ---------------- differentiation
def test_central_more_accurate():
    r = differentiate.derivative("sin(x)", 1, 0.1, exact=math.cos(1))
    fwd, bwd, cen = [row["abs error"] for row in r.table]
    assert cen < fwd and cen < bwd
    assert abs(r.extra["second_derivative"] + math.sin(1)) < 1e-2


# ---------------- ODE
def exact_ode(x):          # y' = x + y, y(0)=1  ->  y = 2e^x - x - 1
    return 2 * math.exp(x) - x - 1


def test_ode_order_of_accuracy():
    e_euler = abs(ode.euler("x + y", 0, 1, 0.1, 1).value - exact_ode(1))
    e_heun = abs(ode.heun("x + y", 0, 1, 0.1, 1).value - exact_ode(1))
    e_rk4 = abs(ode.rk4("x + y", 0, 1, 0.1, 1).value - exact_ode(1))
    assert e_rk4 < e_heun < e_euler
    assert e_rk4 < 1e-5


def test_rk4_vs_solve_ivp():
    ref = sint.solve_ivp(lambda x, y: [-2 * x * y[0]], (0, 1), [1], rtol=1e-12, atol=1e-12).y[0][-1]
    assert abs(ode.rk4("-2*x*y", 0, 1, 0.05, 1).value - ref) < 1e-6


# ---------------- error analysis
def test_errors():
    assert errors.absolute_error(3.14, math.pi) == pytest.approx(0.0015926, rel=1e-4)
    assert errors.significant_digits(3.14159, math.pi) >= 5
    newton_err = [r["error"] for r in roots.newton(F, 1, tol=1e-14).table]
    p = errors.convergence_order(newton_err)
    assert any(1.7 < v < 2.3 for v in p)     # Newton ~ order 2
