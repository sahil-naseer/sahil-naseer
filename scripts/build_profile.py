#!/usr/bin/env python3
"""Builds the animated profile pieces (dark + light): terminal card and project cards.

python3 scripts/build_profile.py   -> assets/terminal-*.svg, assets/cards/*-{dark,light}.svg
Pure SVG + CSS. Entrances play once; the small drawings on the cards keep a slow,
quiet loop. Everything stops for viewers who prefer reduced motion.
"""
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SANS = "-apple-system, BlinkMacSystemFont, 'Inter', 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'JetBrains Mono', Menlo, Consolas, monospace"
E = "cubic-bezier(.2,.8,.2,1)"
WIPE = "cubic-bezier(.77,0,.18,1)"
THEMES = {
    "dark": dict(bg="#0d1117", card="#161b22", ink="#f0f6fc", muted="#8b949e", faint="#6e7681",
                 accent="#d4b46a", hair="#30363d", chip="#21262d"),
    "light": dict(bg="#ffffff", card="#f6f8fa", ink="#1f2328", muted="#59636e", faint="#818b98",
                  accent="#9a7b2f", hair="#d1d9e0", chip="#eaeef2"),
}
REDUCED = "@media (prefers-reduced-motion: reduce){*{animation:none!important;opacity:1!important;stroke-dashoffset:0!important;transform:none!important}}"


def wrap(text, n):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > n and cur:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    lines.append(cur)
    return lines


# ---------------------------------------------------------------- terminal card
TERMINAL = [
    ("name", "Sahil Naseer"),
    ("role", "AI + full-stack engineer, co-founder of TAMYIZ"),
    ("base", "Sopore, Kashmir"),
    ("ships", "Clinic platforms · e-commerce · AI support agents"),
    ("stack", "TypeScript · Next.js · Python · FastAPI · Cloudflare"),
    ("now", "Multi-agent systems with Google ADK and Gemini"),
    ("motto", "Understand · Engineer · Integrate · Deploy · Improve"),
]


def terminal(theme):
    c = THEMES[theme]
    W, H = 960, 330
    rows = []
    y0 = 92
    for i, (k, v) in enumerate(TERMINAL):
        y = y0 + i * 30
        d = 0.9 + i * 0.32
        rows.append(
            f'<g class="row" style="animation-delay:{d:.2f}s">'
            f'<text class="k" x="40" y="{y}">{escape(k)}</text>'
            f'<text class="v" x="150" y="{y}">{escape(v)}</text></g>'
        )
    end = 0.9 + len(TERMINAL) * 0.32
    cy = y0 + len(TERMINAL) * 30
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="About Sahil Naseer">
<style>
  .frame{{fill:{c["card"]};stroke:{c["hair"]};stroke-width:1}}
  .bar{{fill:none;stroke:{c["hair"]};stroke-width:1}}
  .dot{{fill:{c["hair"]}}}
  .title{{font:500 12px {MONO};fill:{c["faint"]};letter-spacing:1px}}
  .cmd{{font:500 14px {MONO};fill:{c["ink"]}}}
  .p{{fill:{c["accent"]}}}
  .typed{{animation:type .7s steps(22,end) .3s both}}
  .k{{font:500 14px {MONO};fill:{c["accent"]}}}
  .v{{font:400 14px {MONO};fill:{c["ink"]}}}
  .row{{opacity:0;animation:row .5s {E} both}}
  .cur{{fill:{c["accent"]};animation:blink 1.1s steps(1) {end:.2f}s infinite;opacity:0}}
  .draw{{stroke-dasharray:2600;stroke-dashoffset:2600;animation:draw 1.4s {WIPE} forwards}}
  @keyframes type{{from{{clip-path:inset(0 100% 0 0)}}to{{clip-path:inset(0 0 0 0)}}}}
  @keyframes row{{from{{opacity:0;transform:translateX(-8px)}}to{{opacity:1;transform:none}}}}
  @keyframes blink{{0%{{opacity:1}}50%{{opacity:0}}}}
  @keyframes draw{{to{{stroke-dashoffset:0}}}}
  {REDUCED}
