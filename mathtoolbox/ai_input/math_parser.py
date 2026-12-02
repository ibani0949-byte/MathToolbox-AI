"""
Rule-based parser: turns typed text, an OCR result, or a voice transcript into an Exercise.

1) spoken_to_math(): "x cubed minus x minus two" -> "x^3 - x - 2"
2) parse_exercise(): finds the method, the function, interval, x0, tol, n ...

No AI is needed here, so text input works fully offline. The AI providers
(image/voice) also return text/JSON that ends up going through this file.

Author: Abdullah Salman (231100208) - CS301
"""
import json
import re

from ..solver import Exercise, METHODS, DEFAULT_METHOD
from ..expr import parse_expression, ExpressionError

# ------------------------------------------------------------------ numbers
UNITS = {"zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
         "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12,
         "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17,
         "eighteen": 18, "nineteen": 19}
TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60,
        "seventy": 70, "eighty": 80, "ninety": 90}
NUM_WORDS = set(UNITS) | set(TENS) | {"hundred", "point"}


def _words_to_number(words):
    """['one','point','five'] -> 1.5 ; ['twenty','three'] -> 23"""
    if "point" in words:
        i = words.index("point")
        whole = _words_to_number(words[:i]) if i > 0 else 0
        digits = "".join(str(UNITS[w]) for w in words[i + 1:] if w in UNITS and UNITS[w] < 10)
        return float(f"{int(whole)}.{digits or 0}")
    total, cur = 0, 0
    for w in words:
        if w in UNITS:
            cur += UNITS[w]
        elif w in TENS:
            cur += TENS[w]
        elif w == "hundred":
            cur = max(cur, 1) * 100
    return total + cur


def replace_number_words(text):
    tokens = re.findall(r"[A-Za-z]+|[^A-Za-z]+", text)
    out, buf = [], []

    def flush():
        if buf:
            # 'point' alone is not a number
            if buf == ["point"]:
                out.append("point")
            else:
                v = _words_to_number(buf)
                out.append(str(int(v)) if float(v).is_integer() else str(v))
            buf.clear()

    for tok in tokens:
        low = tok.lower()
        if low in NUM_WORDS:
            buf.append(low)
        elif buf and tok.strip() == "":
            continue          # spaces between number words
        else:
            flush()
            out.append(tok)
    flush()
    s = "".join(out)
    # put back spaces lost between numbers and words
    s = re.sub(r"(\d)([A-Za-z])", r"\1 \2", s)
    s = re.sub(r"([A-Za-z])(\d)", r"\1 \2", s)
    return s


# ------------------------------------------------------------------ spoken math
SPOKEN = [
    # order matters (longer phrases first)
    (r"\bto the power of\b", "^"), (r"\braised to the\b", "^"), (r"\bto the power\b", "^"),
    (r"\bpower\b", "^"),
    (r"\bsquared\b", "^2"), (r"\bcubed\b", "^3"),
    (r"\bsquare root of\b", "sqrt"), (r"\broot of\b", "sqrt"),
    (r"\bdivided by\b", "/"), (r"\bover\b", "/"),
    (r"\bmultiplied by\b", "*"), (r"\btimes\b", "*"),
    (r"\bplus\b", "+"), (r"\bminus\b", "-"), (r"\bnegative\b", "-"),
    (r"\bopen bracket\b|\bopen parenthesis\b|\bopen paren\b", "("),
    (r"\bclose bracket\b|\bclose parenthesis\b|\bclose paren\b", ")"),
    (r"\bsine of\b|\bsine\b|\bsin of\b", "sin"), (r"\bcosine of\b|\bcosine\b|\bcos of\b", "cos"),
    (r"\btangent of\b|\btan of\b", "tan"),
    (r"\bnatural log of\b|\bln of\b|\blog of\b", "log"),
    (r"\be to the\b", "e^"), (r"\bexponential of\b", "exp"),
    (r"\bpi\b", "pi"),
    (r"\bex\b", "x"),          # speech-to-text often writes "ex" for "x"
]

