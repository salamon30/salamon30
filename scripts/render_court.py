"""Draws the tennis-themed images on my profile, each in a wide and a phone version.

  GH_TOKEN=... python scripts/render_court.py

court/rally.svg uses my real GitHub contributions and is redrawn daily by .github/workflows/court.yml.
"""

import json
import math
import os
import urllib.request
from collections import Counter
from datetime import date
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "court"
LOGIN = "salamon30"
CLAY, GRASS, HARD, NIGHT = "#b9532f", "#2f6b3f", "#2a5f9e", "#12372a"
BALL, WHITE, SOFT = "#dff04a", "#ffffff", "#ffffffcc"
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
FULL = ("January February March April May June July August September October November December").split()


def text(x, y, s, size=15, fill=WHITE, weight=400, anchor="start") -> str:
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}">{escape(str(s))}</text>')


def svg(w: int, h: int, label: str, body: str, fill: str = "", css: str = "") -> str:
    back = f'<rect width="{w}" height="{h}" fill="{fill}"/>' if fill else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" '
            f'aria-label="{escape(label, quote=True)}"><style>text{{font-family:"Avenir Next","Segoe UI",Helvetica,'
            f'Arial,sans-serif}}{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
            f'<defs><clipPath id="c"><rect width="{w}" height="{h}" rx="16"/></clipPath></defs>'
            f'<g clip-path="url(#c)">{back}{body}</g></svg>\n')


def animate(attr: str, values: list[float], seconds: float) -> str:
    return (f'<animate attributeName="{attr}" dur="{seconds}s" repeatCount="indefinite" '
            f'values="{";".join(f"{v:.1f}" for v in values)}"/>')


def court(x: float, width: float, net: float, height: float, reach: float) -> str:
    """A court seen from above, cropped at the edges, with a rally going on. Proportions are the real ones."""
    m = width / 10.97  # pixels per metre
    left, right, service = x + 1.37 * m, x + 9.6 * m, 6.4 * m
    lines = (f'M{x} 0V{height}M{x + width} 0V{height}M{left} 0V{height}M{right} 0V{height}'
             f'M{left} {net - service}H{right}M{left} {net + service}H{right}M{x + width / 2} {net - service}V{net + service}')
    # where the ball is hit (beyond the edges), and where it bounces in between
    hits = [(0.30, -1), (0.72, 1), (0.22, -1), (0.45, 1), (0.80, -1), (0.28, 1)]
    xs, ys, size, shade, marks = [], [], [], [], ""
    for i, (fx, side) in enumerate(hits):
        tx, to = hits[(i + 1) % len(hits)]
        a, b = (x + fx * width, net + side * reach), (x + tx * width, net + to * reach)
        steps = 16
        for k in range(steps):
            t = k / steps
            up = abs(math.sin(math.pi * t / 0.7)) if t < 0.7 else 0.45 * math.sin(math.pi * (t - 0.7) / 0.3)
            xs.append(a[0] + (b[0] - a[0]) * t)
            ys.append(a[1] + (b[1] - a[1]) * t)
            size.append(6 + 4.5 * up)
            shade.append(22 * up)
        marks += (f'<ellipse cx="{a[0] + (b[0] - a[0]) * 0.7:.1f}" cy="{a[1] + (b[1] - a[1]) * 0.7:.1f}" rx="4" ry="7" '
                  f'fill="#8f3c20" opacity=".55"/>')
    for v in (xs, ys, size, shade):
        v.append(v[0])
    secs = 1.15 * len(hits)
    shadow = (f'<ellipse rx="6" ry="6" fill="#5c230f" opacity=".45" cx="{xs[8]:.1f}" cy="{ys[8]:.1f}">'
              f'{animate("cx", [p + s for p, s in zip(xs, shade)], secs)}{animate("cy", [p + s for p, s in zip(ys, shade)], secs)}'
              f'</ellipse>')
    ball = (f'<circle r="8" fill="{BALL}" cx="{xs[8]:.1f}" cy="{ys[8]:.1f}">{animate("cx", xs, secs)}'
            f'{animate("cy", ys, secs)}{animate("r", size, secs)}</circle>')
    return (f'<rect x="{x}" width="{width}" height="{height}" fill="#c96440"/>{marks}'
            f'<path d="{lines}" fill="none" stroke="#fff" stroke-width="3"/>{shadow}'
            f'<path d="M{x - 14} {net}H{x + width + 14}" stroke="#2b1a12" stroke-width="5"/>'
            f'<path d="M{x - 14} {net - 2}H{x + width + 14}" stroke="#fff" stroke-width="2"/>{ball}')


