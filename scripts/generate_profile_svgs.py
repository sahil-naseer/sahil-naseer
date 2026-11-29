#!/usr/bin/env python3
"""Generate 20 dual-theme animated SVGs for sahil-naseer's GitHub profile hub.

Supports optional live GitHub GraphQL stats refresh when LIVE_FETCH=1 and
GITHUB_TOKEN (or GH_TOKEN) is set in the environment; otherwise uses verified
baseline stats so it runs cleanly offline.
"""

from __future__ import annotations

import html
import json
import os
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "assets"
OUT_DIR.mkdir(parents=True, exist_ok=True)

USERNAME = "sahil-naseer"

THEMES = {
    "dark": {
        "bg_start": "#0a0e17",
        "bg_end": "#111827",
        "card_bg": "#0f172a",
        "card_opacity": "0.84",
        "border": "#1f2937",
        "border_soft": "#283548",
        "grid_dot": "#38bdf8",
        "grid_opacity": "0.14",
        "text": "#cbd5e1",
        "heading": "#f8fafc",
        "secondary": "#94a3b8",
        "muted": "#64748b",
        "cyan": "#38bdf8",
        "blue": "#3b82f6",
        "indigo": "#6366f1",
        "violet": "#a78bfa",
        "emerald": "#34d399",
        "amber": "#fbbf24",
        "val": "#bae6fd",
        "pill_bg": "#0b1929",
        "pill_border": "#134e4a",
        "proto_bg": "#1e1b4b",
        "proto_border": "#4338ca",
        "tag_bg": "#162033",
        "tag_border": "#263449",
        "tag_txt": "#93c5fd",
        "track": "#1e293b",
        "c_color": "#94a3b8",
        "hero_mid": "#e0f2fe",
        "wave1": "#38bdf8",
        "wave2": "#6366f1",
        "icon_bg": "#172554",
    },
    "light": {
        "bg_start": "#ffffff",
        "bg_end": "#f8fafc",
        "card_bg": "#ffffff",
        "card_opacity": "0.96",
        "border": "#e2e8f0",
        "border_soft": "#cbd5e1",
        "grid_dot": "#0284c7",
        "grid_opacity": "0.10",
        "text": "#334155",
        "heading": "#0f172a",
        "secondary": "#475569",
        "muted": "#64748b",
        "cyan": "#0284c7",
        "blue": "#2563eb",
        "indigo": "#4f46e5",
        "violet": "#7c3aed",
        "emerald": "#059669",
        "amber": "#b45309",
        "val": "#0c4a6e",
        "pill_bg": "#ecfdf5",
        "pill_border": "#a7f3d0",
        "proto_bg": "#eef2ff",
        "proto_border": "#c7d2fe",
        "tag_bg": "#f1f5f9",
        "tag_border": "#cbd5e1",
        "tag_txt": "#1e40af",
        "track": "#e2e8f0",
        "c_color": "#64748b",
        "hero_mid": "#1e40af",
        "wave1": "#0284c7",
        "wave2": "#4f46e5",
        "icon_bg": "#eff6ff",
    },
}

SANS = '-apple-system, BlinkMacSystemFont, "SF Pro Display", "Inter", "Segoe UI", Helvetica, Arial, sans-serif'
MONO = 'ui-monospace, SFMono-Regular, "JetBrains Mono", Menlo, Monaco, Consolas, monospace'

DEFAULT_STATS = {
    "public_repos": 6,
    "total_repos": 9,
    "total_stars": 3,
    "total_contributions": 371,
    "commits": 331,
    "prs": 32,
    "langs": [
        ("JavaScript", 44.1, "#f1e05a"),
        ("TypeScript", 37.6, "#3178c6"),
        ("Python", 17.3, "#3572A5"),
        ("C", 1.0, None),
    ],
    "days": [
        ("Oct 31", 4), ("Nov 01", 0), ("Nov 02", 30), ("Nov 03", 22), ("Nov 04", 4),
        ("Nov 05", 0), ("Nov 06", 0), ("Nov 07", 1), ("Nov 08", 14), ("Nov 09", 2),
        ("Nov 10", 0), ("Nov 11", 8), ("Nov 12", 2), ("Nov 13", 0), ("Nov 14", 33),
        ("Nov 15", 0), ("Nov 16", 26), ("Nov 17", 0), ("Nov 18", 4), ("Nov 19", 6),
        ("Nov 20", 8), ("Nov 21", 0), ("Nov 22", 0), ("Nov 23", 24), ("Nov 24", 0),
        ("Nov 25", 9), ("Nov 26", 15), ("Nov 27", 27), ("Nov 28", 0), ("Nov 29", 43),
    ],
}