# "to the fourth" style
ORDINAL_POW = {"second": 2, "third": 3, "fourth": 4, "fifth": 5, "sixth": 6}


def spoken_to_math(text):
    s = " " + text.lower() + " "
    for word, n in ORDINAL_POW.items():
        s = re.sub(rf"\bto the {word}( power)?\b", f"^{n}", s)
    for pat, rep in SPOKEN:
        s = re.sub(pat, rep, s)
    s = replace_number_words(s)
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"\^\s+", "^", s)
    return s.strip()


# ------------------------------------------------------------------ method detection
METHOD_KEYWORDS = [
    ("bisection", [r"bisection", r"interval halving", r"تنصيف"]),
    ("false_position", [r"false position", r"regula falsi"]),
    ("newton_divided", [r"divided difference", r"newton'?s? interpolation", r"newton forward"]),
    ("newton", [r"newton", r"raphson"]),
    ("secant", [r"secant"]),
    ("fixed_point", [r"fixed[- ]point", r"x\s*=\s*g\(x\)"]),
    ("gauss_seidel", [r"gauss[- ]seidel", r"seidel"]),
    ("jacobi", [r"jacobi"]),
    ("lu", [r"\blu\b", r"l\s*u decomposition", r"doolittle"]),
    ("gauss", [r"gauss(ian)? elimination", r"gauss\b", r"elimination", r"linear system", r"system of (linear )?equations"]),
    ("lagrange", [r"lagrange"]),
    ("simpson38", [r"simpson'?s? ?3\s*/\s*8", r"three eighths", r"3 8 rule", r"3 / 8"]),
    ("simpson13", [r"simpson"]),
    ("trapezoidal", [r"trapez"]),
    ("romberg", [r"romberg"]),
    ("finite_diff", [r"finite difference", r"central difference", r"forward difference", r"backward difference", r"derivative"]),
    ("rk4", [r"runge", r"\brk ?4\b", r"rk four", r"rk"]),
    ("heun", [r"heun", r"improved euler", r"modified euler"]),
    ("euler", [r"euler"]),
]


def detect_method(text):
    low = text.lower()
    for key, pats in METHOD_KEYWORDS:
        for p in pats:
            if re.search(p, low):
                return key
    return None


def guess_category(text):
    low = text.lower()
    if "∫" in text or "integral" in low or "integrate" in low or "area under" in low:
        return "integration"
    if "y'" in low or "dy/dx" in low or "differential equation" in low or "ode" in low.split():
        return "ode"
    if "interpolat" in low:
        return "interpolation"
    if "matrix" in low or "system" in low or re.search(r"\[\s*\[", text):
        return "linear"
    if "derivative" in low or "differentiat" in low:
        return "differentiation"
    if "root" in low or "solve" in low or "= 0" in low or "zero of" in low:
        return "roots"
    return None


def suggest_method(ex):
    """Explainable method suggestion (extra-credit item). Returns (method, reason)."""
    if ex.matrix:
        if ex.matrix and _diag_dom(ex.matrix):
            return "gauss_seidel", "The matrix is diagonally dominant, so Gauss-Seidel converges fast; Gaussian elimination is also fine."
        return "gauss", "Linear system with a square matrix -> Gaussian elimination with partial pivoting (direct, no convergence issues)."
    if ex.x_points and ex.y_points:
        return "newton_divided", "Data points given -> Newton divided differences (easy to add more points)."
    if ex.a is not None and ex.b is not None and ex.n:
        if ex.n % 2 == 0:
            return "simpson13", f"n = {ex.n} is even -> Simpson's 1/3 rule (error O(h^4))."
        if ex.n % 3 == 0:
            return "simpson38", f"n = {ex.n} is a multiple of 3 -> Simpson's 3/8 rule."
        return "trapezoidal", f"n = {ex.n} is odd -> trapezoidal rule works for any n."
    if ex.a is not None and ex.b is not None:
        return "bisection", "An interval [a, b] is given -> bisection is guaranteed to converge if f(a)f(b) < 0."
    if ex.x0 is not None and ex.y0 is not None:
        return "rk4", "Initial value problem -> RK4 is the most accurate of the taught ODE methods."
    if ex.x0 is not None and ex.x1 is not None:
        return "secant", "Two starting guesses -> secant method."
    if ex.x0 is not None:
        return "newton", "One starting guess -> Newton-Raphson (fast, quadratic convergence)."
    return None, "Not enough information to suggest a method."


