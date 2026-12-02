"""
MathToolbox-AI  -  Streamlit interface
Run:  streamlit run app.py

Workflow: Acquire -> Recognize -> Confirm (edit) -> Validate -> Solve -> Explain

Student : Abdullah Salman (231100208)
Course  : CS301 Applied Math for Computing - Jeddah International College
"""
import re

import streamlit as st

from mathtoolbox import METHODS, Exercise, solve
from mathtoolbox.ai_input.math_parser import parse_exercise, suggest_method
from mathtoolbox.ai_input.validation import validate, FIELD_LABELS
from mathtoolbox.ai_input import providers, config
from mathtoolbox.ai_input.image_input import image_to_exercise
from mathtoolbox.ai_input.voice_input import transcribe
from mathtoolbox.plotting import plot_result

st.set_page_config(page_title="MathToolbox-AI", page_icon="🧮", layout="wide")

# ------------------------------------------------------------------ sidebar
with st.sidebar:
    st.title("🧮 MathToolbox-AI")
    st.caption("CS301 Applied Math for Computing\n\nAbdullah Salman — 231100208\n\nJeddah International College")
    st.divider()
    st.subheader("AI service (image / voice)")
    provider_name = st.selectbox("Provider", ["gemini", "openai", "local"],
                                 index=["gemini", "openai", "local"].index(config.PROVIDER)
                                 if config.PROVIDER in ("gemini", "openai", "local") else 0)
    key_var = {"gemini": "GEMINI_API_KEY", "openai": "OPENAI_API_KEY"}.get(provider_name)
    if key_var:
        if config.get(key_var):
            st.success(f"{key_var} found")
        else:
            st.warning(f"{key_var} not set. Image/voice won't work; typed input still works.")
    st.markdown("**Privacy**")
    consent = st.checkbox(
        "I allow sending my image / recording to the external AI service for recognition only",
        value=False, disabled=(provider_name == "local"),
        help="Images and recordings are sent only after you tick this box. Nothing is stored by this app.")
    if provider_name == "local":
        consent = True
    st.divider()
    st.caption("The AI only READS the exercise. All answers are computed by our own numerical code. "
               "AI output is never executed (no eval).")

st.title("MathToolbox-AI — numerical methods with text, image and voice input")

if "ex" not in st.session_state:
    st.session_state.ex = None
    st.session_state.result = None


def set_exercise(ex):
    st.session_state.ex = ex
    st.session_state.result = None
    st.session_state.confirmed = False


# ------------------------------------------------------------------ 1. ACQUIRE + 2. RECOGNIZE
st.header("1. Enter the exercise")
tab_text, tab_img, tab_voice = st.tabs(["⌨️ Text", "🖼️ Image", "🎤 Voice"])

with tab_text:
    examples = {
        "—": "",
        "Bisection": "Solve x^3 - x - 2 = 0 on [1, 2] using bisection with tol = 0.001",
        "Newton": "Newton method f(x) = exp(-x) - x, x0 = 0, tol = 1e-6",
        "Simpson 1/3": "Integral of x^2 from 0 to 2 using Simpson 1/3 with n = 4",
        "Gaussian elimination": "Solve 2x + y - z = 8, -3x - y + 2z = -11, -2x + y + 2z = -3 by Gaussian elimination",
        "Lagrange": "Lagrange interpolation through (1,1), (2,4), (3,9), estimate f(2.5)",
        "RK4": "RK4: y' = x + y, y(0) = 1, h = 0.1, find y(1)",
    }
    pick = st.selectbox("Example (optional)", list(examples))
    text = st.text_area("Type the exercise", value=examples[pick], height=90,
                        placeholder="e.g. Use bisection for x^3 - x - 2 between 1 and 2, tolerance 0.001")
    if st.button("Interpret text", type="primary"):
        if text.strip():
            set_exercise(parse_exercise(text, source="text"))
        else:
            st.error("Please type an exercise")

with tab_img:
    up = st.file_uploader("Upload a JPG/PNG image", type=["png", "jpg", "jpeg"])
    cam = st.camera_input("…or take a photo")
    img = up or cam
    if img is not None:
        st.image(img, caption="Source image", width=420)
        if st.button("Recognize image", type="primary", disabled=not consent):
            try:
                with st.spinner("Reading the image…"):
                    ex = image_to_exercise(img.getvalue(), img.type, providers.get_provider(provider_name), consent)
                set_exercise(ex)
            except Exception as e:
                st.error(f"Image recognition failed: {e}. You can type the exercise instead.")
        if not consent:
            st.info("Tick the privacy box in the sidebar to allow sending the image.")

with tab_voice:
    rec = st.audio_input("Record the exercise") if hasattr(st, "audio_input") else None
    upa = st.file_uploader("…or upload audio", type=["wav", "mp3", "m4a", "ogg", "webm"])
    audio = rec or upa
    if audio is not None:
        st.audio(audio)
        if st.button("Transcribe", type="primary", disabled=not consent):
            try:
                with st.spinner("Transcribing…"):
                    mime = audio.type or "audio/wav"
                    st.session_state.transcript = transcribe(audio.getvalue(), mime,
                                                             providers.get_provider(provider_name), consent)
            except Exception as e:
                st.error(f"Transcription failed: {e}. You can type the exercise instead.")
        if not consent:
            st.info("Tick the privacy box in the sidebar to allow sending the recording.")
    if st.session_state.get("transcript") is not None:
        tr = st.text_area("Transcript (you can fix it)", st.session_state.transcript)
        if st.button("Interpret transcript"):
            set_exercise(parse_exercise(tr, source="voice", spoken=True))

ex = st.session_state.ex
if ex is None:
    st.stop()

