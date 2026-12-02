// Builds docs/report.docx  (node docs/build_report.js)
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, AlignmentType,
  HeadingLevel, WidthType, ShadingType, BorderStyle, LevelFormat, Header, Footer, PageNumber,
  TabStopType,
} = require("docx");

const R = (p) => path.join(__dirname, "..", p);
const FONT = "Calibri";
const W = 9026; // A4 width minus 1" margins (DXA)

const p = (text, opts = {}) => new Paragraph({
  spacing: { after: 100, line: 264 }, alignment: opts.align || AlignmentType.JUSTIFIED,
  children: (Array.isArray(text) ? text : [text]).map((t) => typeof t === "string" ? new TextRun(t) : t),
});
const b = (t) => new TextRun({ text: t, bold: true });
const code = (t) => new TextRun({ text: t, font: "Consolas", size: 20 });
const h1 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(t)] });
const h2 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(t)] });
const bullet = (parts) => new Paragraph({
  numbering: { reference: "bullets", level: 0 }, spacing: { after: 60 },
  children: (Array.isArray(parts) ? parts : [parts]).map((t) => typeof t === "string" ? new TextRun(t) : t),
});
const num = (parts) => new Paragraph({
  numbering: { reference: "steps", level: 0 }, spacing: { after: 60 },
  children: (Array.isArray(parts) ? parts : [parts]).map((t) => typeof t === "string" ? new TextRun(t) : t),
});
const img = (file, w, h) => new ImageRun({ type: "png", data: fs.readFileSync(R(file)), transformation: { width: w, height: h } });
const caption = (t) => new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 160 },
  children: [new TextRun({ text: t, italics: true, size: 18, color: "555555" })] });

const border = { style: BorderStyle.SINGLE, size: 4, color: "BFBFBF" };
const borders = { top: border, bottom: border, left: border, right: border };
function table(head, rows, widths) {
  const total = widths.reduce((a, c) => a + c, 0);
  const cell = (t, i, isHead) => new TableCell({
    borders, width: { size: widths[i], type: WidthType.DXA },
    shading: isHead ? { fill: "1F3864", type: ShadingType.CLEAR, color: "auto" } : undefined,
    margins: { top: 50, bottom: 50, left: 90, right: 90 },
    children: [new Paragraph({ children: [new TextRun({ text: String(t), bold: isHead, color: isHead ? "FFFFFF" : undefined, size: 18 })] })],
  });
  return new Table({
    width: { size: total, type: WidthType.DXA }, columnWidths: widths,
    rows: [new TableRow({ tableHeader: true, children: head.map((t, i) => cell(t, i, true)) }),
      ...rows.map((r) => new TableRow({ children: r.map((t, i) => cell(t, i, false)) }))],
  });
}
const gap = () => new Paragraph({ spacing: { after: 80 }, children: [] });

// ---------------- data from experiments
const csv = (f) => fs.readFileSync(R(f), "utf8").trim().split("\n").slice(1).map((l) => l.split(","));
const e1 = csv("experiments/results/e1_roots.csv");
const e5 = csv("experiments/results/e5_gauss.csv");
const sci = (v) => Number(v).toExponential(1);

// ---------------- title block (college letterhead style)
const titleBlock = [
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 0 },
    children: [new TextRun({ text: "Jeddah International College", bold: true, size: 30, color: "1F3864" })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 120 },
    border: { bottom: { style: BorderStyle.SINGLE, size: 12, color: "1F3864", space: 4 } },
    children: [new TextRun({ text: "CS 301 – Applied Math for Computing  |  Course Project Report", size: 22, color: "444444" })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 120, after: 60 },
    children: [new TextRun({ text: "MathToolbox-AI: A Python Toolkit for Numerical Methods with Image and Voice Exercise Input", bold: true, size: 32 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 40 },
    children: [new TextRun({ text: "Student: ", bold: true }), new TextRun("Abdullah Salman"),
      new TextRun({ text: "      Student ID: ", bold: true }), new TextRun("231100208")] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 200 },
    children: [new TextRun({ text: "Repository: ", bold: true }), new TextRun("github.com/ibani0949-byte/MathToolbox-AI"),
      new TextRun({ text: "      Date: ", bold: true }), new TextRun("December 2026")] }),
];

