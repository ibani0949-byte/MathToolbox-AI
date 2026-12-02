// Builds docs/presentation.pptx   (node docs/build_slides.js)
const path = require("path");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require(process.env.PPTX_SKILL + "/scripts/apply_theme.js");

const R = (p) => path.join(__dirname, "..", p);
const THEME = {
  name: "MathToolbox", headFontFace: "Cambria", bodyFontFace: "Calibri",
  colors: { dk1: "1B2A4A", lt1: "FFFFFF", dk2: "3A4A66", lt2: "EEF2F7",
    accent1: "1B2A4A", accent2: "F2A541", accent3: "3A7CA5", accent4: "2E8B57", accent5: "C0392B", accent6: "7F8C8D",
    hlink: "3A7CA5", folHlink: "7F8C8D" },
};
const HEX = THEME.colors;

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5
pres.author = "Abdullah Salman (231100208)";
pres.title = "MathToolbox-AI";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;

pres.defineSlideMaster({
  title: "DARK", background: { color: HEX.dk1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.2, w: 11.7, h: 1.4, fontSize: 44, bold: true, color: C.background1, fontFace: "Cambria", valign: "bottom", align: "left" }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 3.75, w: 11.7, h: 2.2, fontSize: 20, color: C.background2, valign: "top" }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT", background: { color: HEX.lt1 },
  margin: [0.5, 0.6, 0.6, 0.6],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.9, fontSize: 34, bold: true, color: C.text1, fontFace: "Cambria", valign: "middle", align: "left" }, text: "" } },
    { text: { text: "Abdullah Salman · 231100208 · CS301 Jeddah International College", options: { x: 0.6, y: 7.0, w: 8, h: 0.3, fontSize: 10, color: C.accent6 } } },
  ],
  slideNumber: { x: 12.2, y: 7.0, w: 0.6, h: 0.3, fontSize: 10, color: HEX.accent6 },
});

const content = (title, section) => {
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: section });
  s.addText(title, { placeholder: "title" });
  return s;
};
const card = (s, x, y, w, h, fill = C.background2) =>
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: fill }, line: { color: fill }, rectRadius: 0.12 });
const circleNum = (s, x, y, n, fill = C.accent2) => {
  s.addShape(pres.shapes.OVAL, { x, y, w: 0.55, h: 0.55, fill: { color: fill }, line: { color: fill } });
  s.addText(String(n), { x, y, w: 0.55, h: 0.55, align: "center", valign: "middle", fontSize: 18, bold: true, color: C.text1, isTextBox: true, margin: 0 });
};
const txt = (s, t, o) => s.addText(t, { isTextBox: true, valign: "top", fontSize: 15, color: C.text1, ...o });

// ---------------------------------------------------------------- 1 title
pres.addSection({ title: "Intro" });
let s = pres.addSlide({ masterName: "DARK", sectionTitle: "Intro" });
s.addText("MathToolbox-AI", { placeholder: "title" });
s.addText([
  { text: "CS301 numerical methods with text, image and voice input", options: { breakLine: true } },
  { text: " ", options: { breakLine: true, fontSize: 10 } },
  { text: "Abdullah Salman  ·  ID 231100208", options: { bold: true, color: C.accent2, breakLine: true } },
  { text: "CS 301 Applied Math for Computing  ·  Jeddah International College" },
], { placeholder: "body" });
s.addNotes("Hello, my project is MathToolbox-AI. It solves CS301 numerical-methods exercises with my own Python code, and you can enter the exercise by typing it, taking a photo, or speaking.");

