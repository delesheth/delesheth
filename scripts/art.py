"""Hand-drawn graphics: banner, buttons, illustration, project cards, stack.

Run after editing text or shapes:  python scripts/art.py
"""
import base64
import json
import random

from common import (ASH, BLOOD, COAL, EMBER, FOG, INK, IRON, RED, ROOT, SLATE, STEEL, W, bat, chamfer,
                    panel, save, svg, text, text_width)

ICONS = json.loads((ROOT / "assets/icons.json").read_text())


# ---------- city ----------
def tower(rng, x, w, h, base, fill, lit):
    """One gothic tower: a body with a stepped, spired or crenellated top, and a few lit windows."""
    top, kind = base - h, rng.choice("spire step twin flat spire step".split())
    m = x + w / 2
    d = f"M{x},{base}V{top}"
    if kind == "spire":
        d += f"L{x + w * .2:.1f},{top - 10}H{m - 4:.1f}L{m:.1f},{top - 34 - w * .5:.1f}L{m + 4:.1f},{top - 10}H{x + w * .8:.1f}L{x + w},{top}"
    elif kind == "step":
        d += (f"H{x + w * .18:.1f}V{top - 14}H{x + w * .36:.1f}V{top - 28}H{m - 1:.1f}V{top - 52}H{m + 1:.1f}V{top - 28}"
              f"H{x + w * .64:.1f}V{top - 14}H{x + w * .82:.1f}V{top}H{x + w}")
    elif kind == "twin":
        d += (f"L{x + w * .12:.1f},{top - 26}L{x + w * .24:.1f},{top}H{x + w * .76:.1f}"
              f"L{x + w * .88:.1f},{top - 26}L{x + w},{top}")
    else:
        d += f"H{x + w}"
    out = [f'<path d="{d}V{base}Z" fill="{fill}"/>']
    for wy in range(int(top) + 12, int(base) - 6, 13):
        for wx in range(int(x) + 7, int(x + w) - 7, 10):
            if rng.random() < lit:
                out.append(f'<rect x="{wx}" y="{wy}" width="3" height="6" fill="{RED if rng.random() < .6 else SLATE}" '
                           f'opacity="{rng.choice([.45, .7, .95])}"/>')
    return "".join(out)


def skyline(seed, base, low, high, fill, lit, w=W, wmin=34, wmax=70):
    rng, x, out = random.Random(seed), -10, []
    while x < w + 10:
        bw = rng.randint(wmin, wmax)
        out.append(tower(rng, x, bw, rng.randint(low, high), base, fill, lit))
        x += bw - 1
    return "".join(out)


def rain(seed, n, h, w=W):
    rng = random.Random(seed)
    d = "".join(f"M{(x := rng.randint(0, w + 60))},{(y := rng.randint(-h, h))}l-5,{rng.randint(16, 30)}" for _ in range(n))
    return (f'<path d="{d}" stroke="{ASH}" stroke-width=".8" opacity=".25" fill="none">'
            f'<animateTransform attributeName="transform" type="translate" dur="1.3s" repeatCount="indefinite" '
            f'values="0,0;-{h / 5:.0f},{h}"/></path>')


# ---------- lettering ----------
LETTERS = {  # 100 x 150 grid, 32 thick
    "D": "M-46,0H70L100,30V120L70,150H0V34ZM32,32V118H57L68,107V43L57,32Z",
    "E": "M0,0H104L92,32H32V59H84L73,91H32V118H104L92,150H0Z",
    "L": "M0,0H32V118H104L92,150H0Z",
    "E2": "M0,0H104L92,32H32V59H84L73,91H32V118H100L158,150H0Z",
}


def wordmark(x, y, k):
    d = "".join(f'<path transform="translate({i * 116},0)" d="{LETTERS[c]}"/>' for i, c in enumerate(["D", "E", "L", "E2"]))
    flicker = ('<animate attributeName="opacity" dur="7s" repeatCount="indefinite" calcMode="discrete" '
               'keyTimes="0;.62;.64;.66;.68;.71;1" values="1;.35;1;.5;1;1;1"/>')
    return (f'<g transform="translate({x},{y}) scale({k})" fill-rule="evenodd" stroke-linejoin="miter">'
            f'<g fill="{INK}" stroke="{INK}" stroke-width="16">{d}</g>'
            f'<g fill="#1a0509" stroke="{RED}" stroke-width="4.5" filter="url(#glow)">{d}{flicker}</g>'
            f'<g fill="none" stroke="#ff8a96" stroke-width="1.2">{d}{flicker}</g></g>')


