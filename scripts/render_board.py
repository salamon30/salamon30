"""Draws the departure board on my profile: a header, one clickable row per project, a footer.

  python scripts/render_board.py         # everything
  python scripts/render_board.py --live  # only the live row, run daily by .github/workflows/live-row.yml

Every row is its own SVG, because links inside an SVG do not work on GitHub: the README wraps each
image in a link. Each piece has a wide and a phone version. Text is readable before, between and
without the animations.
"""

import json
import random
import sys
import urllib.request
from datetime import date
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "board"
AMBER, TEXT, DIM, BG, LINE = "#ffc83d", "#f6f3ea", "#9aa4b2", "#11151b", "#4a5462"
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
LOOP, STEPS = 18, 6  # seconds per loop, letters shown while a flap turns
NAME_LEN = 17
# Written by my flight bot whenever it sends a long-haul deal
LAST_DEAL = "https://raw.githubusercontent.com/salamon30/flight-deal-alert/main/state/last_deal.json"

# file, flight, name (max 17 characters), result, what it is. Flight numbers match recepuzun.vercel.app/projects
ROWS = [
    ("turbofan", "RU 101", "Turbofan Copilot", "RMSE 41.9 → 14.2 cycles", "Engine life prediction and a repair agent"),
    ("car", "RU 102", "In-Car Assistant", "Prompt fix: 86 → 90 of 90", "LLM tested from clean text to noisy speech"),
    ("rag", "RU 103", "Medical Paper QA", "Right page: 0.45 → 0.90", "Cited answers, or “I don’t know”"),
    ("flights", "RU 110", "Flight Deal Alert", "About 27,000 routes", "Telegram message when a fare drops"),
    ("helmet", "RU 105", "Helmet Detection", "94.9% mAP@50", "YOLOv8s, FastAPI and Docker"),
    ("sensor", "RU 111", "Sensor Anomaly", "95% F1", "Finds faults without labelled data"),
    ("portfolio", "RU 113", "This Portfolio", "24 of 24 test questions", "Site assistant with cited answers"),
]


def text(x, y, s, size=14, fill=TEXT, weight=400, anchor="start", extra="") -> str:
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}" {extra}>{escape(s)}</text>')


def flaps(s: str, length: int, x: float, y: float, w: float, h: float, seed: str, start: float = 0) -> str:
    """Split-flap letters. Each turns through random letters, then shows the real one, left to right."""
    rnd, out, gap = random.Random(seed), "", w * 0.1
    for i, c in enumerate(s.upper().ljust(length)):
        left, mid, base = x + i * w, x + i * w + (w - gap) / 2, y + h * 0.5 + w * 0.29
        out += f'<rect x="{left:.1f}" y="{y}" width="{w - gap:.1f}" height="{h}" rx="3" fill="#262d37"/>'
        if c != " ":
            delay = start + i * 0.07
            for k in range(STEPS):
                out += (f'<text x="{mid:.1f}" y="{base:.1f}" class="f t" '
                        f'style="animation-delay:{delay + k * 0.075:.3f}s">{rnd.choice(LETTERS)}</text>')
            out += f'<text x="{mid:.1f}" y="{base:.1f}" class="f r" style="animation-delay:{delay:.3f}s">{c}</text>'
        out += f'<rect x="{left:.1f}" y="{y + h / 2 - 0.5}" width="{w - gap:.1f}" height="1" fill="#0b0e12" opacity=".55"/>'
    return out


def svg(width: int, height: int, label: str, body: str, size: float, shape: str = "", css: str = "") -> str:
    one, turn = 100 * 0.075 / LOOP, 100 * 0.075 * STEPS / LOOP
    style = (f'text{{font-family:-apple-system,"Segoe UI",Helvetica,Arial,sans-serif}}'
             f'.f{{font:600 {size}px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;text-anchor:middle;fill:{TEXT}}}'
             f'.t{{opacity:0;animation:t {LOOP}s step-end infinite}}.r{{animation:r {LOOP}s step-end infinite}}'
             f'@keyframes t{{0%{{opacity:1}}{one:.3f}%,100%{{opacity:0}}}}'
             f'@keyframes r{{0%{{opacity:0}}{turn:.3f}%,100%{{opacity:1}}}}{css}'
             f'@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}.plane{{display:none}}}}')
    shape = shape or f'<rect width="{width}" height="{height}" fill="{BG}"/>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" '
            f'aria-label="{escape(label, quote=True)}"><style>{style}</style>{shape}{body}</svg>\n')


def route(x1: float, x2: float, y: float, size: float) -> str:
    """My own route, Istanbul to Bavaria, with a plane on it."""
    path = f"M{x1} {y}Q{(x1 + x2) / 2} {y - 44} {x2} {y}"
    plane = ('<path class="plane" d="M11 0L2 -2.500L-3 -9H-5.500L-3 -2.200L-8 -1.800L-10 -4.500H-11.500L-10.500 0'
             'L-11.500 4.500H-10L-8 1.800L-3 2.200L-5.500 9H-3L2 2.500Z" '
             f'fill="{AMBER}"><animateMotion dur="9s" repeatCount="indefinite" rotate="auto" path="{path}"/></path>')
    return (f'<path d="{path}" fill="none" stroke="#5b6878" stroke-width="1.5" stroke-dasharray="3 5"/>'
            f'<circle cx="{x1}" cy="{y}" r="4" fill="{TEXT}"/><circle cx="{x2}" cy="{y}" r="4" fill="{TEXT}"/>'
            f'{text(x1, y + 22, "Istanbul", size, DIM)}{text(x2, y + 22, "Bavaria", size, DIM, 400, "end")}{plane}')


