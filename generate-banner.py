#!/usr/bin/env python3
"""
Generate every graphic on the profile: the boot banner, the four system cards,
the credentials panel and the contact buttons.

    python3 generate-banner.py

Standard library only. Text is drawn as vector outlines (assets/glyphs.json),
so it looks identical on every machine, with no font installed.
Edit the CONTENT section, run the script, commit the result.
"""

import base64
import json
import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"

# ═════════════════════════════ CONTENT (edit me) ═════════════════════════════

NAME = "Ogwang Gift Gideon"
TITLE = "Systems engineer"
HEADLINE = ["I work out how things tick, connecting", "the dots until everything lights up."]
HOST = "Andromeda-43"
USER = "gideon"

BOOT_LOG = [  # (tag, message)
    ("OK", "Booting Andromeda-43"),
    ("OK", "Mounted /systems/acadex (live in a school)"),
    ("OK", "Started utter.service (about 9x real time)"),
    ("..", "Loading motio.service (in development)"),
    ("OK", "Mounted /systems/nextract"),
    ("OK", "Reached target: gideon.target"),
]

COMMANDS = [  # (command, output, typo) typo = (typed_wrong, characters_kept)
    ("whoami", "I ship from interface to database to deployment. Kampala, Uganda.", ("whoamme", 5)),
    ("cat motto.txt", "Systems that outlast motivation.", None),
    ("stack --list", "TypeScript, Python, Next.js, React, FastAPI, Prisma, PostgreSQL, Linux", None),
]

CARDS = [
    dict(file="card-acadex", image="acadex.jpg", links=("Live app", ), name="Acadex", status="Live", tone="live",
         body=["School management: records,", "grades, attendance and fees."],
         proof="Running in a live school",
         stack="Next.js, TypeScript, Tailwind, PostgreSQL", motif="grid"),
    dict(file="card-utter", image="utter.png", links=("Code", ), name="UTTER", status="Working on Linux", tone="live",
         body=["Speak, get editable text for", "your coding agent. Audio", "never leaves memory."],
         proof="About 9x real time, no GPU",
         stack="Python, GTK4, sherpa-onnx, Whisper", motif="wave"),
    dict(file="card-motio", image=None, links=(), name="MOTIO", status="In development", tone="dev",
         body=["Hand-gesture control from", "21 tracked landmarks."],
         proof="Fully local, no telemetry",
         stack="Python, OpenCV, MediaPipe, React", motif="hand"),
    dict(file="card-nextract", image="nextract.png", links=("Code", ), name="Nextract", status="Shipped", tone="done",
         body=["Video and audio extraction", "and archiving, on desktop."],
         proof="Local-first by design",
         stack="Tauri, FastAPI, Next.js, yt-dlp", motif="extract"),
]

CERTS = [  # (name, issuer and date)
    ("Associate Data Scientist", "DataCamp, Aug 2026"),
    ("Associate Data Analyst", "DataCamp, Aug 2026"),
    ("SQL Associate", "DataCamp, Aug 2026"),
    ("AI Fundamentals", "DataCamp, Sep 2026"),
    ("GitHub Foundations", "Microsoft, Sep 2026"),
    ("Next.js App Router", "Vercel, Aug 2025"),
]
DEGREE = "BSc Computer Science, Victoria University. Year 2, expected 2028."
LEARNING = "Now learning machine learning, computer vision and system design."
NEXT_UP = "Next up: robotics."

LINK_BUTTONS = [  # (file, label) drawn under each card; "" = nothing to link yet
    ("link-live", "Live app"),
    ("link-code", "Code"),
    ("link-none", ""),
]

BUTTONS = [  # (file, label)
    ("btn-portfolio", "iamgideon.dev"),
    ("btn-linkedin", "LinkedIn"),
    ("btn-x", "@OgwangGift"),
    ("btn-email", "Email me"),
]

# ══════════════════════════════════ LOOK ═════════════════════════════════════