</style>
<rect class="frame draw" x="1" y="1" width="{W-2}" height="{H-2}" rx="12"/>
<line class="bar" x1="1" y1="38" x2="{W-1}" y2="38"/>
<circle class="dot" cx="24" cy="20" r="5"/><circle class="dot" cx="42" cy="20" r="5"/><circle class="dot" cx="60" cy="20" r="5"/>
<text class="title" x="{W/2}" y="24" text-anchor="middle">sahil@github: ~</text>
<g class="typed"><text class="cmd" x="40" y="66"><tspan class="p">❯</tspan> whoami --verbose</text></g>
{''.join(rows)}
<text class="cmd" x="40" y="{cy}"><tspan class="p">❯</tspan></text>
<rect class="cur" x="58" y="{cy-13}" width="9" height="17"/>
</svg>
'''


# ---------------------------------------------------------------- project cards
PROJECTS = [
    dict(slug="clinic", label="CLIENT · LIVE", title="Eternal Polyclinic",
         desc="Clinic booking, reception and lab reports with staff logins and expiring, mobile-verified report links.",
         stack=["Next.js 16", "TypeScript", "D1", "KV"], art="ecg"),
    dict(slug="tamyiz", label="OWN PRODUCT · LIVE", title="TAMYIZ",
         desc="Zero-framework e-book shop with server-set prices, verified Razorpay payments and signed downloads.",
         stack=["JavaScript", "Vite", "Cloudflare", "Razorpay"], art="pages"),
    dict(slug="khala", label="AI · LIVE", title="Khala AI Agents",
         desc="Embeddable support assistant, live on TAMYIZ as Vee, with Gemini fallback and per-client knowledge.",
         stack=["Web Components", "Gemini", "Cloudflare"], art="chat"),
    dict(slug="agents", label="AI · PROTOTYPE", title="TAMYIZ Multi-Agent",
         desc="Ten Google ADK specialists behind FastAPI, with tenant isolation, roles and human approvals.",
         stack=["Python", "FastAPI", "Google ADK"], art="graph"),
]


def art(kind, c, x, y):
    a = c["accent"]
    m = c["faint"]
    if kind == "ecg":
        path = f"M{x},{y+34} h26 l8,-20 l10,44 l10,-56 l8,32 h18 l6,-8 l6,8 h28"
        return (f'<path d="{path}" fill="none" stroke="{c["hair"]}" stroke-width="2" stroke-linejoin="round"/>'
                f'<path class="ecg" d="{path}" fill="none" stroke="{a}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>')
    if kind == "pages":
        out = []
        for i, (dx, rot) in enumerate([(-10, -8), (0, 0), (10, 8)]):
            out.append(f'<g class="pg pg{i}" style="transform-origin:{x+60}px {y+64}px"><rect x="{x+38}" y="{y}" width="44" height="58" rx="3" fill="{c["card"]}" stroke="{a if i == 1 else m}" stroke-width="1.5"/>'
                       f'<line x1="{x+46}" y1="{y+14}" x2="{x+74}" y2="{y+14}" stroke="{m}" stroke-width="1.5"/>'
                       f'<line x1="{x+46}" y1="{y+22}" x2="{x+70}" y2="{y+22}" stroke="{m}" stroke-width="1.5"/>'
                       f'<line x1="{x+46}" y1="{y+30}" x2="{x+66}" y2="{y+30}" stroke="{m}" stroke-width="1.5"/></g>')
        return "".join(out)
    if kind == "chat":
        return (f'<rect x="{x+10}" y="{y+6}" width="90" height="34" rx="12" fill="none" stroke="{m}" stroke-width="1.5"/>'
                f'<rect class="b2" x="{x+30}" y="{y+46}" width="90" height="30" rx="12" fill="none" stroke="{a}" stroke-width="1.5"/>'
                + "".join(f'<circle class="td td{i}" cx="{x+60+i*12}" cy="{y+61}" r="3" fill="{a}"/>' for i in range(3)))
    if kind == "graph":
        pts = [(x+20, y+20), (x+100, y+14), (x+60, y+44), (x+16, y+70), (x+104, y+72)]
        edges = [(0, 2), (1, 2), (2, 3), (2, 4), (0, 3), (1, 4)]
        out = []
        for i, (p, q) in enumerate(edges):
            (x1, y1), (x2, y2) = pts[p], pts[q]
            out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c["hair"]}" stroke-width="1.5"/>')
            out.append(f'<line class="edge" style="animation-delay:{0.6+i*0.12:.2f}s" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{a}" stroke-width="1.5"/>')
        for i, (px, py) in enumerate(pts):
            r = 7 if i == 2 else 5
            out.append(f'<circle class="node" style="animation-delay:{0.4+i*0.08:.2f}s;transform-origin:{px}px {py}px" cx="{px}" cy="{py}" r="{r}" fill="{c["card"]}" stroke="{a if i == 2 else m}" stroke-width="1.5"/>')
        x1, y1 = pts[2]
        out.append(f'<circle class="pulse" cx="{x1}" cy="{y1}" r="7" fill="none" stroke="{a}" stroke-width="1.5" style="transform-origin:{x1}px {y1}px"/>')
        return "".join(out)
    return ""


def card(p, theme):
    c = THEMES[theme]
    W, H = 470, 230
    lines = wrap(p["desc"], 44)
    desc = "".join(f'<text class="d" x="24" y="{104 + i*21}">{escape(l)}</text>' for i, l in enumerate(lines[:3]))
    chips, cx = [], 24
    for s in p["stack"]:
        w = 14 + len(s) * 7.1
        chips.append(f'<g class="chip"><rect x="{cx}" y="{H-46}" width="{w:.0f}" height="24" rx="12" fill="{c["chip"]}"/>'
                     f'<text x="{cx + w/2:.0f}" y="{H-30}" text-anchor="middle">{escape(s)}</text></g>')
        cx += w + 8
    perim = 2 * (W + H)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(p["title"])}: {escape(p["desc"])}">
<style>
  .f{{fill:{c["card"]};stroke:{c["hair"]};stroke-width:1}}
  .fd{{fill:none;stroke:{c["accent"]};stroke-width:1.2;stroke-dasharray:{perim};stroke-dashoffset:{perim};animation:draw 1.6s {WIPE} forwards,fade 1s ease 1.8s forwards}}
  .lb{{font:500 11px {MONO};letter-spacing:2px;fill:{c["accent"]};opacity:0;animation:up .6s {E} .2s both}}
  .t{{font:700 24px {SANS};letter-spacing:-.01em;fill:{c["ink"]};opacity:0;animation:up .7s {E} .35s both}}
  .d{{font:400 14px {SANS};fill:{c["muted"]};opacity:0;animation:up .7s {E} .55s both}}
  .chip text{{font:500 11.5px {MONO};fill:{c["muted"]}}}
  .chip{{opacity:0;animation:up .6s {E} .8s both}}
  .ecg{{stroke-dasharray:240;stroke-dashoffset:240;animation:ecg 3.2s {WIPE} .6s infinite}}
  .pg{{animation:settle 1.1s {E} .5s both}}
  .pg0{{--r:-9deg;--x:-12px}} .pg2{{--r:9deg;--x:12px}} .pg1{{--r:0deg;--x:0px;animation:settle 1.1s {E} .5s both,float 4s ease-in-out 1.8s infinite}}
  .b2{{opacity:0;animation:up .6s {E} .7s both}}
  .td{{animation:hop 1.2s ease-in-out infinite}} .td1{{animation-delay:.15s}} .td2{{animation-delay:.3s}}
  .node{{opacity:0;animation:pop .5s {E} both}}
  .edge{{stroke-dasharray:120;stroke-dashoffset:120;animation:draw .7s {WIPE} both}}
  .pulse{{opacity:0;animation:ring 2.6s ease-out 1.6s infinite}}
  @keyframes draw{{to{{stroke-dashoffset:0}}}}
  @keyframes fade{{to{{stroke-opacity:.0}}}}
  @keyframes up{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:none}}}}
  @keyframes ecg{{0%{{stroke-dashoffset:240}}55%{{stroke-dashoffset:0;opacity:1}}85%{{stroke-dashoffset:0;opacity:0}}100%{{stroke-dashoffset:240;opacity:0}}}}
  @keyframes settle{{from{{transform:translateX(0) rotate(0)}}to{{transform:translateX(var(--x)) rotate(var(--r))}}}}
  @keyframes float{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-4px)}}}}
  @keyframes hop{{0%,60%,100%{{transform:translateY(0)}}30%{{transform:translateY(-4px)}}}}
  @keyframes pop{{from{{opacity:0;transform:scale(.4)}}to{{opacity:1;transform:none}}}}
  @keyframes ring{{0%{{opacity:.8;transform:scale(1)}}100%{{opacity:0;transform:scale(2.6)}}}}
  {REDUCED}
</style>
<rect class="f" x=".5" y=".5" width="{W-1}" height="{H-1}" rx="12"/>
<rect class="fd" x=".5" y=".5" width="{W-1}" height="{H-1}" rx="12"/>
<text class="lb" x="24" y="38">{escape(p["label"])}</text>
<text class="t" x="24" y="72">{escape(p["title"])}</text>
{desc}
{''.join(chips)}
<g>{art(p["art"], c, W-150, 24)}</g>
</svg>
'''


def main():
    (ROOT / "assets" / "cards").mkdir(parents=True, exist_ok=True)
    for t in THEMES:
        (ROOT / "assets" / f"terminal-{t}.svg").write_text(terminal(t))
        for p in PROJECTS:
            (ROOT / "assets" / "cards" / f'{p["slug"]}-{t}.svg').write_text(card(p, t))


if __name__ == "__main__":
    main()