def fetch_live_stats() -> dict:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if os.environ.get("LIVE_FETCH") != "1" or not token:
        return DEFAULT_STATS

    query = """
    query($login: String!) {
      user(login: $login) {
        repositories(first: 100, ownerAffiliations: OWNER) {
          totalCount
          nodes {
            isPrivate
            stargazerCount
            languages(first: 10) { edges { size node { name } } }
          }
        }
        contributionsCollection {
          totalCommitContributions
          totalPullRequestContributions
          contributionCalendar {
            totalContributions
            weeks { contributionDays { date contributionCount } }
          }
        }
      }
    }
    """
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"login": USERNAME}}).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "sahil-naseer-profile-generator",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            payload = json.loads(resp.read().decode("utf-8"))["data"]["user"]
    except Exception:
        return DEFAULT_STATS

    repos = payload["repositories"]["nodes"]
    pub_repos = [r for r in repos if not r["isPrivate"]]
    lang_bytes: dict[str, int] = {}
    lang_colors = {"JavaScript": "#f1e05a", "TypeScript": "#3178c6", "Python": "#3572A5"}
    for r in pub_repos:
        for edge in r["languages"]["edges"]:
            name = edge["node"]["name"]
            if name in ("JavaScript", "TypeScript", "Python", "C"):
                lang_bytes[name] = lang_bytes.get(name, 0) + edge["size"]
    total_b = sum(lang_bytes.values()) or 1
    langs = [
        (name, round(size / total_b * 100.0, 1), lang_colors.get(name))
        for name, size in sorted(lang_bytes.items(), key=lambda x: -x[1])
    ]

    cal = payload["contributionsCollection"]["contributionCalendar"]
    all_days = [d for w in cal["weeks"] for d in w["contributionDays"]][-30:]
    from datetime import datetime

    days = [
        (datetime.strptime(d["date"], "%Y-%m-%d").strftime("%b %d"), d["contributionCount"])
        for d in all_days
    ]

    return {
        "public_repos": len(pub_repos),
        "total_repos": payload["repositories"]["totalCount"],
        "total_stars": sum(r["stargazerCount"] for r in pub_repos),
        "total_contributions": cal["totalContributions"],
        "commits": payload["contributionsCollection"]["totalCommitContributions"],
        "prs": payload["contributionsCollection"]["totalPullRequestContributions"],
        "langs": langs or DEFAULT_STATS["langs"],
        "days": days or DEFAULT_STATS["days"],
    }


def esc(s: str) -> str:
    return html.escape(s, quote=False)


def build_hero_svg(theme: str, t: dict, _stats: dict) -> str:
    orb_opacity1 = "0.22" if theme == "dark" else "0.12"
    orb_opacity2 = "0.18" if theme == "dark" else "0.10"
    trace_opacity = "0.38" if theme == "dark" else "0.26"
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="985" height="215" viewBox="0 0 985 215" role="img" aria-label="Sahil Naseer — Forward Deployed Engineer">
  <defs>
    <linearGradient id="bg-grad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['bg_start']}"/>
      <stop offset="100%" stop-color="{t['bg_end']}"/>
    </linearGradient>
    <linearGradient id="name-grad" x1="-100%" y1="0%" x2="200%" y2="0%">
      <stop offset="0%" stop-color="{t['cyan']}"/>
      <stop offset="30%" stop-color="{t['hero_mid']}"/>
      <stop offset="60%" stop-color="{t['indigo']}"/>
      <stop offset="100%" stop-color="{t['cyan']}"/>
      <animate attributeName="x1" values="-100%;0%;-100%" dur="7s" repeatCount="indefinite"/>
      <animate attributeName="x2" values="100%;200%;100%" dur="7s" repeatCount="indefinite"/>
    </linearGradient>
    <linearGradient id="bar-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['cyan']}" stop-opacity="0.1"/>
      <stop offset="35%" stop-color="{t['cyan']}" stop-opacity="0.9"/>
      <stop offset="65%" stop-color="{t['indigo']}" stop-opacity="0.9"/>
      <stop offset="100%" stop-color="{t['violet']}" stop-opacity="0.1"/>
    </linearGradient>
    <radialGradient id="orb1" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['cyan']}" stop-opacity="{orb_opacity1}"/>
      <stop offset="100%" stop-color="{t['cyan']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="orb2" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['indigo']}" stop-opacity="{orb_opacity2}"/>
      <stop offset="100%" stop-color="{t['indigo']}" stop-opacity="0"/>
    </radialGradient>
    <pattern id="dot-grid" width="22" height="22" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1" fill="{t['grid_dot']}" fill-opacity="{t['grid_opacity']}"/>
    </pattern>
    <clipPath id="hero-clip">
      <rect x="0.5" y="0.5" width="984" height="214" rx="16"/>
    </clipPath>
  </defs>
  <style>
    .eyebrow {{ font-family: {MONO}; font-size: 12px; font-weight: 600; fill: {t['cyan']}; letter-spacing: 1.8px; }}
    .hero-name {{ font-family: {SANS}; font-size: 46px; font-weight: 800; letter-spacing: -0.6px; }}
    .tagline {{ font-family: {MONO}; font-size: 14.5px; fill: {t['text']}; }}
    .prompt {{ fill: {t['emerald']}; font-weight: 700; }}
    .status-txt {{ font-family: {MONO}; font-size: 11px; font-weight: 700; fill: {t['emerald']}; letter-spacing: 0.9px; }}
    .orb-a {{ animation: driftA 11s ease-in-out infinite alternate; }}
    .orb-b {{ animation: driftB 14s ease-in-out infinite alternate; }}
    .cursor {{ fill: {t['cyan']}; animation: blink 1.05s steps(2, start) infinite; }}
    .radar {{ animation: radarPulse 2.2s ease-out infinite; transform-origin: 825px 38px; }}
    @keyframes driftA {{
      0% {{ transform: translate(0px, 0px); }}
      100% {{ transform: translate(45px, -18px); }}
    }}
    @keyframes driftB {{
      0% {{ transform: translate(0px, 0px); }}
      100% {{ transform: translate(-40px, 20px); }}
    }}
    @keyframes blink {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0; }}
    }}
    @keyframes radarPulse {{
      0% {{ transform: scale(1); opacity: 0.85; }}
      100% {{ transform: scale(2.4); opacity: 0; }}
    }}
  </style>

  <g clip-path="url(#hero-clip)">
    <rect x="0.5" y="0.5" width="984" height="214" rx="16" fill="url(#bg-grad)"/>
    <rect width="985" height="215" fill="url(#dot-grid)"/>
    <circle class="orb-a" cx="190" cy="40" r="190" fill="url(#orb1)"/>
    <circle class="orb-b" cx="830" cy="180" r="210" fill="url(#orb2)"/>

    <g fill="none" stroke="{t['border_soft']}" stroke-width="1.2" opacity="{trace_opacity}">
      <path id="trace1" d="M 710 175 L 785 175 L 812 148 L 935 148"/>
      <path id="trace2" d="M 750 112 L 830 112 L 856 86 L 945 86"/>
    </g>
    <circle r="3" fill="{t['cyan']}">
      <animateMotion dur="3.8s" repeatCount="indefinite">
        <mpath href="#trace1"/>
      </animateMotion>
    </circle>
    <circle r="3" fill="{t['indigo']}">
      <animateMotion dur="4.6s" begin="1.2s" repeatCount="indefinite">
        <mpath href="#trace2"/>
      </animateMotion>
    </circle>
    <circle cx="935" cy="148" r="2.5" fill="{t['cyan']}" opacity="0.6"/>
    <circle cx="945" cy="86" r="2.5" fill="{t['indigo']}" opacity="0.6"/>

    <rect x="806" y="23" width="144" height="30" rx="15" fill="{t['pill_bg']}" stroke="{t['pill_border']}" stroke-width="1"/>
    <circle class="radar" cx="825" cy="38" r="4" fill="{t['emerald']}"/>
    <circle cx="825" cy="38" r="4" fill="{t['emerald']}"/>
    <text x="838" y="42" class="status-txt">SHIPPING LIVE</text>

    <text x="44" y="54" class="eyebrow">// FORWARD DEPLOYED ENGINEER · CO-FOUNDER @ TAMYIZ</text>
    <text x="44" y="114" class="hero-name" fill="url(#name-grad)">SAHIL NASEER</text>
    <text x="44" y="156" class="tagline"><tspan class="prompt">~$ </tspan>building AI agents, full-stack systems &amp; edge infrastructure</text>
    <rect class="cursor" x="598" y="142" width="9" height="17" rx="1.5"/>

    <rect x="0" y="211" width="985" height="4" fill="url(#bar-grad)">
      <animate attributeName="opacity" values="0.65;1;0.65" dur="4s" repeatCount="indefinite"/>
    </rect>
  </g>
  <rect x="0.5" y="0.5" width="984" height="214" rx="16" fill="none" stroke="{t['border']}" stroke-width="1"/>