def _diag_dom(A):
    try:
        return all(abs(A[i][i]) > sum(abs(A[i][j]) for j in range(len(A)) if j != i) for i in range(len(A)))
    except Exception:
        return False


# ------------------------------------------------------------------ field extraction
NUM = r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?"


def _num(s):
    v = float(s)
    return int(v) if v.is_integer() and "e" not in s.lower() and "." not in s else v


def _find(pattern, text, cast=float):
    m = re.search(pattern, text, re.IGNORECASE)
    if not m:
        return None
    try:
        return cast(m.group(1))
    except ValueError:
        return None


def _first(*vals):
    """first value that is not None (0 is a valid value!)"""
    for v in vals:
        if v is not None:
            return v
    return None


def _parse_list(s):
    return [float(v) for v in re.findall(NUM, s)]


def _parse_matrix(text):
    # [[1,2],[3,4]]  or  [1 2; 3 4]
    m = re.search(r"\[\s*\[.*?\]\s*\]", text, re.S)
    if m:
        rows = re.findall(r"\[([^\[\]]+)\]", m.group(0))
        return [_parse_list(r) for r in rows]
    m = re.search(r"\[([^\]]*;[^\]]*)\]", text)
    if m:
        return [_parse_list(r) for r in m.group(1).split(";")]
    return None


def _parse_equations(text):
    """'2x + y - z = 8' style lines -> (A, b) for up to 4 unknowns x,y,z,w"""
    lines = [l for l in re.split(r"[\n;,]", text) if "=" in l and re.search(r"[xyzw]", l)]
    if len(lines) < 2:
        return None, None
    vars_ = [v for v in "xyzw" if any(re.search(rf"\b\d*\.?\d*\s*\*?\s*{v}\b", l) for l in lines)]
    A, b = [], []
    clean = []
    for l in lines:
        m = re.search(r"([-+]?\s*\d*\.?\d*\s*\*?\s*[xyzw](?:\s*[-+]\s*\d*\.?\d*\s*\*?\s*[xyzw])*)\s*=\s*([-+]?\s*\d*\.?\d+)", l)
        if not m:
            return None, None
        clean.append(m.group(1) + "=" + m.group(2).replace(" ", ""))
    lines = clean
    vars_ = [v for v in "xyzw" if any(v in l for l in lines)]
    for l in lines:
        lhs, rhs = l.split("=", 1)
        lhs = lhs.replace(" ", "").replace("−", "-")
        row = []
        for v in vars_:
            m = re.search(rf"([+-]?\d*\.?\d*)\*?{v}", lhs)
            if not m:
                row.append(0.0)
            else:
                c = m.group(1)
                row.append(float(c + "1") if c in ("", "+", "-") else float(c))
        try:
            b.append(float(rhs.strip()))
        except ValueError:
            return None, None
        A.append(row)
    if len(A) != len(vars_):
        return None, None
    return A, b