// ---------------------------------------------------------------- 2 problem + workflow
s = content("The AI reads the exercise; my code solves it", "Intro");
txt(s, [
  { text: "Problem", options: { bold: true, fontSize: 18, breakLine: true } },
  { text: "Hand calculation is slow and error-prone, and typing math is annoying.", options: { breakLine: true } },
  { text: " ", options: { breakLine: true, fontSize: 8 } },
  { text: "Rule", options: { bold: true, fontSize: 18, breakLine: true } },
  { text: "AI is used only for input. Every answer comes from the student-written algorithms.", options: {} },
], { x: 0.6, y: 1.6, w: 4.2, h: 4.5, fontSize: 17 });
const steps = ["Acquire", "Recognize", "Confirm", "Validate", "Solve", "Explain"];
const desc = ["text · image · voice", "vision / speech AI + my parser", "user edits & approves", "sign change, even n, …", "my numerical code", "table · plot · error"];
steps.forEach((t, i) => {
  const x = 5.2 + (i % 3) * 2.55, y = 1.6 + Math.floor(i / 3) * 2.45;
  card(s, x, y, 2.3, 2.0, i === 2 ? C.accent2 : C.background2);
  circleNum(s, x + 0.2, y + 0.2, i + 1, i === 2 ? C.background1 : C.accent2);
  txt(s, [{ text: t, options: { bold: true, fontSize: 18, breakLine: true } }, { text: desc[i], options: { fontSize: 14 } }],
    { x: x + 0.2, y: y + 0.9, w: 1.95, h: 1.0, margin: 0 });
});
s.addNotes("Workflow: acquire the input, recognize it, show it to the user to confirm, validate it, solve it with my own code, then explain it with a table, plots and the error. Step 3 matters most: nothing is calculated until the user approves.");

// ---------------------------------------------------------------- 3 methods
pres.addSection({ title: "Numerical methods" });
s = content("19 methods implemented from scratch", "Numerical methods");
const topics = [
  ["Roots", "Bisection · False position · Newton · Secant · Fixed-point"],
  ["Linear systems", "Gauss (pivoting) · LU · Jacobi · Gauss-Seidel · det, ×, transpose"],
  ["Interpolation", "Lagrange · Newton divided differences"],
  ["Integration", "Trapezoidal · Simpson 1/3 · Simpson 3/8 · Romberg"],
  ["Differentiation", "Forward · Backward · Central · 2nd derivative"],
  ["ODEs + errors", "Euler · Heun · RK4 · convergence order, rel. error"],
];
topics.forEach(([t, d], i) => {
  const x = 0.6 + (i % 3) * 4.1, y = 1.55 + Math.floor(i / 3) * 2.45;
  card(s, x, y, 3.85, 2.15);
  txt(s, [{ text: t, options: { bold: true, fontSize: 20, color: C.accent3, breakLine: true } }, { text: d, options: { fontSize: 18 } }],
    { x: x + 0.25, y: y + 0.25, w: 3.4, h: 1.7, margin: 0 });
});
s.addNotes("All methods are plain Python in the mathtoolbox package. NumPy and SciPy are only used in the tests to check my answers. Each method returns the answer, an iteration table, explanation steps and an error estimate.");

// ---------------------------------------------------------------- 4 safety
s = content("Safe by design: no eval(), ever", "Numerical methods");
txt(s, [
  { text: "\"x^3 - 2x\" → normalize → ast.parse → white-list check → my tree evaluator", options: { bold: true, breakLine: true } },
  { text: " ", options: { breakLine: true, fontSize: 8 } },
  { text: "Allowed: numbers, + − × ÷ ^, x / y, sin cos exp log sqrt …, pi, e", options: { bullet: true, breakLine: true } },
  { text: "Rejected: __import__, attributes, strings, lambdas, unknown names", options: { bullet: true, breakLine: true } },
  { text: "AI replies are data: only known JSON fields are copied, then validated", options: { bullet: true, breakLine: true } },
  { text: "Uploads checked: 10 MB limit, real PNG/JPG signature, audio types", options: { bullet: true, breakLine: true } },
  { text: "Images and audio are sent to the AI only after the user ticks the consent box", options: { bullet: true } },
], { x: 0.6, y: 1.6, w: 7.6, h: 4.8, paraSpaceAfter: 8 });
card(s, 8.8, 1.7, 3.9, 4.4, C.text1);
s.addText([{ text: "90", options: { fontSize: 72, bold: true, color: C.accent2, breakLine: true } },
  { text: "automated tests pass", options: { fontSize: 18, color: C.background1, breakLine: true } },
  { text: " ", options: { breakLine: true, fontSize: 10 } },
  { text: "numerical · safety · image/voice · GUI", options: { fontSize: 14, color: C.background2 } }],
  { x: 9.0, y: 2.0, w: 3.5, h: 3.8, align: "center", valign: "middle", isTextBox: true });
s.addNotes("Safety: we never call eval. The expression is parsed into a syntax tree, every node is checked against a white-list, and my own function evaluates it. Fourteen malicious inputs are tested and all are rejected.");

