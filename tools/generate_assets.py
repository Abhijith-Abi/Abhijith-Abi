"""Generates the animated SVGs used by README.md. Run: python3 tools/generate_assets.py"""
import html
import math
import os
import random

random.seed(11)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
os.makedirs(OUT, exist_ok=True)

MONO = "'JetBrains Mono','Fira Code','SF Mono',Menlo,Consolas,'Courier New',monospace"
CW = 0.6
BG, PANEL = "#05060f", "#0b0d1f"
VIO, CYA, PNK, AMB = "#8b5cf6", "#22d3ee", "#f472b6", "#fbbf24"
TXT, MUTE = "#e8ecff", "#8b93b8"


def w(name, s):
    with open(os.path.join(OUT, name), "w") as f:
        f.write(s)


# ----------------------------------------------------------------- HERO
def hero():
    W, H = 1200, 460
    name, nsize = "ABHIJITH P A", 82
    nw = len(name) * nsize * CW
    nx0 = W / 2 - nw / 2
    sub = "Full Stack Architect  //  AI Engineer  //  Founder @ Abi Solutions"
    ssize = 21
    sw = len(sub) * ssize * CW
    sx = W / 2 - sw / 2
    wa, wb = nx0 + 24, nx0 + nw - 24
    ny = 238
    top = ny - nsize * 0.72  # top edge of capital letters

    # floating code fragments
    frags = ["async/await", "=> {}", "useEffect()", "docker run", "SELECT *", "git push", "<Suspense/>",
             "pip install", "await llm()", "kubectl", "npm run build", "0x1F", "RAG.query()", "{ ai: true }"]
    fl, fcss = [], []
    for i in range(18):
        x = random.randint(30, W - 140)
        c = random.choice([VIO, CYA, PNK, AMB])
        dur = random.uniform(9, 17)
        dl = -random.uniform(0, dur)
        fl.append(f'<text class="fr" x="{x}" y="{H}" fill="{c}" style="animation-duration:{dur:.1f}s;animation-delay:{dl:.1f}s">{html.escape(random.choice(frags))}</text>')
    # perspective floor
    horizon, floor_y = 330, H
    ys = [horizon, 345, 365, 392, 428, 475]
    hl = []
    for i in range(len(ys) - 1):
        d = ys[i + 1] - ys[i]
        hl.append(f'<line x1="0" x2="{W}" y1="{ys[i]}" y2="{ys[i]}" class="hz" style="--d:{d}px;animation-delay:{-i*0.0:.1f}s"/>')
    vl = []
    for k in range(-12, 13):
        x2 = W / 2 + k * 150
        vl.append(f'<line x1="{W/2 + k*14}" y1="{horizon}" x2="{x2}" y2="{H}"/>')

    # particles
    pts = "".join(
        f'<circle class="pt" cx="{random.randint(10,W-10)}" cy="{random.randint(10,H-10)}" r="{random.choice([1,1.2,1.8,2.4])}" fill="{random.choice([CYA,VIO,PNK,"#fff"])}" style="animation-delay:{random.uniform(0,4):.1f}s;animation-duration:{random.uniform(2.5,5):.1f}s"/>'
        for _ in range(70))

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">
<defs>
<linearGradient id="nm" x1="0" x2="1" y1="0" y2="0" gradientUnits="objectBoundingBox">
<stop offset="0" stop-color="{CYA}"/><stop offset=".5" stop-color="{VIO}"/><stop offset="1" stop-color="{PNK}"/>
<animate attributeName="x1" values="0;-1;0" dur="7s" repeatCount="indefinite"/><animate attributeName="x2" values="1;0;1" dur="7s" repeatCount="indefinite"/>
</linearGradient>
<linearGradient id="nmw" x1="0" x2="1"><stop offset="0" stop-color="{CYA}"/><stop offset=".5" stop-color="#fff"/><stop offset="1" stop-color="{PNK}"/></linearGradient>
<radialGradient id="a1" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="{VIO}" stop-opacity=".55"/><stop offset="1" stop-color="{VIO}" stop-opacity="0"/></radialGradient>
<radialGradient id="a2" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="{CYA}" stop-opacity=".45"/><stop offset="1" stop-color="{CYA}" stop-opacity="0"/></radialGradient>
<radialGradient id="a3" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="{PNK}" stop-opacity=".4"/><stop offset="1" stop-color="{PNK}" stop-opacity="0"/></radialGradient>
<linearGradient id="floorfade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG}" stop-opacity="1"/><stop offset=".25" stop-color="{BG}" stop-opacity="0"/></linearGradient>
<linearGradient id="hood" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7c3aed"/><stop offset="1" stop-color="#312e81"/></linearGradient>
<linearGradient id="beam" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{CYA}" stop-opacity="0"/><stop offset=".5" stop-color="{CYA}" stop-opacity=".9"/><stop offset="1" stop-color="{PNK}" stop-opacity="0"/></linearGradient>
<filter id="glow" x="-30%" y="-60%" width="160%" height="220%"><feGaussianBlur stdDeviation="6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="soft"><feGaussianBlur stdDeviation="2"/></filter>
<clipPath id="frame"><rect width="{W}" height="{H}" rx="18"/></clipPath>
</defs>
<style>
text{{font-family:{MONO}}}
.blob1{{animation:b1 12s ease-in-out infinite alternate}}.blob2{{animation:b2 14s ease-in-out infinite alternate}}.blob3{{animation:b3 10s ease-in-out infinite alternate}}
@keyframes b1{{to{{transform:translate(260px,50px)}}}}@keyframes b2{{to{{transform:translate(-300px,-30px)}}}}@keyframes b3{{to{{transform:translate(-120px,60px)}}}}
.pt{{animation:tw 3s ease-in-out infinite}}@keyframes tw{{0%,100%{{opacity:.15}}50%{{opacity:1}}}}
.fr{{font-size:13px;opacity:0;animation:rise linear infinite}}
@keyframes rise{{0%{{opacity:0;transform:translateY(0)}}12%{{opacity:.5}}80%{{opacity:.35}}100%{{opacity:0;transform:translateY(-{H+20}px)}}}}
.grid line{{stroke:{VIO};stroke-opacity:.45;stroke-width:1}}
.hz{{stroke:{CYA};stroke-opacity:.5;stroke-width:1;animation:hz 3s linear infinite}}
@keyframes hz{{0%{{transform:translateY(0);opacity:0}}20%{{opacity:.8}}100%{{transform:translateY(var(--d));opacity:.2}}}}
.name{{font-size:{nsize}px;font-weight:800}}
.g1{{fill:{CYA};animation:g1 5s infinite steps(1)}}.g2{{fill:{PNK};animation:g2 5s infinite steps(1)}}
@keyframes g1{{0%,86%{{transform:translate(0,0);opacity:0}}87%{{transform:translate(-6px,1px);opacity:.85}}90%{{transform:translate(5px,-2px);opacity:.85}}93%,100%{{transform:translate(0,0);opacity:0}}}}
@keyframes g2{{0%,87%{{transform:translate(0,0);opacity:0}}88%{{transform:translate(6px,-1px);opacity:.85}}91%{{transform:translate(-5px,2px);opacity:.85}}94%,100%{{transform:translate(0,0);opacity:0}}}}
.shine{{animation:shine 6s ease-in-out infinite}}@keyframes shine{{0%{{transform:translateX(-{nw+120:.0f}px)}}40%,100%{{transform:translateX({nw+120:.0f}px)}}}}
.scan{{animation:scan 6s linear infinite}}@keyframes scan{{from{{transform:translateY(-80px)}}to{{transform:translateY({H}px)}}}}
.blink{{animation:bl 1s steps(1) infinite}}@keyframes bl{{50%{{opacity:0}}}}
.walk{{animation:walk 15s linear infinite}}
@keyframes walk{{0%{{transform:translate({wa:.0f}px,{top:.0f}px) scaleX(1)}}47%{{transform:translate({wb:.0f}px,{top:.0f}px) scaleX(1)}}50%{{transform:translate({wb:.0f}px,{top:.0f}px) scaleX(-1)}}97%{{transform:translate({wa:.0f}px,{top:.0f}px) scaleX(-1)}}100%{{transform:translate({wa:.0f}px,{top:.0f}px) scaleX(1)}}}}
.bob{{animation:bob .5s ease-in-out infinite alternate}}@keyframes bob{{to{{transform:translateY(-2.2px)}}}}
.sw{{transform-box:fill-box;transform-origin:50% 0}}
.p1{{animation:s1 .5s ease-in-out infinite alternate}}.p2{{animation:s2 .5s ease-in-out infinite alternate}}
@keyframes s1{{from{{transform:rotate(-30deg)}}to{{transform:rotate(30deg)}}}}@keyframes s2{{from{{transform:rotate(30deg)}}to{{transform:rotate(-30deg)}}}}
.cover{{transform-box:fill-box;transform-origin:100% 50%;animation:ty 10s infinite}}
@keyframes ty{{0%,6%{{transform:scaleX(1);animation-timing-function:steps({len(sub)})}}52%,92%{{transform:scaleX(0)}}92.1%,100%{{transform:scaleX(1)}}}}
.cur{{animation:cu 10s infinite}}
@keyframes cu{{0%,6%{{transform:translateX(0);animation-timing-function:steps({len(sub)})}}52%,92%{{transform:translateX({sw:.0f}px)}}92.1%,100%{{transform:translateX(0)}}}}
.led{{animation:bl 1.2s steps(1) infinite}}
.ring{{transform-box:fill-box;transform-origin:center;animation:spin 18s linear infinite}}.ring2{{animation-duration:26s;animation-direction:reverse}}
@keyframes spin{{to{{transform:rotate(360deg)}}}}
</style>
<g clip-path="url(#frame)">
<rect width="{W}" height="{H}" fill="{BG}"/>
<circle class="blob1" cx="220" cy="130" r="260" fill="url(#a1)"/>
<circle class="blob2" cx="980" cy="150" r="260" fill="url(#a2)"/>
<circle class="blob3" cx="600" cy="400" r="240" fill="url(#a3)"/>
<g class="grid" opacity=".8">{''.join(vl)}{''.join(hl)}</g>
<rect y="{horizon-40}" width="{W}" height="{H-horizon+40}" fill="url(#floorfade)"/>
{pts}
{''.join(fl)}
<!-- HUD rings -->
<g fill="none" stroke-width="1.4">
<circle class="ring" cx="1030" cy="130" r="58" stroke="{CYA}" stroke-opacity=".55" stroke-dasharray="6 10"/>
<circle class="ring ring2" cx="1030" cy="130" r="42" stroke="{PNK}" stroke-opacity=".6" stroke-dasharray="2 8"/>
<circle cx="1030" cy="130" r="4" fill="{CYA}" class="led"/>
<circle class="ring ring2" cx="170" cy="340" r="50" stroke="{VIO}" stroke-opacity=".6" stroke-dasharray="8 8"/>
<circle class="ring" cx="170" cy="340" r="34" stroke="{CYA}" stroke-opacity=".5" stroke-dasharray="3 7"/>
</g>
<g font-size="12" fill="{MUTE}">
<text x="30" y="40"><tspan fill="{CYA}">abi@wayanad</tspan>:~$ ./boot --future</text>
<text x="{W-30}" y="40" text-anchor="end"><tspan class="led" fill="{PNK}">●</tspan> SYSTEM ONLINE  /  BUILD 2026</text>
<text x="30" y="{H-24}">lat 11.6854 N  lon 76.1320 E</text>
<text x="{W-30}" y="{H-24}" text-anchor="end">latency 12ms  //  uptime ∞</text>
</g>
<g fill="none" stroke="{CYA}" stroke-width="2" opacity=".75">
<path d="M16 44V16H44"/><path d="M{W-16} 44V16H{W-44}"/><path d="M16 {H-44}V{H-16}H44"/><path d="M{W-16} {H-44}V{H-16}H{W-44}"/></g>
<rect class="scan" width="{W}" height="80" fill="{CYA}" opacity=".05"/>
<!-- NAME -->
<g filter="url(#glow)">
<text class="name g1" x="{W/2}" y="{ny}" text-anchor="middle" textLength="{nw:.0f}">{name}</text>
<text class="name g2" x="{W/2}" y="{ny}" text-anchor="middle" textLength="{nw:.0f}">{name}</text>
<text class="name" x="{W/2}" y="{ny}" text-anchor="middle" fill="url(#nm)" textLength="{nw:.0f}">{name}</text>
</g>
<rect x="{nx0-10:.0f}" y="{ny+14}" width="{nw+20:.0f}" height="3" rx="1.5" fill="url(#beam)"/>
<!-- WALKER -->
<g class="walk"><g class="bob">
<rect x="-18" y="-42" width="10" height="22" rx="3" fill="#1e1b4b" stroke="{VIO}"/><circle cx="-13" cy="-36" r="1.8" fill="{CYA}" class="led"/>
<g class="sw p2"><rect x="-2" y="-38" width="6" height="16" rx="3" fill="#4c1d95"/><circle cx="1" cy="-21" r="3.2" fill="#f3c9a5"/></g>
<g class="sw p2"><rect x="-6" y="-17" width="7" height="14" rx="3" fill="#1e1b4b"/><rect x="-8" y="-4" width="12" height="4.5" rx="2.2" fill="#f1f5ff"/><rect x="-8" y="-1" width="12" height="1.6" fill="{CYA}"/></g>
<g class="sw p1"><rect x="0" y="-17" width="7" height="14" rx="3" fill="#312e81"/><rect x="-2" y="-4" width="12" height="4.5" rx="2.2" fill="#f1f5ff"/><rect x="-2" y="-1" width="12" height="1.6" fill="{CYA}"/></g>
<rect x="-10" y="-42" width="20" height="28" rx="8" fill="url(#hood)"/>
<rect x="-4" y="-24" width="9" height="5" rx="2" fill="#000" opacity=".25"/>
<ellipse cx="1" cy="-52" rx="9" ry="10" fill="#f3c9a5"/>
<path d="M-9 -53C-10 -66 8 -68 11 -55C6 -59 0 -58 -4 -55C-6 -53 -8 -52 -9 -53Z" fill="#12082a"/>
<rect x="-6" y="-55" width="5" height="8" rx="2.5" fill="{VIO}"/><path d="M-4 -58C-4 -64 5 -64 5 -58" fill="none" stroke="{VIO}" stroke-width="1.6"/>
<rect x="3" y="-55" width="9" height="4" rx="2" fill="{CYA}" filter="url(#glow)"/>
<g class="sw p1"><rect x="-3" y="-38" width="6" height="16" rx="3" fill="url(#hood)"/><circle cx="0" cy="-21" r="3.4" fill="#f3c9a5"/></g>
</g></g>
<!-- sub -->
<clipPath id="tc"><rect x="{sx:.0f}" y="280" height="36" width="0"><animate attributeName="width" dur="10s" repeatCount="indefinite" keyTimes="0;.06;.52;.92;.921;1" values="0;0;{sw:.0f};{sw:.0f};0;0"/></rect></clipPath>
<text x="{sx:.0f}" y="305" font-size="{ssize}" fill="{TXT}" textLength="{sw:.0f}" lengthAdjust="spacing" clip-path="url(#tc)">{sub}</text>
<rect x="{sx:.0f}" y="285" width="10" height="24" fill="{CYA}"><animate attributeName="x" dur="10s" repeatCount="indefinite" keyTimes="0;.06;.52;.92;.921;1" values="{sx:.0f};{sx:.0f};{sx+sw:.0f};{sx+sw:.0f};{sx:.0f};{sx:.0f}"/></rect>
<rect width="{W}" height="{H}" rx="18" fill="none" stroke="{VIO}" stroke-opacity=".5"/>
</g>
</svg>'''


# ----------------------------------------------------------------- TERMINAL
def terminal():
    W, H = 900, 340
    D, fs, lh, x0 = 26, 14, 28, 34
    ps = "abi@wayanad:~$ "
    lines = [
        ("p", "whoami"), ("o", "abhijith-pa  |  founder @ abi-solutions  |  wayanad, kerala"),
        ("p", "cat stack.txt"), ("o", "react19 · nextjs14 · typescript · django · postgres · redis · aws · docker"),
        ("p", "ls ./projects"), ("o", "start-visa  house-of-vaz  yuva-paripalan  palana-neuro-sync  hosface  finwage"),
        ("p", "./status.sh --now"), ("o", "[ OK ] shipping production systems  [ OK ] training ai agents  [ .. ] coffee"),
    ]
    t, items, kf = 3.0, [], []
    for i, (k, txt) in enumerate(lines):
        y = 94 + i * lh
        full = (ps if k == "p" else "") + txt
        n = len(full)
        wpx = n * fs * CW
        dur = (0.9 + n * 0.045) if k == "p" else 0.7
        a, b = t / D * 100, (t + dur) / D * 100
        t += dur + (0.35 if k == "p" else 0.5)
        body = (f'<tspan fill="{CYA}">{ps}</tspan><tspan fill="{TXT}">{txt}</tspan>' if k == "p"
                else f'<tspan fill="{PNK if i in (1,) else VIO if i in (3,) else AMB if i == 5 else "#a5f3fc"}">{txt}</tspan>')
        items.append(f'<g><text x="{x0}" y="{y}" font-size="{fs}" textLength="{wpx:.0f}" lengthAdjust="spacing">{body}</text>'
                     f'<rect class="c{i} cv" x="{x0-1}" y="{y-fs-2}" width="{wpx+3:.0f}" height="{lh-4}" fill="{PANEL}"/>'
                     f'<rect class="u{i} cu" x="{x0}" y="{y-fs}" width="8" height="{fs+4}" fill="{PNK}"/></g>')
        kf.append(f'.c{i}{{animation:c{i} {D}s infinite}}@keyframes c{i}{{0%,{a:.2f}%{{transform:scaleX(1);animation-timing-function:steps({n})}}{b:.2f}%,96%{{transform:scaleX(0)}}96.1%,100%{{transform:scaleX(1)}}}}'
                  f'.u{i}{{opacity:0;animation:u{i} {D}s infinite}}@keyframes u{i}{{0%,{a:.2f}%{{opacity:1;transform:translateX(0);animation-timing-function:steps({n})}}{b:.2f}%{{opacity:1;transform:translateX({wpx:.0f}px)}}{b+.01:.2f}%,100%{{opacity:0;transform:translateX({wpx:.0f}px)}}}}')
    ly = 94 + len(lines) * lh
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">
<defs><linearGradient id="tb" x1="0" x2="1"><stop offset="0" stop-color="{VIO}"/><stop offset="1" stop-color="{CYA}"/></linearGradient></defs>
<style>text{{font-family:{MONO}}}.cv,.cu{{transform-box:fill-box}}.cv{{transform-origin:100% 50%}}{''.join(kf)}.cursor{{animation:bl 1s steps(1) infinite}}@keyframes bl{{50%{{opacity:0}}}}</style>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="{PANEL}" stroke="url(#tb)" stroke-width="1.5"/>
<path d="M1 14a13 13 0 0 1 13-13h{W-28}a13 13 0 0 1 13 13V40H1z" fill="#12153a"/>
<circle cx="26" cy="21" r="6" fill="{PNK}"/><circle cx="48" cy="21" r="6" fill="{AMB}"/><circle cx="70" cy="21" r="6" fill="{CYA}"/>
<text x="{W/2}" y="26" text-anchor="middle" font-size="13" fill="{MUTE}">abi@wayanad: ~/profile  --  zsh</text>
{''.join(items)}
<text x="{x0}" y="{ly+4}" font-size="{fs}" fill="{CYA}">{ps}</text>
<rect class="cursor" x="{x0+len(ps)*fs*CW:.0f}" y="{ly-fs+4}" width="8" height="{fs+4}" fill="{PNK}"/>
</svg>'''