const body = [
  h1("1. Problem and Goals"),
  p("In CS301 we learned many numerical methods, but solving exercises by hand takes a long time and it is easy to make arithmetic mistakes. The goal of this project is a reusable Python toolkit that implements the main course methods and shows every step (iteration tables, plots and error estimates), so it can be used to check homework and to understand how each method behaves."),
  p("The second goal is easier input. The user can type the exercise, upload a photo of it, or say it out loud. An AI model is used only to recognize the exercise. It never solves it. The recognized exercise is shown in an editable form, the user must approve it, and then our own algorithms compute the answer."),
  p([b("Main goals: "), "(1) implement and test the course methods; (2) support text, image and voice input; (3) convert recognized content into structured, editable inputs; (4) validate and solve with our code and explain the result; (5) provide tests, experiments, documentation and a demo."]),

  h1("2. Numerical Algorithms"),
  p("All methods are written from scratch in plain Python in the package mathtoolbox/ (no numpy.linalg or scipy solvers). Each function returns a Result object containing the answer, an iteration/calculation table, explanation steps, warnings and an error estimate. SciPy and NumPy are used only in the tests and in an optional 'verify' panel to check our answers independently."),
  table(["Topic", "Methods implemented", "Main formula / idea"], [
    ["Nonlinear equations", "Bisection, False position, Newton–Raphson, Secant, Fixed-point", "c=(a+b)/2;  xₙ₊₁ = xₙ − f(xₙ)/f′(xₙ)"],
    ["Linear systems", "Gaussian elimination with partial pivoting, LU (Doolittle), Jacobi, Gauss–Seidel, matrix ops, determinant", "Forward elimination + back substitution; A = LU"],
    ["Interpolation", "Lagrange, Newton divided differences", "P(x) = Σ yᵢ Lᵢ(x)"],
    ["Integration", "Trapezoidal, Simpson 1/3, Simpson 3/8, Romberg", "h/3 [f₀ + 4f₁ + 2f₂ + … + fₙ]"],
    ["Differentiation", "Forward, backward, central differences; 2nd derivative", "(f(x+h) − f(x−h)) / 2h"],
    ["ODEs", "Euler, Heun, Runge–Kutta 4", "yₙ₊₁ = yₙ + h/6 (k₁+2k₂+2k₃+k₄)"],
    ["Error analysis", "Abs./relative error, significant digits, observed order, bisection bound", "p ≈ ln(eₙ₊₁/eₙ) / ln(eₙ/eₙ₋₁)"],
  ], [1700, 3900, 3426]),
  gap(),
  p([b("Expressions are parsed safely. "), "A function such as \"x^3 - x - 2\" is never passed to eval(). The text is normalized (^ → **, 2x → 2*x, ² → ^2), parsed with Python's ast module, checked against a white-list (numbers, + − × ÷ ^, the variables x and y, sin/cos/exp/log/sqrt…, pi and e), and evaluated by our own small tree-walker. Anything else (for example __import__, attributes, strings, lambdas) raises an error. For Newton's method the derivative is obtained with SymPy from the already-checked expression, or with a central difference if a Python function is given."]),
  p([b("Edge cases handled: "), "no sign change in bisection, zero derivative in Newton, equal values in secant, singular matrices and zero pivots (pivoting fixes them where possible), non-diagonally-dominant matrices for Jacobi/Gauss–Seidel (warning), odd n for Simpson 1/3, n not a multiple of 3 for Simpson 3/8, duplicate x values in interpolation, extrapolation (warning), and divergence of fixed-point iteration."]),

  h1("3. AI Pipeline and Tools"),
  p("The application (app.py, Streamlit) follows the workflow required in the project description:"),
  num([b("Acquire: "), "text box, image upload / camera (JPG/PNG), or audio recorder / upload. The source image, audio player or transcript is shown."]),
  num([b("Recognize: "), "images are sent to a vision model (Google Gemini 2.5 Flash by default, GPT-4o-mini as an option) with a prompt that asks for JSON only (method, expression, a, b, x0, tol, n, matrix …) and tells the model not to solve. Audio is transcribed by Gemini or Whisper. Our own rule-based parser (math_parser.py) then turns spoken math (\"x cubed minus x minus two\", \"zero point zero zero one\") into an expression and extracts the parameters with regular expressions. The parser also fills in any fields the vision model missed."]),
  num([b("Confirm: "), "every field is shown in an editable form. The detected method can be overridden, and an explainable suggestion is displayed (for example \"n = 4 is even, so Simpson's 1/3 rule\"). Nothing is computed until the user presses Approve."]),
  num([b("Validate: "), "validation.py checks the syntax with the safe parser and the method requirements (sign change, even n, square matrix, distinct x points, h > 0 …) and lists missing values."]),
  num([b("Solve and Explain: "), "the student-written algorithm runs, and the app shows the answer, steps, table, plots (function and root, convergence on a log scale, integration nodes, ODE curve), warnings, a SciPy cross-check, and a Markdown export of the steps."]),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 80 }, children: [img("docs/screenshots/gui_solution.png", 470, 302)] }),
  caption("Figure 1. Confirmation step (editable fields, overridable method, explained suggestion) followed by the solution."),
  p([b("Tools: "), "Python 3.9+, NumPy, SymPy, Matplotlib, Pandas, Streamlit, pytest, google-genai, openai; optional offline mode with Tesseract OCR and faster-whisper. API keys are read from a .env file (not committed) or environment variables. The provider can be changed in the sidebar or with AI_PROVIDER."]),
  p([b("Supported recognition scope: "), "single-variable expressions in x (and y for ODEs) with the operators and functions above; integrals written with ∫ and limits; matrices as [[…]] or as equations in x, y, z, w; data points as (x, y) pairs. Spoken phrases include plus, minus, times, over, squared, cubed, to the power of, square root of, sine of, and number words. Other requests (for example \"what is the weather today\") produce the message \"Unsupported or unrecognized exercise\"."]),

  h1("4. Experiments and Results"),
  p("All experiments are reproducible with python experiments/run_experiments.py, and the CSV files and plots are saved in experiments/results/. The automated test suite (90 pytest tests) compares every method with exact answers or with SciPy/NumPy and covers the safe parser, the parser for valid, ambiguous and unsupported inputs, the image and voice pipelines (using a mock AI), the consent rule, and the GUI end to end."),
  h2("E1 – Root finding on f(x) = x³ − x − 2, tolerance 10⁻¹²"),
  table(["Method", "Iterations", "Root", "|error|", "Observed order"],
    e1.map((r) => [r[0], r[1], Number(r[2]).toFixed(10), sci(r[3]), r[0] === "Bisection" ? "linear (error halves)" : r[4]]),
    [2300, 1300, 2026, 1500, 1900]),
  gap(),
  p("Newton reaches machine precision in 4 iterations and its observed order is 2.0, as the theory predicts. The secant method gives 1.61, which is close to the golden ratio 1.618. False position converges linearly (23 iterations). Bisection needs 40 iterations, which matches the bound ⌈log₂((b−a)/tol)⌉ = 40, but it is the only method that is guaranteed to converge."),
  new Paragraph({ alignment: AlignmentType.CENTER, children: [img("experiments/results/e1_roots_convergence.png", 400, 248)] }),
  caption("Figure 2. Error per iteration for the four root-finding methods (log scale)."),
  h2("E2/E3 – Integration and ODE accuracy vs step size"),
  new Paragraph({ alignment: AlignmentType.CENTER, children: [
    img("experiments/results/e2_integration_error.png", 290, 184), new TextRun(" "),
    img("experiments/results/e3_ode_error.png", 290, 184)] }),
  caption("Figure 3. Left: ∫₀¹ e⁻ˣ dx. Right: y′ = x + y, y(0) = 1, error at x = 1 (log–log)."),
  p("The slopes of the log–log lines give the observed order: trapezoidal 2.00 and Simpson 3.99 (theory: 2 and 4); Euler 0.94, Heun 1.95 and RK4 3.94 (theory: 1, 2 and 4). With h = 0.1, RK4 has an error of 4.2×10⁻⁶ while Euler has 0.25, so RK4 is about 60 000 times more accurate for about 4 times the work per step."),
  h2("E4/E5 – Linear systems: iterations and runtime"),
  p([`For a diagonally dominant 4×4 system with tolerance 10⁻¹⁰, Jacobi needed 29 iterations and Gauss–Seidel needed 12, because Gauss–Seidel uses the new values immediately. Gaussian elimination on random systems took ${(Number(e5[0][1]) * 1000).toFixed(2)} ms for n = 10 and ${(Number(e5[e5.length - 1][1]) * 1000).toFixed(0)} ms for n = 120. Doubling n from 40 to 80 multiplied the time by about ${(Number(e5[3][1]) / Number(e5[2][1])).toFixed(1)}, which is close to the 8 expected for O(n³) cost. The maximum residual |b − Ax| was 1.1×10⁻¹⁵ in every case.`]),
  h2("E6 – Recognition and correction"),
  p("For a baseline, the six sample images were read with offline Tesseract OCR, and the six voice samples (as speech-to-text transcripts) were passed through our parser:"),
  table(["Input", "Method found", "Solved without edits", "What happened"], [
    ["printed_rk4.png", "Yes", "Yes (correct)", "Read correctly; curly apostrophe in y’ fixed by clean-up"],
    ["printed_gauss.png", "Yes", "No (wrong)", "OCR read y+2z as yt2z; passed checks, so the user must review"],
    ["printed_bisection.png", "Yes", "No", "x³ read as x? → syntax error shown, user corrects"],
    ["printed_simpson.png", "Yes", "No", "∫ symbol lost → missing f, a, b requested"],
    ["handwritten (2 images)", "Yes", "No", "x² read as x2, 4 as ¥, 1 as 7 → errors/missing values"],
    ["voice: bisection, Newton, Simpson", "Yes", "Yes (correct)", "Spoken math converted correctly"],
    ["voice: \"x two minus three\"", "Yes", "No", "Ambiguity warning: x^2 or 2*x? User decides"],
    ["STT error \"ex cubed\"", "Yes", "Yes (correct)", "'ex' mapped to x, with a note"],
    ["voice: weather question", "—", "No", "Rejected as unsupported (correct behavior)"],
  ], [2500, 1300, 1700, 3526]),
  gap(),
  p("Ordinary OCR finds the method in every case, but it struggles with mathematical notation (superscripts, ∫, handwriting), which is exactly why the project uses a vision model and why the confirmation step is required. The printed_gauss case is the most important result: the OCR error produced a valid but wrong system that no automatic check can detect, so only the user's review catches it. The vision-model results are measured with experiments/eval_ai_provider.py (table E7) using the same sample files."),

  h1("5. Limitations, Privacy and Safety"),
  bullet([b("Limitations: "), "one-variable functions only (two for ODEs); no systems of nonlinear equations; at most 4 unknowns when a system is written as equations (any size works with matrix notation); the rule-based spoken-math parser covers common phrases but not every way of speaking; handwriting quality depends on the AI provider; the free Gemini tier has rate limits; Newton's method can still diverge from a bad x0 (a warning is shown)."]),
  bullet([b("Privacy: "), "images and recordings are sent to an external AI service only after the user ticks a permission checkbox, and the code itself refuses to call an external provider without consent (this is tested). Nothing is stored by the app. The offline mode (Tesseract and Whisper) keeps all data on the computer."]),
  bullet([b("Safety: "), "uploads are treated as untrusted (size limit, real file-type check with magic bytes). AI responses are treated as data: only known JSON fields are copied, unknown methods are ignored, and expressions go through the white-list parser. No eval(), exec() or AI-generated code is ever executed. API keys are kept in .env, which is git-ignored."]),

  h1("6. Conclusion"),
  p("MathToolbox-AI implements 19 numerical methods across all of the CS301 topics. The experiments confirm the theoretical convergence orders, and every result is checked against independent references. Text, image and voice input all reach the same safe and editable confirmation step, so the AI helps with input while the mathematics is done by our own algorithms. Future work: systems of nonlinear equations, better handwriting recognition, and more Arabic speech phrases."),
];

