"""Builds assets/stats.svg from live public GitHub data (contribution calendar, PRs, languages).
Run: python3 tools/update_stats.py   (set GITHUB_TOKEN to avoid API rate limits)"""
import base64
import datetime as dt
import html
import json
import os
import re
import urllib.request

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


def build():
    total, days = calendar()
    cur, longest = streaks(days)
    if os.environ.get("STATS_OFFLINE"):  # local layout testing only
        prs, langs = 27, [("TypeScript", 81.6), ("Python", 8.8), ("JavaScript", 5.2), ("CSS", 2.5), ("HTML", 1.9)]
    else:
        prs = api(f"/search/issues?q=author:{USER}+type:pr")["total_count"]
        langs = languages()
    W, H = 1200, 840

    tiles = [(f"{total:,}", "CONTRIBUTIONS / LAST 12 MONTHS"), (str(cur), "CURRENT STREAK / DAYS"),
             (str(longest), "LONGEST STREAK / DAYS"), (str(prs), "PULL REQUESTS / ALL TIME")]
    ts = ""
    for i, (n, l) in enumerate(tiles):
        x = 70 + i * 270
        ts += (f'<g><rect x="{x}" y="40" width="230" height="1" fill="{G4}"/>'
               f'<text x="{x}" y="118" font-family="{SERIF}" font-size="76" fill="#fff" class="n" style="animation-delay:{i*.6}s">{n}</text>'
               f'<text x="{x}" y="150" font-family="{MONO}" font-size="10.5" letter-spacing="2" fill="{G3}">{l}</text></g>')

    # heatmap
    shades = ["#151515", "#3d3d3d", "#6e6e6e", "#a9a9a9", "#ffffff"]
    weeks = {}
    for idx, (d, lvl, n) in enumerate(days):
        date = dt.date.fromisoformat(d)
        col = (date - dt.timedelta(days=(date.weekday() + 1) % 7)).toordinal()
        weeks.setdefault(col, []).append((date, lvl, n))
    cols = sorted(weeks)[-53:]
    cell, gap, x0, y0 = 16, 4, 70, 236
    hm, months, last_m = "", "", None
    for ci, c in enumerate(cols):
        x = x0 + ci * (cell + gap)
        g = ""
        for date, lvl, n in weeks[c]:
            r = (date.weekday() + 1) % 7
            g += f'<rect x="{x}" y="{y0 + r*(cell+gap)}" width="{cell}" height="{cell}" rx="4" fill="{shades[lvl]}"/>'
        hm += f'<g class="w" style="animation-delay:{ci*0.07:.2f}s">{g}</g>'
        m = weeks[c][0][0].month
        if m != last_m:
            months += f'<text x="{x}" y="{y0-14}" font-family="{MONO}" font-size="10.5" letter-spacing="1.5" fill="{G3}">{weeks[c][0][0].strftime("%b").upper()}</text>'
            last_m = m
    legend_x = x0 + 53 * (cell + gap) - 5 * 24 - 90
    lg = f'<text x="{legend_x}" y="{y0+7*(cell+gap)+22}" font-family="{MONO}" font-size="10.5" letter-spacing="1.5" fill="{G3}">LESS</text>'
    for i, s in enumerate(shades):
        lg += f'<rect x="{legend_x+50+i*22}" y="{y0+7*(cell+gap)+12}" width="14" height="14" rx="4" fill="{s}"/>'
    lg += f'<text x="{legend_x+50+5*22+8}" y="{y0+7*(cell+gap)+22}" font-family="{MONO}" font-size="10.5" letter-spacing="1.5" fill="{G3}">MORE</text>'


    # ---- race strip: "Need for Commits"
    ry, rh, rw = 452, 120, 800
    avg = total / 365
    lane = ry + 78
    road = (f'<text x="70" y="{ry-14}" font-family="{MONO}" font-size="12" letter-spacing="3" fill="{G3}">NEED FOR COMMITS  /  LAP 01</text>'
            f'<clipPath id="rc"><rect x="70" y="{ry}" width="{rw}" height="{rh}" rx="14"/></clipPath>'
            f'<rect x="70" y="{ry}" width="{rw}" height="{rh}" rx="14" fill="#080808" stroke="{G5}"/>'
            f'<g clip-path="url(#rc)">'
            f'<rect x="70" y="{ry+16}" width="{rw}" height="1" fill="{G4}"/><rect x="70" y="{ry+rh-14}" width="{rw}" height="1" fill="{G4}"/>'
            f'<line class="dash" x1="70" x2="{70+rw+80}" y1="{ry+58}" y2="{ry+58}" stroke="#fff" stroke-opacity=".45" stroke-width="3" stroke-dasharray="46 40"/>')
    for i in range(14):
        yy = ry + 20 + (i * 37) % 92
        ln = 40 + (i * 53) % 110
        road += (f'<rect class="sp" x="{70+rw}" y="{yy}" width="{ln}" height="1.5" fill="#fff" opacity=".35" '
                 f'style="animation-duration:{0.5+(i%5)*0.18:.2f}s;animation-delay:{-(i*0.23):.2f}s"/>')
    def rival(delay, dur, y, sc, shade):
        return (f'<g class="rv" style="animation-duration:{dur}s;animation-delay:{delay}s"><g transform="translate(0,{y}) scale({sc})">'
                f'<path d="M2 -8L8 -16L34 -20L52 -30L92 -30L112 -20L130 -17L134 -8L130 -2L6 -2Z" fill="{shade}"/>'
                f'<path d="M56 -27L90 -27L106 -20L44 -20Z" fill="#000" opacity=".7"/>'
                f'<circle cx="32" cy="-4" r="10" fill="#050505" stroke="#bbb" stroke-width="1.5"/><circle cx="104" cy="-4" r="10" fill="#050505" stroke="#bbb" stroke-width="1.5"/>'
                f'<rect x="-8" y="-12" width="10" height="2" fill="#fff" opacity=".8"/></g></g>')
    road += rival(0, 7, ry + 54, 0.8, "#555") + rival(-3.5, 9.5, ry + 54, 0.75, "#3a3a3a")
    car = (f'<g transform="translate(250,{ry+108})"><g class="cb">'
           f'<path class="fl" d="M-6 -12L-48 -9L-6 -6Z" fill="#fff"/>'
           f'<path d="M130 -14L330 -30L330 6L130 -4Z" fill="url(#hb)" opacity=".9"/>'
           f'<path d="M2 -8L8 -16L34 -20L52 -33L92 -33L112 -20L130 -17L134 -8L130 -2L6 -2Z" fill="url(#cb)"/>'
           f'<path d="M56 -30L90 -30L106 -20L44 -20Z" fill="#0a0a0a"/><path d="M60 -28L72 -28L60 -21Z" fill="#fff" opacity=".18"/>'
           f'<rect x="0" y="-12" width="6" height="3" fill="#fff"/><rect x="127" y="-14" width="7" height="4" rx="2" fill="#fff" filter="url(#gw)"/>'
           f'<path d="M10 -9L126 -9" stroke="#000" stroke-opacity=".35" stroke-width="1.5"/>'
           f'<g><circle cx="32" cy="-4" r="11" fill="#050505" stroke="#fff" stroke-width="2"/><g class="sw1"><path d="M32 -13V5M23 -4H41M26 -10L38 2M38 -10L26 2" stroke="#fff" stroke-width="1.4"/></g></g>'
           f'<g><circle cx="104" cy="-4" r="11" fill="#050505" stroke="#fff" stroke-width="2"/><g class="sw2"><path d="M104 -13V5M95 -4H113M98 -10L110 2M110 -10L98 2" stroke="#fff" stroke-width="1.4"/></g></g>'
           f'</g></g>')
    road += car
    gcx, gcy = 1030, ry + 84
    gauge = (f'<rect x="900" y="{ry}" width="230" height="{rh}" rx="14" fill="#080808" stroke="{G5}"/>'
             f'<path d="M{gcx-56} {gcy} A56 56 0 0 1 {gcx+56} {gcy}" fill="none" stroke="{G4}" stroke-width="3" stroke-linecap="round"/>'
             f'<path class="gv" d="M{gcx-56} {gcy} A56 56 0 0 1 {gcx+56} {gcy}" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-dasharray="176" />')
    for k in range(9):
        a = 3.14159 * (1 - k / 8)
        import math
        x1, y1 = gcx + 48 * math.cos(a), gcy - 48 * math.sin(a)
        x2, y2 = gcx + 56 * math.cos(a), gcy - 56 * math.sin(a)
        gauge += f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{G3}" stroke-width="1.5"/>'
    gauge += (f'<line class="nd" x1="{gcx}" y1="{gcy}" x2="{gcx}" y2="{gcy-44}" stroke="#fff" stroke-width="2.5" stroke-linecap="round" style="transform-origin:{gcx}px {gcy}px"/>'
              f'<circle cx="{gcx}" cy="{gcy}" r="5" fill="#fff"/>'
              f'<text x="{gcx}" y="{gcy+22}" text-anchor="middle" font-family="{SERIF}" font-size="30" fill="#fff">{avg:.1f}</text>'
              f'<text x="{gcx}" y="{ry+22}" text-anchor="middle" font-family="{MONO}" font-size="10" letter-spacing="2" fill="{G3}">COMMITS / DAY</text>')
    race_svg = road + "</g>" + gauge

    # languages
    ly = 650
    lt = f'<text x="70" y="{ly}" font-family="{MONO}" font-size="12" letter-spacing="3" fill="{G3}">MOST USED LANGUAGES</text>'
    barx, barw, acc, bar = 70, 1060, 0, ""
    tones = ["#ffffff", "#c9c9c9", "#9a9a9a", "#707070", "#4a4a4a", "#2d2d2d"]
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
.w{{animation:wv 7s ease-in-out infinite}}@keyframes wv{{0%,100%{{opacity:1}}8%{{opacity:.35}}16%{{opacity:1}}}}
.n{{animation:nn 4s ease-in-out infinite}}@keyframes nn{{50%{{fill:#a3a3a3}}}}
.dash{{animation:ds .35s linear infinite}}@keyframes ds{{to{{stroke-dashoffset:-86}}}}
.sp{{animation:spd linear infinite}}@keyframes spd{{from{{transform:translateX(0)}}to{{transform:translateX(-{rw+260}px)}}}}
.rv{{animation:rvm linear infinite}}@keyframes rvm{{from{{transform:translateX({70+rw+40}px)}}to{{transform:translateX(-200px)}}}}
.cb{{animation:cb .18s ease-in-out infinite alternate}}@keyframes cb{{to{{transform:translateY(-1.2px)}}}}
.fl{{animation:fl .08s steps(1) infinite}}@keyframes fl{{50%{{opacity:.3}}}}
.sw1,.sw2{{transform-box:fill-box;transform-origin:center;animation:wh .25s linear infinite}}@keyframes wh{{to{{transform:rotate(360deg)}}}}
.nd{{animation:nd 3.2s ease-in-out infinite alternate}}@keyframes nd{{from{{transform:rotate(-70deg)}}to{{transform:rotate(62deg)}}}}
.gv{{animation:gv 3.2s ease-in-out infinite alternate}}@keyframes gv{{from{{stroke-dashoffset:150}}to{{stroke-dashoffset:20}}}}
.sh{{animation:sh 6s ease-in-out infinite}}@keyframes sh{{0%{{transform:translateX(-200px)}}60%,100%{{transform:translateX(1100px)}}}}</style>
<defs><linearGradient id="cb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#6a6a6a"/></linearGradient><linearGradient id="hb" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient><filter id="gw" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>
<clipPath id="bc"><rect x="70" y="{ly+22}" width="{barw}" height="16" rx="4"/></clipPath>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="20" fill="#000" stroke="{G5}"/>
{ts}{months}{hm}{lg}{race_svg}{lt}{bar}
<g clip-path="url(#bc)"><rect class="sh" x="70" y="{ly+22}" width="120" height="16" fill="#fff" opacity=".25" transform="skewX(-20)"/></g>
{leg}
<rect x="70" y="{H-64}" width="1060" height="1" fill="{G5}"/>
<text x="70" y="{H-34}" font-family="{MONO}" font-size="10.5" letter-spacing="2" fill="{G3}">LIVE FROM GITHUB / AUTO-REFRESHED DAILY / LAST UPDATE {upd}</text></svg>'''


if __name__ == "__main__":
    with open(OUT, "w") as f:
        f.write(build())
    print("wrote", OUT)