# ----------------------------------------------------------------- MARQUEE
def marquee():
    W, H = 1200, 130
    r1 = [("React 19", "#61dafb"), ("Next.js 14", "#ffffff"), ("TypeScript", "#3b82f6"), ("Tailwind", CYA), ("Redux", VIO), ("Zustand", AMB),
          ("Django REST", "#34d399"), ("Python", "#facc15"), ("PostgreSQL", "#60a5fa"), ("Redis", "#f87171"), ("Celery", "#a3e635")]
    r2 = [("AWS EC2", "#fb923c"), ("S3", "#fb923c"), ("Docker", "#38bdf8"), ("Nginx", "#4ade80"), ("GitHub Actions", "#60a5fa"),
          ("CI/CD", CYA), ("LLM Agents", PNK), ("RAG", "#c084fc"), ("WhatsApp Bots", "#4ade80"), ("Telegram Bots", CYA), ("Vercel", "#ffffff")]

    def row(items, y):
        x, out = 0, []
        for n, c in items:
            wd = len(n) * 8.4 + 46
            out.append(f'<g transform="translate({x:.0f},{y})"><rect width="{wd:.0f}" height="38" rx="19" fill="{PANEL}" stroke="{c}" stroke-opacity=".6"/><circle cx="19" cy="19" r="5" fill="{c}"/><circle cx="19" cy="19" r="9" fill="{c}" opacity=".18"/><text x="34" y="24" font-size="14" fill="{TXT}">{n}</text></g>')
            x += wd + 14
        return "".join(out), x

    a, wa = row(r1, 10)
    b, wb = row(r2, 74)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">