// ---------------------------------------------------------------- 5 demo text
pres.addSection({ title: "Live demo" });
s = content("Demo 1 · Typed: bisection on x³ − x − 2", "Live demo");
s.addImage({ path: R("docs/screenshots/gui_plots.png"), x: 0.6, y: 1.45, w: 7.6, h: 4.89 });
txt(s, [
  { text: "Input", options: { bold: true, breakLine: true } },
  { text: "Solve x^3 - x - 2 = 0 on [1, 2] using bisection with tol = 0.001", options: { italic: true, breakLine: true } },
  { text: " ", options: { breakLine: true, fontSize: 8 } },
  { text: "Result", options: { bold: true, breakLine: true } },
  { text: "root ≈ 1.52051 after 10 iterations", options: { bullet: true, breakLine: true } },
  { text: "error bound 9.8 × 10⁻⁴", options: { bullet: true, breakLine: true } },
  { text: "table + function plot + convergence plot", options: { bullet: true } },
], { x: 8.6, y: 1.6, w: 4.1, h: 4.6, paraSpaceAfter: 6 });
s.addNotes("Demo 1: type the exercise, press Interpret, show that the method, interval and tolerance were found, press Approve, then show the iteration table and the convergence plot.");

// ---------------------------------------------------------------- 6 demo image
s = content("Demo 2 · Image: Simpson's 1/3 rule", "Live demo");
s.addImage({ path: R("samples/images/printed_simpson.png"), x: 0.6, y: 1.6, w: 5.6, h: 1.63 });
s.addImage({ path: R("samples/images/handwritten_trapezoid.png"), x: 0.6, y: 3.6, w: 5.6, h: 1.66 });
txt(s, "Printed and handwritten samples (samples/images)", { x: 0.6, y: 5.4, w: 5.6, h: 0.4, fontSize: 12, color: C.accent6 });
const rows = [["i", "xᵢ", "f(xᵢ)", "w", "w·f"], ["0", "0", "0", "1", "0"], ["1", "0.5", "0.25", "4", "1"], ["2", "1", "1", "2", "2"], ["3", "1.5", "2.25", "4", "9"], ["4", "2", "4", "1", "4"]];
s.addTable(rows.map((r, ri) => r.map((v) => ({ text: v, options: ri === 0 ? { bold: true, color: HEX.lt1, fill: { color: HEX.dk1 } } : {} }))),
  { x: 6.8, y: 1.6, w: 5.9, colW: [0.8, 1.2, 1.4, 1.0, 1.5], fontSize: 15, border: { type: "solid", pt: 0.75, color: "BFBFBF" }, align: "center", rowH: 0.42 });
txt(s, [{ text: "I ≈ h/3 · Σ w·f = 0.5/3 · 16 = ", options: {} }, { text: "2.6667", options: { bold: true, color: C.accent3 } },
  { text: "   (exact 8/3 ✓)", options: {} }], { x: 6.8, y: 4.4, w: 5.9, h: 0.6, fontSize: 18 });
txt(s, "Gemini reads ∫₀² x² dx and n = 4 → user confirms → my Simpson code computes", { x: 6.8, y: 5.1, w: 5.9, h: 0.8, fontSize: 14, color: C.text2 });
s.addNotes("Demo 2: tick the consent box, upload printed_simpson.png, and show the recognized expression and limits. If something is wrong, correct it in the form. Then show the weights 1,4,2,4,1 and the answer 2.6667.");

// ---------------------------------------------------------------- 7 demo voice
s = content("Demo 3 · Voice: “x cubed minus x minus two”", "Live demo");
const flow = [
  ["Speech", "“Use bisection for x cubed minus x minus two, between one and two, tolerance 0.001”"],
  ["My parser", "x^3 - x - 2   ·   a = 1, b = 2   ·   tol = 0.001   ·   method = bisection"],
  ["Answer", "root ≈ 1.52051 (same as the typed demo ✓)"],
];
flow.forEach(([h, d], i) => {
  const y = 1.55 + i * 1.45;
  card(s, 0.6, y, 12.1, 1.2, i === 2 ? C.accent2 : C.background2);
  txt(s, h, { x: 0.85, y: y + 0.1, w: 2.2, h: 1.0, bold: true, fontSize: 20, valign: "middle", margin: 0 });
  txt(s, d, { x: 3.1, y: y + 0.1, w: 9.4, h: 1.0, fontSize: 17, valign: "middle", margin: 0 });
});
txt(s, [{ text: "Ambiguity check: ", options: { bold: true } }, { text: "“x two” → warning “x^2 or 2·x?” · unsupported request (weather) → clear message, nothing solved" }],
  { x: 0.6, y: 6.0, w: 12.1, h: 0.6, fontSize: 14 });
