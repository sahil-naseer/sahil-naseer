#!/usr/bin/env python3
"""Draws assets/activity-{dark,light}.svg from real GitHub data (run daily by Actions).

Needs GITHUB_TOKEN. Uses only public data GitHub returns for the user. If the API call
fails, it exits without touching the existing images, so the profile never shows fake numbers.
Test drawing offline: python3 scripts/live_stats.py --demo OUT_DIR
"""
import datetime as dt
import json
import os
import sys
import urllib.request
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_profile import E, MONO, REDUCED, SANS, THEMES, WIPE  # noqa: E402

USER = os.environ.get("PROFILE_USER", "sahil-naseer")
ROOT = Path(__file__).resolve().parent.parent

QUERY = """
query($login:String!){ user(login:$login){
  contributionsCollection{ contributionCalendar{ totalContributions
    weeks{ contributionDays{ date contributionCount } } } }
  repositories(ownerAffiliations:OWNER, privacy:PUBLIC, first:100, isFork:false){
    totalCount nodes{ languages(first:6, orderBy:{field:SIZE,direction:DESC}){ edges{ size node{ name } } } } }
}}"""


def fetch():
    token = os.environ["GITHUB_TOKEN"]
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        raise RuntimeError(data["errors"])
    return data["data"]["user"]


def summarise(user):
    cal = user["contributionsCollection"]["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    weeks = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in cal["weeks"]][-26:]
    today = dt.date.today().isoformat()
    days = [d for d in days if d["date"] <= today]
    streak = 0
    for d in reversed(days):
        if d["contributionCount"] > 0:
            streak += 1
        elif d["date"] == today:
            continue  # today isn't over yet
        else:
            break
    best = cur = 0
    for d in days:
        cur = cur + 1 if d["contributionCount"] > 0 else 0
        best = max(best, cur)
    langs = {}
    for repo in user["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    top = sorted(langs.items(), key=lambda kv: -kv[1])[:5]
    total = sum(v for _, v in top) or 1
    return dict(total=cal["totalContributions"], streak=streak, best=best,
                repos=user["repositories"]["totalCount"], weeks=weeks,
                langs=[(n, v / total) for n, v in top], date=today)


def draw(s, theme):
    c = THEMES[theme]
    W, H = 960, 250
    stats = [(f'{s["total"]:,}', "contributions, past year"), (str(s["streak"]), "day streak now"),
             (str(s["best"]), "longest streak"), (str(s["repos"]), "public repos")]
    out = []
    for i, (n, label) in enumerate(stats):
        x = 32 + (i % 2) * 170
        y = 78 + (i // 2) * 74
        d = 0.3 + i * 0.12
        out.append(f'<g class="st" style="animation-delay:{d:.2f}s"><text class="n" x="{x}" y="{y}">{escape(n)}</text>'
                   f'<text class="sl" x="{x}" y="{y+20}">{escape(label)}</text></g>')
    # weekly bars, last 26 weeks
    bx, by, bw, bh = 360, 40, 568, 120
    peak = max(s["weeks"] + [1])
    n = len(s["weeks"]) or 1
    gap = 4
    w = (bw - gap * (n - 1)) / n
    for i, v in enumerate(s["weeks"]):
        h = max(2, bh * v / peak)
        x = bx + i * (w + gap)
        hot = i == n - 1
        out.append(f'<rect class="bar" style="animation-delay:{0.5 + i*0.035:.2f}s;transform-origin:{x:.1f}px {by+bh}px" '
                   f'x="{x:.1f}" y="{by+bh-h:.1f}" width="{w:.1f}" height="{h:.1f}" rx="2" fill="{c["accent"] if hot else c["hair"]}"/>')
    out.append(f'<text class="cap" x="{bx}" y="{by+bh+20}">last 26 weeks</text>')
    out.append(f'<text class="cap" x="{bx+bw}" y="{by+bh+20}" text-anchor="end">updated {escape(s["date"])}</text>')
    # languages
    lx, ly, lw = 32, 212, 896
    x = lx
    shades = [c["accent"], c["ink"], c["muted"], c["faint"], c["hair"]]
    labels = []
    for i, (name, frac) in enumerate(s["langs"]):
        seg = lw * frac
        out.append(f'<rect class="lang" style="animation-delay:{1.2 + i*0.1:.2f}s;transform-origin:{x:.1f}px 0" x="{x:.1f}" y="{ly}" '
                   f'width="{max(seg-3, 1):.1f}" height="6" rx="3" fill="{shades[i]}"/>')
        labels.append(f'{name} {frac*100:.0f}%')
        x += seg
    out.append(f'<text class="cap lt" x="{lx}" y="{ly+30}">{escape("   ·   ".join(labels))}</text>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H+16}" viewBox="0 0 {W} {H+16}" role="img" aria-label="GitHub activity: {s["total"]} contributions in the last 12 months">
<style>
  .f{{fill:{c["card"]};stroke:{c["hair"]};stroke-width:1}}
  .n{{font:700 30px {SANS};fill:{c["ink"]};letter-spacing:-.02em}}
  .sl{{font:400 12.5px {SANS};fill:{c["muted"]}}}
  .cap{{font:500 11px {MONO};fill:{c["faint"]};letter-spacing:1px}}
  .st{{opacity:0;animation:up .7s {E} both}}
  .bar{{transform:scaleY(0);animation:grow .9s {E} both}}
  .lang{{transform:scaleX(0);animation:growx 1s {WIPE} both}}
  .lt{{opacity:0;animation:up .7s {E} 1.6s both}}
  @keyframes up{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:none}}}}
  @keyframes grow{{to{{transform:scaleY(1)}}}}
  @keyframes growx{{to{{transform:scaleX(1)}}}}
  {REDUCED}
</style>
<rect class="f" x=".5" y=".5" width="{W-1}" height="{H+15}" rx="12"/>
<text class="cap" x="32" y="34">[ ACTIVITY ]</text>
{''.join(out)}
</svg>
'''


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "--demo":
        import random
        rnd = random.Random(3)
        s = dict(total=1234, streak=12, best=40, repos=9, weeks=[rnd.randint(0, 60) for _ in range(26)],
                 langs=[("TypeScript", .42), ("JavaScript", .27), ("Python", .18), ("CSS", .09), ("HTML", .04)],
                 date="demo")
        outdir = Path(sys.argv[2])
    else:
        try:
            s = summarise(fetch())
        except Exception as e:  # keep yesterday's images rather than show anything wrong
            print(f"activity: skipped ({e})")
            return
        outdir = ROOT / "assets"
    for t in THEMES:
        (outdir / f"activity-{t}.svg").write_text(draw(s, t))
    print("activity: drawn", s["total"], s["streak"], s["repos"])


if __name__ == "__main__":
    main()