# ---------- figures ----------
SENTINEL = ("M-14,-240L-11,-214Q-15,-206 -14,-196L-10,-184Q-28,-180 -46,-170Q-56,-130 -56,-84Q-58,-40 -70,2"
            "Q-52,-8 -40,2Q-26,-8 -10,2Q8,-10 26,1Q44,-14 66,-6Q82,-28 112,-24Q122,-50 158,-52Q160,-78 204,-92"
            "Q150,-98 116,-128Q84,-160 46,-170Q28,-180 10,-184L14,-196Q15,-206 11,-214L14,-240L6,-219Q0,-221 -6,-219Z")


def header():
    h = 330
    moon = (f'<circle cx="672" cy="138" r="120" fill="{RED}" opacity=".3" filter="url(#halo)"/>'
            f'<circle cx="672" cy="138" r="104" fill="url(#moon)"/>'
            f'<g fill="{BLOOD}" opacity=".45"><circle cx="628" cy="104" r="17"/><circle cx="716" cy="84" r="10"/>'
            f'<circle cx="722" cy="176" r="21"/><circle cx="646" cy="186" r="9"/><circle cx="604" cy="152" r="7"/></g>')
    clouds = "".join(
        f'<path d="M{x},{y}q40,-13 92,-3q46,-13 98,1q46,-5 78,6q-130,9 -268,-4z" fill="{c}" opacity="{o}">'
        f'<animateTransform attributeName="transform" type="translate" dur="{t}s" repeatCount="indefinite" values="0,0;-36,0;0,0"/></path>'
        for x, y, c, o, t in [(520, 176, INK, .8, 26), (640, 92, INK, .6, 34), (440, 70, STEEL, .3, 40), (700, 214, INK, .75, 30)])
    figure = (f'<g transform="translate(664,268) scale(.8)"><path d="{SENTINEL}" fill="{INK}"/>'
              f'<path d="M46,-170Q84,-160 116,-128Q150,-98 204,-92" fill="none" stroke="{RED}" stroke-width="2"/>'
              f'<path d="M14,-240L11,-214Q15,-206 14,-196L10,-184" fill="none" stroke="{RED}" stroke-width="1.6"/>'
              f'<path d="M30,-160Q66,-110 66,-6M40,-162Q100,-110 112,-24M44,-164Q110,-120 158,-52" fill="none" stroke="{STEEL}" stroke-width="1.5"/></g>')
    ledge = (f'<path d="M560,330V296H574V280H590V268H784V280H800V296H814V330Z" fill="{INK}"/>'
             f'<path d="M590,268H784M574,280H590M784,280H800" stroke="{RED}" stroke-width="1.5" opacity=".8"/>'
             f'<path d="M606,330V300q9,-14 18,0V330M642,330V300q9,-14 18,0V330M678,330V300q9,-14 18,0V330M714,330V300q9,-14 18,0V330M750,330V300q9,-14 18,0V330" fill="{IRON}"/>')
    bats = "".join([bat(520, 66, .34, INK, .42, (46, -18, 9)), bat(566, 110, .22, INK, .36, (-30, 14, 7)),
                    bat(790, 58, .44, "#1b1b20", .5, (-60, 22, 11)), bat(842, 128, .26, "#24242a", .4, (-34, -20, 8)),
                    bat(600, 48, .2, INK, .33, (38, 16, 6))])
    body = (f'<rect width="{W}" height="{h}" fill="url(#sky)"/>{moon}{clouds}'
            f'{skyline(4, h, 60, 150, "#1b1b20", .04)}<rect y="150" width="{W}" height="180" fill="url(#mist)"/>'
            f'{skyline(11, h, 26, 96, "#0e0e12", .13)}{bats}{ledge}{figure}{rain(2, 90, h)}'
            f'<rect width="520" height="{h}" fill="url(#shade)"/>{wordmark(62, 74, .86)}'
            + text(64, 242, "QUANG ANH NGUYEN", 17, FOG, "bold", spacing=4.6)
            + text(64, 268, "AI agents, 3D offices, automation", 16, ASH))
    defs = (f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{INK}"/><stop offset=".6" stop-color="#121215"/><stop offset="1" stop-color="{EMBER}"/></linearGradient>'
            f'<radialGradient id="moon" cx=".42" cy=".38"><stop offset="0" stop-color="#ff4257"/><stop offset=".6" stop-color="#e2112b"/><stop offset="1" stop-color="{BLOOD}"/></radialGradient>'
            f'<linearGradient id="mist" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{RED}" stop-opacity="0"/><stop offset="1" stop-color="{RED}" stop-opacity=".2"/></linearGradient>'
            f'<linearGradient id="shade"><stop offset=".55" stop-color="{INK}" stop-opacity=".78"/><stop offset="1" stop-color="{INK}" stop-opacity="0"/></linearGradient>'
            f'<filter id="halo" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="30"/></filter>')
    save("header.svg", panel(h, body, "Dele: a caped figure above a gothic city under a red moon", defs=defs))