const doc = new Document({
  creator: "Abdullah Salman", title: "MathToolbox-AI Report",
  styles: {
    default: { document: { run: { font: FONT, size: 22 } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 28, bold: true, color: "1F3864" }, paragraph: { spacing: { before: 220, after: 100 }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 23, bold: true, color: "2E5597" }, paragraph: { spacing: { before: 140, after: 80 }, keepNext: true, outlineLevel: 1 } },
    ],
  },
  numbering: { config: [
    { reference: "bullets", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 540, hanging: 270 } } } }] },
    { reference: "steps", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 540, hanging: 300 } } } }] },
  ] },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1300, bottom: 1200, left: 1440, right: 1440 } } },
    headers: { default: new Header({ children: [new Paragraph({ tabStops: [{ type: TabStopType.RIGHT, position: W }],
      children: [new TextRun({ text: "Jeddah International College — CS 301", size: 16, color: "888888" }),
        new TextRun({ text: "\tAbdullah Salman (231100208)", size: 16, color: "888888" })] })] }) },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER,
      children: [new TextRun({ children: ["Page ", PageNumber.CURRENT, " of ", PageNumber.TOTAL_PAGES], size: 16, color: "888888" })] })] }) },
    children: [...titleBlock, ...body],
  }],
});

Packer.toBuffer(doc).then((buf) => { fs.writeFileSync(R("docs/report.docx"), buf); console.log("ok"); });
