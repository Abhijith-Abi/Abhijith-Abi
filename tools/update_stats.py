"""Builds assets/stats.svg from live public GitHub data (contribution calendar, PRs, languages).
Run: python3 tools/update_stats.py   (set GITHUB_TOKEN to avoid API rate limits)"""
import base64
import datetime as dt
import html
import json
import math
import os
import re
import urllib.request

from theme import tint, GOLD, GOLD_HI, GOLD_LO, ROSE, CYAN, ORANGE

USER = "Abhijith-Abi"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets", "stats.svg")
TOKEN = os.environ.get("GITHUB_TOKEN")
SERIF = "'Instrument Serif',Georgia,serif"
MONO = "'JetBrains Mono',Menlo,Consolas,monospace"
G3, G4, G5 = "#737373", "#404040", "#1c1c1c"


def get(url, accept=None):
    h = {"User-Agent": "profile-stats"}
    if accept:
        h["Accept"] = accept
    if TOKEN and "api.github.com" in url:
        h["Authorization"] = f"Bearer {TOKEN}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30) as r:
        return r.read().decode()


def api(path):
    return json.loads(get("https://api.github.com" + path))


def calendar():
    page = get(f"https://github.com/users/{USER}/contributions")
    total = int(re.search(r"([\d,]+)\s+contributions?\s+in the last year", page).group(1).replace(",", ""))
    cells = {}
    for m in re.finditer(r'data-date="([\d-]+)"[^>]*?id="(contribution-day-component-\d+-\d+)"[^>]*?data-level="(\d)"', page):
        cells[m.group(2)] = [m.group(1), int(m.group(3)), 0]
    for m in re.finditer(r'for="(contribution-day-component-\d+-\d+)"[^>]*>\s*([^<]*?)\s+on ', page):
        if m.group(1) in cells:
            n = m.group(2).split()[0]
            cells[m.group(1)][2] = 0 if n == "No" else int(n)
    days = sorted(cells.values())
    return total, days


def streaks(days):
    today = dt.date.today().isoformat()
    days = [d for d in days if d[0] <= today]
    longest = run = 0
    for _, _, n in days:
        run = run + 1 if n > 0 else 0
        longest = max(longest, run)
    cur, i = 0, len(days) - 1
    if i >= 0 and days[i][2] == 0:
        i -= 1  # today may not have commits yet
    while i >= 0 and days[i][2] > 0:
        cur += 1
        i -= 1
    return cur, longest


def languages():
    repos = [r for r in api(f"/users/{USER}/repos?per_page=100&type=owner&sort=pushed") if not r["fork"]][:40]
    tot = {}
    for r in repos:
        try:
            for k, v in api(f"/repos/{USER}/{r['name']}/languages").items():
                tot[k] = tot.get(k, 0) + v
        except Exception:
            pass
    s = sum(tot.values()) or 1
    top = sorted(tot.items(), key=lambda kv: -kv[1])[:5]
    other = s - sum(v for _, v in top)
    res = [(k, v / s * 100) for k, v in top]
    if other / s > 0.005:
        res.append(("Other", other / s * 100))
    return res


def font(keys):
    spec = {"is": ("Instrument Serif", "normal", "instrument-serif-400-normal"),
            "isi": ("Instrument Serif", "italic", "instrument-serif-400-italic"),
            "jb4": ("JetBrains Mono", "normal", "jetbrains-mono-400-normal")}
    out = ""
    for k in keys:
        fam, st, f = spec[k]
        b = base64.b64encode(open(os.path.join(HERE, "fonts", f + ".woff2"), "rb").read()).decode()
        out += f"@font-face{{font-family:'{fam}';font-style:{st};font-weight:400;src:url(data:font/woff2;base64,{b}) format('woff2')}}"
    return out


def pad(svg, mx=20, my=18):
    m = re.search(r'viewBox="0 0 (\d+) (\d+)"', svg)
    return svg.replace(m.group(0), f'viewBox="{-mx} {-my} {int(m.group(1))+2*mx} {int(m.group(2))+2*my}"', 1)