NIGHT, PLUM, LINE = "#15111d", "#241f31", "#3d3846"
AMBER, PAPER, DUST, LIVE = "#ffa348", "#f6f5f4", "#a8a3b5", "#8ff0a4"

# ═════════════════════════════════ ENGINE ════════════════════════════════════

FONTS = json.loads((ASSETS / "glyphs.json").read_text(encoding="utf-8"))


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


class Svg:
    def __init__(self, w, h, label):
        self.w, self.h, self.label = w, h, label
        self.body, self.css, self.used = [], [], {}

    def add(self, markup):
        self.body.append(markup)

    def width(self, s, font, size):
        f = FONTS[font]
        return sum(f["glyphs"][c][0] for c in s) * size / f["upm"]

    def text(self, x, y, s, font="code", size=16, fill=PAPER, anchor="start", attrs=""):
        f = FONTS[font]
        if anchor != "start":
            x -= self.width(s, font, size) * (1 if anchor == "end" else 0.5)
        k = size / f["upm"]
        uses, pen = [], 0
        for c in s:
            adv, d = f["glyphs"][c]
            if d:
                gid = f"{font}{ord(c)}"
                self.used[gid] = d
                uses.append(f'<use href="#{gid}" x="{pen}"/>')
            pen += adv
        self.add(f'<g transform="translate({x:.1f},{y:.1f}) scale({k:.5f},{-k:.5f})" '
                 f'fill="{fill}" {attrs}>{"".join(uses)}</g>')
        return x + pen * k

    def render(self):
        defs = "".join(f'<path id="{i}" d="{d}"/>' for i, d in sorted(self.used.items()))
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{esc(self.label)}">\n'
                f'<title>{esc(self.label)}</title>\n<style>{"".join(self.css)}</style>\n'
                f'<defs>{defs}</defs>\n' + "\n".join(self.body) + "\n</svg>\n")

    def save(self, path):
        path.write_text(self.render(), encoding="utf-8")
        print(f"  {path.relative_to(ROOT)}  {path.stat().st_size / 1024:.0f} KB")


# ── Andromeda ────────────────────────────────────────────────────────────────

def galaxy(svg, cx, cy, radius):
    rng = random.Random(43)
    svg.add('<defs><radialGradient id="core">'
            '<stop offset="0" stop-color="#fff6e6" stop-opacity=".95"/>'
            '<stop offset=".18" stop-color="#ffc078" stop-opacity=".7"/>'
            f'<stop offset=".5" stop-color="{AMBER}" stop-opacity=".16"/>'
            f'<stop offset="1" stop-color="{AMBER}" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="halo">'
            '<stop offset="0" stop-color="#8a6fd0" stop-opacity=".38"/>'
            '<stop offset="1" stop-color="#8a6fd0" stop-opacity="0"/></radialGradient></defs>')
    stars = []
    for i in range(1100):  # two logarithmic spiral arms
        t = rng.random() ** 0.8
        r = 14 + t * radius
        a = math.log(r / 14) * 2.35 + (i % 2) * math.pi + rng.gauss(0, 0.26 + 0.12 * (1 - t))
        r += rng.gauss(0, 7)
        warm = rng.random() < 0.75 - t
        col = rng.choice(["#ffd8a8", AMBER] if warm else [PAPER, "#c9bcff", "#99c1f1"])
        size = rng.choice([0.7, 0.9, 1.1, 1.4]) * (1.9 if rng.random() < 0.02 else 1)
        op = max(0.18, 0.95 - t * 0.65 + rng.uniform(-0.15, 0.15))
        stars.append(f'<circle cx="{r * math.cos(a):.1f}" cy="{r * math.sin(a):.1f}" '
                     f'r="{size:.1f}" fill="{col}" opacity="{min(op, 1):.2f}"/>')
    svg.add(f'<g transform="translate({cx},{cy}) rotate(-24) scale(1,.42)">'
            f'<circle r="{radius * 1.15}" fill="url(#halo)"/>'
            f'<g class="spin">{"".join(stars)}</g>'
            f'<circle r="{radius * 0.5}" fill="url(#core)"/></g>')
    field = []
    for _ in range(110):  # background stars, a few of them twinkling
        x, y = rng.uniform(12, 988), rng.uniform(48, 350)
        tw = f' class="tw" style="animation-delay:{rng.uniform(0, 5):.1f}s"' if rng.random() < 0.18 else ""
        field.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rng.choice([0.6, 0.8, 1.1])}" '
                     f'fill="{PAPER}" opacity=".45"{tw}/>')
    svg.add("".join(field))


