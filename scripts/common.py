"""Shared palette, text and shapes for the profile graphics."""
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent / "images"

W = 900  # README column is ~850px wide, so 1 unit is about 1 CSS pixel

INK, COAL, IRON = "#050507", "#0c0c0f", "#17171b"
STEEL, SLATE = "#2a2a30", "#4a4a52"
ASH, FOG = "#9a9aa3", "#e4e4e8"
RED, BLOOD, EMBER = "#ff1a35", "#8f0a1c", "#33060d"

_FONTS = {
    "bold": TTFont(ROOT / "fonts/ChakraPetch-Bold.ttf"),
    "medium": TTFont(ROOT / "fonts/ChakraPetch-Medium.ttf"),
}


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace('"', "&quot;")


def text_width(s, size, weight="medium", spacing=0):
    font = _FONTS[weight]
    cmap, hmtx = font.getBestCmap(), font["hmtx"]
    scale = size / font["head"].unitsPerEm
    return sum(hmtx[cmap[ord(c)]][0] * scale + spacing for c in s) - (spacing if s else 0)


def text(x, y, s, size=16, fill=FOG, weight="medium", anchor="start", spacing=0, extra=""):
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


def chamfer(x, y, w, h, c=16):
    """Rectangle with two cut corners."""
    return (f"M{x + c},{y}H{x + w}V{y + h - c}L{x + w - c},{y + h}H{x}V{y + c}Z")


BAT = ("M0,-5L-4,-14L-7,-6C-18,-8 -28,-20 -50,-18Q-43,-7 -41,6Q-34,-3 -26,8Q-18,1 -12,10Q-5,8 0,19"
       "Q5,8 12,10Q18,1 26,8Q34,-3 41,6Q43,-7 50,-18C28,-20 18,-8 7,-6L4,-14Z")


def bat(x, y, scale, fill=INK, flap=0.5, drift=None, extra=""):
    move = ""
    if drift:
        dx, dy, dur = drift
        move = (f'<animateTransform attributeName="transform" type="translate" dur="{dur}s" '
                f'repeatCount="indefinite" calcMode="spline" keySplines=".4 0 .6 1;.4 0 .6 1" '
                f'keyTimes="0;.5;1" values="0,0;{dx},{dy};0,0"/>')
    return (f'<g>{move}<g transform="translate({x},{y}) scale({scale})"><path d="{BAT}" fill="{fill}" {extra}>'
            f'<animateTransform attributeName="transform" type="scale" dur="{flap}s" repeatCount="indefinite" '
            f'values="1,1;.82,.55;1,1"/></path></g></g>')


DEFS = f"""<filter id="glow" x="-40%" y="-40%" width="180%" height="180%">
<feGaussianBlur stdDeviation="3" result="a"/><feGaussianBlur in="SourceGraphic" stdDeviation="10" result="b"/>
<feMerge><feMergeNode in="b"/><feMergeNode in="a"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="soft" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="7"/></filter>
<linearGradient id="panel" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{COAL}"/>
<stop offset=".7" stop-color="{INK}"/><stop offset="1" stop-color="#16060a"/></linearGradient>
<style>.led{{animation:run 7s linear infinite}}@keyframes run{{to{{stroke-dashoffset:-1000}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>"""


def led_frame(h, w=W, c=18):
    """Panel edge: a dim red strip with a bright segment travelling around it."""
    d = chamfer(3, 3, w - 6, h - 6, c)
    run = f'd="{d}" fill="none" stroke="{RED}" pathLength="1000" stroke-dasharray="190 810" class="led"'
    return (f'<path d="{d}" fill="none" stroke="{BLOOD}" stroke-width="1.5"/>'
            f'<path {run} stroke-width="6" opacity=".45" filter="url(#soft)"/>'
            f'<path {run} stroke-width="2.5"/>')


def panel(h, body, title, w=W, defs=""):
    clip = f'<clipPath id="card"><path d="{chamfer(3, 3, w - 6, h - 6, 18)}"/></clipPath>'
    return svg(w, h, f'<g clip-path="url(#card)"><rect width="{w}" height="{h}" fill="url(#panel)"/>{body}</g>'
               + led_frame(h, w), title, clip + defs)


def svg(w, h, body, title, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img"><title>{esc(title)}</title>'
            f"<defs>{DEFS}{defs}</defs>{body}</svg>\n")


def save(name, content):
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text(content, encoding="utf-8")
    print(f"{name:26}{len(content) / 1024:7.1f} KB")