def build():
    total, days = calendar()
    cur, longest = streaks(days)
    if os.environ.get("STATS_OFFLINE"):  # local layout testing only
        prs, langs = 31, [("TypeScript", 82.5), ("Python", 9.3), ("JavaScript", 4.3), ("CSS", 2.1), ("HTML", 1.8)]
    else:
        prs = api(f"/search/issues?q=author:{USER}+type:pr")["total_count"]
        langs = languages()
    W, H = 1200, 780

    tiles = [(f"{total:,}", "CONTRIBUTIONS / LAST 12 MONTHS"), (str(cur), "CURRENT STREAK / DAYS"),
             (str(longest), "LONGEST STREAK / DAYS"), (str(prs), "PULL REQUESTS / ALL TIME")]
    ts = ""
    for i, (n, l) in enumerate(tiles):
        x = 70 + i * 270
        ts += (f'<g><rect x="{x}" y="40" width="230" height="1" fill="{G4}"/>'
               f'<text x="{x}" y="118" font-family="{SERIF}" font-size="76" fill="#fff" class="n" style="animation-delay:{i*.6}s">{n}</text>'
               f'<text x="{x}" y="150" font-family="{MONO}" font-size="10.5" letter-spacing="2" fill="{G3}">{l}</text></g>')

    # heatmap: Pac-Man snakes through the 7 rows, eating every contribution, ghosts in pursuit
    shades = ["#f1ebdc", "#f4e3b0", "#ecc86a", "#d4a62a", "#a8780f"]
    weeks = {}
    for idx, (d, lvl, n) in enumerate(days):
        date = dt.date.fromisoformat(d)
        col = (date - dt.timedelta(days=(date.weekday() + 1) % 7)).toordinal()
        weeks.setdefault(col, []).append((date, lvl, n))
    cols = sorted(weeks)[-53:]
    cell, gap, x0, y0 = 16, 4, 70, 262
    ncol = len(cols)
    step = cell + gap
    xa, xb = x0 + cell / 2, x0 + (ncol - 1) * step + cell / 2          # first / last cell centre
    rows_y = [y0 + r * step + cell / 2 for r in range(7)]
    pts = []
    for r in range(7):
        a_, b_ = (xa, xb) if r % 2 == 0 else (xb, xa)
        pts += [(a_, rows_y[r]), (b_, rows_y[r])]
    seg = [0.0]
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        seg.append(seg[-1] + abs(x2 - x1) + abs(y2 - y1))
    L = seg[-1]
    D = 34.0
    path = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    hm, months, last_m = "", "", None
    for ci, c in enumerate(cols):
        x = x0 + ci * step
        g = ""
        for date, lvl, n in weeks[c]:
            r = (date.weekday() + 1) % 7
            cx = x + cell / 2
            dist = seg[2 * r] + abs(cx - pts[2 * r][0])
            f = max((dist - 8) / L, 0.0005)
            if lvl:   # empty days are not pellets: stay put
                g += (f'<rect x="{x}" y="{y0 + r*step}" width="{cell}" height="{cell}" rx="4" fill="{shades[lvl]}">'
                      f'<animate attributeName="opacity" dur="{D}s" repeatCount="indefinite" calcMode="discrete" values="1;0;1" keyTimes="0;{f:.4f};.985"/></rect>')
            else:
                g += f'<rect x="{x}" y="{y0 + r*step}" width="{cell}" height="{cell}" rx="4" fill="{shades[0]}"/>'
        hm += f'<g>{g}</g>'
        m = weeks[c][0][0].month
        if m != last_m:
            months += f'<text x="{x}" y="{y0-14}" font-family="{MONO}" font-size="10.5" letter-spacing="1.5" fill="{G3}">{weeks[c][0][0].strftime("%b").upper()}</text>'
            last_m = m

    def pac_d(t, r=11):
        px, py = r * math.cos(math.radians(t)), r * math.sin(math.radians(t))
        return f"M0 0L{px:.2f} {-py:.2f}A{r} {r} 0 1 0 {px:.2f} {py:.2f}Z"

    def ghost(color, lag):
        body = (f'<path d="M-9 9V-1A9 9 0 0 1 9 -1V9L6 6L3 9L0 6L-3 9L-6 6Z" fill="{color}"/>'
                '<circle cx="-3.4" cy="-2" r="2.7" fill="#fffffe"/><circle cx="3.4" cy="-2" r="2.7" fill="#fffffe"/>'
                '<circle cx="-2.4" cy="-2" r="1.3" fill="#10131f"/><circle cx="4.4" cy="-2" r="1.3" fill="#10131f"/>')
        return (f'<g visibility="hidden"><set attributeName="visibility" to="visible" begin="{lag}s"/>{body}'
                f'<animate attributeName="opacity" dur="{D}s" begin="{lag}s" repeatCount="indefinite" calcMode="discrete" values="1;0" keyTimes="0;.99"/>'
                f'<animateMotion dur="{D}s" begin="{lag}s" repeatCount="indefinite" path="{path}"/></g>')

    sprite = (f'<defs><radialGradient id="pg" cx="35%" cy="30%" r="80%"><stop offset="0" stop-color="{GOLD_HI}"/><stop offset=".6" stop-color="{GOLD}"/><stop offset="1" stop-color="{GOLD_LO}"/></radialGradient>'
              '<filter id="gw" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>'
              f'<g filter="url(#gw)"><g><animateMotion dur="{D}s" repeatCount="indefinite" rotate="auto" path="{path}"/>'
              f'<animate attributeName="opacity" dur="{D}s" repeatCount="indefinite" calcMode="discrete" values="1;0" keyTimes="0;.99"/>'
              f'<path fill="url(#pg)" d="{pac_d(34)}"><animate attributeName="d" dur=".36s" repeatCount="indefinite" values="{pac_d(34)};{pac_d(2)};{pac_d(34)}"/></path></g></g>'
              + ghost(ROSE, 1.6) + ghost(CYAN, 2.5) + ghost(ORANGE, 3.4))
    hud = (f'<text x="70" y="{y0-34}" font-family="{MONO}" font-size="12" letter-spacing="3" fill="{G3}">PAC-COMMITS  /  EAT THE CONTRIBUTIONS</text>'
           f'<text x="1130" y="{y0-34}" text-anchor="end" font-family="{MONO}" font-size="12" letter-spacing="3" fill="{GOLD}">HIGH SCORE {total:,}</text>')
    legend_x = x0 + 53 * (cell + gap) - 5 * 24 - 90
    lg = f'<text x="{legend_x}" y="{y0+7*(cell+gap)+62}" font-family="{MONO}" font-size="10.5" letter-spacing="1.5" fill="{G3}">LESS</text>'
    for i, s in enumerate(shades):
        lg += f'<rect x="{legend_x+50+i*22}" y="{y0+7*(cell+gap)+52}" width="14" height="14" rx="4" fill="{s}"/>'
    lg += f'<text x="{legend_x+50+5*22+8}" y="{y0+7*(cell+gap)+62}" font-family="{MONO}" font-size="10.5" letter-spacing="1.5" fill="{G3}">MORE</text>'

    # languages
    ly = 540
    lt = f'<text x="70" y="{ly}" font-family="{MONO}" font-size="12" letter-spacing="3" fill="{G3}">MOST USED LANGUAGES</text>'
    barx, barw, acc, bar = 70, 1060, 0, ""
    tones = ["#8a6118", "#b8862b", "#d4a62a", "#e6c26a", "#efd89a", "#f4e8c4"]
    tot = sum(p for _, p in langs) or 1
    for i, (k, p) in enumerate(langs):
        wd = barw * p / tot
        bar += f'<rect x="{barx+acc:.1f}" y="{ly+22}" width="{max(wd-3,2):.1f}" height="16" rx="4" fill="{tones[i]}"/>'
        acc += wd
    leg = ""
    for i, (k, p) in enumerate(langs):
        x = 70 + (i % 3) * 360
        y = ly + 80 + (i // 3) * 34
        leg += (f'<circle cx="{x+6}" cy="{y-5}" r="5" fill="{tones[i]}"/>'
                f'<text x="{x+22}" y="{y}" font-family="{MONO}" font-size="14" fill="#e5e5e5">{html.escape(k)}</text>'
                f'<text x="{x+22+len(k)*8.6+14:.0f}" y="{y}" font-family="{MONO}" font-size="14" fill="{G3}">{p:.1f}%</text>')
    upd = dt.date.today().strftime("%Y-%m-%d")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><style>{font(("is","isi","jb4"))}
.n{{animation:nn 4s ease-in-out infinite}}@keyframes nn{{50%{{fill:{GOLD}}}}}
.sh{{animation:sh 6s ease-in-out infinite}}@keyframes sh{{0%{{transform:translateX(-200px)}}60%,100%{{transform:translateX(1100px)}}}}</style>
<clipPath id="bc"><rect x="70" y="{ly+22}" width="{barw}" height="16" rx="4"/></clipPath>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="28" fill="#000" stroke="{G5}"/>
{ts}{hud}{months}{hm}{sprite}{lg}{lt}{bar}
<g clip-path="url(#bc)"><rect class="sh" x="70" y="{ly+22}" width="120" height="16" fill="#fffffe" opacity=".35" transform="skewX(-20)"/></g>
{leg}
<rect x="70" y="{H-64}" width="1060" height="1" fill="{G5}"/>
<text x="70" y="{H-34}" font-family="{MONO}" font-size="10.5" letter-spacing="2" fill="{G3}">LIVE FROM GITHUB / AUTO-REFRESHED DAILY / LAST UPDATE {upd}</text></svg>'''


if __name__ == "__main__":
    with open(OUT, "w") as f:
        f.write(tint(pad(build())))
    print("wrote", OUT)
