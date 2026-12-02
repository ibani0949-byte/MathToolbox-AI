"""
Tests for text / image / voice interpretation: valid, ambiguous and unsupported inputs.
The AI services are replaced by MockProvider so tests run offline.
"""
from pathlib import Path

import pytest

from mathtoolbox import solve
from mathtoolbox.ai_input.math_parser import parse_exercise, spoken_to_math, exercise_from_ai_json, suggest_method
from mathtoolbox.ai_input.validation import validate
from mathtoolbox.ai_input.providers import MockProvider
from mathtoolbox.ai_input.image_input import image_to_exercise, check_image
from mathtoolbox.ai_input.voice_input import voice_to_exercise

SAMPLES = Path(__file__).resolve().parents[1] / "samples"


# ---------------------------------------------------------------- spoken math
@pytest.mark.parametrize("spoken,expected", [
    ("x cubed minus x minus two", "x^3 - x - 2"),
    ("x squared plus three x", "x^2 + 3 x"),
    ("zero point zero zero one", "0.001"),
    ("twenty five", "25"),
    ("x to the power of four", "x^4"),
    ("sine of x minus x over two", "sinx - x / 2"),
])
def test_spoken_to_math(spoken, expected):
    assert spoken_to_math(spoken).replace(" ", "") == expected.replace(" ", "")


# ---------------------------------------------------------------- text (valid)
CASES = [
    ("Solve x^3 - x - 2 = 0 on [1, 2] using bisection with tol = 0.001", "bisection", 1.5205078125),
    ("Newton method f(x) = exp(-x) - x, x0 = 0, tol = 1e-8", "newton", 0.5671432904),
    ("Integral of x^2 from 0 to 2 using Simpson 1/3 with n = 4", "simpson13", 8 / 3),
    ("∫₀² x² dx  Simpson's 1/3, n = 4", "simpson13", 8 / 3),
    ("Integral of x^2 from 0 to 2 using trapezoidal rule with n = 4", "trapezoidal", 2.75),
    ("Solve 2x + y - z = 8, -3x - y + 2z = -11, -2x + y + 2z = -3 by Gaussian elimination", "gauss", [2, 3, -1]),
    ("A = [[4,1],[1,3]] b = [1,2] gauss seidel", "gauss_seidel", [1 / 11, 7 / 11]),
    ("Lagrange interpolation through (1,1), (2,4), (3,9), estimate f(2.5)", "lagrange", 6.25),
    ("RK4: y' = x + y, y(0) = 1, h = 0.1, find y(1)", "rk4", 3.436559488),
    ("Find the root of cos(x) - x with secant x0 = 0 x1 = 1", "secant", 0.7390851332),
    ("central difference derivative of sin(x) at x = 1 with h = 0.01", "finite_diff", 0.5402933),
]


@pytest.mark.parametrize("text,method,answer", CASES)
def test_text_end_to_end(text, method, answer):
    ex = parse_exercise(text)
    assert ex.method == method
    rep = validate(ex)
    assert rep.ok, rep
    val = solve(ex).value
    if isinstance(answer, list):
        assert val == pytest.approx(answer, abs=1e-6)
    else:
        assert val == pytest.approx(answer, abs=1e-5)


# ---------------------------------------------------------------- voice (mock STT)
VOICE = [
    ("Use bisection for x cubed minus x minus two, between one and two, tolerance 0.001.", "bisection", 1.5205),
    ("Use Newton's method for x squared minus two, starting at one.", "newton", 2 ** 0.5),
    ("Simpson one third rule for x squared from zero to two with four subintervals.", "simpson13", 8 / 3),
]


@pytest.mark.parametrize("transcript,method,answer", VOICE)
def test_voice_end_to_end(transcript, method, answer):
    audio = (SAMPLES / "audio" / "voice_bisection.wav").read_bytes()
    ex = voice_to_exercise(audio, "audio/wav", MockProvider(transcript=transcript))
    assert ex.source == "voice" and ex.method == method
    assert validate(ex).ok
    assert solve(ex).value == pytest.approx(answer, abs=1e-3)