</svg>
"""


def build_terminal_svg(theme: str, t: dict, stats: dict) -> str:
    ascii_lines = [
        "███████╗ ███╗   ██╗",
        "██╔════╝ ████╗  ██║",
        "███████╗ ██╔██╗ ██║",
        "╚════██║ ██║╚██╗██║",
        "███████║ ██║ ╚████║",
        "╚══════╝ ╚═╝  ╚═══╝",
    ]
    ascii_tspans = "\n".join(
        f'      <tspan x="138" y="{138 + i * 21}" text-anchor="middle">{esc(line)}</tspan>'
        for i, line in enumerate(ascii_lines)
    )

    short_langs = " · ".join(
        f"{'JS' if n == 'JavaScript' else ('TS' if n == 'TypeScript' else n)} {pct:.1f}%"
        for n, pct, _ in stats["langs"]
    )
    sections = [
        (
            "- sahil-naseer " + "─" * 51,
            [
                ("Role", "Aspiring Forward Deployed Engineer"),
                ("Host", "Co-Founder @ TAMYIZ"),
                ("Location", "Sopore, Jammu & Kashmir"),
                ("Focus.AI", "Agents, Gemini API, Google ADK, RAG, MCP"),
                ("Focus.Web", "Next.js, TypeScript, FastAPI, Cloudflare"),
                ("Languages", "TypeScript, JavaScript, Python, SQL, C"),
                ("Infra", "Pages, Workers, D1, KV, Docker, Git"),
            ],
        ),
        (
            "- Contact " + "─" * 56,
            [
                ("LinkedIn", "linkedin.com/in/sahil-naseer"),
                ("X", "@sahilnaseer0123"),
                ("Website", "tamyiz.pages.dev"),
                ("Email", "sahilnaseer0123@gmail.com"),
            ],
        ),
        (
            "- GitHub Stats " + "─" * 51,
            [
                ("Repos", f"{stats['public_repos']} public ({stats['total_repos']} total) · {stats['total_stars']} stars"),
                ("Activity", f"{stats['total_contributions']} contributions · {stats['commits']} commits · {stats['prs']} PRs"),
                ("Top Langs", short_langs),
            ],
        ),
    ]

    rows_svg = []
    y = 68
    col_width = 14
    for idx, (header, items) in enumerate(sections):
        if idx > 0:
            y += 10
        rows_svg.append(
            f'    <text x="298" y="{y}" class="heading">{esc(header)}</text>'
        )
        y += 22
        for key, val in items:
            dots_len = max(2, col_width - len(key) - 2)
            dots = " " + ("." * dots_len) + " "
            rows_svg.append(
                f'    <text x="298" y="{y}">'
                f'<tspan class="muted">. </tspan>'
                f'<tspan class="key">{esc(key)}</tspan>'
                f'<tspan class="muted">:{dots}</tspan>'
                f'<tspan class="val">{esc(val)}</tspan>'
                f"</text>"
            )
            y += 20

    prompt_y = y + 10
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="985" height="478" viewBox="0 0 985 478" role="img" aria-label="Sahil Naseer neofetch terminal card">
  <defs>
    <linearGradient id="term-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['bg_start']}"/>
      <stop offset="100%" stop-color="{t['bg_end']}"/>
    </linearGradient>
    <linearGradient id="ascii-grad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['cyan']}"/>
      <stop offset="100%" stop-color="{t['indigo']}"/>
    </linearGradient>
    <linearGradient id="bar-shimmer" x1="-100%" y1="0%" x2="200%" y2="0%">
      <stop offset="0%" stop-color="{t['border']}" stop-opacity="0.4"/>
      <stop offset="50%" stop-color="{t['cyan']}" stop-opacity="0.9"/>
      <stop offset="100%" stop-color="{t['border']}" stop-opacity="0.4"/>
      <animate attributeName="x1" values="-100%;100%" dur="5s" repeatCount="indefinite"/>
      <animate attributeName="x2" values="0%;200%" dur="5s" repeatCount="indefinite"/>
    </linearGradient>
  </defs>
  <style>
    .mono {{ font-family: {MONO}; font-size: 14px; }}
    .title {{ font-family: {MONO}; font-size: 12.5px; fill: {t['secondary']}; }}
    .ascii {{ font-family: {MONO}; font-size: 14px; font-weight: 700; animation: glowPulse 4s ease-in-out infinite alternate; }}
    .name {{ font-family: {MONO}; font-size: 15px; fill: {t['heading']}; font-weight: 700; }}
    .sub {{ font-family: {MONO}; font-size: 13px; fill: {t['secondary']}; }}
    .online {{ font-family: {MONO}; font-size: 11.5px; fill: {t['emerald']}; font-weight: 600; }}
    .heading {{ fill: {t['heading']}; font-weight: 700; }}
    .key {{ fill: {t['amber']}; font-weight: 600; }}
    .val {{ fill: {t['val']}; }}
    .muted {{ fill: {t['muted']}; }}
    .prompt-user {{ fill: {t['emerald']}; font-weight: 700; }}
    .prompt-cmd {{ fill: {t['heading']}; }}
    .cursor {{ fill: {t['cyan']}; animation: blink 1.05s steps(2, start) infinite; }}
    .dot-pulse {{ animation: dotPulse 2.2s ease-in-out infinite; }}
    text, tspan {{ white-space: pre; }}
    @keyframes glowPulse {{
      0% {{ opacity: 0.85; }}
      100% {{ opacity: 1; }}
    }}
    @keyframes blink {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0; }}
    }}
    @keyframes dotPulse {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.35; }}
    }}
  </style>

  <rect x="0.5" y="0.5" width="984" height="477" rx="16" fill="url(#term-bg)" stroke="{t['border']}" stroke-width="1"/>
  <circle cx="26" cy="22" r="5.5" fill="#ff5f56"/>
  <circle cx="46" cy="22" r="5.5" fill="#ffbd2e"/>
  <circle cx="66" cy="22" r="5.5" fill="#27c93f"/>
  <text x="86" y="26.5" class="title">sahil@github: ~/README.md</text>
  <rect x="1" y="42" width="983" height="1.5" fill="url(#bar-shimmer)"/>
  <line x1="275" y1="56" x2="275" y2="454" stroke="{t['border']}" stroke-width="1"/>

  <text class="ascii" fill="url(#ascii-grad)">
{ascii_tspans}
  </text>
  <text x="138" y="284" text-anchor="middle" class="name">sahil naseer</text>
  <text x="138" y="304" text-anchor="middle" class="sub">────────────────────</text>
  <text x="138" y="326" text-anchor="middle" class="sub">Aspiring FDE</text>
  <text x="138" y="348" text-anchor="middle" class="sub">Co-Founder @ TAMYIZ</text>
  <circle class="dot-pulse" cx="62" cy="374" r="4" fill="{t['emerald']}"/>
  <text x="72" y="378" class="online">online · Sopore, J&amp;K</text>

  <g class="mono">
{chr(10).join(rows_svg)}
    <text x="298" y="{prompt_y}"><tspan class="prompt-user">sahil@github:~$</tspan><tspan class="prompt-cmd"> ./ship --env=production</tspan></text>
    <rect class="cursor" x="632" y="{prompt_y - 13}" width="8.5" height="16" rx="1.5"/>
  </g>
</svg>
"""