<defs><linearGradient id="m" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".08" stop-color="#fff"/><stop offset=".92" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<mask id="mk"><rect width="{W}" height="{H}" fill="url(#m)"/></mask></defs>
<style>text{{font-family:{MONO}}}.a{{animation:l {wa/55:.0f}s linear infinite}}.b{{animation:r {wb/55:.0f}s linear infinite}}
@keyframes l{{to{{transform:translateX(-{wa:.0f}px)}}}}@keyframes r{{from{{transform:translateX(-{wb:.0f}px)}}to{{transform:translateX(0)}}}}</style>
<g mask="url(#mk)"><g class="a">{a}<g transform="translate({wa:.0f},0)">{a}</g><g transform="translate({2*wa:.0f},0)">{a}</g></g>
<g class="b">{b}<g transform="translate({wb:.0f},0)">{b}</g><g transform="translate({2*wb:.0f},0)">{b}</g></g></g></svg>'''


# ----------------------------------------------------------------- DIVIDER
def divider():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 30">
<defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="{VIO}" stop-opacity="0"/><stop offset=".3" stop-color="{VIO}"/><stop offset=".7" stop-color="{CYA}"/><stop offset="1" stop-color="{PNK}" stop-opacity="0"/></linearGradient>
<filter id="gl"><feGaussianBlur stdDeviation="3"/></filter></defs>
<style>.p{{animation:m 3.6s linear infinite}}@keyframes m{{from{{transform:translateX(-160px)}}to{{transform:translateX(1200px)}}}}.d{{animation:r 6s linear infinite;transform-box:fill-box;transform-origin:center}}@keyframes r{{to{{transform:rotate(360deg)}}}}</style>
<rect y="14" width="1200" height="2" fill="url(#g)" opacity=".45"/>
<rect class="p" y="12" width="160" height="6" rx="3" fill="url(#g)" filter="url(#gl)"/>
<rect class="p" y="13.5" width="160" height="3" rx="1.5" fill="url(#g)"/>
<rect class="d" x="593" y="8" width="14" height="14" fill="none" stroke="{CYA}" stroke-width="1.5"/>
<rect x="598" y="13" width="4" height="4" fill="{PNK}"/>
</svg>'''