def test_voice_ambiguous_x_two():
    ex = parse_exercise("Use bisection for x two minus three between one and two", spoken=True)
    assert any("x^2 or 2*x" in n for n in ex.notes)     # user is warned and must confirm
    ex.expression = "x^2 - 3"                             # user corrects it
    assert validate(ex).ok
    assert solve(ex).value == pytest.approx(3 ** 0.5, abs=1e-5)


def test_voice_unsupported():
    ex = parse_exercise("What is the weather like in Jeddah today?", spoken=True)
    rep = validate(ex)
    assert not rep.ok
    assert "Unsupported" in rep.errors[0]


# ---------------------------------------------------------------- image (mock vision model)
def test_image_end_to_end_simpson():
    img = (SAMPLES / "images" / "printed_simpson.png").read_bytes()
    fake = {"text": "Evaluate ∫_0^2 x^2 dx using Simpson's 1/3 rule with n = 4",
            "method": "simpson13", "expression": "x^2", "a": 0, "b": 2, "n": 4}
    ex = image_to_exercise(img, "image/png", MockProvider(image_json=fake))
    assert ex.source == "image" and ex.method == "simpson13"
    assert solve(ex).value == pytest.approx(8 / 3)


def test_image_ai_missing_fields_filled_by_parser():
    img = (SAMPLES / "images" / "printed_bisection.png").read_bytes()
    fake = {"text": "Find a root of f(x) = x^3 - x - 2 on [1, 2] by bisection, tol = 0.001"}
    ex = image_to_exercise(img, "image/png", MockProvider(image_json=fake))
    assert (ex.method, ex.a, ex.b, ex.tol) == ("bisection", 1, 2, 0.001)


def test_image_correction_flow():
    """AI misreads x^2 as x2 (common OCR error) -> validation flags it -> user edits."""
    ex = exercise_from_ai_json({"method": "trapezoidal", "expression": "x2", "a": 0, "b": 2, "n": 4}, "image")
    assert not validate(ex).ok                    # 'x2' is an unknown symbol
    ex.expression = "x^2"
    assert validate(ex).ok
    assert solve(ex).value == pytest.approx(2.75)


def test_ai_json_is_data_not_code():
    ex = exercise_from_ai_json('{"method": "bisection", "expression": "__import__(\'os\')", "a": 1, "b": 2}', "image")
    assert not validate(ex).ok
    assert any("Expression error" in e for e in validate(ex).errors)


def test_ai_unknown_method_ignored():
    ex = exercise_from_ai_json({"method": "rm -rf", "expression": "x^2-2", "x0": 1}, "image")
    assert ex.method == "newton"         # falls back to our explainable suggestion


def test_external_ai_requires_consent():
    img = (SAMPLES / "images" / "printed_simpson.png").read_bytes()
    p = MockProvider(image_json={})
    p.external = True
    with pytest.raises(PermissionError):
        image_to_exercise(img, "image/png", p, consent=False)


def test_fake_image_rejected():
    with pytest.raises(ValueError):
        check_image(b"not an image at all", "image/png")


# ---------------------------------------------------------------- validation
def test_validation_sign_change():
    ex = parse_exercise("bisection x^2 + 1 on [-1, 1]")
    assert any("sign change" in e for e in validate(ex).errors)


def test_validation_simpson_odd():
    ex = parse_exercise("Simpson 1/3 for x^2 from 0 to 2 with n = 5")
    assert any("even" in e for e in validate(ex).errors)


def test_validation_missing_values():
    ex = parse_exercise("use bisection for x^3 - 2")
    rep = validate(ex)
    assert "a (left end)" in rep.missing and "b (right end)" in rep.missing


def test_validation_bad_matrix():
    ex = parse_exercise("A = [[1,2],[3,4]] b = [1,2,3] gauss")
    assert any("entries" in e for e in validate(ex).errors)


# ---------------------------------------------------------------- method suggestion
def test_suggestion_overridable_and_explained():
    ex = parse_exercise("Integrate x^2 from 0 to 2 with n = 3")
    assert ex.method == "simpson38"        # n multiple of 3 -> 3/8 rule suggested
    assert any("3/8" in n for n in ex.notes)
    ex.method = "trapezoidal"               # user overrides
    assert solve(ex).method == "Trapezoidal Rule"
    m, reason = suggest_method(ex)
    assert m and reason
