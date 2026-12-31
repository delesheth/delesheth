"""python check.py [scene...]: size, dimensions, still and loop seam of the rendered scenes. Needs Pillow and numpy."""
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
OUT = HERE.parent.parent / "images/gotham"
HEIGHTS = {k: int(h) for k, h in re.findall(r"^  (\w+): \{ h: (\d+)", (HERE / "scenes.js").read_text(), re.M)}


def check(name):
    file, still = OUT / f"{name}.webp", OUT / f"{name}-still.webp"
    assert file.exists() and still.exists(), "not rendered"
    assert file.stat().st_size <= 2e6, f"{file.stat().st_size / 1e6:.2f} MB is over 2 MB"
    im = Image.open(file)
    assert im.size == Image.open(still).size == (1200, HEIGHTS[name]), im.size
    frames = []
    for i in range(im.n_frames):
        im.seek(i)
        frames.append(np.asarray(im.convert("L").resize((300, HEIGHTS[name] // 4)), float))
    step = [np.abs(frames[i] - frames[i - 1]).mean() for i in range(len(frames))]  # step[0] is the seam
    usual = np.median(step[1:6] + step[-5:])
    assert step[0] <= 1.5 * usual + .05, f"seam {step[0]:.2f}, usual step {usual:.2f}"
    return f"{file.stat().st_size / 1e6:.2f} MB, {im.n_frames} frames, seam {step[0]:.2f} / {usual:.2f}"


bad = 0
for scene in sys.argv[1:] or HEIGHTS:
    try:
        print("ok  ", scene, check(scene))
    except AssertionError as e:
        bad += 1
        print("FAIL", scene, e)
sys.exit(bool(bad))
