"""Graphics that depend on GitHub data: stats.svg and city.svg.

Needs GITHUB_TOKEN. The daily workflow runs this:  python scripts/live.py
"""
import datetime as dt
import json
import os
import random
import urllib.request

from common import ASH, BLOOD, EMBER, FOG, INK, IRON, RED, SLATE, STEEL, W, bat, emblem, panel, save, text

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
        body += (f'<path d="M{x},34v58" stroke="{RED}" stroke-width="3"/>' + text(x + 14, 66, f"{n:,}", 36, FOG, "bold")
                 + text(x + 14, 90, label, 16, ASH))
    # contributions per week, whole year
    base, top = 236, 146
    totals = [sum(d["contributionCount"] for d in w) for w in weeks]
    peak, step = max(max(totals), 1), 832 / len(totals)
    body += text(34, 130, "Contributions per week, last 12 months", 15, ASH)
    body += f'<path d="M34,{base + .5}H866" stroke="{SLATE}"/>'
    seen = None
    for i, (n, w) in enumerate(zip(totals, weeks)):
        x, height = 34 + i * step, n / peak * (base - top)
        if n:
            body += f'<rect x="{x + 1.5:.1f}" y="{base - height:.1f}" width="{step - 3:.1f}" height="{height:.1f}" fill="{RED}"/>'
        if n == peak:
            body += text(x + step / 2, base - height - 7, n, 15, FOG, "bold", "middle")
        month = dt.date.fromisoformat(w[0]["date"])
        if month.month != seen and month.day <= 7 and i < len(totals) - 2:
            body += text(x, base + 20, month.strftime("%b"), 14, ASH)
            seen = month.month
    save("stats.svg", panel(274, body, "Last 12 months: " + ", ".join(f"{n} {label}" for n, label in tiles)))