def hero(phone: bool) -> str:
    label = "Recep Ulaş Uzun. I build AI systems and measure whether they work."
    if phone:
        body = (court(50, 300, 392, 560, 172) + f'<rect width="400" height="244" fill="{CLAY}"/>'
                + text(24, 66, "Recep Ulaş", 46, WHITE, 800) + text(24, 116, "Uzun", 46, WHITE, 800)
                + text(24, 156, "I build AI systems and measure", 19, WHITE, 600) + text(24, 180, "whether they work.", 19, WHITE, 600)
                + text(24, 208, "M.Eng. AI for Smart Sensors & Actuators,", 15, SOFT) + text(24, 228, "THD Deggendorf", 15, SOFT))
        return svg(400, 540, label, body, CLAY)
    body = (court(542, 250, 155, 310, 179)
            + text(36, 102, "Recep Ulaş", 62, WHITE, 800) + text(36, 166, "Uzun", 62, WHITE, 800)
            + text(36, 214, "I build AI systems and measure", 21, WHITE, 600) + text(36, 241, "whether they work.", 21, WHITE, 600)
            + text(36, 272, "M.Eng. AI for Smart Sensors & Actuators, THD Deggendorf", 15.5, SOFT))
    return svg(840, 310, label, body, CLAY)


def contributions() -> list[tuple[date, int]]:
    query = ('{user(login:"%s"){contributionsCollection{contributionCalendar{weeks{contributionDays'
             '{date contributionCount}}}}}}' % LOGIN)
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": query}).encode(),
                                 {"Authorization": f"Bearer {os.environ['GH_TOKEN']}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        weeks = json.loads(r.read())["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [(date.fromisoformat(d["date"]), d["contributionCount"]) for w in weeks for d in w["contributionDays"]]


def longest_streak(days: list[tuple[date, int]]) -> int:
    best = run = 0
    for _, n in days:
        run = run + 1 if n else 0
        best = max(best, run)
    return best


def rally(phone: bool, days: list[tuple[date, int]]) -> str:
    """One bounce per month: the ball goes as high as the month was busy."""
    per = Counter()
    for d, n in days:
        per[(d.year, d.month)] += n
    months = sorted(per)[-12:]
    counts = [per[m] for m in months]
    total, top = sum(counts), max(max(counts), 1)
    busiest = months[counts.index(max(counts))]
    w, h = (400, 400) if phone else (840, 330)
    x0, floor, high = (20, 340, 150) if phone else (36, 272, 140)
    step = (w - 2 * x0) / 12
    trail, labels, xs, ys = "", "", [], []
    tick = 0.045  # seconds between animation points
    for i, (m, n) in enumerate(zip(months, counts)):
        peak = 7 + high * n / top
        a, mid, b = x0 + i * step, x0 + (i + 0.5) * step, x0 + (i + 1) * step
        trail += f"M{a:.1f} {floor}Q{mid:.1f} {floor - 2 * peak:.1f} {b:.1f} {floor}"
        k = max(4, round(0.95 * math.sqrt(peak / (7 + high)) / tick))  # a higher ball is in the air longer
        for j in range(k):
            t = j / k
            xs.append(a + (b - a) * t)
            ys.append(floor - 4 * peak * t * (1 - t) - 8)
        labels += text(mid, floor + 24, MONTHS[m[1] - 1][:1] if phone else MONTHS[m[1] - 1], 14, SOFT, 400, "middle")
        if n:
            labels += text(mid, floor - peak - 18, n, 14 if phone else 16, WHITE, 700, "middle")
    xs.append(w - x0)
    ys.append(floor - 8)
    secs = round(len(xs) * tick, 1)
    ball = (f'<circle r="8" cx="{w - x0}" cy="{floor - 8}" fill="{BALL}">{animate("cx", xs, secs)}{animate("cy", ys, secs)}</circle>')
    floor_line = f'<path d="M{x0} {floor}H{w - x0}" stroke="#fff" stroke-width="3"/>'
    path = f'<path d="{trail}" fill="none" stroke="{BALL}" stroke-opacity=".5" stroke-width="2" stroke-dasharray="2 6" stroke-linecap="round"/>'
    facts = [f"Busiest month: {FULL[busiest[1] - 1]}", f"Longest streak: {longest_streak(days)} days"]
    title = f"{total} contributions in 12 months"
    if phone:
        head = (text(20, 46, title, 21, WHITE, 800) + text(20, 72, "One bounce per month. Higher means busier.", 15, SOFT)
                + text(20, 106, facts[0], 15, BALL, 600) + text(20, 128, facts[1], 15, BALL, 600))
    else:
        head = (text(36, 52, title, 28, WHITE, 800) + text(36, 78, "One bounce per month. Higher means busier.", 15.5, SOFT)
                + text(804, 48, facts[0], 15.5, BALL, 600, "end") + text(804, 72, facts[1], 15.5, BALL, 600, "end"))
    return svg(w, h, f"{title} on GitHub. {facts[0]}. {facts[1]}.", head + path + floor_line + labels + ball, NIGHT)


def vision() -> str:
    """A detector finding a helmet and a person."""
    return ('<path d="M112 92a26 26 0 0 1 52 0z" fill="#fff"/><path d="M106 92h64" stroke="#fff" stroke-width="5" stroke-linecap="round"/>'
            '<path d="M119 98a19 19 0 0 0 38 0z" fill="#f1b89f"/><path d="M98 146q4-28 40-28t40 28z" fill="#e7936f"/>'
            f'<g class="box"><rect x="98" y="58" width="80" height="42" fill="none" stroke="{BALL}" stroke-width="3"/>'
            f'<rect x="98" y="40" width="58" height="18" fill="{BALL}"/>{text(103, 53.5, "helmet", 13, "#2b1a12", 700)}</g>')


def language() -> str:
    """A question, then an answer with its source."""
    return ('<rect x="24" y="36" width="150" height="34" rx="10" fill="#ffffff33"/>' + text(36, 58, "Is this in the papers?", 13)
            + f'<g class="answer"><rect x="76" y="84" width="172" height="54" rx="10" fill="#fff"/>'
            f'{text(88, 106, "Yes, and here is", 13, "#173d22", 600)}{text(88, 125, "where:", 13, "#173d22", 600)}'
            f'<rect x="136" y="112" width="54" height="18" rx="5" fill="{BALL}"/>{text(163, 125.5, "page 4", 12.5, "#173d22", 700, "middle")}</g>')


def sensors() -> str:
    """A sensor signal with one fault in it."""
    pts = []
    for i in range(0, 225, 5):
        y = 98 + 9 * math.sin(i / 9) + 5 * math.sin(i / 3.7)
        if 140 <= i <= 155:
            y = {140: 78, 145: 48, 150: 56, 155: 84}[i]
        pts.append(f"{24 + i} {y:.1f}")
    return (f'<path class="line" d="M{"L".join(pts)}" fill="none" stroke="#fff" stroke-width="2.5" stroke-linejoin="round"/>'
            f'<g class="fault"><circle cx="170" cy="52" r="17" fill="none" stroke="{BALL}" stroke-width="3"/>'
            f'{text(194, 50, "fault", 13.5, BALL, 700)}</g>')


SURFACES = [
    (CLAY, "Clay", "Computer vision", ["Detection models with YOLOv8,", "from raw images to a running app"], vision),
    (GRASS, "Grass", "LLM systems", ["RAG and tool-calling agents,", "tested before I trust them"], language),
    (HARD, "Hard", "Sensor data", ["Fault detection and remaining life", "of machines, with reasons shown"], sensors),
]
SURFACE_CSS = (
    ".box{animation:box 5s ease-out infinite;transform-origin:138px 80px}"
    "@keyframes box{0%,12%{opacity:0;transform:scale(1.35)}22%,94%{opacity:1;transform:none}100%{opacity:0}}"
    ".answer{animation:ans 6s ease-out infinite}"
    "@keyframes ans{0%,18%{opacity:0;transform:translateY(10px)}28%,94%{opacity:1;transform:none}100%{opacity:0}}"
    ".line{stroke-dasharray:420;animation:line 6s linear infinite}@keyframes line{0%{stroke-dashoffset:420}55%,100%{stroke-dashoffset:0}}"
    ".fault{animation:fault 6s ease-out infinite}@keyframes fault{0%,42%{opacity:0}48%,95%{opacity:1}100%{opacity:0}}")


def surfaces(phone: bool) -> str:
    body = ""
    for i, (color, _, title, lines, draw) in enumerate(SURFACES):
        x, y = (0, i * 252) if phone else (i * 284, 0)
        w = 400 if phone else 272
        inner = f'<g transform="translate({64 if phone else 0} 0)">{draw()}</g>'
        body += (f'<g transform="translate({x} {y})"><rect width="{w}" height="240" rx="16" fill="{color}"/>'
                 f'<path d="M0 160H{w}" stroke="#fff" stroke-width="3"/>{inner}'
                 f'{text(20, 190, title, 20, WHITE, 800)}{text(20, 211, lines[0], 14, "#ffffffe6")}'
                 f'{text(20, 229, lines[1], 14, "#ffffffe6")}</g>')
    label = "What I work on: " + "; ".join(f"{t}, {' '.join(ls)}" for _, _, t, ls, _ in SURFACES)
    return svg(400 if phone else 840, 744 if phone else 240, label, body, "", SURFACE_CSS)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    days = contributions()
    for phone, end in ((False, ""), (True, "-phone")):
        (OUT / f"hero{end}.svg").write_text(hero(phone))
        (OUT / f"rally{end}.svg").write_text(rally(phone, days))
        (OUT / f"surfaces{end}.svg").write_text(surfaces(phone))