def render_spans(parts: list[tuple[str, bool]]) -> str:
    out = []
    for text, bold in parts:
        if bold:
            out.append(f'<tspan class="b">{esc(text)}</tspan>')
        else:
            out.append(esc(text))
    return "".join(out)


def build_what_i_do_svg(theme: str, t: dict, _stats: dict) -> str:
    icons = {
        "ai": f'<circle cx="14" cy="14" r="2.2" fill="{t["cyan"]}"/><circle cx="7" cy="8" r="1.7" fill="{t["indigo"]}"/><circle cx="21" cy="8" r="1.7" fill="{t["indigo"]}"/><circle cx="7" cy="20" r="1.7" fill="{t["indigo"]}"/><circle cx="21" cy="20" r="1.7" fill="{t["indigo"]}"/><path d="M8.5 9.2 L12.5 12.5 M19.5 9.2 L15.5 12.5 M8.5 18.8 L12.5 15.5 M19.5 18.8 L15.5 15.5" stroke="{t["cyan"]}" stroke-width="1.3" stroke-linecap="round"/>',
        "web": f'<path d="M10.5 9.5 L6 14 L10.5 18.5 M17.5 9.5 L22 14 L17.5 18.5 M15.2 8.5 L12.8 19.5" fill="none" stroke="{t["cyan"]}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>',
        "data": f'<ellipse cx="14" cy="8.5" rx="7" ry="2.6" fill="none" stroke="{t["cyan"]}" stroke-width="1.5"/><path d="M7 8.5 V19.5 C7 21 10.1 22 14 22 C17.9 22 21 21 21 19.5 V8.5 M7 14 C7 15.5 10.1 16.5 14 16.5 C17.9 16.5 21 15.5 21 14" fill="none" stroke="{t["indigo"]}" stroke-width="1.5"/>',
        "edge": f'<path d="M15.2 6.5 L8.5 15 H14 L12.8 21.5 L19.5 13 H14 Z" fill="none" stroke="{t["cyan"]}" stroke-width="1.6" stroke-linejoin="round"/>',
    }

    cards = [
        {
            "x": 20, "y": 20, "icon": "ai", "title": "AI & Agentic Systems",
            "bullets": [
                [("Embeddable AI widgets (", False), ("Gemini API", True), (", tool calling)", False)],
                [("Multi-agent routing with ", False), ("Google ADK", True)],
                [("Tenant isolation & human approvals", False)],
                [("Knowledge-base Q&A with FAQ fallback", False)],
                [("Exploring ", False), ("RAG", True), (", ", False), ("LangGraph", True), (" & ", False), ("MCP", True)],
            ],
        },
        {
            "x": 458, "y": 20, "icon": "web", "title": "Full-Stack Engineering",
            "bullets": [
                [("Production apps in ", False), ("Next.js", True), (", ", False), ("React", True), (" & ", False), ("TS", True)],
                [("Fast UIs with ", False), ("Vite", True), (", ", False), ("Tailwind", True), (" & Web Components", False)],
                [("E-commerce with verified ", False), ("Razorpay", True), (" flow", False)],
                [("Role-based portals, bookings & lab workflows", False)],
                [("End-to-end delivery from prototype to prod", False)],
            ],
        },
        {
            "x": 20, "y": 216, "icon": "data", "title": "Backend & Data",
            "bullets": [
                [("APIs, auth & webhooks in ", False), ("FastAPI", True), (" & ", False), ("Node.js", True)],
                [("Edge storage: ", False), ("Cloudflare D1", True), (", ", False), ("KV", True), (" & ", False), ("SQLite", True)],
                [("Signed private downloads & server pricing", False)],
                [("Systems & algorithms in ", False), ("Python", True), (" & ", False), ("C", True)],
                [("Learning ", False), ("PostgreSQL", True), (" & vector databases", False)],
            ],
        },
        {
            "x": 458, "y": 216, "icon": "edge", "title": "Edge & Deployment",
            "bullets": [
                [("Edge hosting on ", False), ("Cloudflare Pages & Workers", True)],
                [("Version control & CI via ", False), ("Git", True), (" & ", False), ("Actions", True)],
                [("Forward-deployed: scope, ship, iterate", False)],
                [("Production debugging & live client systems", False)],
                [("Learning ", False), ("Docker", True), (" & ", False), ("Linux", True), (" operations", False)],
            ],
        },
    ]

    card_svg = []
    for idx, c in enumerate(cards):
        cx, cy = c["x"], c["y"]
        delay = f"{idx * 0.6:.1f}s"
        card_svg.append(
            f'  <rect x="{cx}" y="{cy}" width="422" height="184" rx="12" fill="{t["card_bg"]}" fill-opacity="{t["card_opacity"]}" stroke="{t["border"]}" stroke-width="1"/>'
        )
        card_svg.append(
            f'  <rect x="{cx + 18}" y="{cy}" width="386" height="2.5" rx="1.25" fill="url(#top-accent)" style="animation: barPulse 4s ease-in-out {delay} infinite alternate;"/>'
        )
        card_svg.append(
            f'  <g transform="translate({cx + 20}, {cy + 16})">'
            f'<rect width="28" height="28" rx="8" fill="{t["icon_bg"]}" stroke="{t["border_soft"]}" stroke-width="1"/>'
            f'{icons[c["icon"]]}'
            f'</g>'
        )
        card_svg.append(f'  <text x="{cx + 58}" y="{cy + 36}" class="h">{esc(c["title"])}</text>')
        by = cy + 66
        for bullet in c["bullets"]:
            card_svg.append(f'  <circle cx="{cx + 26}" cy="{by - 4}" r="3" fill="{t["cyan"]}"/>')
            card_svg.append(f'  <text x="{cx + 39}" y="{by}" class="body">{render_spans(bullet)}</text>')
            by += 23

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="900" height="420" viewBox="0 0 900 420" role="img" aria-label="What I do">
  <defs>
    <linearGradient id="outer-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['bg_start']}"/>
      <stop offset="100%" stop-color="{t['bg_end']}"/>
    </linearGradient>
    <linearGradient id="top-accent" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['cyan']}"/>
      <stop offset="100%" stop-color="{t['indigo']}"/>
    </linearGradient>
  </defs>
  <style>
    .h {{ font-family: {SANS}; font-size: 16.5px; font-weight: 700; fill: {t['heading']}; letter-spacing: -0.2px; }}
    .body {{ font-family: {SANS}; font-size: 13px; fill: {t['text']}; }}
    .b {{ font-weight: 700; fill: {t['heading']}; }}
    @keyframes barPulse {{
      0% {{ opacity: 0.55; }}
      100% {{ opacity: 1; }}
    }}
  </style>
  <rect x="0.5" y="0.5" width="899" height="419" rx="16" fill="url(#outer-bg)" stroke="{t['border']}" stroke-width="1"/>
{chr(10).join(card_svg)}
</svg>
"""


def build_project_card_svg(spec: dict, theme: str, t: dict) -> str:
    is_live = spec["status_kind"] == "live"
    pill_bg = t["pill_bg"] if is_live else t["proto_bg"]
    pill_border = t["pill_border"] if is_live else t["proto_border"]
    pill_color = t["emerald"] if is_live else t["violet"]
    pill_w = 96 if is_live else 102
    pill_x = 418 - pill_w

    tags_svg = []
    tx = 22
    ty = 132
    for tag in spec["tags"]:
        tw = max(44, len(tag) * 7 + 18)
        tags_svg.append(
            f'  <rect x="{tx}" y="{ty}" width="{tw}" height="24" rx="6" fill="{t["tag_bg"]}" stroke="{t["tag_border"]}" stroke-width="1"/>'
        )
        tags_svg.append(
            f'  <text x="{tx + tw / 2:.1f}" y="{ty + 15.5}" text-anchor="middle" class="tag">{esc(tag)}</text>'
        )
        tx += tw + 8

    radar_svg = ""
    if is_live:
        radar_svg = (
            f'  <circle class="radar" cx="{pill_x + 14}" cy="33" r="3.5" fill="{pill_color}"/>'
            f'  <circle cx="{pill_x + 14}" cy="33" r="3.5" fill="{pill_color}"/>'
        )
    else:
        radar_svg = f'  <polygon points="{pill_x + 14},28.5 {pill_x + 18},33 {pill_x + 14},37.5 {pill_x + 10},33" fill="{pill_color}"/>'

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="440" height="176" viewBox="0 0 440 176" role="img" aria-label="{esc(spec['title'])}">
  <defs>
    <linearGradient id="p-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['bg_start']}"/>
      <stop offset="100%" stop-color="{t['bg_end']}"/>
    </linearGradient>
    <linearGradient id="p-bar" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['cyan']}"/>
      <stop offset="100%" stop-color="{t['indigo']}"/>
    </linearGradient>
  </defs>
  <style>
    .ptitle {{ font-family: {SANS}; font-size: 18px; font-weight: 800; fill: {t['heading']}; letter-spacing: -0.3px; }}
    .pdesc {{ font-family: {SANS}; font-size: 13px; fill: {t['text']}; }}
    .pstat {{ font-family: {MONO}; font-size: 10.5px; font-weight: 700; fill: {pill_color}; letter-spacing: 0.6px; }}
    .tag {{ font-family: {MONO}; font-size: 11px; font-weight: 600; fill: {t['tag_txt']}; }}
    .radar {{ animation: pRadar 2.3s ease-out infinite; transform-origin: {pill_x + 14}px 33px; }}
    .bar {{ animation: pBar 3.8s ease-in-out infinite alternate; }}
    @keyframes pRadar {{
      0% {{ transform: scale(1); opacity: 0.85; }}
      100% {{ transform: scale(2.3); opacity: 0; }}
    }}
    @keyframes pBar {{
      0% {{ opacity: 0.6; }}
      100% {{ opacity: 1; }}
    }}
  </style>
  <rect x="0.5" y="0.5" width="439" height="175" rx="14" fill="url(#p-bg)" stroke="{t['border']}" stroke-width="1"/>
  <rect class="bar" x="22" y="0.5" width="396" height="2.5" rx="1.25" fill="url(#p-bar)"/>

  <text x="22" y="39" class="ptitle">{esc(spec['title'])}</text>
  <rect x="{pill_x}" y="20" width="{pill_w}" height="26" rx="13" fill="{pill_bg}" stroke="{pill_border}" stroke-width="1"/>
{radar_svg}
  <text x="{pill_x + 25}" y="36.5" class="pstat">{esc(spec['status_text'])}</text>

  <text x="22" y="74" class="pdesc">{esc(spec['line1'])}</text>
  <text x="22" y="95" class="pdesc">{esc(spec['line2'])}</text>

{chr(10).join(tags_svg)}
</svg>
"""