def rain(rng, h, n):
    """Two sheets of rain, each drawn twice so the fall repeats without a jump."""
    out = ""
    for k, (count, length, dur, alpha) in enumerate([(n, 26, 1.1, .20), (n // 2, 40, .8, .28)]):
        d = "".join(f"M{x},{y}l{-length * .16:.1f},{length}" for x, y in ((rng.randint(0, W + 60), rng.randint(0, h)) for _ in range(count)))
        out += (f'<g stroke="#ff9aa4" stroke-width="{.8 + k * .3:.1f}" opacity="{alpha}"><animateTransform attributeName="transform" type="translate" '
                f'dur="{dur}s" repeatCount="indefinite" from="0,0" to="{-h * .16:.1f},{h}"/><path d="{d}"/>'
                f'<path transform="translate({h * .16:.1f},{-h})" d="{d}"/></g>')
    return out


def signal(x, y, lx, ly):
    """The bat signal: a lamp at (lx, ly) and its disc on the clouds at (x, y)."""
    flick = '<animate attributeName="opacity" dur="9s" repeatCount="indefinite" keyTimes="0;.03;.05;.07;.09;.5;.9;.94;1" values=".15;1;.4;1;.9;1;.9;.15;.15"/>'
    return (f'<g>{flick}<path d="M{lx - 4},{ly}L{x - 50},{y + 12}L{x + 50},{y + 12}L{lx + 4},{ly}Z" fill="url(#beam)"/>'
            f'<ellipse cx="{x}" cy="{y}" rx="92" ry="74" fill="{RED}" opacity=".28" filter="url(#fog)"/>'
            f'<ellipse cx="{x}" cy="{y}" rx="54" ry="46" fill="#e8152d"/>{emblem(x, y - 1, 43)}'
            f'<circle cx="{lx}" cy="{ly}" r="4" fill="#ffd5d9"/></g>')


def city(user):
    """The last 26 weeks as a city block. One lot per day; the height is that day's contributions."""
    weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"][-26:]
    busiest = max(d["contributionCount"] for w in weeks for d in w["contributionDays"])
    peak = max(busiest, 1)
    hw, hh, ox, oy, h = 24, 10.5, 210, 140, 500
    rng = random.Random(7)
    body = "".join(f'<circle cx="{rng.randint(10, 890)}" cy="{rng.randint(12, 170)}" r="{rng.choice([.7, 1, 1.4])}" fill="{ASH}" opacity=".6"/>' for _ in range(46))
    body += "".join(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r * .16:.0f}" fill="{EMBER}" opacity=".75" filter="url(#fog)"><animateTransform attributeName="transform" '
                    f'type="translate" dur="{t}s" repeatCount="indefinite" values="0,0;{m},0;0,0"/></ellipse>' for x, y, r, t, m in [(560, 70, 210, 34, 60), (240, 96, 170, 42, -50)])
    body += signal(450, 88, 330, 300)
    body += bat(150, 330, .5, "#24242a", .5, (50, -26, 9)) + bat(290, 70, .34, "#24242a", .4, (-40, 18, 7)) + bat(96, 236, .28, "#24242a", .36, (36, 20, 6))
    for i, w in enumerate(weeks):
        for day in w["contributionDays"]:
            j = (dt.date.fromisoformat(day["date"]).weekday() + 1) % 7
            n = day["contributionCount"]
            x, y = ox + (i - j) * hw, oy + (i + j) * hh
            z = 3 if not n else 16 + n / peak * 130
            a, b = hw * .86, hh * .86
            left = f"M{x - a:.1f},{y - z:.1f}L{x:.1f},{y + b - z:.1f}V{y + b:.1f}L{x - a:.1f},{y:.1f}Z"
            right = f"M{x + a:.1f},{y - z:.1f}L{x:.1f},{y + b - z:.1f}V{y + b:.1f}L{x + a:.1f},{y:.1f}Z"
            roof = f"M{x:.1f},{y - b - z:.1f}L{x + a:.1f},{y - z:.1f}L{x:.1f},{y + b - z:.1f}L{x - a:.1f},{y - z:.1f}Z"
            if not n:
                body += f'<path d="{left}{right}" fill="{INK}"/><path d="{roof}" fill="{IRON}" stroke="{STEEL}" stroke-width=".6"/>'
                continue
            body += (f'<path d="{left}" fill="#1a1a1f"/><path d="{right}" fill="#0d0d10"/>'
                     f'<path d="{roof}" fill="{BLOOD}" stroke="{RED}" stroke-width="1.6"/>'
                     f'<path d="M{x:.1f},{y + b - z:.1f}V{y + b:.1f}" stroke="{RED}" stroke-width="1" opacity=".7"/>')
            win = ""
            for k in range(int((z - 10) // 11)):
                for side in (-1, 1):
                    for f in (.3, .66):
                        if rng.random() < .55:
                            wx = x + side * a * f
                            wy = y - z + b * (1 - f) + 7 + k * 11
                            win += f"M{wx - 1.8:.1f},{wy + side * .8:.1f}l3.6,{-side * 1.6:.1f}v5l-3.6,{side * 1.6:.1f}z"
            if win:
                blink = (f'<animate attributeName="opacity" dur="{rng.randint(4, 9)}s" repeatCount="indefinite" values="1;.45;1"/>'
                         if rng.random() < .4 else "")
                body += f'<path d="{win}" fill="{RED}">{blink}</path>'
    body += "".join(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="34" fill="{RED}" opacity=".10" filter="url(#fog)"><animateTransform attributeName="transform" '
                    f'type="translate" dur="{t}s" repeatCount="indefinite" values="0,0;{m},0;0,0"/></ellipse>' for x, y, r, t, m in [(330, 330, 260, 26, 70), (650, 420, 280, 31, -80)])
    body += rain(rng, h, 70)
    first, last = weeks[0]["contributionDays"][0]["date"], weeks[-1]["contributionDays"][-1]["date"]
    span = f"{dt.date.fromisoformat(first):%b %Y} to {dt.date.fromisoformat(last):%b %Y}"
    body += (text(866, 48, "CONTRIBUTION CITY", 20, FOG, "bold", "end", 2) + text(866, 72, span, 16, ASH, anchor="end")
             + text(34, h - 50, "One lot per day.", 15, ASH) + text(34, h - 30, f"Tallest tower: {busiest} contribution{'' if busiest == 1 else 's'}.", 15, ASH))
    defs = (f'<filter id="fog" x="-50%" y="-100%" width="200%" height="300%"><feGaussianBlur stdDeviation="22"/></filter>'
            f'<linearGradient id="beam" gradientUnits="userSpaceOnUse" x1="330" y1="300" x2="450" y2="88"><stop stop-color="#ff8a96" stop-opacity=".7"/>'
            f'<stop offset=".25" stop-color="{RED}" stop-opacity=".34"/><stop offset="1" stop-color="{RED}" stop-opacity=".12"/></linearGradient>')
    save("city.svg", panel(h, body, f"Contributions as a city, {span}. Busiest day: {busiest}", defs=defs))


if __name__ == "__main__":
    me = fetch()
    stats(me)
    city(me)