# ------------------------------------------------------------------ 3. CONFIRM (editable)
st.header("2. Check and edit the interpretation")
if ex.raw_text:
    st.markdown(f"**Source ({ex.source}):** `{ex.raw_text.strip()}`")
for n in ex.notes:
    st.warning(n)
if not ex.method:
    st.error("Unsupported or unrecognized exercise: choose a method below or rephrase it.")

keys = list(METHODS)
labels = [f"{METHODS[k]['name']}  ({METHODS[k]['category']})" for k in keys]
sugg, reason = suggest_method(ex)
if ex.method:
    by = {"ai": "AI", "parser": "keyword parser", "user": "you"}.get(ex.method_suggested_by, "")
    st.caption(f"Method detected by {by}. You can override it.")
if sugg:
    st.caption(f"💡 Suggestion: **{METHODS[sugg]['name']}** — {reason}")


def fmt(v):
    if v is None:
        return ""
    if isinstance(v, list):
        return str(v)
    return f"{v:g}" if isinstance(v, float) else str(v)


def parse_num(s, cast=float):
    s = s.strip()
    if not s:
        return None
    if not re.fullmatch(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", s):
        raise ValueError(f"'{s}' is not a number")
    return cast(float(s)) if cast is int else cast(s)


def parse_vec(s):
    s = s.strip()
    if not s:
        return None
    return [float(v) for v in re.findall(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", s)]


def parse_mat(s):
    s = s.strip()
    if not s:
        return None
    rows = re.findall(r"\[([^\[\]]+)\]", s) or [r for r in re.split(r"[;\n]", s) if r.strip()]
    return [parse_vec(r) for r in rows]


with st.form("confirm"):
    idx = keys.index(ex.method) if ex.method in keys else 0
    method = keys[st.selectbox("Numerical method", range(len(keys)), index=idx, format_func=lambda i: labels[i])]
    params = METHODS[method]["params"]
    vals = {}
    cols = st.columns(3)
    i = 0
    for p in ["expression", "a", "b", "x0", "x1", "y0", "tol", "n", "h", "x_end", "x_eval",
              "matrix", "vector", "x_points", "y_points"]:
        if p not in params:
            continue
        label = FIELD_LABELS[p] + (" (y' = f(x, y))" if p == "expression" and METHODS[method]["category"] == "ode" else "")
        if p == "expression":
            vals[p] = st.text_input(label, ex.expression or "")
        elif p == "matrix":
            vals[p] = st.text_area(label + "  e.g. [[2,1],[1,3]]", fmt(ex.matrix))
        else:
            with cols[i % 3]:
                vals[p] = st.text_input(label, fmt(getattr(ex, p)))
            i += 1
    approved = st.form_submit_button("✅ Approve and solve", type="primary")

if approved:
    try:
        new = Exercise(method=method, source=ex.source, raw_text=ex.raw_text, method_suggested_by="user")
        for p, v in vals.items():
            if p == "expression":
                new.expression = v.strip() or None
            elif p == "matrix":
                new.matrix = parse_mat(v)
            elif p in ("vector", "x_points", "y_points"):
                setattr(new, p, parse_vec(v))
            elif p == "n":
                new.n = parse_num(v, int)
            else:
                setattr(new, p, parse_num(v))
        st.session_state.ex = new
        ex = new
        # ------------------------------------------------------------ 4. VALIDATE
        rep = validate(new)
        for w in rep.warnings:
            st.warning(w)
        if rep.missing:
            st.error("Please enter the missing values: " + ", ".join(rep.missing))
        for e in rep.errors:
            st.error(e)
        if rep.ok:
            # -------------------------------------------------------- 5. SOLVE
            st.session_state.result = solve(new)
    except Exception as e:
        st.error(f"Error: {e}")
        st.session_state.result = None

res = st.session_state.result
if res is None:
    st.stop()

# ------------------------------------------------------------------ 6. EXPLAIN
st.header("3. Solution")
c1, c2, c3 = st.columns(3)
val = res.value
c1.metric("Answer", ", ".join(f"{v:.6f}" for v in val) if isinstance(val, list) else f"{val:.8f}")
c2.metric("Method", res.method)
if res.error_estimate is not None:
    c3.metric("Error estimate", f"{res.error_estimate:.2e}")
elif res.iterations:
    c3.metric("Steps", res.iterations)
for w in res.warnings:
    st.warning(w)

st.subheader("Steps")
st.code("\n".join(res.steps) or "-", language=None)
if res.table:
    st.subheader("Calculation table")
    st.dataframe(res.table_df(), width="stretch")
figs = plot_result(ex, res)
if figs:
    st.subheader("Plots")
    pc = st.columns(len(figs))
    for c, f in zip(pc, figs):
        c.pyplot(f)

# independent check with scipy (verification only)
with st.expander("Verify with SciPy (independent check)"):
    try:
        from verify import scipy_check
        ref = scipy_check(ex)
        if ref is None:
            st.write("No SciPy reference for this method.")
        else:
            st.write(f"SciPy reference: {ref}")
    except Exception as e:
        st.write(f"Verification not available: {e}")

# export (extra feature)
def md_table(rows):
    if not rows:
        return "-"
    cols = list(rows[0])
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in rows:
        out.append("| " + " | ".join(f"{r.get(c):.6g}" if isinstance(r.get(c), float) else str(r.get(c, "")) for c in cols) + " |")
    return "\n".join(out)


md = [f"# {res.method}", f"Exercise ({ex.source}): {ex.raw_text}", "", "## Steps", *res.steps, "",
      "## Table", md_table(res.table), "", f"**Answer:** {res.value}"]
st.download_button("⬇️ Export solution steps (Markdown)", "\n".join(md), file_name="solution.md")