def _extract_function(text, category):
    t = text
    # integral sign: ∫_0^2 x^2 dx  or  ∫₀² x² dx
    sub = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
    sup = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789")
    if "∫" in t:
        t2 = re.sub(r"∫\s*([₀-₉]+)\s*([⁰¹²³⁴-⁹]+)", lambda mm: "∫_" + mm.group(1).translate(sub) + "^" + mm.group(2).translate(sup) + " ", t)
        m = re.search(r"∫\s*_\s*\{?([-\d.]+)\}?\s*\^\s*\{?([-\d.]+)\}?\s*(.+?)\s*d\s*x", t2)
        if m:
            body = m.group(3).strip().replace("²", "^2").replace("³", "^3")
            return body, float(m.group(1)), float(m.group(2))
    # "integral of f from a to b"
    m = re.search(rf"integra(?:l|te)\s+(?:of\s+)?(.+?)\s+(?:dx\s+)?from\s+({NUM})\s+to\s+({NUM})", t, re.I)
    if m:
        return m.group(1).replace("dx", "").strip(), float(m.group(2)), float(m.group(3))
    # y' = f(x,y)  /  dy/dx = ...
    m = re.search(r"(?:y'|dy\s*/\s*dx)\s*=\s*([^,;\n]+)", t, re.I)
    if m:
        return m.group(1).strip(), None, None
    # f(x) = ...
    m = re.search(r"f\s*\(\s*x\s*\)\s*=\s*([^,;\n]+)", t, re.I)
    if m:
        return m.group(1).strip(), None, None
    # g(x) = ...
    m = re.search(r"g\s*\(\s*x\s*\)\s*=\s*([^,;\n]+)", t, re.I)
    if m:
        return m.group(1).strip(), None, None
    # "for <expr> between/on/in/with/from"  (typical spoken form)
    m = re.search(r"(?:for|of|solve|root of|find the root of)\s+(.+?)(?:\s*=\s*0)?\s*(?:,|\bbetween\b|\bon\b|\bin\b|\bwith\b|\bfrom\b|\bstarting\b|\binitial\b|\busing\b|\bat\b|\bx0\b|\bh\s*=|\bn\s*=|\btol|$)", t, re.I)
    if m:
        cand = m.group(1).strip()
        cand = re.sub(r"^(the )?(equation|function)\s+", "", cand, flags=re.I)
        cand = re.sub(r"^(use|using)\s+\w+\s+(method\s+)?(for|on)\s+", "", cand, flags=re.I)
        return cand, None, None
    # expression = 0
    m = re.search(r"([^\n,;:]+?)\s*=\s*0\b", t)
    if m:
        return m.group(1).strip(), None, None
    # last try: remove the method words and take the first math-looking piece
    t2 = t
    for _, pats in METHOD_KEYWORDS:
        for p in pats:
            t2 = re.sub(p + r"('?s)?( method| rule)?", " ", t2, flags=re.I)
    t2 = re.split(r"\b(?:on|between|in|with|from|starting|using|at|tol|tolerance|n\s*=|h\s*=)\b|,|\[", t2, flags=re.I)[0]
    m = re.search(r"[-+(\d]*\s*(?:\b(?:sin|cos|tan|exp|log|ln|sqrt)\b|\bx\b).*", t2)
    if m and m.group(0).strip():
        return m.group(0).strip(), None, None
    return None, None, None


def _clean_expr(expr):
    if not expr:
        return expr
    expr = expr.strip().rstrip(".").strip()
    expr = re.sub(r"^(the\s+)?(function|equation)\s+", "", expr, flags=re.I)
    expr = re.sub(r"\s*=\s*0$", "", expr)
    return expr