# ----------------------------------------------------------------- ORBIT
def orbit():
    W, H = 760, 560
    cx, cy = 380, 280
    rings = [
        (120, 22, False, ["React", "Next.js", "TypeScript"]),
        (185, 34, True, ["Django", "PostgreSQL", "Redis", "Python"]),
        (250, 50, False, ["AWS", "Docker", "LLM Agents", "RAG", "CI/CD"]),
    ]
    css, body = [], []
    cols = [CYA, VIO, PNK, AMB, "#34d399"]
    for ri, (r, dur, rev, names) in enumerate(rings):
        d = "reverse" if rev else "normal"
        css.append(f'.o{ri}{{transform-origin:{cx}px {cy}px;animation:spin {dur}s linear infinite {d}}}.k{ri}{{transform-box:fill-box;transform-origin:center;animation:spin {dur}s linear infinite {"normal" if rev else "reverse"}}}')
        nodes = []
        for ni, n in enumerate(names):
            a = 2 * math.pi * ni / len(names) + ri
            x, y = cx + r * math.cos(a), cy + r * math.sin(a)
            wd = len(n) * 8.2 + 34
            c = cols[(ri + ni) % len(cols)]
            nodes.append(f'<g transform="translate({x:.1f},{y:.1f})"><g class="k{ri}"><rect x="{-wd/2:.0f}" y="-15" width="{wd:.0f}" height="30" rx="15" fill="{PANEL}" stroke="{c}" stroke-opacity=".8"/><circle cx="{-wd/2+15:.0f}" cy="0" r="4" fill="{c}"/><text x="{-wd/2+26:.0f}" y="4.5" font-size="13" fill="{TXT}">{n}</text></g></g>')
        body.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{[CYA,VIO,PNK][ri]}" stroke-opacity=".35" stroke-dasharray="4 8"/><g class="o{ri}">{"".join(nodes)}</g>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">