def mirror(d_left):
    return f'<g>{d_left}</g><g transform="scale(-1,1)">{d_left}</g>'


def vigil():
    """Close-up of the masked figure in front of an LED ring."""
    h = 400
    half = lambda d, fill, more="": mirror(f'<path d="{d}" fill="{fill}" {more}/>')
    cape = half("M0,-196L-40,-214Q-60,-196 -118,-178Q-196,-160 -232,-112Q-262,-60 -282,20H0Z", "#0a0a0d")
    folds = half("M-70,-188Q-130,-90 -128,20H-168Q-160,-90 -96,-182ZM-150,-168Q-214,-90 -226,20H-250Q-236,-90 -176,-158Z", "#141418")
    chest = half("M0,-150L-54,-176Q-72,-110 -84,20H0Z", "#131317") + half("M0,-122L-46,-146L-62,-86L0,-66Z", "#1c1c21")
    collar = half("M0,-150L-58,-190L-44,-222L0,-184Z", "#1f1f25")
    head = half("M0,-352Q-20,-354 -34,-346L-52,-420L-62,-318Q-64,-280 -54,-246L-26,-200L0,-194Z", "#101014")
    planes = (half("M-36,-340L-52,-408L-59,-318L-46,-300Z", "#1d1d22") + half("M0,-344L-24,-340L-34,-302L0,-284Z", "#1a1a1f")
              + half("M0,-284L-11,-262L-8,-246L0,-242Z", "#26262d") + half("M-56,-296L-36,-272L-42,-240L-52,-250Z", "#1b1b20")
              + half("M0,-238L-30,-244L-36,-230L-22,-206L0,-200Z", "#34343b") + half("M0,-224L-15,-222L-13,-219L0,-219Z", "#0d0d10"))
    brow = half("M0,-280L-46,-306L-48,-296L-12,-268L0,-272Z", INK)
    eyes = half("M-14,-277L-42,-292L-37,-277L-20,-271Z", "#ff5063", 'filter="url(#glow)"')
    rim = mirror(f'<path d="M-34,-346L-52,-420L-62,-318Q-64,-280 -54,-246L-42,-224M-44,-214Q-60,-196 -118,-178Q-196,-160 -232,-112Q-262,-60 -282,20" '
                 f'fill="none" stroke="{RED}" stroke-width="2.2" stroke-linejoin="round"/>')
    figure = f'<g transform="translate(450,396) scale(.86)">{cape}{folds}{chest}{collar}{head}{planes}{brow}{eyes}{rim}</g>'
    ring = (f'<circle cx="450" cy="196" r="164" fill="{RED}" opacity=".1" filter="url(#wide)"/>'
            f'<circle cx="450" cy="196" r="164" fill="none" stroke="{RED}" stroke-width="20" opacity=".5" filter="url(#wide)">'
            f'<animate attributeName="opacity" dur="5s" repeatCount="indefinite" values=".5;.8;.5"/></circle>'
            f'<circle cx="450" cy="196" r="164" fill="none" stroke="{RED}" stroke-width="6"/>'
            f'<circle cx="450" cy="196" r="164" fill="none" stroke="#ffa0aa" stroke-width="1.6"/>'
            f'<circle cx="450" cy="196" r="182" fill="none" stroke="{SLATE}" stroke-width="1" stroke-dasharray="2 9"/>')
    spots = [(236, 92, .8, -40, 18, 9), (150, 170, .5, 40, -20, 7), (92, 74, .32, 30, 18, 8), (300, 40, .36, -26, 20, 6),
             (196, 246, .3, -24, -20, 7), (668, 84, .7, 40, 20, 10), (754, 176, .46, -40, -18, 8), (820, 70, .34, -30, 22, 7),
             (606, 34, .3, 24, 16, 6), (712, 256, .28, 26, -18, 8)]
    bats = "".join(bat(x, y, k, "#1d1d22", .36 + k / 4, (dx, dy, t), f'stroke="{BLOOD}" stroke-width="1.6"') for x, y, k, dx, dy, t in spots)
    defs = ('<filter id="wide" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="16"/></filter>'
            '<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset=".72" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
            f'<mask id="m"><rect width="{W}" height="{h}" fill="url(#fade)"/></mask>')
    save("vigil.svg", svg(W, h, f'<g mask="url(#m)">{ring}{bats}{figure}</g>', "A masked, caped figure with red eyes in front of a red LED ring, bats around", defs))


