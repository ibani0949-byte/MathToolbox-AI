"""End-to-end test of the Streamlit GUI (typed exercise -> confirm -> solve)."""
from pathlib import Path

import pytest

st_testing = pytest.importorskip("streamlit.testing.v1")
APP = str(Path(__file__).resolve().parents[1] / "app.py")


def test_typed_bisection_through_gui():
    at = st_testing.AppTest.from_file(APP, default_timeout=60).run()
    at.text_area[0].set_value("Solve x^3 - x - 2 = 0 on [1, 2] using bisection with tol = 0.001").run()
    next(b for b in at.button if b.label == "Interpret text").click().run()
    next(b for b in at.button if "Approve" in b.label).click().run()
    assert not at.exception
    assert at.metric[0].value.startswith("1.5205")
    assert len(at.dataframe) == 1


def test_gui_shows_validation_error():
    at = st_testing.AppTest.from_file(APP, default_timeout=60).run()
    at.text_area[0].set_value("Simpson 1/3 for x^2 from 0 to 2 with n = 5").run()
    next(b for b in at.button if b.label == "Interpret text").click().run()
    next(b for b in at.button if "Approve" in b.label).click().run()
    assert any("even n" in e.value for e in at.error)
    assert len(at.metric) == 0       # nothing solved before the user fixes it
