"""
Safe math expression parser.

We NEVER call eval() on user / AI text. Instead the expression is parsed
with Python's `ast` module and only a small white-list of nodes is allowed
(numbers, + - * / **, the variables x / y / t, and some math functions).
Then we walk the tree ourselves to compute the value.

Author: Abdullah Salman (231100208) - CS301
"""
import ast
import math
import re

# functions the user is allowed to use
ALLOWED_FUNCS = {
    "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "asin": math.asin, "acos": math.acos, "atan": math.atan,
    "sinh": math.sinh, "cosh": math.cosh, "tanh": math.tanh,
    "exp": math.exp, "log": math.log, "ln": math.log, "log10": math.log10,
    "sqrt": math.sqrt, "abs": abs,
}
ALLOWED_CONSTS = {"pi": math.pi, "e": math.e}
ALLOWED_VARS = {"x", "y", "t"}

ALLOWED_BINOPS = {
    ast.Add: lambda a, b: a + b,
    ast.Sub: lambda a, b: a - b,
    ast.Mult: lambda a, b: a * b,
    ast.Div: lambda a, b: a / b,
    ast.Pow: lambda a, b: a ** b,
}
ALLOWED_UNARY = {ast.UAdd: lambda a: a, ast.USub: lambda a: -a}


class ExpressionError(ValueError):
    """Raised when the expression is not supported or not safe."""


def normalize(text):
    """Clean the text so it looks like python math.
    examples:  'x^3 - x - 2' -> 'x**3 - x - 2'
               '2x + 3'      -> '2*x + 3'
               'e^(-x)'      -> 'e**(-x)'
    """
    if text is None:
        raise ExpressionError("Empty expression")
    s = str(text).strip()
    s = s.replace("−", "-").replace("×", "*").replace("·", "*").replace("÷", "/")
    s = s.replace("²", "^2").replace("³", "^3")
    s = s.replace("^", "**")
    # remove 'f(x) =' or 'y =' at the start
    s = re.sub(r"^\s*(f\s*\(\s*[xyt]\s*\)|y)\s*=", "", s)
    # implicit multiplication: 2x -> 2*x , 2( -> 2*( , )( -> )*( , )x -> )*x
    s = re.sub(r"(\d)\s*([a-zA-Z(])", r"\1*\2", s)
    s = re.sub(r"\)\s*([a-zA-Z0-9(])", r")*\1", s)
    s = re.sub(r"\b([xyt])\s*\(", r"\1*(", s)   # x(x+1) -> x*(x+1)
    s = s.strip()
    if not s:
        raise ExpressionError("Empty expression")
    return s


def _check(node):
    """Recursively make sure every node in the tree is allowed."""
    if isinstance(node, ast.Expression):
        _check(node.body)
    elif isinstance(node, ast.Constant):
        if not isinstance(node.value, (int, float)):
            raise ExpressionError("Only numbers are allowed as constants")
    elif isinstance(node, ast.Name):
        if node.id not in ALLOWED_VARS and node.id not in ALLOWED_CONSTS:
            raise ExpressionError(f"Unknown symbol '{node.id}'")
    elif isinstance(node, ast.BinOp):
        if type(node.op) not in ALLOWED_BINOPS:
            raise ExpressionError("Operator not supported")
        _check(node.left)
        _check(node.right)
    elif isinstance(node, ast.UnaryOp):
        if type(node.op) not in ALLOWED_UNARY:
            raise ExpressionError("Operator not supported")
        _check(node.operand)
    elif isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name) or node.func.id not in ALLOWED_FUNCS:
            raise ExpressionError("Function not supported")
        if node.keywords or len(node.args) != 1:
            raise ExpressionError("Functions take exactly one argument")
        _check(node.args[0])
    else:
        raise ExpressionError(f"'{type(node).__name__}' is not allowed")


def _evaluate(node, env):
    if isinstance(node, ast.Expression):
        return _evaluate(node.body, env)
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.Name):
        if node.id in env:
            return env[node.id]
        if node.id in ALLOWED_CONSTS:
            return ALLOWED_CONSTS[node.id]
        raise ExpressionError(f"No value given for '{node.id}'")
    if isinstance(node, ast.BinOp):
        return ALLOWED_BINOPS[type(node.op)](_evaluate(node.left, env), _evaluate(node.right, env))
    if isinstance(node, ast.UnaryOp):
        return ALLOWED_UNARY[type(node.op)](_evaluate(node.operand, env))
    if isinstance(node, ast.Call):
        return ALLOWED_FUNCS[node.func.id](_evaluate(node.args[0], env))
    raise ExpressionError("Bad expression")


def parse_expression(text):
    """Return a checked AST tree for the expression."""
    s = normalize(text)
    if len(s) > 300:
        raise ExpressionError("Expression too long")
    try:
        tree = ast.parse(s, mode="eval")
    except SyntaxError:
        raise ExpressionError(f"Syntax error in '{text}'")
    _check(tree)
    return tree


def variables_in(text):
    tree = parse_expression(text)
    return sorted({n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and n.id in ALLOWED_VARS})


def make_function(text, variables=("x",)):
    """Turn a string into a python function, safely.

    make_function('x^2 - 2')(3)            -> 7
    make_function('x + y', ('x', 'y'))(1, 2) -> 3
    """
    tree = parse_expression(text)
    used = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and n.id in ALLOWED_VARS}
    extra = used - set(variables)
    if extra:
        raise ExpressionError(f"Unexpected variable(s): {', '.join(sorted(extra))}")

    def f(*args):
        env = dict(zip(variables, args))
        return _evaluate(tree, env)

    f.expression = normalize(text)
    return f


def derivative_text(text, var="x"):
    """Symbolic derivative using sympy (only used to help Newton's method;
    the expression was already checked by our own parser first)."""
    import sympy as sp
    s = normalize(text).replace("ln(", "log(")
    parse_expression(s)  # safety check before sympy sees it
    sym = {v: sp.Symbol(v) for v in ALLOWED_VARS}
    sym.update({"pi": sp.pi, "e": sp.E})
    for name in ALLOWED_FUNCS:
        if hasattr(sp, name):
            sym[name] = getattr(sp, name)
    sym["log10"] = lambda a: sp.log(a, 10)
    expr = sp.sympify(s, locals=sym)
    d = sp.diff(expr, sym[var])
    return re.sub(r"\bE\b", "e", str(d))