# ---------- small pieces ----------
def button(name, label, icon):
    w, h = 52 + round(text_width(label, 17, "bold")) + 20, 44
    body = (f'<path d="{chamfer(2, 2, w - 4, h - 4, 10)}" fill="{COAL}" stroke="{BLOOD}" stroke-width="1.5"/>'
            f'<path d="{chamfer(2, 2, w - 4, h - 4, 10)}" fill="none" stroke="{RED}" stroke-width="2" pathLength="1000" stroke-dasharray="260 740" class="led"/>'
            f'<path transform="translate(16,12) scale(.8333)" d="{ICONS[icon]}" fill="{RED}"/>' + text(48, 28, label, 17, FOG, "bold"))
    save(f"btn-{name}.svg", svg(w, h, body, label))


def typing():
    lines = ["Building AI teams you can watch at work", "TypeScript / React Three Fiber / Node.js", "Agents, automation and 3D offices"]
    n, each, css, out = len(lines), 4.5, "", ""
    for i, s in enumerate(lines):
        w = text_width(s, 20)
        x = (640 - w) / 2
        a, b = i / n * 100, (i + 1) / n * 100
        css += (f"@keyframes t{i}{{0%,{a:.2f}%{{width:0}}{a + 12:.2f}%,{b - 7:.2f}%{{width:{w + 6:.0f}px}}{b:.2f}%,100%{{width:0}}}}"
                f"#c{i} rect{{animation:t{i} {n * each}s linear infinite}}")
        out += (f'<clipPath id="c{i}"><rect x="{x - 2:.1f}" y="0" height="40" width="{w + 6 if i == 0 else 0:.0f}"/></clipPath>'
                f'<g clip-path="url(#c{i})">{text(x, 27, s, 20, RED)}</g>')
    save("typing.svg", svg(640, 40, f"<style>{css}@media (prefers-reduced-motion:reduce){{rect{{animation:none!important}}}}</style>{out}", " | ".join(lines)))


def divider():
    body = (f'<path d="M0,20H400L416,28M900,20H500L484,28" fill="none" stroke="{BLOOD}" stroke-width="1.5"/>'
            f'<path d="M400,20H0M500,20H900" fill="none" stroke="{RED}" stroke-width="2.5" pathLength="1000" stroke-dasharray="90 410">'
            f'<animate attributeName="stroke-dashoffset" dur="4s" repeatCount="indefinite" values="500;0"/></path>'
            + bat(450, 20, .7, RED, 1.6, extra='filter="url(#glow)"'))
    save("divider.svg", svg(W, 40, body, "divider"))


def footer():
    h = 110
    body = skyline(21, h, 14, 56, "#1b1b20", .05) + skyline(33, h, 8, 34, "#0c0c0f", .2) + f'<path d="M0,{h - 1}H{W}" stroke="{RED}" stroke-width="2"/>'
    save("footer.svg", svg(W, h, body, "City skyline"))


# ---------- projects ----------
def tags(x, y, names):
    out = ""
    for s in names:
        w = text_width(s, 14) + 22
        out += f'<path d="{chamfer(x, y, w, 26, 7)}" fill="{IRON}" stroke="{SLATE}"/>' + text(x + 11, y + 18, s, 14, FOG)
        x += w + 8
    return out


def project(slug, number, role, tagline, points, stack, visual, title):
    h = 280
    body = visual + (
        text(34, 46, number, 16, RED, "bold", spacing=2) + f'<path d="M62,41H92" stroke="{RED}" stroke-width="2"/>'
        + text(102, 46, role, 14, ASH, "bold", spacing=2)
        + text(32, 98, slug, 46, FOG, "bold") + text(34, 128, tagline, 18, RED)
        + "".join(f'<path d="M35,{154 + i * 24}l7,5l-7,5z" fill="{RED}"/>' + text(52, 165 + i * 24, p, 16, "#c4c4cb") for i, p in enumerate(points))
        + tags(34, 231, stack))
    defs = (f'<linearGradient id="reveal"><stop offset="0" stop-color="#000"/><stop offset=".5" stop-color="#fff"/></linearGradient>'
            f'<mask id="r"><rect x="400" width="500" height="{h}" fill="url(#reveal)"/></mask>')
    save(f"project-{slug}.svg", panel(h, body, title, defs=defs))