def catmull_rom_path(points: list[tuple[float, float]]) -> str:
    if len(points) < 2:
        return ""
    d = [f"M {points[0][0]:.2f} {points[0][1]:.2f}"]
    for i in range(len(points) - 1):
        p0 = points[i - 1] if i > 0 else points[i]
        p1 = points[i]
        p2 = points[i + 1]
        p3 = points[i + 2] if i + 2 < len(points) else points[i + 1]
        c1x = p1[0] + (p2[0] - p0[0]) / 6.0
        c1y = min(172.0, max(52.0, p1[1] + (p2[1] - p0[1]) / 6.0))
        c2x = p2[0] - (p3[0] - p1[0]) / 6.0
        c2y = min(172.0, max(52.0, p2[1] - (p3[1] - p1[1]) / 6.0))
        d.append(f"C {c1x:.2f} {c1y:.2f}, {c2x:.2f} {c2y:.2f}, {p2[0]:.2f} {p2[1]:.2f}")
    return " ".join(d)


def build_activity_svg(theme: str, t: dict, stats: dict) -> str:
    days = stats["days"]
    x_left, x_right = 54.0, 788.0
    y_base, y_top = 172.0, 64.0
    max_raw = max(c for _, c in days)
    max_val = float(max(45, ((max_raw + 14) // 15) * 15))

    pts = []
    for i, (_, cnt) in enumerate(days):
        px = x_left + (x_right - x_left) * (i / (len(days) - 1))
        py = y_base - (y_base - y_top) * (cnt / max_val)
        pts.append((px, py))

    curve_d = catmull_rom_path(pts)
    area_d = f"{curve_d} L {pts[-1][0]:.2f} {y_base:.2f} L {pts[0][0]:.2f} {y_base:.2f} Z"
    peak_idx = max(range(len(days)), key=lambda i: days[i][1])
    peak_x, peak_y = pts[peak_idx]
    peak_val = days[peak_idx][1]

    step = int(max_val // 3)
    grid_lines = []
    for val in (0, step, step * 2, int(max_val)):
        gy = y_base - (y_base - y_top) * (val / max_val)
        grid_lines.append(
            f'  <line x1="{x_left:.0f}" y1="{gy:.1f}" x2="{x_right:.0f}" y2="{gy:.1f}" stroke="{t["border"]}" stroke-width="1" stroke-dasharray="3 4"/>'
        )
        grid_lines.append(
            f'  <text x="{x_left - 10:.0f}" y="{gy + 4:.1f}" text-anchor="end" class="axis">{val}</text>'
        )

    tick_indices = [0, 8, 14, 22, 29]
    ticks_svg = []
    for idx in tick_indices:
        tx = pts[idx][0]
        anchor = "start" if idx == 0 else ("end" if idx == 29 else "middle")
        ticks_svg.append(
            f'  <text x="{tx:.1f}" y="196" text-anchor="{anchor}" class="axis">{days[idx][0]}</text>'
        )

    area_top_op = "0.34" if theme == "dark" else "0.22"
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="835" height="225" viewBox="0 0 835 225" role="img" aria-label="30-Day Contribution Pulse">
  <defs>
    <linearGradient id="act-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['bg_start']}"/>
      <stop offset="100%" stop-color="{t['bg_end']}"/>
    </linearGradient>
    <linearGradient id="line-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['cyan']}"/>
      <stop offset="55%" stop-color="{t['blue']}"/>
      <stop offset="100%" stop-color="{t['indigo']}"/>
    </linearGradient>
    <linearGradient id="area-grad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t['cyan']}" stop-opacity="{area_top_op}"/>
      <stop offset="100%" stop-color="{t['indigo']}" stop-opacity="0.0"/>
    </linearGradient>
    <filter id="glow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="2.5" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>
  <style>
    .title {{ font-family: {SANS}; font-size: 16px; font-weight: 700; fill: {t['heading']}; }}
    .pill-txt {{ font-family: {MONO}; font-size: 11.5px; font-weight: 600; fill: {t['cyan']}; }}
    .axis {{ font-family: {MONO}; font-size: 11px; fill: {t['muted']}; }}
    .peak-txt {{ font-family: {MONO}; font-size: 10.5px; font-weight: 700; fill: #ffffff; }}
    .sonar {{ animation: sonarRing 2.4s ease-out infinite; transform-origin: {peak_x:.2f}px {peak_y:.2f}px; }}
    @keyframes sonarRing {{
      0% {{ transform: scale(1); opacity: 0.8; }}
      100% {{ transform: scale(3.0); opacity: 0; }}
    }}
  </style>

  <rect x="0.5" y="0.5" width="834" height="224" rx="14" fill="url(#act-bg)" stroke="{t['border']}" stroke-width="1"/>
  <text x="30" y="34" class="title">30-Day Contribution Pulse</text>
  <rect x="556" y="16" width="249" height="26" rx="13" fill="{t['card_bg']}" stroke="{t['border_soft']}" stroke-width="1"/>
  <text x="680.5" y="33" text-anchor="middle" class="pill-txt">{stats['total_contributions']} contributions / yr · peak {peak_val}</text>

{chr(10).join(grid_lines)}
  <path d="{area_d}" fill="url(#area-grad)"/>
  <path id="contrib-curve" d="{curve_d}" fill="none" stroke="url(#line-grad)" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>

  <circle r="4" fill="{t['cyan']}" filter="url(#glow)">
    <animateMotion dur="5.5s" repeatCount="indefinite">
      <mpath href="#contrib-curve"/>
    </animateMotion>
  </circle>

  <circle class="sonar" cx="{peak_x:.2f}" cy="{peak_y:.2f}" r="4.5" fill="{t['cyan']}"/>
  <circle cx="{peak_x:.2f}" cy="{peak_y:.2f}" r="4.5" fill="{t['indigo']}" stroke="{t['heading']}" stroke-width="1.5"/>
  <rect x="{peak_x - 16:.1f}" y="{peak_y - 26:.1f}" width="32" height="18" rx="6" fill="{t['indigo']}"/>
  <text x="{peak_x:.1f}" y="{peak_y - 13.5:.1f}" text-anchor="middle" class="peak-txt">{peak_val}</text>

{chr(10).join(ticks_svg)}
</svg>
"""


def build_langs_svg(theme: str, t: dict, stats: dict) -> str:
    langs = [
        (name, pct, color or t["c_color"])
        for name, pct, color in stats["langs"]
    ]
    bar_x = 30
    bar_y = 58
    bar_w = 775
    bar_h = 12

    segs = []
    cur_x = float(bar_x)
    for i, (_, pct, color) in enumerate(langs):
        w = ((bar_x + bar_w) - cur_x) if i == len(langs) - 1 else round(bar_w * (pct / 100.0), 2)
        segs.append(f'    <rect x="{cur_x:.2f}" y="{bar_y}" width="{w:.2f}" height="{bar_h}" fill="{color}"/>')
        cur_x += w

    legend_items = []
    lx = 30
    ly = 102
    for name, pct, color in langs:
        legend_items.append(f'  <circle cx="{lx + 5}" cy="{ly - 4}" r="5" fill="{color}"/>')
        legend_items.append(
            f'  <text x="{lx + 16}" y="{ly}" class="leg">'
            f'<tspan class="lname">{esc(name)}</tspan>'
            f'<tspan class="lpct"> {pct:.1f}%</tspan>'
            f"</text>"
        )
        lx += 185

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="835" height="132" viewBox="0 0 835 132" role="img" aria-label="Top Languages across public repositories">
  <defs>
    <linearGradient id="lang-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['bg_start']}"/>
      <stop offset="100%" stop-color="{t['bg_end']}"/>
    </linearGradient>
    <linearGradient id="shimmer" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="50%" stop-color="#ffffff" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="bar-clip">
      <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="6"/>
    </clipPath>
  </defs>
  <style>
    .title {{ font-family: {SANS}; font-size: 16px; font-weight: 700; fill: {t['heading']}; }}
    .sub {{ font-family: {MONO}; font-size: 12px; fill: {t['muted']}; }}
    .leg {{ font-family: {SANS}; font-size: 13px; }}
    .lname {{ fill: {t['heading']}; font-weight: 600; }}
    .lpct {{ fill: {t['secondary']}; }}
    .sheen {{ animation: sweep 4.2s ease-in-out infinite; }}
    @keyframes sweep {{
      0% {{ transform: translateX(-180px); }}
      100% {{ transform: translateX(960px); }}
    }}
  </style>
  <rect x="0.5" y="0.5" width="834" height="131" rx="14" fill="url(#lang-bg)" stroke="{t['border']}" stroke-width="1"/>
  <text x="30" y="36" class="title">Top Languages</text>
  <text x="805" y="36" text-anchor="end" class="sub">Public Repositories</text>
  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="6" fill="{t['track']}"/>
  <g clip-path="url(#bar-clip)">
{chr(10).join(segs)}
    <rect class="sheen" x="0" y="{bar_y}" width="160" height="{bar_h}" fill="url(#shimmer)"/>
  </g>
{chr(10).join(legend_items)}
</svg>
"""


def build_footer_svg(theme: str, t: dict, _stats: dict) -> str:
    w1_op = "0.18" if theme == "dark" else "0.12"
    w2_op = "0.14" if theme == "dark" else "0.09"
    wave_path_1 = (
        "M 0 68 C 164 42, 328 94, 492.5 68 C 657 42, 821 94, 985 68 "
        "C 1149 42, 1313 94, 1477.5 68 C 1642 42, 1806 94, 1970 68 L 1970 104 L 0 104 Z"
    )
    wave_path_2 = (
        "M 0 76 C 164 96, 328 54, 492.5 76 C 657 96, 821 54, 985 76 "
        "C 1149 96, 1313 54, 1477.5 76 C 1642 96, 1806 54, 1970 76 L 1970 104 L 0 104 Z"
    )
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="985" height="104" viewBox="0 0 985 104" role="img" aria-label="Understand the problem, engineer the solution, integrate, deploy, improve">
  <defs>
    <linearGradient id="foot-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['bg_start']}"/>
      <stop offset="100%" stop-color="{t['bg_end']}"/>
    </linearGradient>
    <clipPath id="foot-clip">
      <rect x="0.5" y="0.5" width="984" height="103" rx="14"/>
    </clipPath>
  </defs>
  <style>
    .motto {{ font-family: {MONO}; font-size: 13.5px; font-weight: 600; fill: {t['heading']}; letter-spacing: 0.3px; }}
    .sep {{ fill: {t['cyan']}; }}
  </style>
  <g clip-path="url(#foot-clip)">
    <rect x="0.5" y="0.5" width="984" height="103" rx="14" fill="url(#foot-bg)"/>
    <path d="{wave_path_1}" fill="{t['wave1']}" fill-opacity="{w1_op}">
      <animateTransform attributeName="transform" type="translate" from="0 0" to="-985 0" dur="9s" repeatCount="indefinite"/>
    </path>
    <path d="{wave_path_2}" fill="{t['wave2']}" fill-opacity="{w2_op}">
      <animateTransform attributeName="transform" type="translate" from="-985 0" to="0 0" dur="12s" repeatCount="indefinite"/>
    </path>
    <text x="492.5" y="50" text-anchor="middle" class="motto">Understand the problem <tspan class="sep">·</tspan> Engineer the solution <tspan class="sep">·</tspan> Integrate <tspan class="sep">·</tspan> Deploy <tspan class="sep">·</tspan> Improve</text>
  </g>
  <rect x="0.5" y="0.5" width="984" height="103" rx="14" fill="none" stroke="{t['border']}" stroke-width="1"/>
</svg>
"""


PROJECTS = [
    {
        "slug": "project-eternal",
        "title": "Eternal Polyclinic",
        "status_kind": "live",
        "status_text": "LIVE PROD",
        "line1": "Booking, reception & lab report system for a real",
        "line2": "multi-specialty clinic with role-based portals.",
        "tags": ["Next.js", "TypeScript", "Cloudflare D1", "KV"],
    },
    {
        "slug": "project-tamyiz",
        "title": "TAMYIZ",
        "status_kind": "live",
        "status_text": "LIVE PROD",
        "line1": "E-book store for a company I co-founded with",
        "line2": "server-verified Razorpay & signed downloads.",
        "tags": ["JavaScript", "Vite", "Cloudflare KV", "Razorpay"],
    },
    {
        "slug": "project-khala",
        "title": "Khala AI Agents",
        "status_kind": "live",
        "status_text": "LIVE PROD",
        "line1": "Embeddable Shadow DOM AI support widget with",
        "line2": "client knowledge bases & graceful FAQ fallback.",
        "tags": ["Web Components", "Gemini API", "Cloudflare"],
    },
    {
        "slug": "project-agents",
        "title": "TAMYIZ Multi-Agent",
        "status_kind": "proto",
        "status_text": "PROTOTYPE",
        "line1": "10 specialist Google ADK agents with multi-tenant",
        "line2": "SQLite isolation, 4-tier RBAC & human approvals.",
        "tags": ["Python", "FastAPI", "Google ADK", "SQLite"],
    },
]


def main() -> None:
    stats = fetch_live_stats()
    builders = {
        "hero": build_hero_svg,
        "terminal": build_terminal_svg,
        "what-i-do": build_what_i_do_svg,
        "activity": build_activity_svg,
        "langs": build_langs_svg,
        "footer": build_footer_svg,
    }
    count = 0
    for name, fn in builders.items():
        for theme_name, theme_vals in THEMES.items():
            (OUT_DIR / f"{name}-{theme_name}.svg").write_text(
                fn(theme_name, theme_vals, stats), encoding="utf-8"
            )
            count += 1

    for spec in PROJECTS:
        for theme_name, theme_vals in THEMES.items():
            (OUT_DIR / f"{spec['slug']}-{theme_name}.svg").write_text(
                build_project_card_svg(spec, theme_name, theme_vals), encoding="utf-8"
            )
            count += 1

    print(f"Generated {count} SVGs in {OUT_DIR}")


if __name__ == "__main__":
    main()
