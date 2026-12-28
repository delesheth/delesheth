"""Rock textures: the header photo, its ember layer and the card background.

Only needed when changing the rock itself. Needs numpy, scipy and pillow:  python scripts/stone.py
Then run art.py. The fractured bat comes from avatar.jpg (made by avatar.py).
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd

ROOT = Path(__file__).resolve().parent
W, H = 1800, 700  # twice the header's size in the README
blur = nd.gaussian_filter
RED = np.array([1, .02, .04])


def fbm(w, h, size, octaves, seed):
    """Layered noise with zero mean and unit deviation."""
    rng, out, amp = np.random.default_rng(seed), np.zeros((h, w)), 1
    for _ in range(octaves):
        k = max(1, int(size / 3))
        n = blur(rng.standard_normal((h // k + 4, w // k + 4)), max(size / k, .6))
        n = nd.zoom(n, (h / (n.shape[0] - 2), w / (n.shape[1] - 2)), order=1)[:h, :w]
        out += amp * n / n.std()
        amp, size = amp * .55, size / 2
    return out / out.std()


def tone(x):
    return (1 - np.exp(-1.55 * np.clip(x, 0, None))) ** (1 / 1.75)


def rock(w, h, seed):
    n = fbm(w, h, 40, 7, seed)
    gy, gx = np.gradient(blur(n, 1) * 7)
    return .03 + .007 * n + .03 * np.clip(-(gx + gy) * .7, -1, 1.5)


def crack(points, seed, width):
    """Jagged line through the points, thinning out toward its end."""
    rng, im = np.random.default_rng(seed), Image.new("L", (W, H))
    pts = [np.array(p, float) for p in points]
    for level in range(6):
        nxt = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            d = b - a
            nxt += [(a + b) / 2 + np.array([-d[1], d[0]]) * rng.normal(0, .085), b]
        pts = nxt
    draw = ImageDraw.Draw(im)
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        t = i / len(pts)
        draw.line([tuple(a), tuple(b)], fill=int(255 * (1 - t) ** .7), width=max(1, round(width * (1 - t) * rng.uniform(.6, 1.3))))
    return np.array(im) / 255


def header():
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    base = rock(W, H, 21)

    # carved name: a V-shaped cut, lit from the upper left like the bat
    font = ImageFont.truetype(str(ROOT / "fonts/Cinzel-Bold.ttf"), 270)
    im = Image.new("L", (W, H))
    draw, x = ImageDraw.Draw(im), 118
    for c in "DELE":
        draw.text((x, 372), c, font=font, fill=255, anchor="ls")
        x += draw.textlength(c, font=font) + 16
    letters = np.array(im) / 255
    depth = nd.distance_transform_edt(letters > .5)
    gy, gx = np.gradient(blur(-depth + fbm(W, H, 9, 3, 4) * .35, 1.1))
    lit = np.clip((gx * .55 + gy * .7) * 1.1, -1, 1)
    inner = np.clip(np.roll(blur(1 - letters, 5), (7, 6), (0, 1)), 0, 1)  # shadow the upper edge throws into the cut
    wear = np.clip(1 + .16 * fbm(W, H, 26, 5, 9), .4, 1.5)
    cut = (.012 + .27 * np.clip(lit, 0, 1) ** 1.3 + .035 * np.clip(1 + lit, 0, 1)) * wear * (1 - .55 * inner)
    mask = blur(letters, .8)
    soft = blur(letters, 2)
    lip = np.clip(np.roll(soft, (2, 2), (0, 1)) - soft, 0, 1)
    grey = base * .62 * (1 - mask) + cut * mask + lip * (1 - mask) * .09
    img = tone(grey)[..., None] * np.array([1, 1, 1.03])

    # the bat from the avatar, feathered into the rock
    size, ox, oy = 900, 880, -112
    av = np.array(Image.open(ROOT.parent / "avatar.jpg").convert("RGB").resize((size, size), Image.LANCZOS)) / 255
    av = av ** [1.22, 1.3, 1.3] * .95
    # the glow belongs to the impact point; elsewhere the red sinks back into the stone
    ay, ax = np.mgrid[0:size, 0:size] / size
    near = .4 + .6 * np.exp(-(np.hypot(ax - .585, ay - .47) / .17) ** 2)
    av[..., 0] = av[..., 1] + (av[..., 0] - av[..., 1]) * near
    layer, w = np.zeros((H, W, 3)), min(size, W - ox)
    layer[:, ox:ox + w] = av[-oy:-oy + H, :w]
    u, v = (xx - ox) / size - .5, (yy - oy) / size - .5
    alpha = np.clip((1.02 - np.hypot(u / .5, v / .43)) / .3, 0, 1)
    wing = np.clip((.47 - np.abs(u)) / .06, 0, 1) * np.clip((.27 - np.abs(v + .0)) / .1, 0, 1)
    alpha = np.maximum(alpha, wing)
    alpha = blur(alpha * alpha * (3 - 2 * alpha), 14)[..., None]
    img = img * (1 - alpha) + layer * alpha

    # one light for the whole wall: it rakes across the name and dies before the right wing
    light = .1 + 1.0 * np.exp(-(((xx - 470) / 560) ** 2 + ((yy - 270) / 300) ** 2)) + .95 * np.exp(-(((xx - 1300) / 300) ** 2 + ((yy - 330) / 260) ** 2))
    img *= np.clip(light, 0, 1.08)[..., None]

    # cracks run out of the bat and through the name
    lines = np.maximum.reduce([crack([(925, 392), (846, 410), (742, 402), (640, 440), (470, 418), (352, 470)], 3, 4),
                               crack([(742, 402), (716, 300), (742, 196), (720, 90)], 8, 3),
                               crack([(640, 440), (600, 520), (520, 590)], 5, 3)])
    heat = np.clip((xx - 420) / 560, 0, 1) ** 1.6
    img *= 1 - np.clip(blur(lines, 1.3) * 1.3, 0, 1)[..., None] * .92
    ember = (blur(lines, .7) * .55 + blur(lines, 9) * .35 + blur(lines, 34) * .5) * heat
    img += ember[..., None] * RED * .8
    img *= np.clip(1.15 - .5 * (np.abs(yy / H - .5) * 2) ** 3, 0, 1)[..., None]
    img = np.clip(img, 0, 1)
    save(img, "header.jpg", 82)

    # what glows: the slow pulse in the header fades this layer in and out
    hot = np.clip(img[..., 0] - img[..., 1] * 1.6 - .12, 0, 1)
    hot = np.clip(blur(hot, 3) * .5 + blur(hot, 16) * .9, 0, 1)
    rgba = np.dstack([np.full_like(hot, 255), hot * 0 + 18, hot * 0 + 30, hot * 255]).astype(np.uint8)
    Image.fromarray(rgba).resize((W // 4, H // 4), Image.LANCZOS).save(ROOT / "assets/ember.png", optimize=True)


def save(img, name, quality):
    noise = np.random.default_rng(1).uniform(0, 1, img.shape[:2])[..., None]
    Image.fromarray((img * 254 + noise).clip(0, 255).astype(np.uint8)).save(ROOT / "assets" / name, quality=quality, optimize=True)


if __name__ == "__main__":
    header()
    save(np.repeat(tone(rock(1100, 620, 77) * .17)[..., None], 3, 2), "stone.jpg", 55)