<defs>
<radialGradient id="core" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#fff"/><stop offset=".25" stop-color="{CYA}"/><stop offset=".6" stop-color="{VIO}"/><stop offset="1" stop-color="{VIO}" stop-opacity="0"/></radialGradient>
<filter id="gl" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="8"/></filter>
</defs>
<style>text{{font-family:{MONO}}}@keyframes spin{{to{{transform:rotate(360deg)}}}}{''.join(css)}
.pulse{{transform-box:fill-box;transform-origin:center;animation:pu 3s ease-in-out infinite}}@keyframes pu{{50%{{transform:scale(1.15)}}}}</style>
{''.join(body)}
<circle class="pulse" cx="{cx}" cy="{cy}" r="62" fill="url(#core)" filter="url(#gl)" opacity=".8"/>
<circle class="pulse" cx="{cx}" cy="{cy}" r="40" fill="url(#core)"/>
<text x="{cx}" y="{cy+7}" text-anchor="middle" font-size="20" font-weight="800" fill="#0b0d1f">ABI</text>
</svg>'''


# ----------------------------------------------------------------- DESK
def desk():
    W, H = 600, 420
    cols = [CYA, VIO, PNK, AMB, TXT, "#34d399"]
    code, y = [], 0
    for _ in range(16):
        ind = random.choice([0, 0, 14, 28, 28, 42])
        x, segs = ind, []
        for _ in range(random.randint(2, 4)):
            s = random.randint(16, 52)
            segs.append(f'<rect x="{x}" y="{y}" width="{s}" height="5" rx="2" fill="{random.choice(cols)}"/>')
            x += s + 6
        code.append("".join(segs))
        y += 13
    block = "".join(code)
    stars = "".join(f'<circle class="st" style="animation-delay:{random.uniform(0,3):.1f}s" cx="{random.randint(20,580)}" cy="{random.randint(14,170)}" r="{random.choice([1,1,1.6])}" fill="#fff"/>' for _ in range(30))
    keys = "".join(f'<rect class="k" style="animation-delay:{random.uniform(0,.5):.2f}s" x="{256+i*9}" y="311" width="6" height="3" rx="1" fill="#475569"/>' for i in range(11))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">
<defs>
<clipPath id="scr"><rect x="292" y="96" width="246" height="150" rx="5"/></clipPath>
<clipPath id="all"><rect width="{W}" height="{H}" rx="18"/></clipPath>
<radialGradient id="gl" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="{VIO}" stop-opacity=".5"/><stop offset="1" stop-color="{VIO}" stop-opacity="0"/></radialGradient>
<linearGradient id="hood" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7c3aed"/><stop offset="1" stop-color="#312e81"/></linearGradient>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a0b24"/><stop offset="1" stop-color="#1b1245"/></linearGradient>
<linearGradient id="skin" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f6d3b3"/><stop offset="1" stop-color="#e0a97f"/></linearGradient>
<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>
<style>
text{{font-family:{MONO}}}
.st{{animation:tw 3s ease-in-out infinite}}@keyframes tw{{50%{{opacity:.15}}}}
.scroll{{animation:sc 7s linear infinite}}@keyframes sc{{to{{transform:translateY(-{13*8}px)}}}}
.fl{{animation:fl 4s ease-in-out infinite}}@keyframes fl{{50%{{transform:translateY(-12px)}}}}
.steam{{opacity:0;animation:sm 2.4s ease-out infinite}}@keyframes sm{{0%{{opacity:0;transform:translateY(0)}}30%{{opacity:.7}}100%{{opacity:0;transform:translateY(-22px)}}}}
.pulse{{animation:pl 3s ease-in-out infinite}}@keyframes pl{{50%{{opacity:.5}}}}
.bl{{animation:b 1s steps(1) infinite}}@keyframes b{{50%{{opacity:0}}}}
.k{{animation:kk .5s steps(1) infinite}}@keyframes kk{{50%{{fill:{CYA}}}}}
.head{{transform-box:fill-box;transform-origin:50% 100%;animation:hd 2.4s ease-in-out infinite}}@keyframes hd{{50%{{transform:rotate(2.5deg)}}}}
.eye{{transform-box:fill-box;transform-origin:center;animation:eye 4s infinite}}@keyframes eye{{0%,92%,100%{{transform:scaleY(1)}}95%{{transform:scaleY(.1)}}}}
.breath{{animation:br 3s ease-in-out infinite}}@keyframes br{{50%{{transform:translateY(-1.5px)}}}}
.ring{{transform-box:fill-box;transform-origin:center;animation:sp 12s linear infinite}}@keyframes sp{{to{{transform:rotate(360deg)}}}}
.eq rect{{transform-box:fill-box;transform-origin:50% 100%;animation:eq .8s ease-in-out infinite alternate}}@keyframes eq{{from{{transform:scaleY(.3)}}to{{transform:scaleY(1)}}}}
</style>
<g clip-path="url(#all)">
<rect width="{W}" height="{H}" fill="url(#sky)"/>{stars}
<circle cx="80" cy="64" r="24" fill="#e8ecff"/><circle cx="91" cy="57" r="22" fill="#12123a"/>
<rect y="356" width="{W}" height="64" fill="#0b0d1f"/>
<rect x="160" y="320" width="430" height="14" rx="4" fill="#1b2148"/><rect x="180" y="334" width="10" height="86" fill="#141a3a"/><rect x="560" y="334" width="10" height="86" fill="#141a3a"/>
<ellipse cx="415" cy="170" rx="210" ry="140" fill="url(#gl)" class="pulse"/>
<!-- monitor -->
<rect x="276" y="80" width="278" height="182" rx="10" fill="#171b3d" stroke="{VIO}" stroke-opacity=".7"/>
<rect x="292" y="96" width="246" height="150" rx="5" fill="#070818"/>
<g clip-path="url(#scr)"><g transform="translate(304,106)"><g class="scroll">{block}<g transform="translate(0,{13*16})">{block}</g></g></g>
<rect x="292" y="96" width="246" height="150" fill="{CYA}" opacity=".05" class="pulse"/>
<rect x="292" y="222" width="246" height="24" fill="#070818"/></g>
<rect x="304" y="229" width="8" height="10" fill="{PNK}" class="bl"/><text x="318" y="238" font-size="10" fill="{CYA}">build passing  ✓  deploying...</text>
<rect x="404" y="262" width="26" height="42" fill="#171b3d"/><rect x="372" y="302" width="90" height="8" rx="3" fill="#2a3070"/>
<g class="eq" fill="{PNK}" opacity=".9"><rect x="500" y="262" width="4" height="14"/><rect x="507" y="262" width="4" height="14"/><rect x="514" y="262" width="4" height="14"/></g>
<!-- keyboard -->
<rect x="250" y="308" width="106" height="10" rx="3" fill="#0b0d1f" stroke="{VIO}" stroke-opacity=".6"/>{keys}
<!-- coffee -->
<rect x="480" y="296" width="26" height="24" rx="4" fill="#e8ecff"/><path d="M506 302h6a5 5 0 0 1 0 12h-6" fill="none" stroke="#e8ecff" stroke-width="3"/>
<g stroke="#c7d2fe" stroke-width="2" fill="none" stroke-linecap="round"><path class="steam" d="M488 290q-4-6 0-12"/><path class="steam" style="animation-delay:.8s" d="M497 290q4-6 0-12"/></g>
<!-- chair -->
<rect x="64" y="200" width="14" height="116" rx="6" fill="#1b2148"/><rect x="64" y="312" width="120" height="12" rx="5" fill="#1b2148"/>
<rect x="118" y="324" width="8" height="40" fill="#1b2148"/><rect x="84" y="362" width="76" height="8" rx="4" fill="#1b2148"/>
<!-- character -->
<g class="breath">
<rect x="104" y="334" width="18" height="26" rx="4" fill="#1e1b4b"/><rect x="94" y="356" width="34" height="9" rx="4.5" fill="#f1f5ff"/><rect x="94" y="362" width="34" height="3" fill="{CYA}"/>
<rect x="86" y="290" width="104" height="26" rx="10" fill="#1e1b4b"/>
<rect x="166" y="290" width="24" height="52" rx="8" fill="#1e1b4b"/><rect x="158" y="338" width="36" height="9" rx="4.5" fill="#f1f5ff"/><rect x="158" y="344" width="36" height="3" fill="{CYA}"/>
<rect x="84" y="214" width="68" height="88" rx="16" fill="url(#hood)"/>
<rect x="88" y="214" width="60" height="10" rx="5" fill="#a78bfa" opacity=".35"/>
<g class="head">
<ellipse cx="124" cy="180" rx="29" ry="32" fill="url(#skin)"/>
<path d="M95 178C90 140 138 130 154 162C142 154 122 156 110 164C102 168 98 172 95 178Z" fill="#12082a"/>
<rect x="96" y="172" width="12" height="20" rx="6" fill="{VIO}"/><path d="M99 172C97 148 126 142 134 158" fill="none" stroke="{VIO}" stroke-width="4" stroke-linecap="round"/>
<g class="eye"><ellipse cx="141" cy="178" rx="3" ry="3.5" fill="#12082a"/></g>
<rect x="132" y="170" width="28" height="12" rx="6" fill="none" stroke="{CYA}" stroke-width="2" filter="url(#glow)" opacity=".9"/>
<path d="M148 194q6 2 10 0" fill="none" stroke="#a0674a" stroke-width="2" stroke-linecap="round"/>
</g>
<line x1="112" y1="240" x2="170" y2="278" stroke="url(#hood)" stroke-width="15" stroke-linecap="round"/>
<line x1="170" y1="278" x2="262" y2="306" stroke="#4c1d95" stroke-width="13" stroke-linecap="round"><animate attributeName="y2" values="306;300;306" dur=".4s" repeatCount="indefinite"/></line>
<circle cx="266" cy="306" r="7" fill="url(#skin)"><animate attributeName="cy" values="306;300;306" dur=".4s" repeatCount="indefinite"/></circle>
<line x1="126" y1="248" x2="182" y2="284" stroke="#1e1b4b" stroke-width="14" stroke-linecap="round"/>
<line x1="182" y1="284" x2="296" y2="306" stroke="#1e1b4b" stroke-width="12" stroke-linecap="round"><animate attributeName="y2" values="300;306;300" dur=".4s" repeatCount="indefinite"/></line>
<circle cx="299" cy="306" r="7" fill="#d9a07a"><animate attributeName="cy" values="300;306;300" dur=".4s" repeatCount="indefinite"/></circle>
</g>
<!-- floating -->
<g font-size="21" font-weight="700">
<text class="fl" x="214" y="88" fill="{CYA}">&lt;/&gt;</text>
<text class="fl" style="animation-delay:-1.3s" x="552" y="62" fill="{VIO}">{{ }}</text>
<text class="fl" style="animation-delay:-2.2s" x="556" y="210" fill="{PNK}">AI</text>
<text class="fl" style="animation-delay:-.7s" x="212" y="140" fill="{AMB}">git</text>
<text class="fl" style="animation-delay:-3s" x="470" y="40" fill="#34d399">$_</text>
</g>
<circle class="ring" cx="540" cy="150" r="0" fill="none"/>
</g>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="18" fill="none" stroke="{VIO}" stroke-opacity=".5"/>
</svg>'''


for n, f in [("hero.svg", hero), ("terminal.svg", terminal), ("marquee.svg", marquee),
             ("divider.svg", divider), ("orbit.svg", orbit), ("desk.svg", desk)]:
    w(n, f())
print("ok")