# ── Banner ───────────────────────────────────────────────────────────────────

def banner():
    W, H = 1000, 640
    svg = Svg(W, H, f"{NAME}, {TITLE.lower()}. {' '.join(HEADLINE)} Motto: systems that outlast motivation.")
    # Resting state (no animation, or reduced motion) is the finished picture.
    svg.css.append(
        ".on{animation:on .1s linear both}"
        "@keyframes on{from{opacity:0}to{opacity:1}}"
        ".during{opacity:0;animation-name:during;animation-timing-function:linear}"
        "@keyframes during{from{opacity:1}to{opacity:1}}"
        ".boot{opacity:0;animation:boot 2.9s linear}"
        "@keyframes boot{0%,84%{opacity:1}100%{opacity:0}}"
        ".spin{animation:spin 260s linear infinite}"
        "@keyframes spin{to{transform:rotate(360deg)}}"
        ".tw{animation:tw 4s ease-in-out infinite}"
        "@keyframes tw{50%{opacity:.08}}"
        ".blink{animation:blink 1.1s steps(1) infinite}"
        "@keyframes blink{50%{opacity:0}}"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    )
    svg.add(f'<clipPath id="win"><rect width="{W}" height="{H}" rx="12"/></clipPath>')
    svg.add('<g clip-path="url(#win)">')
    svg.add(f'<rect width="{W}" height="{H}" fill="{NIGHT}"/>')

    galaxy(svg, 752, 200, 245)

    # Identity
    svg.text(40, 138, NAME, "head", 54)
    svg.text(40, 196, TITLE, "head", 44, AMBER)
    for i, line in enumerate(HEADLINE):
        svg.text(42, 248 + i * 30, line, "code", 19, PAPER)

    # Terminal
    svg.add(f'<rect x="20" y="340" width="960" height="280" rx="10" fill="{PLUM}" '
            f'fill-opacity=".96" stroke="{LINE}"/>')

    rng = random.Random(42)
    t, y = 3.0, 376

    def on(at):
        return f'class="on" style="animation-delay:{at:.2f}s"'

    def during(a, b):
        return f'class="during" style="animation-delay:{a:.2f}s;animation-duration:{b - a:.2f}s"'

    def prompt(y, at):
        x = 42
        for s, col in ((USER, LIVE), ("@", PAPER), (HOST, LIVE), (":", PAPER), ("~", "#62a0ea"), ("$ ", PAPER)):
            x = svg.text(x, y, s, "bold", 17, col, attrs=on(at))
        return x

    cw = svg.width("m", "code", 17)
    for cmd, out, typo in COMMANDS:
        x0 = prompt(y, t)
        t += 0.22
        # Keystrokes as (time, visible text) states
        states, buf = [(t, "")], ""

        def key(ch, delay):
            nonlocal t, buf
            t += delay
            buf = buf[:-1] if ch is None else buf + ch
            states.append((t, buf))

        first, keep = typo if typo else (cmd, len(cmd))
        for ch in first:
            key(ch, rng.uniform(0.05, 0.12))
        if typo:
            t += 0.38
            for _ in range(len(first) - keep):
                key(None, 0.08)
            t += 0.12
            for ch in cmd[keep:]:
                key(ch, rng.uniform(0.07, 0.11))
        enter = t + 0.28

        # Each character cell is shown from when it is typed until it is deleted
        live = {}
        for at, text in states:
            for i in [i for i in live if i >= len(text) or text[i] != live[i][0]]:
                ch, start = live.pop(i)
                svg.text(x0 + i * cw, y, ch, "code", 17, attrs=during(start, at))
            for i, ch in enumerate(text):
                live.setdefault(i, (ch, at))
        for i, (ch, start) in live.items():
            svg.text(x0 + i * cw, y, ch, "code", 17, attrs=on(start))
        for n, (at, text) in enumerate(states):
            end = states[n + 1][0] if n + 1 < len(states) else enter
            svg.add(f'<rect x="{x0 + len(text) * cw:.1f}" y="{y - 14}" width="9" height="18" '
                    f'fill="{AMBER}" {during(at, end)}/>')

        t = enter
        y += 28
        motto = cmd.startswith("cat")
        svg.text(42, y, out, "bold" if motto else "code", 17 if motto else 15.5,
                 AMBER if motto else "#c9d9f5", attrs=on(t))
        y += 40
        t += 0.3

    x0 = prompt(y, t)
    svg.add(f'<g {on(t)}><rect class="blink" x="{x0:.1f}" y="{y - 14}" width="9" height="18" fill="{AMBER}"/></g>')

    # Boot screen: covers everything, then fades to reveal the page
    svg.add('<g class="boot">')
    svg.add(f'<rect width="{W}" height="{H}" fill="{NIGHT}"/>')
    at = 0.15
    for i, (tag, msg) in enumerate(BOOT_LOG):
        yy = 86 + i * 34
        ok = tag == "OK"
        svg.text(40, yy, f"[ {tag} ]", "bold", 17, LIVE if ok else AMBER, attrs=on(at))
        svg.text(132, yy, msg, "code", 17, PAPER, attrs=on(at))
        at += 0.3 if i else 0.4
    svg.add("</g>")

    # Title bar stays above the boot screen
    svg.add(f'<rect width="{W}" height="36" fill="#2d2a3d"/>')
    svg.text(22, 23, f"{USER}@{HOST}", "code", 13, DUST)
    for dx, shape in ((916, "M-5 0H5"), (942, "M-5-5H5V5H-5Z"), (968, "M-5-5L5 5M5-5L-5 5")):
        svg.add(f'<path transform="translate({dx},18)" d="{shape}" fill="none" stroke="{DUST}" '
                'stroke-width="1.6" stroke-linecap="round"/>')
    svg.add("</g>")
    svg.add(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="12" fill="none" stroke="{LINE}"/>')
    svg.save(ROOT / "terminal-banner.svg")
    print(f"  banner finishes typing at {t:.1f}s")


# ── System cards ─────────────────────────────────────────────────────────────

def motif(svg, kind, x, y, scale):
    """A small drawing that says what the system does."""
    rng = random.Random(7)
    svg.add(f'<g transform="translate({x},{y}) scale({scale})">')
    bold = 2 if scale < 1 else 1
    if kind == "grid":  # attendance register
        for r in range(6):
            for c in range(7):
                p = rng.random()
                col, op = (AMBER, 1) if p > 0.82 else (DUST, 0.45 if p > 0.25 else 0.18)
                svg.add(f'<rect x="{c * 17}" y="{r * 17}" width="12" height="12" rx="2" fill="{col}" opacity="{op}"/>')
    elif kind == "wave":  # speech
        for i in range(20):
            h = 8 + abs(math.sin(i * 0.72) * math.sin(i * 0.21 + 0.6)) * 92
            svg.add(f'<rect x="{i * 6}" y="{52 - h / 2:.1f}" width="3.4" height="{h:.1f}" rx="1.7" '
                    f'fill="{AMBER if 5 <= i <= 14 else DUST}"/>')
    elif kind == "hand":  # MediaPipe 21-landmark hand
        pts = [(58, 108), (36, 96), (21, 79), (11, 64), (2, 51),
               (38, 58), (32, 36), (28, 20), (25, 6),
               (57, 54), (57, 28), (57, 12), (57, -3),
               (75, 58), (79, 35), (82, 20), (84, 7),
               (90, 68), (99, 52), (105, 40), (110, 29)]
        chains = [[0, 1, 2, 3, 4], [0, 5, 6, 7, 8], [9, 10, 11, 12], [13, 14, 15, 16],
                  [0, 17, 18, 19, 20], [5, 9, 13, 17]]
        for ch in chains:
            svg.add(f'<polyline points="{" ".join(f"{pts[i][0]},{pts[i][1]}" for i in ch)}" fill="none" '
                    f'stroke="{DUST}" stroke-width="{1.6 * bold}" opacity=".7"/>')
        for i, (px, py) in enumerate(pts):
            tip = i in (4, 8, 12, 16, 20)
            svg.add(f'<circle cx="{px}" cy="{py}" r="{(4.5 if tip else 3) * (1.5 if bold > 1 else 1)}" fill="{AMBER if tip else PAPER}"/>')
    else:  # pull a file out of a stream
        for i, w in enumerate((112, 88, 100)):
            svg.add(f'<rect x="{(112 - w) / 2}" y="{i * 13}" width="{w}" height="7" rx="3.5" fill="{DUST}" opacity=".45"/>')
        svg.add(f'<path d="M56 44V82M40 68L56 84L72 68" fill="none" stroke="{AMBER}" stroke-width="6" '
                'stroke-linecap="round" stroke-linejoin="round"/>')
        svg.add(f'<path d="M18 86V104H94V86" fill="none" stroke="{PAPER}" stroke-width="4" '
                'stroke-linecap="round" stroke-linejoin="round"/>')
    svg.add("</g>")


def data_uri(path):
    mime = "image/jpeg" if path.suffix == ".jpg" else "image/png"
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


def picture(svg, c, x, y, w, h):
    """The project picture, framed. No screenshot yet means a large drawing."""
    svg.add(f'<clipPath id="pic"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8"/></clipPath>')
    svg.add('<g clip-path="url(#pic)">')

    def place(px, py, pw, ph):
        svg.add(f'<image x="{px}" y="{py}" width="{pw}" height="{ph}" '
                f'preserveAspectRatio="xMidYMid meet" href="{data_uri(ASSETS / "img" / c["image"])}"/>')

    if c["image"] == "acadex.jpg":  # a light web page fills the frame
        svg.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fafafa"/>')
        place(x + 8, y, w - 16, h)
    else:
        svg.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{NIGHT}"/>')
        if c["image"] == "utter.png":  # the working part of the app window
            place(x, y, w, h)
        elif c["image"]:  # an app icon
            for r in (140, 108):
                svg.add(f'<circle cx="{x + w / 2}" cy="{y + h / 2}" r="{r}" fill="none" stroke="{LINE}"/>')
            place(x + w / 2 - 80, y + h / 2 - 80, 160, 160)
        else:
            for gx in range(x + 24, x + w, 24):
                for gy in range(y + 24, y + h, 24):
                    svg.add(f'<circle cx="{gx}" cy="{gy}" r="1" fill="{LINE}"/>')
            motif(svg, c["motif"], x + w / 2 - 106, y + 24, 1.9)
            svg.text(x + w / 2, y + h - 22, "UI in progress", "code", 15, DUST, anchor="middle")
    svg.add("</g>")
    svg.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="none" stroke="{LINE}" stroke-width="1.5"/>')


def card(c):
    W, H = 500, 540
    svg = Svg(W, H, f"{c['name']} ({c['status']}). {' '.join(c['body'])} {c['proof']}.")
    svg.add(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12" fill="{PLUM}" stroke="{LINE}" stroke-width="2"/>')
    motif(svg, c["motif"], 26, 24, 0.4)
    svg.text(82, 58, c["name"], "head", 34)
    tone = {"live": LIVE, "dev": AMBER, "done": DUST}[c["tone"]]
    end = W - 28
    svg.text(end, 52, c["status"], "code", 15, tone, anchor="end")
    dot = end - svg.width(c["status"], "code", 15) - 13
    if c["tone"] == "dev":
        svg.add(f'<circle cx="{dot:.0f}" cy="47" r="4.5" fill="none" stroke="{tone}" stroke-width="2"/>')
    else:
        svg.add(f'<circle cx="{dot:.0f}" cy="47" r="5.5" fill="{tone}"/>')
    picture(svg, c, 24, 86, 452, 290)
    for i, line in enumerate(c["body"]):
        svg.text(28, 408 + i * 23, line, "code", 15.5, DUST)
    svg.text(28, 486, c["proof"], "head", 21, AMBER)
    svg.add(f'<path d="M28 502H{W - 28}" stroke="{LINE}"/>')
    svg.text(28, 525, c["stack"], "code", 13.5, PAPER)
    svg.save(ASSETS / f"{c['file']}.svg")


def link_button(file, label):
    """A full-width slot under a card, so the two columns stay aligned."""
    W, H = 500, 56
    svg = Svg(W, H, label or "No public link yet")
    if label:
        svg.add(f'<rect x="1.5" y="3" width="{W - 3}" height="{H - 8}" rx="10" fill="{PLUM}" stroke="{AMBER}" stroke-width="2"/>')
        svg.text(W / 2, 37, label, "head", 23, PAPER, anchor="middle")
    else:
        svg.add(f'<rect x="1.5" y="3" width="{W - 3}" height="{H - 8}" rx="10" fill="{PLUM}" stroke="{LINE}" stroke-width="2"/>')
        svg.text(W / 2, 36, "No public link yet", "code", 16, DUST, anchor="middle")
    svg.save(ASSETS / f"{file}.svg")


# ── Credentials and contact buttons ──────────────────────────────────────────

def credentials():
    W, H = 1000, 364
    svg = Svg(W, H, "Certifications: " + "; ".join(f"{n} ({i})" for n, i in CERTS) + f". {DEGREE} {LEARNING} {NEXT_UP}")
    svg.add(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12" fill="{PLUM}" stroke="{LINE}" stroke-width="2"/>')
    svg.text(36, 56, "Certified", "head", 30)
    for i, (name, who) in enumerate(CERTS):
        x, y = 36 + (i % 3) * 322, 102 + (i // 3) * 68
        svg.add(f'<rect x="{x}" y="{y - 16}" width="4" height="42" rx="2" fill="{AMBER}"/>')
        svg.text(x + 18, y, name, "head", 20)
        svg.text(x + 18, y + 24, who, "code", 14, DUST)
    svg.add(f'<path d="M36 232H{W - 36}" stroke="{LINE}"/>')
    svg.text(36, 266, DEGREE, "code", 17, PAPER)
    svg.text(36, 300, LEARNING, "code", 17, AMBER)
    svg.text(36, 334, NEXT_UP, "code", 17, AMBER)
    svg.save(ASSETS / "credentials.svg")


def button(file, label):
    W, H = 240, 60
    svg = Svg(W, H, label)
    svg.add(f'<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="10" fill="{PLUM}" stroke="{AMBER}" stroke-width="2"/>')
    svg.text(W / 2, 38, label, "head", 23, PAPER, anchor="middle")
    svg.save(ASSETS / f"{file}.svg")


if __name__ == "__main__":
    print("Generating:")
    banner()
    for c in CARDS:
        card(c)
    for b in LINK_BUTTONS:
        link_button(*b)
    credentials()
    for b in BUTTONS:
        button(*b)