def header(phone: bool) -> str:
    label = ("Recep Ulaş Uzun. I build AI systems and measure whether they work. "
             "M.Eng. AI for Smart Sensors and Actuators, THD Deggendorf.")
    if phone:
        body = (flaps("Recep Ulaş", 10, 16, 22, 36.8, 46, "a") + flaps("Uzun", 10, 16, 74, 36.8, 46, "b", 0.5)
                + text(16, 152, "I build AI systems and measure", 18, TEXT, 600)
                + text(16, 176, "whether they work.", 18, TEXT, 600)
                + text(16, 202, "M.Eng. AI for Smart Sensors & Actuators,", 14, DIM) + text(16, 221, "THD Deggendorf", 14, DIM)
                + route(20, 380, 282, 14))
        w, h, size = 400, 322, 27
    else:
        body = (flaps("Recep Ulaş Uzun", 15, 28, 30, 52.4, 66, "a")
                + text(28, 138, "I build AI systems and measure whether they work.", 20, TEXT, 600)
                + text(28, 163, "M.Eng. AI for Smart Sensors & Actuators, THD Deggendorf", 15, DIM)
                + route(560, 808, 168, 14)
                + text(28, 220, "Flight", 13, DIM) + text(96, 220, "Project", 13, DIM) + text(478, 220, "Result", 13, DIM))
        w, h, size = 840, 232, 38
    shape = f'<path d="M0 {h}V16Q0 0 16 0H{w - 16}Q{w} 0 {w} 16V{h}Z" fill="{BG}"/>'
    return svg(w, h, label, body, size, shape)


def row(i: int, item: tuple, phone: bool) -> str:
    slug, flight, name, result, what = item
    assert len(name) <= NAME_LEN, name
    start = 0.25 * (i + 1)
    if phone:
        body = (f'<path d="M0 .5H400" stroke="{LINE}"/>' + flaps(name, NAME_LEN, 16, 14, 21.7, 32, slug, start)
                + text(16, 68, result, 15, AMBER, 600) + text(384, 68, flight, 13, DIM, 400, "end")
                + text(16, 88, what, 14, DIM))
        return svg(400, 102, f"{name}. {result}. {what}.", body, 17)
    body = (f'<path d="M0 .5H840" stroke="{LINE}"/>' + text(28, 35, flight, 14, DIM)
            + flaps(name, NAME_LEN, 96, 13, 21.4, 33, slug, start)
            + text(478, 27, result, 15, AMBER, 600) + text(478, 46, what, 14, DIM))
    return svg(840, 59, f"{name}. {result}. {what}.", body, 17)


def live_row(phone: bool, deal: dict) -> str:
    found = date.fromisoformat(deal["found"])
    price = f"€{deal['price_eur']:,} {'one way' if deal['one_way'] else 'return'}"
    cities = f"{deal['from']} → {deal['to']}"
    if len(cities) > 34:
        cities = cities[:33].rstrip() + "…"
    item = ("live", "Live", "Last Deal Found", price, f"{cities}, {found.day} {found:%b}")
    return row(len(ROWS), item, phone)


def footer(phone: bool) -> str:
    w, h = (400, 84) if phone else (840, 62)
    css = "@keyframes b{50%{opacity:.25}}.lamp{animation:b 1.600s ease-in-out infinite}"
    lamp = f'<circle class="lamp" cx="{24 if phone else 36}" cy="31" r="6" fill="{AMBER}"/>'
    said = "Open to working student roles in AI"
    body = (f'<path d="M0 .5H{w}" stroke="{LINE}"/>' + lamp
            + text(42 if phone else 56, 36.5, said, 17, TEXT, 600)
            + (text(42, 60, "Bavaria, available now", 14, DIM) if phone
               else text(812, 36, "Bavaria, available now", 14, DIM, 400, "end")))
    shape = f'<path d="M0 0H{w}V{h - 16}Q{w} {h} {w - 16} {h}H16Q0 {h} 0 {h - 16}Z" fill="{BG}"/>'
    return svg(w, h, f"{said}. Bavaria, available now.", body, 17, shape, css)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    with urllib.request.urlopen(LAST_DEAL, timeout=30) as r:
        last_deal = json.loads(r.read())
    for phone, end in ((False, ""), (True, "-phone")):
        (OUT / f"live{end}.svg").write_text(live_row(phone, last_deal))
        if "--live" in sys.argv:
            continue
        (OUT / f"header{end}.svg").write_text(header(phone))
        (OUT / f"footer{end}.svg").write_text(footer(phone))
        for i, item in enumerate(ROWS):
            (OUT / f"{item[0]}{end}.svg").write_text(row(i, item, phone))