def parse_exercise(text, source="text", spoken=False):
    """Main entry: returns an Exercise (maybe incomplete) + notes about ambiguity."""
    raw = text
    # light clean-up of typical OCR characters
    text = text.replace("’", "'").replace("‘", "'").replace("—", "-").replace("–", "-").replace("−", "-")
    if spoken:
        text = spoken_to_math(text)
    ex = Exercise(source=source, raw_text=raw)

    ex.method = detect_method(text)
    if ex.method:
        ex.method_suggested_by = "parser"
    category = METHODS[ex.method]["category"] if ex.method else guess_category(text)

    # matrices / linear systems
    A = _parse_matrix(text)
    if A:
        ex.matrix = A
        rest = text[text.find("]]") + 2:] if "]]" in text else text
        m = re.search(r"b\s*=\s*\[([^\]]+)\]", text) or re.search(r"\[([^\[\]]+)\]", rest)
        if m:
            ex.vector = _parse_list(m.group(1))
        category = category or "linear"
    else:
        A, b = _parse_equations(text)
        if A and category in (None, "linear"):
            ex.matrix, ex.vector = A, b
            category = "linear"

    # data points
    xm = re.search(r"\bx\s*(?:points|values|data)?\s*=\s*\[([^\]]+)\]", text, re.I)
    ym = re.search(r"\by\s*(?:points|values|data)?\s*=\s*\[([^\]]+)\]", text, re.I)
    if xm and ym:
        ex.x_points, ex.y_points = _parse_list(xm.group(1)), _parse_list(ym.group(1))
        category = category or "interpolation"
    else:
        pts = re.findall(rf"\(\s*({NUM})\s*,\s*({NUM})\s*\)", text)
        if len(pts) >= 2 and category in (None, "interpolation"):
            ex.x_points = [float(p[0]) for p in pts]
            ex.y_points = [float(p[1]) for p in pts]
            category = "interpolation"

    # function
    if category not in ("linear", "interpolation"):
        expr, a, b = _extract_function(text, category)
        ex.expression = _clean_expr(expr)
        if a is not None:
            ex.a, ex.b = a, b
            category = category or "integration"

    # interval
    if ex.a is None:
        m = (re.search(rf"\[\s*({NUM})\s*,\s*({NUM})\s*\]", text) if not ex.matrix else None) \
            or re.search(rf"between\s+({NUM})\s+and\s+({NUM})", text, re.I) \
            or re.search(rf"from\s+({NUM})\s+to\s+({NUM})", text, re.I) \
            or re.search(rf"\ba\s*=\s*({NUM}).{{0,20}}?\bb\s*=\s*({NUM})", text, re.I) \
            or re.search(rf"interval\s+({NUM})\s*(?:,|to|and)\s*({NUM})", text, re.I)
        if m and category not in ("linear", "interpolation", "ode"):
            ex.a, ex.b = float(m.group(1)), float(m.group(2))

    # other parameters
    ex.tol = _find(rf"(?:tol(?:erance)?|epsilon|ε|error)\s*(?:=|of|is|:)?\s*({NUM})", text)
    ex.n = _first(_find(r"\bn\s*(?:=|is|equals|:)?\s*(\d+)\b", text, int),
        _find(r"(\d+)\s*(?:sub-?intervals|subintervals|intervals|strips|segments|panels)", text, int))
    ex.h = _find(rf"\b(?:h|step(?: size)?)\s*(?:=|of|is|:)?\s*({NUM})", text)
    ex.x0 = _first(_find(rf"\bx\s*_?0\s*(?:=|is|:)\s*({NUM})", text),
                   _find(rf"(?:initial guess|starting (?:at|from|value)|start at|guess)\s*(?:of|=|is|x0 =)?\s*({NUM})", text))
    ex.x1 = _find(rf"\bx_?1\s*(?:=|is|:)\s*({NUM})", text)
    ex.y0 = _first(_find(rf"y\s*\(\s*{NUM}\s*\)\s*=\s*({NUM})", text), _find(rf"\by_?0\s*(?:=|is|:)\s*({NUM})", text))
    if category == "ode":
        x0 = _find(rf"y\s*\(\s*({NUM})\s*\)\s*=", text)
        if x0 is not None:
            ex.x0 = x0
        m = re.findall(rf"y\s*\(\s*({NUM})\s*\)", text)
        if len(m) >= 2:
            ex.x_end = float(m[-1])
        ex.x_end = _first(ex.x_end, _find(rf"(?:x_?end|until x|up to x|to x)\s*=?\s*({NUM})", text))
    if category in ("interpolation", "differentiation"):
        ex.x_eval = _first(_find(rf"(?:f|P|y)\s*\(\s*({NUM})\s*\)", text),
                           _find(rf"(?:\bat|estimate|evaluate)\s*x?\s*=?\s*({NUM})", text))
    if ex.x1 is None and ex.method == "secant":
        m = re.search(rf"(?:guesses|points|starting values)\s*({NUM})\s*(?:and|,)\s*({NUM})", text, re.I)
        if m:
            ex.x0, ex.x1 = float(m.group(1)), float(m.group(2))
        elif ex.a is not None:
            ex.x0, ex.x1 = ex.a, ex.b
            ex.notes.append("Used the interval ends as the two secant starting points")

    # if still no method -> suggest one
    if not ex.method:
        if category in DEFAULT_METHOD and category not in ("roots", "integration"):
            ex.method = DEFAULT_METHOD[category]
            ex.method_suggested_by = "parser"
        else:
            m, reason = suggest_method(ex)
            if m:
                ex.method = m
                ex.method_suggested_by = "parser"
                ex.notes.append(f"Method suggested: {reason}")

    # ambiguity notes (important for voice input)
    if spoken:
        low = raw.lower()
        if re.search(r"x (two|2)\b", low) and "times" not in low and "squared" not in low:
            ex.notes.append("Heard 'x two': did you mean x^2 or 2*x? Please check the expression.")
        if " over " in low:
            ex.notes.append("'over' was read as division '/': check the brackets.")
        if re.search(r"\bex\b", low):
            ex.notes.append("'ex' was read as the variable x.")
    if ex.expression:
        try:
            parse_expression(ex.expression)
        except ExpressionError as e:
            ex.notes.append(f"Expression problem: {e}")
    return ex