s.addNotes("Demo 3: record the sentence in the Voice tab or upload voice_bisection.wav. Show the transcript, then the expression my parser built from the spoken words, confirm it, and solve.");

// ---------------------------------------------------------------- 8 results
pres.addSection({ title: "Results" });
s = content("Experiments match the theory", "Results");
s.addImage({ path: R("experiments/results/e1_roots_convergence.png"), x: 0.6, y: 1.45, w: 6.6, h: 4.08 });
const stats = [["2.0", "Newton order"], ["1.61", "Secant order (φ)"], ["3.99", "Simpson order"], ["3.94", "RK4 order"]];
stats.forEach(([v, l], i) => {
  const x = 7.6 + (i % 2) * 2.6, y = 1.5 + Math.floor(i / 2) * 2.1;
  card(s, x, y, 2.4, 1.85);
  s.addText([{ text: v, options: { fontSize: 40, bold: true, color: C.accent3, breakLine: true } }, { text: l, options: { fontSize: 14, color: C.text1 } }],
    { x, y: y + 0.1, w: 2.4, h: 1.65, align: "center", valign: "middle", isTextBox: true });
});
txt(s, "Jacobi 29 vs Gauss-Seidel 12 iterations · Gauss elimination ≈ O(n³), residual 10⁻¹⁵", { x: 0.6, y: 5.8, w: 12.1, h: 0.5, fontSize: 14, color: C.text2 });
s.addNotes("The observed orders match the theory: Newton 2, secant about 1.6, trapezoidal 2, Simpson 4, Euler 1, Heun 2, RK4 4. Bisection needed exactly the 40 iterations the formula predicts.");

// ---------------------------------------------------------------- 9 recognition
s = content("Why the confirmation step matters", "Results");
const rec = [
  ["Plain OCR (Tesseract)", "Found the method 6/6, but x² → x?, ∫ lost, handwriting 4 → ¥", C.background2],
  ["Silent error", "OCR read y+2z as yt2z → a valid but WRONG system. Only the user's review catches it.", C.accent2],
  ["Voice", "3/3 clear exercises solved correctly · ambiguity flagged · unsupported request rejected", C.background2],
];
rec.forEach(([h, d, f], i) => {
  const x = 0.6 + i * 4.1;
  card(s, x, 1.6, 3.85, 2.9, f);
  txt(s, [{ text: h, options: { bold: true, fontSize: 20, breakLine: true } }, { text: " ", options: { breakLine: true, fontSize: 8 } }, { text: d, options: { fontSize: 18 } }],
    { x: x + 0.25, y: 1.85, w: 3.35, h: 2.5, margin: 0 });
});
txt(s, "That is why we use a vision model (Gemini) for images, and why the user always edits and approves before anything is solved.", { x: 0.6, y: 4.9, w: 12.1, h: 0.8, fontSize: 18 });
s.addNotes("Ordinary OCR is weak with math symbols. The most important case is the Gauss image: the OCR mistake produced a system that looks valid but is wrong, and no automatic check can see it. That is why the confirm step is required.");

// ---------------------------------------------------------------- 10 conclusion
pres.addSection({ title: "Conclusion" });
s = pres.addSlide({ masterName: "DARK", sectionTitle: "Conclusion" });
s.addText("Summary", { placeholder: "title" });
s.addText([
  { text: "19 methods written by hand, verified by 90 tests and SciPy", options: { bullet: true, breakLine: true } },
  { text: "Text, image and voice input all go through one editable, validated confirmation step", options: { bullet: true, breakLine: true } },
  { text: "Safe: no eval, AI output treated as data, consent before upload", options: { bullet: true, breakLine: true } },
  { text: "Next: nonlinear systems, better handwriting, more Arabic speech phrases", options: { bullet: true, breakLine: true } },
  { text: " ", options: { breakLine: true } },
  { text: "Thank you · Questions?", options: { bold: true, color: C.accent2 } },
], { placeholder: "body", paraSpaceAfter: 6 });
s.addNotes("To summarize: the mathematics is all my own code, the AI only helps with input, and the user always has control before solving. Thank you.");

pres.writeFile({ fileName: R("docs/presentation.pptx") }).then(async (f) => {
  await applyTheme(f, THEME);
  console.log("ok", f);
});
