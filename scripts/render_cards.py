#!/usr/bin/env python3
"""Render the organisation README cards into profile/cards/.

Colours and fonts match mimirnest.com. Cards are shown through <img>, so they only
use inline CSS and embedded fonts. No dependencies:  python scripts/render_cards.py
Edit the data lists below when the site changes, then run again.
"""
import base64
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "fonts"
OUT = ROOT / "profile" / "cards"

PAPER, INK, MUTED, RULE = "#f5f7f4", "#14171c", "#59606a", "#e3e7eb"
BLUE, SKY, YELLOW, WHITE = "#087bcb", "#29a9f5", "#ffd34e", "#ffffff"
DIM = "#8b929c"  # secondary text on ink
W = 880          # GitHub's README column

SERIF = "Fraunces, Georgia, serif"
SANS = "Inter, system-ui, sans-serif"
MONO = "'JetBrains Mono', ui-monospace, Menlo, monospace"

FACES = {
    "serif": ("Fraunces", 600, "fraunces-600.woff2", "woff2"),
    "sans": ("Inter", 400, "inter-400.woff", "woff"),
    "sans-b": ("Inter", 600, "inter-600.woff", "woff"),
    "mono": ("JetBrains Mono", 400, "jbmono-400.woff", "woff"),
    "mono-b": ("JetBrains Mono", 700, "jbmono-700.woff", "woff"),
}

# ---- content (from mimirnest.com) ------------------------------------------
TICKETS = [  # the three that rotate in the hero
    ("INC-142", "SEV-2", ["Retry storm sails", "through the rate limiter"], "race", "medium", 45),
    ("INC-229", "SEV-1", ["Customers are seeing", "another company's dashboard"], "cache", "medium", 35),
    ("INC-251", "SEV-1", ["Forged webhooks marked", "invoices as paid"], "security", "medium", 35),
]
INCIDENTS = [  # the open queue
    ("INC-229", 1, "Customers are seeing another company's dashboard", "cache", "medium", 35),
    ("INC-251", 1, "Forged webhooks marked invoices as paid", "security", "medium", 35),
    ("INC-288", 1, "Payouts sent twice, failed payouts silently dropped", "race", "hard", 60),
    ("INC-142", 2, "Retry storm sails through the rate limiter", "race", "medium", 45),
    ("INC-118", 3, "Nightly CRM export is missing customers", "off-by-one", "easy", 20),
    ("INC-163", 3, "Customer invoices are off by a cent", "money", "easy", 25),
]

CSS = """
@keyframes rise{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
@keyframes drop{0%{opacity:0;transform:translateY(-28px) rotate(3deg)}70%{opacity:1;transform:translateY(4px) rotate(-.5deg)}100%{opacity:1;transform:none}}
@keyframes cycle{0%{opacity:0}3%,30%{opacity:1}33%,100%{opacity:0}}
@keyframes blink{0%,100%{opacity:1}50%{opacity:.2}}
.r{animation:rise .7s cubic-bezier(.2,.7,.2,1) both}
.dr{transform-box:fill-box;transform-origin:center;animation:drop .9s cubic-bezier(.2,.8,.2,1) .35s both}
.t{opacity:0;animation:cycle 15s linear infinite both}
.t0{opacity:1}
.live{animation:blink 1.6s ease-in-out infinite}
@media (prefers-reduced-motion: reduce){.r,.dr,.t,.live{animation:none!important}}
"""


def font_css(keys):
    out = []
    for key in keys:
        family, weight, file, fmt = FACES[key]
        data = base64.b64encode((FONTS / file).read_bytes()).decode()
        out.append(f"@font-face{{font-family:'{family}';font-weight:{weight};"
                   f"src:url(data:font/{fmt};base64,{data}) format('{fmt}')}}")
    return "".join(out)


def save(name, w, h, body, fonts, label):
    OUT.mkdir(parents=True, exist_ok=True)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.3f}" height="{h}" viewBox="0 0 {w:.3f} {h}" '
           f'role="img" aria-label="{escape(label)}"><title>{escape(label)}</title>'
           f"<style>{font_css(fonts)}{CSS}</style>{body}</svg>")
    (OUT / name).write_text(svg, encoding="utf-8")
    print(f"{name}  {len(svg) // 1024} KB")


