"""Static graphics: banner, buttons, project cards, stack.

Run after editing text or shapes:  python scripts/art.py
The rock itself comes from stone.py.
"""
import json

from common import ASH, FOG, INK, IRON, RED, ROOT, SLATE, STEEL, W, embed, panel, save, svg, text, text_width

ICONS = json.loads((ROOT / "assets/icons.json").read_text())


def header():
    h = 350
    pulse = '<animate attributeName="opacity" dur="9s" repeatCount="indefinite" calcMode="spline" keyTimes="0;.5;1" keySplines=".4 0 .6 1;.4 0 .6 1" values="0;.5;0"/>'
    body = (f'<image width="{W}" height="{h}" xlink:href="{embed("header.jpg")}"/>'
            f'<image width="{W}" height="{h}" opacity="0" xlink:href="{embed("ember.png")}">{pulse}</image>'
            + text(67, 262, "Quang Anh Nguyen", 22, FOG, "medium")
            + text(67, 288, "AI agents, 3D offices, automation", 17, ASH))
    save("header.svg", svg(W, h, body, "Dele, carved into black rock beside a fractured bat with red light in its cracks"))


def button(name, label, icon):
    w, h = 46 + round(text_width(label, 17, "medium")) + 18, 44
    body = (f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" fill="{INK}" stroke="{STEEL}"/>'
            f'<path transform="translate(16,13) scale(.75)" d="{ICONS[icon]}" fill="{ASH}"/>' + text(46, 28, label, 17, FOG, "medium"))
    save(f"btn-{name}.svg", svg(w, h, body, label))


# ---------- projects ----------
def project(slug, role, tagline, points, stack, visual, title):
    h = 270
    body = visual + (
        text(34, 44, role, 16, ASH) + text(32, 92, slug, 46, FOG, "medium") + text(34, 122, tagline, 19, FOG)
        + "".join(text(34, 158 + i * 24, p, 16.5, ASH) for i, p in enumerate(points))
        + f'<path d="M34,{h - 42}v14" stroke="{RED}" stroke-width="2"/>' + text(44, h - 30, ", ".join(stack), 16, FOG))
    defs = ('<linearGradient id="reveal"><stop offset="0" stop-color="#000"/><stop offset=".75" stop-color="#fff"/></linearGradient>'
            f'<mask id="r"><rect x="380" width="520" height="{h}" fill="url(#reveal)"/></mask>'
            # the screenshots are red duotones: turn them into dim greys and hold back the white labels
            '<filter id="ash" color-interpolation-filters="sRGB"><feColorMatrix values=".36 .06 0 0 0  .36 .06 0 0 0  .375 .06 0 0 0  0 0 0 1 0"/></filter>')
    save(f"project-{slug}.svg", panel(h, body, title, defs=defs))


def shot(slug):
    return f'<g mask="url(#r)"><image x="380" y="-10" width="520" height="322" filter="url(#ash)" preserveAspectRatio="xMidYMid slice" xlink:href="{embed(slug + ".jpg")}"/></g>'


def pipeline():
    """What was contributed to bint: lint, race tests, then builds for three platforms."""
    nodes = [(566, 135, "lint"), (678, 135, "test -race"), (812, 77, "linux"), (812, 135, "macos"), (812, 193, "windows")]
    out = f'<path d="M566,135H812M746,135V77H812M746,135V193H812" fill="none" stroke="{SLATE}"/>'
    for x, y, s in nodes:
        w = text_width(s, 16) + 28
        out += f'<rect x="{x - w / 2:.1f}" y="{y - 17.5}" width="{w:.1f}" height="35" fill="{IRON}" stroke="{SLATE}"/>' + text(x, y + 5, s, 16, FOG, anchor="middle")
    return out


# ---------- stack ----------
STACK = [("Frontend", [("typescript", "TypeScript"), ("react", "React"), ("threedotjs", "Three.js"), ("vite", "Vite")]),
         ("Backend", [("nodedotjs", "Node.js"), ("hono", "Hono"), ("sqlite", "SQLite"), ("drizzle", "Drizzle")]),
         ("AI", [("claude", "Claude Code"), ("googlegemini", "Gemini"), ("modelcontextprotocol", "MCP"), ("meta", "Meta Graph")]),
         ("Tooling", [("pnpm", "pnpm"), ("vitest", "Vitest"), ("git", "Git"), ("githubactions", "Actions")])]


def stack():
    body = ""
    for r, (group, items) in enumerate(STACK):
        y = 10 + r * 58
        if r:
            body += f'<path d="M34,{y + .5}H866" stroke="{STEEL}"/>'
        body += text(34, y + 35, group, 17, ASH)
        for i, (icon, label) in enumerate(items):
            x = 186 + i * 176
            body += f'<path transform="translate({x},{y + 19}) scale(.84)" d="{ICONS[icon]}" fill="{ASH}"/>' + text(x + 32, y + 35, label, 17, FOG)
    save("stack.svg", panel(252, body, "; ".join(f"{g}: {', '.join(l for _, l in i)}" for g, i in STACK)))


if __name__ == "__main__":
    header()
    stack()
    button("facebook", "Facebook", "facebook")
    button("instagram", "Instagram", "instagram")
    button("email", "Email", "gmail")
    project("delebanana", "Creator", "A marketing agency staffed by AI",
            ["Eight-room 3D office, live agent state", "Research, scripts, short video, publishing", "Reels to Facebook and Instagram"],
            ["TypeScript", "React Three Fiber", "Hono", "SQLite"], shot("delebanana"),
            "delebanana: a marketing agency staffed by AI agents in a 3D office")
    project("bflow", "Contributor, by qxbao", "Multi-agent software delivery",
            ["Built its 3D office and staff behaviors", "Built the Director chat and launcher", "Specs, tests and approvals at every step"],
            ["TypeScript", "Three.js", "SQLite"], shot("bflow"),
            "bflow by qxbao: multi-agent software delivery; Dele built the 3D office and Director")
    project("bint", "Contributor, by qxbao", "Meta-harness for coding agents",
            ["Set up CI: lint, race tests, builds", "One layer over Claude Code, Codex and more", "Task manager with human review gates"],
            ["Go", "GitHub Actions"], pipeline(),
            "bint by qxbao: meta-harness and task manager for coding agents; Dele set up its CI")
