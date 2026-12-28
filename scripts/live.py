"""Graphics that depend on GitHub data: stats.svg and city.svg.

Needs GITHUB_TOKEN. The daily workflow runs this:  python scripts/live.py
"""
import datetime as dt
import json
import os
import urllib.request

from common import ASH, BLOOD, FOG, INK, IRON, RED, SLATE, STEEL, panel, save, text

LOGIN = os.environ.get("PROFILE_LOGIN", "delesheth")
QUERY = """query($login:String!){user(login:$login){contributionsCollection{totalCommitContributions totalPullRequestContributions
contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""


def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "profile-readme"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if data.get("errors"):
        raise SystemExit(f"GitHub API error: {data['errors']}")
    return data["data"]["user"]


def longest_streak(counts):
    best = run = 0
    for c in counts:
        run = run + 1 if c else 0
        best = max(best, run)
    return best


def stats(user):
    col = user["contributionsCollection"]
    weeks = [w["contributionDays"] for w in col["contributionCalendar"]["weeks"]]
    counts = [d["contributionCount"] for w in weeks for d in w]
    tiles = [(col["contributionCalendar"]["totalContributions"], "contributions"), (col["totalCommitContributions"], "commits"),
             (col["totalPullRequestContributions"], "pull requests"), (sum(c > 0 for c in counts), "active days"),
             (longest_streak(counts), "longest streak")]
    body = ""
    for i, (n, label) in enumerate(tiles):
        x = 34 + i * 168
        body += text(x, 68, f"{n:,}", 40, FOG) + text(x, 92, label, 16, ASH)
    # contributions per week, whole year
    base, top = 240, 160
    totals = [sum(d["contributionCount"] for d in w) for w in weeks]
    peak, step = max(max(totals), 1), 832 / len(totals)
    body += text(34, 138, "Contributions per week, last 12 months", 15, ASH)
    body += f'<path d="M34,{base + .5}H866" stroke="{SLATE}"/>'
    seen = None
    for i, (n, w) in enumerate(zip(totals, weeks)):
        x, height = 34 + i * step, n / peak * (base - top)
        if n:
            body += f'<rect x="{x + 1.5:.1f}" y="{base - height:.1f}" width="{step - 3:.1f}" height="{height:.1f}" fill="{RED if n == peak else SLATE}"/>'
        if n == peak:
            body += text(x + step / 2, base - height - 7, n, 15, FOG, "medium", "middle")
        month = dt.date.fromisoformat(w[0]["date"])
        if month.month != seen and month.day <= 7 and i < len(totals) - 2:
            body += text(x, base + 20, month.strftime("%b"), 14, ASH)
            seen = month.month
    save("stats.svg", panel(280, body, "Last 12 months: " + ", ".join(f"{n} {label}" for n, label in tiles)))


def city(user):
    """The last 26 weeks as blocks of black stone. One lot per day; the height is that day's contributions."""
    weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"][-26:]
    peak = max([d["contributionCount"] for w in weeks for d in w["contributionDays"]] + [1])
    hw, hh, ox, oy, h = 24, 10.5, 210, 140, 490
    body, blocks = "", ""
    for i, w in enumerate(weeks):
        for day in w["contributionDays"]:
            j = (dt.date.fromisoformat(day["date"]).weekday() + 1) % 7
            n = day["contributionCount"]
            x, y = ox + (i - j) * hw, oy + (i + j) * hh
            z = 0 if not n else 12 + n / peak * 134
            a, b = hw * .88, hh * .88
            left = f"M{x - a:.1f},{y - z:.1f}L{x:.1f},{y + b - z:.1f}V{y + b:.1f}L{x - a:.1f},{y:.1f}Z"
            right = f"M{x + a:.1f},{y - z:.1f}L{x:.1f},{y + b - z:.1f}V{y + b:.1f}L{x + a:.1f},{y:.1f}Z"
            roof = f"M{x:.1f},{y - b - z:.1f}L{x + a:.1f},{y - z:.1f}L{x:.1f},{y + b - z:.1f}L{x - a:.1f},{y - z:.1f}Z"
            if not n:
                blocks += f'<path d="{roof}" fill="{INK}" stroke="{IRON}" stroke-width=".8"/>'
            elif n == peak:
                blocks += (f'<path d="{left}" fill="url(#hot)"/><path d="{right}" fill="url(#hotside)"/>'
                           f'<path d="{roof}" fill="{RED}"/>')
                body = (f'<ellipse cx="{x:.1f}" cy="{y - z / 2:.1f}" rx="120" ry="{z / 2 + 60:.0f}" fill="url(#ember)"/>')
            else:
                blocks += (f'<path d="{left}" fill="url(#face)"/><path d="{right}" fill="#0f0f11"/>'
                           f'<path d="{roof}" fill="#55555c"/>')
    defs = (f'<linearGradient id="face" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#36363b"/><stop offset="1" stop-color="#18181a"/></linearGradient>'
            f'<linearGradient id="hot" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{RED}"/><stop offset=".9" stop-color="#22070b"/></linearGradient>'
            f'<linearGradient id="hotside" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BLOOD}"/><stop offset=".8" stop-color="#120507"/></linearGradient>'
            f'<radialGradient id="ember"><stop offset="0" stop-color="{RED}" stop-opacity=".3"/><stop offset="1" stop-color="{RED}" stop-opacity="0"/></radialGradient>'
            '<filter id="grain" x="0" y="0" width="1" height="1" color-interpolation-filters="sRGB"><feTurbulence type="fractalNoise" baseFrequency=".09 .16" numOctaves="4" seed="3"/>'
            '<feColorMatrix values="1.7 0 0 0 .1  1.7 0 0 0 .1  1.7 0 0 0 .1  0 0 0 0 1" result="n"/>'
            '<feComposite in="SourceGraphic" in2="n" operator="arithmetic" k1="1"/></filter>')
    first, last = weeks[0]["contributionDays"][0]["date"], weeks[-1]["contributionDays"][-1]["date"]
    span = f"{dt.date.fromisoformat(first):%b %Y} to {dt.date.fromisoformat(last):%b %Y}"
    body += (f'<g filter="url(#grain)">{blocks}</g>' + text(866, 48, "Contribution city", 22, FOG, "medium", "end")
             + text(866, 72, span, 16, ASH, anchor="end")
             + text(34, h - 52, "One lot per day.", 16, ASH) + text(34, h - 30, f"Tallest tower: {peak} contributions.", 16, ASH))
    save("city.svg", panel(h, body, f"Contributions as a city, {span}. Busiest day: {peak}", defs=defs))


if __name__ == "__main__":
    me = fetch()
    stats(me)
    city(me)