# ------------------------------------------------------------------ AI JSON
def exercise_from_ai_json(data, source, raw_text=""):
    """The vision / audio model is asked to return JSON with our field names.
    We only COPY known fields; nothing from the AI is executed."""
    if isinstance(data, str):
        m = re.search(r"\{.*\}", data, re.S)
        if not m:
            raise ValueError("AI did not return JSON")
        data = json.loads(m.group(0))
    ex = Exercise(source=source, raw_text=raw_text or data.get("transcript") or data.get("text") or "")
    num_fields = ["a", "b", "x0", "x1", "y0", "tol", "h", "x_end", "x_eval"]
    for k in num_fields:
        v = data.get(k)
        if v is not None:
            try:
                setattr(ex, k, float(v))
            except (TypeError, ValueError):
                ex.notes.append(f"Ignored bad value for {k}: {v!r}")
    if data.get("n") is not None:
        try:
            ex.n = int(data["n"])
        except (TypeError, ValueError):
            ex.notes.append("Ignored bad n")
    if isinstance(data.get("expression"), str):
        ex.expression = data["expression"].strip()
    for k in ("matrix",):
        if isinstance(data.get(k), list):
            ex.matrix = [[float(v) for v in row] for row in data[k]]
    for k in ("vector", "x_points", "y_points"):
        if isinstance(data.get(k), list):
            setattr(ex, k, [float(v) for v in data[k]])
    method = data.get("method")
    if method in METHODS:
        ex.method = method
        ex.method_suggested_by = "ai"
    else:
        # fall back to our own keyword detection on the text the AI read
        m = detect_method(ex.raw_text or "")
        if m:
            ex.method, ex.method_suggested_by = m, "parser"
        else:
            m, reason = suggest_method(ex)
            if m:
                ex.method, ex.method_suggested_by = m, "parser"
                ex.notes.append(f"Method suggested: {reason}")
    for note in data.get("notes", []) or []:
        ex.notes.append(f"AI note: {note}")
    if ex.expression:
        try:
            parse_expression(ex.expression)
        except ExpressionError as e:
            ex.notes.append(f"Expression problem: {e}")
    return ex
