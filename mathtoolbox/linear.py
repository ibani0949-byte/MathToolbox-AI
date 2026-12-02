"""
Linear algebra: matrix operations, Gaussian elimination (with partial pivoting),
LU decomposition, Jacobi and Gauss-Seidel iterative methods.
Matrices are plain python lists (we don't use numpy.linalg for solving).

Author: Abdullah Salman (231100208) - CS301
"""
from .result import Result


# ---------- basic matrix operations ----------
def shape(A):
    return len(A), len(A[0])


def mat_add(A, B):
    if shape(A) != shape(B):
        raise ValueError("Matrices must have the same size to add")
    return [[A[i][j] + B[i][j] for j in range(len(A[0]))] for i in range(len(A))]


def mat_mul(A, B):
    n, m = shape(A)
    m2, p = shape(B)
    if m != m2:
        raise ValueError(f"Cannot multiply {n}x{m} by {m2}x{p}")
    return [[sum(A[i][k] * B[k][j] for k in range(m)) for j in range(p)] for i in range(n)]


def transpose(A):
    return [list(r) for r in zip(*A)]


def mat_vec(A, x):
    return [sum(A[i][j] * x[j] for j in range(len(x))) for i in range(len(A))]


def determinant(A):
    """Determinant using elimination (product of pivots)."""
    M = [list(map(float, r)) for r in A]
    n = len(M)
    det = 1.0
    for k in range(n):
        p = max(range(k, n), key=lambda i: abs(M[i][k]))
        if abs(M[p][k]) < 1e-14:
            return 0.0
        if p != k:
            M[k], M[p] = M[p], M[k]
            det = -det
        det *= M[k][k]
        for i in range(k + 1, n):
            factor = M[i][k] / M[k][k]
            for j in range(k, n):
                M[i][j] -= factor * M[k][j]
    return det


def _check_system(A, b):
    n = len(A)
    if n == 0 or any(len(r) != n for r in A):
        raise ValueError("A must be a square matrix")
    if len(b) != n:
        raise ValueError(f"b must have {n} entries")


def _fmt_row(r):
    return "[" + ", ".join(f"{v:.4g}" for v in r) + "]"


# ---------- direct methods ----------
def gaussian_elimination(A, b, pivoting=True):
    _check_system(A, b)
    n = len(A)
    M = [list(map(float, A[i])) + [float(b[i])] for i in range(n)]
    res = Result("Gaussian Elimination" + (" (partial pivoting)" if pivoting else ""))
    res.steps.append("Augmented matrix [A|b]:")
    res.steps += ["  " + _fmt_row(r) for r in M]

    # forward elimination
    for k in range(n - 1):
        if pivoting:
            p = max(range(k, n), key=lambda i: abs(M[i][k]))
            if p != k:
                M[k], M[p] = M[p], M[k]
                res.steps.append(f"Swap R{k+1} <-> R{p+1}")
        if abs(M[k][k]) < 1e-14:
            raise ValueError("Zero pivot: matrix is singular (or needs pivoting)")
        for i in range(k + 1, n):
            factor = M[i][k] / M[k][k]
            for j in range(k, n + 1):
                M[i][j] -= factor * M[k][j]
            res.steps.append(f"R{i+1} = R{i+1} - ({factor:.4g}) R{k+1}")
    if abs(M[n - 1][n - 1]) < 1e-14:
        raise ValueError("Matrix is singular: no unique solution")
    res.steps.append("Upper triangular matrix:")
    res.steps += ["  " + _fmt_row(r) for r in M]

    # back substitution
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        s = sum(M[i][j] * x[j] for j in range(i + 1, n))
        x[i] = (M[i][n] - s) / M[i][i]
        res.table.append({"variable": f"x{i+1}", "value": x[i]})
    res.table.reverse()
    res.value = x
    r = [bi - axi for bi, axi in zip(b, mat_vec(A, x))]
    res.error_estimate = max(abs(v) for v in r)
    res.steps.append(f"Back substitution -> x = {_fmt_row(x)}")
    res.steps.append(f"Residual max|b - Ax| = {res.error_estimate:.2e}")
    res.extra["upper"] = M
    return res


def lu_decomposition(A):
    """Doolittle LU (no pivoting): A = L U"""
    n = len(A)
    L = [[0.0] * n for _ in range(n)]
    U = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for k in range(i, n):
            U[i][k] = A[i][k] - sum(L[i][j] * U[j][k] for j in range(i))
        if abs(U[i][i]) < 1e-14:
            raise ValueError("Zero pivot in LU decomposition")
        L[i][i] = 1.0
        for k in range(i + 1, n):
            L[k][i] = (A[k][i] - sum(L[k][j] * U[j][i] for j in range(i))) / U[i][i]
    return L, U


def lu_solve(A, b):
    _check_system(A, b)
    L, U = lu_decomposition(A)
    n = len(A)
    y = [0.0] * n
    for i in range(n):                     # L y = b
        y[i] = b[i] - sum(L[i][j] * y[j] for j in range(i))
    x = [0.0] * n
    for i in range(n - 1, -1, -1):         # U x = y
        x[i] = (y[i] - sum(U[i][j] * x[j] for j in range(i + 1, n))) / U[i][i]
    res = Result("LU Decomposition", value=x)
    res.steps += ["L =", *["  " + _fmt_row(r) for r in L], "U =", *["  " + _fmt_row(r) for r in U]]
    res.steps.append(f"Forward: y = {_fmt_row(y)} ; Backward: x = {_fmt_row(x)}")
    res.table = [{"variable": f"x{i+1}", "value": v} for i, v in enumerate(x)]
    return res


# ---------- iterative methods ----------
def is_diagonally_dominant(A):
    return all(abs(A[i][i]) >= sum(abs(A[i][j]) for j in range(len(A)) if j != i) for i in range(len(A)))


def _iterative(A, b, x0, tol, max_iter, seidel):
    _check_system(A, b)
    n = len(A)
    x = [0.0] * n if x0 is None else list(map(float, x0))
    res = Result("Gauss-Seidel" if seidel else "Jacobi")
    if not is_diagonally_dominant(A):
        res.warnings.append("Matrix is not diagonally dominant: convergence is not guaranteed")
    for k in range(1, max_iter + 1):
        new = list(x)
        for i in range(n):
            src = new if seidel else x
            s = sum(A[i][j] * src[j] for j in range(n) if j != i)
            new[i] = (b[i] - s) / A[i][i]
        err = max(abs(new[i] - x[i]) for i in range(n))
        row = {"iter": k}
        row.update({f"x{i+1}": new[i] for i in range(n)})
        row["error"] = err
        res.table.append(row)
        x = new
        if err < tol:
            res.iterations = k
            break
        if err > 1e12:
            res.converged = False
            res.warnings.append("Iteration diverged")
            res.iterations = k
            break
    else:
        res.iterations = max_iter
        res.converged = False
        res.warnings.append("Maximum iterations reached")
    res.value = x
    res.error_estimate = res.table[-1]["error"]
    return res


def jacobi(A, b, x0=None, tol=1e-6, max_iter=200):
    return _iterative(A, b, x0, tol, max_iter, seidel=False)


def gauss_seidel(A, b, x0=None, tol=1e-6, max_iter=200):
    return _iterative(A, b, x0, tol, max_iter, seidel=True)
