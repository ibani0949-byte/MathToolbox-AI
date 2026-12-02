"""
Creates the sample exercise images and audio files used in the demo and tests.
  - printed images  : matplotlib mathtext
  - handwritten-style images : handwriting font on lined paper, slightly rotated
  - audio : espeak-ng text-to-speech (WAV)
Run: python samples/make_samples.py
"""
import os
import random
import shutil
import subprocess
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = Path(__file__).parent
IMG = HERE / "images"
AUD = HERE / "audio"
IMG.mkdir(exist_ok=True)
AUD.mkdir(exist_ok=True)

PRINTED = {
    "printed_simpson.png": [r"Evaluate  $\int_{0}^{2} x^{2}\,dx$", r"using Simpson's 1/3 rule with $n = 4$"],
    "printed_bisection.png": [r"Find a root of  $f(x) = x^{3} - x - 2$", r"on $[1, 2]$ by bisection,  tol $= 0.001$"],
    "printed_gauss.png": [r"Solve by Gaussian elimination:", r"$2x + y - z = 8$", r"$-3x - y + 2z = -11$",
                          r"$-2x + y + 2z = -3$"],
    "printed_rk4.png": [r"Use RK4 to solve  $y' = x + y$,  $y(0) = 1$", r"with $h = 0.1$, find $y(1)$"],
}

HANDWRITTEN = {
    "handwritten_trapezoid.png": ["Integral of x^2 from 0 to 2", "trapezoidal rule, n = 4"],
    "handwritten_newton.png": ["Newton's method", "f(x) = x^2 - 2 ,  x0 = 1", "tol = 0.0001"],
}

SPOKEN = {
    "voice_bisection.wav": "Use bisection for x cubed minus x minus two, between one and two, tolerance zero point zero zero one.",
    "voice_newton.wav": "Use Newton's method for x squared minus two, starting at one.",
    "voice_simpson.wav": "Simpson one third rule for x squared from zero to two with four subintervals.",
    "voice_ambiguous.wav": "Use bisection for x two minus three between one and two.",
    "voice_unsupported.wav": "What is the weather like in Jeddah today?",
}


def printed():
    for name, lines in PRINTED.items():
        fig = plt.figure(figsize=(7, 0.75 * len(lines) + 0.5), dpi=150)
        for i, line in enumerate(lines):
            fig.text(0.05, 1 - (i + 1) / (len(lines) + 0.6), line, fontsize=20)
        fig.savefig(IMG / name, facecolor="white")
        plt.close(fig)


def handwritten():
    font_path = HERE / "Caveat.ttf"
    font = ImageFont.truetype(str(font_path), 64) if font_path.exists() else ImageFont.load_default()
    random.seed(1)
    for name, lines in HANDWRITTEN.items():
        W, H = 1100, 140 + 95 * len(lines)
        im = Image.new("RGB", (W, H), (250, 248, 240))
        d = ImageDraw.Draw(im)
        for y in range(70, H, 48):                      # notebook lines
            d.line([(0, y), (W, y)], fill=(180, 200, 230), width=2)
        d.line([(80, 0), (80, H)], fill=(230, 150, 150), width=2)
        for i, line in enumerate(lines):
            d.text((110 + random.randint(-8, 8), 40 + i * 95), line, font=font, fill=(20, 30, 90))
        im = im.rotate(random.uniform(-2, 2), expand=False, fillcolor=(250, 248, 240))
        im = im.filter(ImageFilter.GaussianBlur(0.6))
        im.save(IMG / name.replace(".png", ".jpg").replace(".jpg", ".png"))


def audio():
    if not shutil.which("espeak-ng"):
        print("espeak-ng not found, skipping audio")
        return
    for name, text in SPOKEN.items():
        subprocess.run(["espeak-ng", "-v", "en-us", "-s", "140", "-w", str(AUD / name), text], check=True)


if __name__ == "__main__":
    printed()
    handwritten()
    audio()
    print("done:", sorted(os.listdir(IMG)), sorted(os.listdir(AUD)))