def text(x, y, s, size, fill, font=SANS, weight=400, extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" {extra}>{escape(s)}</text>')


def rect(x, y, w, h, fill, rx=14, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" {extra}/>'


def raised(x, y, w, h, fill, rx=14, shadow=INK):
    """The site's signature: ink outline with a hard offset shadow."""
    return (rect(x + 4, y + 5, w, h, shadow, rx)
            + rect(x, y, w, h, fill, rx, f'stroke="{INK}" stroke-width="1.5"'))


def delay(s):
    return f'style="animation-delay:{s:.2f}s"'


def grid(w, h):
    return (f'<defs><pattern id="g" width="28" height="28" patternUnits="userSpaceOnUse">'
            f'<path d="M28 0H0V28" fill="none" stroke="{RULE}"/></pattern></defs>'
            + rect(0, 0, w, h, PAPER, 16) + rect(0, 0, w, h, "url(#g)", 16)
            + rect(.5, .5, w - 1, h - 1, "none", 16, f'stroke="{RULE}"'))


def hero():
    h = 514
    b = grid(W, h)
    b += text(42, 61, "Mimir Nest", 28, INK, SERIF, 600)
    b += text(W - 36, 58, "An open-source organisation", 12.5, MUTED, MONO, 400, 'text-anchor="end"')
    b += rect(36, 96, W - 72, 1, RULE, 0)
    b += '<g transform="translate(0 78)">'
    b += (f'<g class="r">{raised(44, 40, 322, 30, YELLOW, 15)}'
          + text(62, 60, "Free and open source engineering practice", 12.5, INK, SANS, 600) + "</g>")
    for i, (line, color) in enumerate([("Build it.", INK), ("Break it.", INK), ("Debug it.", BLUE)]):
        b += f'<g class="r" {delay(.1 + i * .18)}>{text(42, 148 + i * 70, line, 70, color, SERIF, 600)}</g>'
    b += (f'<g class="r" {delay(.7)}>{raised(44, 318, 392, 44, BLUE, 12)}'
          + text(62, 346, "Learn backend engineering by breaking things.", 15.5, WHITE, SANS, 600) + "</g>")
    b += f'<g class="r" {delay(.85)}>' + text(44, 406, "mimirnest.com", 13, INK, MONO, 700)
    b += text(180, 406, "Supported by Mintlify's Open Source Program", 12, MUTED, MONO) + "</g>"

    x, y, tw, th = 494, 78, 340, 238
    b += '<g class="dr">'
    b += raised(x - 28, y - 22, 52, 52, YELLOW, 12) + raised(x + tw - 70, y - 30, 82, 90, BLUE, 12)
    b += rect(x + 5, y + 6, tw, th, BLUE, 16) + rect(x, y, tw, th, INK, 16)
    for i, (inc, sev, title, bug, level, mins) in enumerate(TICKETS):
        t = text(x + 26, y + 40, f"{inc}  {sev}", 13, YELLOW, MONO, 700)
        t += "".join(text(x + 26, y + 76 + j * 24, s, 16, WHITE, MONO, 700) for j, s in enumerate(title))
        t += text(x + 26, y + 142, f"bug class: {bug}", 13, DIM, MONO)
        t += text(x + 26, y + 166, f"difficulty: {level}, {mins} min", 13, SKY, MONO)
        b += f'<g class="t t{i}" style="animation-delay:{i * 5 - (15 if i else 0)}s">{t}</g>'
    b += rect(x + 26, y + 188, tw - 52, 1, "#2c313a", 0)
    b += text(x + 26, y + 216, "Take the ticket →", 13, WHITE, MONO, 700)
    b += "</g>"
    b += f'<g class="r" {delay(1.0)}>' + rect(494, 342, 8, 8, "#2f8538", 2, 'class="live"')
    b += text(512, 350, "6 incidents open, all run in your browser", 11.5, MUTED, MONO) + "</g>"
    b += "</g>"
    save("hero.svg", W, h + 12, b, ["serif", "sans", "sans-b", "mono", "mono-b"],
         "Mimir Nest. Build it. Break it. Debug it. Free and open source engineering practice: "
         "learn backend engineering by breaking things.")


def column(i, n, gap=12):
    """Card width plus left offset, so n images at 100/n % tile with equal gaps."""
    slot = W / n
    width = (W - gap * (n - 1)) / n
    left = i * (width + gap) - i * slot
    return slot, width, left


ICONS = {  # 18 x 18 line icons
    "globe": '<circle cx="9" cy="9" r="8"/><path d="M1 9h16M9 1c3 3 3 13 0 16M9 1c-3 3-3 13 0 16"/>',
    "branch": '<circle cx="4" cy="3.5" r="2.2"/><circle cx="4" cy="14.5" r="2.2"/><circle cx="14" cy="5" r="2.2"/><path d="M4 6v6M14 7.5c0 4-5 3-9 5"/>',
    "repo": '<path d="M3 15V3a2 2 0 012-2h10v13H5a2 2 0 000 3h10v-3"/>',
    "book": '<path d="M9 4C7 2 4 2 1 3v12c3-1 6-1 8 1 2-2 5-2 8-1V3c-3-1-6-1-8 1zM9 4v12"/>',
    "issue": '<circle cx="9" cy="9" r="8"/><circle cx="9" cy="9" r="1.6"/>',
    "plus": '<circle cx="9" cy="9" r="8"/><path d="M9 5v8M5 9h8"/>',
    "mail": '<rect x="1" y="3" width="16" height="12" rx="2"/><path d="M2 5l7 5 7-5"/>',
    "out": '<path d="M5 13L13 5M6 5h7v7"/>',
}


def button(i, n, name, label, fill, color, icon):
    slot, w, left = column(i, n)
    bw = w - 6
    tw = len(label) * 8.1  # close enough to centre icon + label at 15px
    x = (bw - tw - 28) / 2 + 1
    mark = (f'<g transform="translate({x:.1f} 15)" fill="none" stroke="{color}" stroke-width="1.7" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICONS[icon]}</g>')
    body = (f'<g transform="translate({left:.3f} 0)">{raised(1, 1, bw, 46, fill, 12)}{mark}'
            + text(f"{x + 28:.1f}", 30, label, 15, color, SANS, 600) + "</g>")
    save(f"btn-{name}.svg", slot, 62, body, ["sans-b"], label)


def repo(i, name, title, lines, meta):
    slot, w, left = column(i, 2)
    b = raised(1, 1, w - 6, 150, WHITE, 16)
    b += (f'<g transform="translate(24 24)" fill="none" stroke="{BLUE}" stroke-width="1.7" '
          f'stroke-linejoin="round">{ICONS["repo"]}</g>')
    b += text(52, 39, title, 18, BLUE, MONO, 700)
    b += "".join(text(24, 74 + j * 22, s, 14, MUTED) for j, s in enumerate(lines))
    b += text(24, 130, meta, 12, INK, MONO)
    save(f"repo-{name}.svg", slot, 168, f'<g transform="translate({left:.3f} 0)">{b}</g>',
         ["sans", "mono", "mono-b"], f"{title}: {' '.join(lines)}")


def way(i, name, title, accent, lines):
    slot, w, left = column(i, 4)
    b = raised(1, 1, w - 6, 112, WHITE, 14) + rect(20, 20, 28, 6, accent, 3)
    b += text(20, 56, title, 19, INK, SERIF, 600)
    b += "".join(text(20, 80 + j * 19, s, 12.5, MUTED) for j, s in enumerate(lines))
    save(f"way-{name}.svg", slot, 130, f'<g transform="translate({left:.3f} 0)">{b}</g>',
         ["serif", "sans"], f"{title}: {' '.join(lines)}")


def step(i, name, title, status, lines):
    slot, w, left = column(i, 3)
    fill, fg, sub = {"build": (WHITE, INK, MUTED), "break": (PAPER, INK, MUTED),
                     "debug": (BLUE, WHITE, "#e3f2fc")}[name]
    if status == "Planned":
        box = rect(1, 1, w - 6, 170, fill, 16, f'stroke="{MUTED}" stroke-width="1.5" stroke-dasharray="6 5"')
    else:
        box = raised(1, 1, w - 6, 170, fill, 16)
    b = box + text(22, 50, title, 32, fg, SERIF, 600)
    chip = YELLOW if status == "Planned" else INK
    b += rect(w - 94, 24, 70, 24, chip, 12)
    b += text(w - 59, 40, status, 11, INK if status == "Planned" else WHITE, MONO, 700, 'text-anchor="middle"')
    b += "".join(text(22, 90 + j * 22, s, 14, sub) for j, s in enumerate(lines))
    save(f"step-{name}.svg", slot, 190, f'<g transform="translate({left:.3f} 0)">{b}</g>',
         ["serif", "sans", "mono-b"], f"{title} ({status.lower()}): {' '.join(lines)}")


def arena():
    top, row = 66, 44
    h = top + row * len(INCIDENTS) + 14
    b = rect(.5, .5, W - 1, h - 1, INK, 16, 'stroke="#3d444d"')
    b += text(28, 41, "Incident queue", 23, WHITE, SERIF, 600)
    b += text(W - 28, 39, "Hidden tests grade your patch", 12, DIM, MONO, 400, 'text-anchor="end"')
    for i, (inc, sev, title, bug, level, mins) in enumerate(INCIDENTS):
        y = top + i * row
        g = rect(28, y, W - 56, 1, "#2c313a", 0)
        g += rect(28, y + 11, 54, 22, YELLOW if sev == 1 else "none", 6,
                  "" if sev == 1 else f'stroke="{YELLOW if sev == 2 else DIM}"')
        g += text(55, y + 26, f"SEV-{sev}", 11, INK if sev == 1 else (YELLOW if sev == 2 else DIM), MONO, 700,
                  'text-anchor="middle"')
        g += text(98, y + 27, inc, 12, DIM, MONO)
        g += text(172, y + 27, title, 14.5, WHITE)
        g += text(604, y + 27, bug, 12, SKY, MONO)
        g += text(W - 28, y + 27, f"{level}, {mins} min", 12, DIM, MONO, 400, 'text-anchor="end"')
        b += f'<g class="r" {delay(.15 + i * .09)}>{g}</g>'
    label = "Bug Squash Arena incident queue. " + " ".join(f"{i}: {t}." for i, _, t, *_ in INCIDENTS)
    save("arena.svg", W, h + 12, b, ["serif", "sans", "mono", "mono-b"], label)


def area(i, name, title, accent, lines, planned=False):
    slot, w, left = column(i % 2, 2)
    if planned:
        box = rect(1, 1, w - 6, 134, PAPER, 16, f'stroke="{MUTED}" stroke-width="1.5" stroke-dasharray="6 5"')
    else:
        box = raised(1, 1, w - 6, 134, WHITE, 16)
    b = box + rect(24, 27, 16, 16, accent, 4, f'stroke="{INK}" stroke-width="1.5"')
    b += text(52, 43, title, 23, INK, SERIF, 600)
    if planned:
        b += rect(w - 98, 23, 74, 24, YELLOW, 12)
        b += text(w - 61, 39, "Planned", 11, INK, MONO, 700, 'text-anchor="middle"')
    b += "".join(text(24, 80 + j * 22, s, 14, MUTED) for j, s in enumerate(lines))
    save(f"area-{name}.svg", slot, 152, f'<g transform="translate({left:.3f} 0)">{b}</g>',
         ["serif", "sans", "mono-b"], f"{title}: {' '.join(lines)}")


if __name__ == "__main__":
    hero()
    button(0, 3, "website", "Visit mimirnest.com", BLUE, WHITE, "globe")
    button(1, 3, "contribute", "Contribute", YELLOW, INK, "branch")
    button(2, 3, "repos", "Explore repositories", WHITE, INK, "repo")
    button(0, 3, "guide", "Read the guide", YELLOW, INK, "book")
    button(1, 3, "issues", "Browse open issues", WHITE, INK, "issue")
    button(2, 3, "new-issue", "Suggest an idea", WHITE, INK, "plus")
    button(0, 3, "linkedin", "LinkedIn", WHITE, INK, "out")
    button(1, 3, "x", "Follow on X", WHITE, INK, "out")
    button(2, 3, "email", "Email us", WHITE, INK, "mail")
    repo(0, "platform", "mimir-nest", ["The platform: Bug Squash Arena, system", "design canvas and interview preparation."], "JavaScript, MIT license")
    repo(1, "profile", ".github", ["This page, and the organisation's shared", "GitHub configuration."], "Organisation profile")
    way(0, "code", "Code", BLUE, ["Fix bugs and", "build features."])
    way(1, "content", "Content", YELLOW, ["Courses, roadmaps", "and project ideas."])
    way(2, "docs", "Docs", INK, ["Make setup and", "guides clearer."])
    way(3, "design", "Design", "#2f8538", ["Interface and", "accessibility."])
    step(0, "build", "Build", "Live", ["Design real systems on a", "canvas: load balancers,", "caches, queues, workers."])
    step(1, "break", "Break", "Planned", ["A traffic simulator floods", "your design until it fails,", "where you can see it."])
    step(2, "debug", "Debug", "Live", ["Fix planted bugs in services", "you have never seen, then", "read why they happened."])
    arena()
    area(0, "design", "System design", BLUE, ["Problems on an interactive canvas, a guide,", "and a bank of 500+ questions."])
    area(1, "prep", "Interview prep", YELLOW, ["Placement DSA, plus non-technical", "preparation for seven roles."])
    area(2, "paths", "Learning paths", INK, ["Paths for each backend primitive, with", "curated courses and project ideas."])
    area(3, "interview", "Mimir Interview", WHITE, ["A mock interview built from your own", "GitHub repository."], planned=True)
