"""Safety: the expression parser must reject anything that is not plain math."""
import math

import pytest

from mathtoolbox.expr import make_function, ExpressionError, normalize


@pytest.mark.parametrize("text,x,expected", [
    ("x^2 - 2", 3, 7),
    ("2x + 3", 1, 5),
    ("x(x+1)", 2, 6),
    ("sin(pi/2) + e^0", 0, 2),
    ("x² + x³", 2, 12),
    ("f(x) = ln(x)", math.e, 1),
    ("−x", 1, -1),
])
def test_valid(text, x, expected):
    assert make_function(text)(x) == pytest.approx(expected)


@pytest.mark.parametrize("evil", [
    "__import__('os').system('ls')",
    "open('secret.txt')",
    "x.__class__",
    "[x for x in range(10)]",
    "lambda: 1",
    "eval('1+1')",
    "exec('x=1')",
    "x if x else 1",
    "'abc'",
    "x; import os",
    "globals()",
    "sin(x, 2)",
    "z + 1",
    "",
])
def test_rejected(evil):
    with pytest.raises(ExpressionError):
        make_function(evil)


def test_too_long():
    with pytest.raises(ExpressionError):
        make_function("+".join(["x"] * 200))


def test_normalize():
    assert normalize("x^3 - 2x") == "x**3 - 2*x"
