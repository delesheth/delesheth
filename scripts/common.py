"""Shared palette, text and shapes for the profile graphics."""
import base64
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent / "images"

W = 900  # README column is ~850px wide, so 1 unit is about 1 CSS pixel

INK, IRON, STEEL, SLATE = "#070708", "#141416", "#2a2a2e", "#48484e"
ASH, FOG = "#8e8e95", "#d6d6da"
RED, BLOOD = "#c4182a", "#5c0b15"  # accents only: one or two marks per graphic

_FONTS = {
    "medium": TTFont(ROOT / "fonts/Barlow-Medium.ttf"),
    "regular": TTFont(ROOT / "fonts/Barlow-Regular.ttf"),
}


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace('"', "&quot;")


def text_width(s, size, weight="regular", spacing=0):
    font = _FONTS[weight]
    cmap, hmtx = font.getBestCmap(), font["hmtx"]
    scale = size / font["head"].unitsPerEm
    return sum(hmtx[cmap[ord(c)]][0] * scale + spacing for c in s) - (spacing if s else 0)


def text(x, y, s, size=16, fill=FOG, weight="regular", anchor="start", spacing=0, extra=""):
    """Text as outlines: README images cannot load web fonts."""
    s = str(s)
    font = _FONTS[weight]
    cmap, hmtx, glyphs = font.getBestCmap(), font["hmtx"], font.getGlyphSet()
    scale = size / font["head"].unitsPerEm
    width = text_width(s, size, weight, spacing)
    x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for c in s:
        name = cmap[ord(c)]
        glyphs[name].draw(TransformPen(pen, (scale, 0, 0, -scale, x, y)))
        x += hmtx[name][0] * scale + spacing
    return f'<path fill="{fill}" d="{pen.getCommands()}" {extra}/>'


def embed(name):
    """An asset as a data URI: README images cannot load other files."""
    kind = "png" if name.endswith("png") else "jpeg"
    return f"data:image/{kind};base64," + base64.b64encode((ROOT / "assets" / name).read_bytes()).decode()


def panel(h, body, title, w=W, defs=""):
    """A slab of the header's rock with a hairline edge."""
    return svg(w, h, f'<rect width="{w}" height="{h}" fill="{INK}"/>'
               f'<image width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice" xlink:href="{embed("stone.jpg")}"/>{body}'
               f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" fill="none" stroke="{STEEL}"/>', title, defs)


def svg(w, h, body, title, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img"><title>{esc(title)}</title>'
            f"<defs>{defs}</defs>{body}</svg>\n")


def save(name, content):
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text(content, encoding="utf-8")
    print(f"{name:26}{len(content) / 1024:7.1f} KB")