def shot(slug, x, y, w):
    data = base64.b64encode((ROOT / f"assets/{slug}.jpg").read_bytes()).decode()
    return f'<g mask="url(#r)"><image x="{x}" y="{y}" width="{w}" height="{w * .62:.0f}" preserveAspectRatio="xMidYMid slice" xlink:href="data:image/jpeg;base64,{data}"/></g>'


def pipeline():
    """What was contributed to bint: lint, race tests, then builds for three platforms."""
    nodes = [(560, 110, "lint"), (672, 110, "test -race"), (806, 52, "linux"), (806, 110, "macos"), (806, 168, "windows")]
    wires = "M590,110H622M722,110H746L760,52H790M722,110H790M722,110H746L760,168H790"
    out = (f'<path d="{wires}" fill="none" stroke="{SLATE}" stroke-width="2"/>'
           f'<path d="{wires}" fill="none" stroke="{RED}" stroke-width="2.5" stroke-dasharray="14 40"><animate attributeName="stroke-dashoffset" dur="1.6s" repeatCount="indefinite" values="54;0"/></path>')
    for x, y, s in nodes:
        w = text_width(s, 15, "bold") + 28
        out += f'<path d="{chamfer(x - w / 2, y - 17, w, 34, 8)}" fill="{IRON}" stroke="{RED}" stroke-width="1.5"/>' + text(x, y + 5, s, 15, FOG, "bold", "middle")
    return f'<g transform="translate(6,30)">{out}</g>'


# ---------- stack ----------
STACK = [("FRONTEND", [("typescript", "TypeScript"), ("react", "React"), ("threedotjs", "Three.js"), ("vite", "Vite")]),
         ("BACKEND", [("nodedotjs", "Node.js"), ("hono", "Hono"), ("sqlite", "SQLite"), ("drizzle", "Drizzle")]),
         ("AI", [("claude", "Claude Code"), ("googlegemini", "Gemini"), ("modelcontextprotocol", "MCP"), ("meta", "Meta Graph")]),
         ("TOOLING", [("pnpm", "pnpm"), ("vitest", "Vitest"), ("git", "Git"), ("githubactions", "Actions")])]


def stack():
    body = ""
    for r, (group, items) in enumerate(STACK):
        y = 28 + r * 62
        body += f'<path d="M34,{y + 12}v22" stroke="{RED}" stroke-width="3"/>' + text(48, y + 29, group, 16, RED, "bold", spacing=2)
        for i, (icon, label) in enumerate(items):
            x = 178 + i * 174
            body += (f'<path d="{chamfer(x, y, 164, 46, 10)}" fill="{IRON}" stroke="{STEEL}"/>'
                     f'<path transform="translate({x + 14},{y + 12}) scale(.92)" d="{ICONS[icon]}" fill="{FOG}"/>' + text(x + 48, y + 29, label, 16, FOG))
    save("stack.svg", panel(284, body, "; ".join(f"{g}: {', '.join(l for _, l in i)}" for g, i in STACK)))


if __name__ == "__main__":
    header(); vigil(); typing(); divider(); footer(); stack()
    button("facebook", "Facebook", "facebook")
    button("instagram", "Instagram", "instagram")
    button("email", "Email", "gmail")
    project("delebanana", "01", "CREATOR", "A marketing agency staffed by AI",
            ["Eight-room 3D office, live agent state", "Research, scripts, short video, publishing", "Reels to Facebook and Instagram"],
            ["TypeScript", "React Three Fiber", "Hono", "SQLite"], shot("delebanana", 400, -20, 500),
            "delebanana: a marketing agency staffed by AI agents in a 3D office")
    project("bflow", "02", "CONTRIBUTOR / BY QXBAO", "Multi-agent software delivery",
            ["Built its 3D office and staff behaviors", "Built the Director chat and launcher", "Specs, tests and approvals at every step"],
            ["TypeScript", "Three.js", "SQLite"], shot("bflow", 400, -20, 500),
            "bflow by qxbao: multi-agent software delivery; Dele built the 3D office and Director")
    project("bint", "03", "CONTRIBUTOR / BY QXBAO", "Meta-harness for coding agents",
            ["Set up CI: lint, race tests, builds", "One layer over Claude Code, Codex and more", "Task manager with human review gates"],
            ["Go", "GitHub Actions"], pipeline(),
            "bint by qxbao: meta-harness and task manager for coding agents; Dele set up its CI")
