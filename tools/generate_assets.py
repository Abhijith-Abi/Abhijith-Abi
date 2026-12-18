"""Generates the animated SVGs used by README.md (obsidian + ivory + Pac-Man gold theme).
Run: python3 tools/generate_assets.py   (fonts are embedded from tools/fonts, all OFL licensed)"""
import base64
import html
import math
import os
import random
import re
import textwrap

from theme import tint, GOLD, GOLD_HI, GOLD_LO, ROSE, CYAN as GCYAN, ORANGE

random.seed(11)
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets")
os.makedirs(OUT, exist_ok=True)

SERIF = "'Instrument Serif',Georgia,'Times New Roman',serif"
SANS = "Inter,-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "'JetBrains Mono',Menlo,Consolas,'Courier New',monospace"
CW = 0.6

# monochrome palette (legacy functions use the colour names, all mapped to greys)
BG, PANEL = "#000000", "#0a0a0a"
VIO, CYA, PNK, AMB = "#8a8a8a", "#ffffff", "#d4d4d4", "#b5b5b5"
TXT, MUTE = "#fafafa", "#8a8a8a"
G2, G3, G4, G5 = "#a3a3a3", "#737373", "#404040", "#1c1c1c"

FONT_FILES = {
    "is": ("Instrument Serif", "normal", 400, "instrument-serif-400-normal"),
    "isi": ("Instrument Serif", "italic", 400, "instrument-serif-400-italic"),
    "in4": ("Inter", "normal", 400, "inter-400-normal"),
    "in6": ("Inter", "normal", 600, "inter-600-normal"),
    "jb4": ("JetBrains Mono", "normal", 400, "jetbrains-mono-400-normal"),
    "jb6": ("JetBrains Mono", "normal", 600, "jetbrains-mono-600-normal"),
}


def fontcss(keys):
    out = []
    for k in keys:
        fam, style, wt, f = FONT_FILES[k]
        b = base64.b64encode(open(os.path.join(HERE, "fonts", f + ".woff2"), "rb").read()).decode()
        out.append(f"@font-face{{font-family:'{fam}';font-style:{style};font-weight:{wt};src:url(data:font/woff2;base64,{b}) format('woff2')}}")
    return "".join(out)


def gray(s):
    def f(m):
        h = m.group(1)
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
        l = (0.299 * r + 0.587 * g + 0.114 * b) / 255
        v = round(255 * (l ** 0.8))
        return "#%02x%02x%02x" % (v, v, v)
    return re.sub(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b", f, s)


def pad(svg, mx=20, my=16):
    """Transparent breathing room around an SVG: grows the viewBox, layout stays untouched."""
    m = re.search(r'viewBox="0 0 (\d+) (\d+)"', svg)
    W, H = int(m.group(1)), int(m.group(2))
    return svg.replace(m.group(0), f'viewBox="{-mx} {-my} {W+2*mx} {H+2*my}"', 1)


def w(name, s, fonts=("jb4", "jb6"), mono=False):
    s = s.replace("<style>", "<style>" + fontcss(fonts), 1)
    if name not in ("hero.svg",):
        m = re.search(r'viewBox="0 0 (\d+) (\d+)">', s)
        s = s.replace(m.group(0), m.group(0) + f'<rect x=".5" y=".5" width="{int(m.group(1))-1}" height="{int(m.group(2))-1}" rx="28" fill="#000" stroke="#1c1c1c"/>', 1)
    with open(os.path.join(OUT, name), "w") as fh:
        fh.write(tint(pad(s, 20, 18)))


def head_group(label, parts, y=0):
    """Editorial section heading. parts: list of (text, italic)."""
    spans = "".join(f'<tspan font-style="{"italic" if it else "normal"}"{f" fill=\"{GOLD}\"" if it else ""}>{html.escape(t)}</tspan>' for t, it in parts)
    return f'''<g transform="translate(70,{y})">
<text y="30" font-family="{MONO}" font-size="12" letter-spacing="3" fill="{G3}">{html.escape(label)}</text>
<rect x="0" y="44" width="1060" height="1" fill="{G5}"/><clipPath id="swc"><rect x="0" y="40" width="1060" height="10"/></clipPath><g clip-path="url(#swc)"><rect class="sweep" x="0" y="43" width="160" height="3" fill="{GOLD}"/></g>
<text y="130" font-family="{SERIF}" font-size="84" fill="#fff" letter-spacing="-1">{spans}</text></g>'''


SWEEP_CSS = ".sweep{animation:sw 5s ease-in-out infinite}@keyframes sw{0%{transform:translateX(-170px);opacity:0}15%{opacity:1}85%{opacity:1}100%{transform:translateX(1070px);opacity:0}}"


def heading(label, parts):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 160"><style>{SWEEP_CSS}</style>
{head_group(label, parts)}</svg>'''


# ----------------------------------------------------------------- HERO
def hero():
    W, H = 1200, 640
    gy = 560
    lane, D = 520, 11
    sx0, sx1 = 120, 1080
    names = ["IDEA", "DESIGN", "BUILD", "SHIP", "SCALE"]
    span = sx1 - sx0
    nodes = ""
    for i, nm in enumerate(names):
        x = sx0 + span * i / 4
        f = max(0.8 * i / 4, 0.002)
        nodes += (f'<circle cx="{x:.0f}" cy="{lane}" r="12" fill="none" stroke="{GOLD_HI}" stroke-width="1.5" opacity="0">'
                  f'<animate attributeName="opacity" dur="{D}s" repeatCount="indefinite" values="0;.9;0;0" keyTimes="0;{f:.3f};{min(f+.07,.95):.3f};1"/>'
                  f'<animate attributeName="r" dur="{D}s" repeatCount="indefinite" values="8;8;22;22" keyTimes="0;{f:.3f};{min(f+.07,.95):.3f};1"/></circle>'
                  f'<circle cx="{x:.0f}" cy="{lane}" r="7" fill="#fff" stroke="{GOLD}" stroke-width="1.5">'
                  f'<animate attributeName="fill" dur="{D}s" repeatCount="indefinite" calcMode="discrete" values="#fffffe;{GOLD};#fffffe" keyTimes="0;{f:.3f};.96"/></circle>'
                  f'<text x="{x:.0f}" y="{lane-26}" text-anchor="middle" font-family="{MONO}" font-size="11" letter-spacing="3" fill="{G3}">{nm}</text>')
    flow = (f'<rect x="{sx0}" y="{lane}" width="{span}" height="1.5" fill="{G4}"/>'
            f'<rect x="{sx0}" y="{lane-.25}" width="0" height="2" fill="{GOLD}"><animate attributeName="width" dur="{D}s" repeatCount="indefinite" values="0;{span};{span};0" keyTimes="0;.8;.96;1"/></rect>'
            + nodes +
            f'<g filter="url(#glow)"><circle cy="{lane}" r="5" fill="{GOLD_HI}" opacity="0"><animate attributeName="cx" dur="{D}s" repeatCount="indefinite" values="{sx0};{sx1};{sx1}" keyTimes="0;.8;1"/>'
            f'<animate attributeName="opacity" dur="{D}s" repeatCount="indefinite" values="0;1;1;0;0" keyTimes="0;.02;.78;.84;1"/></circle></g>')
    ticker = "REACT 19  /  NEXT.JS 14  /  TYPESCRIPT  /  DJANGO  /  POSTGRES  /  AWS  /  DOCKER  /  LLM AGENTS  /  RAG  /  WHATSAPP BOTS  /  "
    tsz = 12
    tw = len(ticker) * tsz * CW
    ticks = "".join(f'<rect x="{70+i*20}" y="{gy}" width="1" height="{8 if i%5 else 14}" fill="{G4}"/>' for i in range(54))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">
<defs>
<radialGradient id="g1" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#fff" stop-opacity=".16"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
<pattern id="dots" width="26" height="26" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r=".9" fill="#fff" opacity=".13"/></pattern>
<radialGradient id="g2" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="{GOLD}" stop-opacity=".16"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient>
<linearGradient id="vf" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000"/></linearGradient>
<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<clipPath id="fr"><rect width="{W}" height="{H}" rx="28"/></clipPath>
</defs>
<style>
.h{{font-family:{SERIF};font-size:112px;fill:#fff;letter-spacing:-2px}}.h i{{font-style:italic}}
.l{{font-family:{MONO};font-size:12px;letter-spacing:3px;fill:{G3}}}
.s{{font-family:{SANS};font-size:20px;fill:{G2}}}
.b1{{animation:d1 14s ease-in-out infinite alternate}}.b2{{animation:d2 17s ease-in-out infinite alternate}}
@keyframes d1{{to{{transform:translate(380px,70px)}}}}@keyframes d2{{to{{transform:translate(-420px,-40px)}}}}
.rv{{opacity:0;animation:rv 1.2s cubic-bezier(.2,.7,.2,1) forwards}}
@keyframes rv{{from{{opacity:0;transform:translateY(46px)}}to{{opacity:1;transform:translateY(0)}}}}
.led{{animation:bl 1.2s steps(1) infinite}}@keyframes bl{{50%{{opacity:.1}}}}
.pulse{{transform-box:fill-box;transform-origin:center;animation:pu 2s ease-out infinite}}@keyframes pu{{0%{{transform:scale(1);opacity:.7}}100%{{transform:scale(3);opacity:0}}}}
.tick{{animation:tk 26s linear infinite}}@keyframes tk{{to{{transform:translateX(-{tw:.0f}px)}}}}
.cur{{animation:bl 1s steps(1) infinite}}
</style>
<g clip-path="url(#fr)">
<rect width="{W}" height="{H}" fill="#000"/>
<rect width="{W}" height="{H}" fill="url(#dots)"/>
<circle class="b1" cx="140" cy="200" r="340" fill="url(#g2)"/><circle class="b2" cx="1060" cy="420" r="360" fill="url(#g1)" opacity=".7"/>
<text class="l" x="70" y="62">ABHIJITH P A</text>
<text class="l" x="{W-70}" y="62" text-anchor="end">WAYANAD, KERALA  /  IN</text>
<rect x="70" y="84" width="1060" height="1" fill="{G5}"/>
<g><circle class="pulse" cx="76" cy="124" r="4" fill="{GOLD}"/><circle cx="76" cy="124" r="4" fill="{GOLD}"/><text class="l" x="94" y="128">OPEN TO PROJECTS  /  2026</text></g>
<g class="rv" style="animation-delay:.2s"><text class="h" x="64" y="262">Software that <tspan font-style="italic" fill="{GOLD}">ships,</tspan></text></g>
<g class="rv" style="animation-delay:.55s"><text class="h" x="64" y="372">scales, and <tspan font-style="italic" fill="{GOLD}">thinks.</tspan><tspan class="cur" fill="{GOLD}" font-style="normal">_</tspan></text></g>
<g class="rv" style="animation-delay:1s"><text class="s" x="70" y="430">Hi, I'm Abhijith. I design and build full-stack products and AI agents</text>
<text class="s" x="70" y="458">as founder of Abi Solutions: ERP, SaaS and automation that run in production.</text></g>
<rect x="70" y="{gy}" width="1060" height="1" fill="{G4}"/>{ticks}
{flow}
<rect y="{H-70}" width="{W}" height="70" fill="url(#vf)" opacity=".0"/>
<rect x="70" y="590" width="1060" height="1" fill="{G5}"/>
<clipPath id="tc"><rect x="70" y="596" width="1060" height="34"/></clipPath>
<g clip-path="url(#tc)"><g class="tick"><text font-family="{MONO}" font-size="{tsz}" fill="{G3}" y="618" x="70" textLength="{tw:.0f}" lengthAdjust="spacing">{ticker}</text><text font-family="{MONO}" font-size="{tsz}" fill="{G3}" y="618" x="{70+tw:.0f}" textLength="{tw:.0f}" lengthAdjust="spacing">{ticker}</text><text font-family="{MONO}" font-size="{tsz}" fill="{G3}" y="618" x="{70+2*tw:.0f}" textLength="{tw:.0f}" lengthAdjust="spacing">{ticker}</text></g></g>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="28" fill="none" stroke="#fff" stroke-opacity=".18"/>
</g></svg>'''


# ----------------------------------------------------------------- ABOUT
def about():
    W, H = 1200, 640
    para = ["I'm Abhijith, founder of Abi Solutions in Wayanad, Kerala.",
            "I design and build ERP and SaaS platforms, and AI agents",
            "that do real work: from pixel-perfect React frontends to",
            "Django backends, AWS infrastructure and LLM workflows."]
    ps = "".join(f'<text x="70" y="{222+i*46}" font-family="{SERIF}" font-size="38" fill="{"#fff" if i<2 else "#d4d4d4"}">{html.escape(t)}</text>' for i, t in enumerate(para))
    cols = [("FRONTEND", ["React 19", "Next.js 14", "TypeScript", "Tailwind CSS"]),
            ("BACKEND", ["Django REST", "PostgreSQL", "Redis + Celery", "Python"]),
            ("AI", ["LLM workflows", "RAG search", "WhatsApp bots", "Telegram bots"]),
            ("CLOUD", ["AWS EC2 / S3", "Docker + Nginx", "GitHub Actions", "CI/CD"])]
    cs = ""
    for i, (t, items) in enumerate(cols):
        x = 70 + i * 270
        li = "".join(f'<text x="{x}" y="{448+j*30}" font-family="{SANS}" font-size="17" fill="#e5e5e5">{html.escape(it)}</text>' for j, it in enumerate(items))
        cs += f'<g class="col" style="animation-delay:{i*.6}s"><rect x="{x}" y="396" width="230" height="1" fill="{G4}"/><text x="{x}" y="424" font-family="{MONO}" font-size="12" letter-spacing="3" fill="{G3}">{t}</text>{li}</g>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><style>{SWEEP_CSS}.col{{animation:cl 6s ease-in-out infinite}}@keyframes cl{{50%{{opacity:.55}}}}</style>
{head_group("01  /  ABOUT", [("Systems thinker, ", False), ("builder.", True)])}{ps}{cs}
<text x="70" y="610" font-family="{MONO}" font-size="12" letter-spacing="3" fill="{G3}">EX-STEYP  /  TEGAIN  /  RIBOS  /  20+ PRODUCTS SHIPPED</text></svg>'''


# ----------------------------------------------------------------- PROOF
def proof():
    W, H = 1200, 600
    cards = [("FOUNDER  /  ABI SOLUTIONS", "Founder & Lead Architect", ["Directing enterprise web and AI", "automation products end to end."]),
             ("TRACK RECORD  /  20+ SHIPPED", "Healthcare, FinTech, ERP", ["Production systems across clinics, payroll,", "visas and e-commerce."])]
    cs = ""
    for i, (m, t, d) in enumerate(cards):
        x = 70 + i * 540
        ds = "".join(f'<text x="{x+32}" y="{338+j*24}" font-family="{SANS}" font-size="16" fill="{G2}">{html.escape(l)}</text>' for j, l in enumerate(d))
        cs += f'''<g><clipPath id="cc{i}"><rect x="{x}" y="196" width="520" height="190" rx="16"/></clipPath>
<rect x="{x}" y="196" width="520" height="190" rx="16" fill="#070707" stroke="#2a2a2a"/>
<g clip-path="url(#cc{i})"><rect class="sheen" style="animation-delay:{i*2.2}s" x="{x-200}" y="150" width="120" height="300" fill="{GOLD_HI}" opacity=".16" transform="skewX(-20)"/></g>
<text x="{x+32}" y="238" font-family="{MONO}" font-size="11" letter-spacing="2.5" fill="{G3}">{m}</text>
<text x="{x+32}" y="298" font-family="{SERIF}" font-size="46" fill="#fff">{html.escape(t)}</text>{ds}</g>'''
    stats = [("4+", "YEARS SHIPPING"), ("20+", "PRODUCTION SYSTEMS"), ("18", "FEATURED BUILDS"), ("3", "COMPANIES BEFORE ABI")]
    ss = ""
    for i, (n, l) in enumerate(stats):
        x = 70 + i * 270
        ss += f'<g><rect x="{x}" y="430" width="230" height="1" fill="{G4}"/><text x="{x}" y="505" font-family="{SERIF}" font-size="76" fill="#fff" class="num" style="animation-delay:{i*.5}s">{n}</text><text x="{x}" y="540" font-family="{MONO}" font-size="11" letter-spacing="2.5" fill="{G3}">{l}</text></g>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><style>{SWEEP_CSS}
.sheen{{animation:sh 5.5s ease-in-out infinite}}@keyframes sh{{0%{{transform:translateX(0) skewX(-20deg)}}60%,100%{{transform:translateX(780px) skewX(-20deg)}}}}
.num{{animation:nm 4s ease-in-out infinite}}@keyframes nm{{50%{{fill:{GOLD}}}}}</style>
{head_group("02  /  PROOF", [("Proof, on the ", False), ("record.", True)])}{cs}{ss}</svg>'''


# ----------------------------------------------------------------- WORK CARDS
PROJECTS = [
    ("01", "DESKTOP  /  LIVE WALLPAPERS", "Drift", "31 original animated scenes behind your desktop icons. Native Mac and Windows apps with HD and 4K loops, offline downloads and signed updates.", "Swift / macOS / C# / .NET / Windows / Vercel", "drift.svg", True),
    ("02", "TRAVEL  /  PHOTOGRAPHIC ATLAS", "Rozevo", "Scroll-driven atlas that flies through Kashmir, Munnar and Kodaikanal, with a two-step trip planner and validated enquiries.", "Next.js 16 / React 19 / Three.js / GSAP / Zod / Tailwind 4", "rozevo.svg", True),
    ("03", "AI  /  VISA TECH", "Start Visa", "Digital visa processing with AI eligibility scoring and multi-country requirement engines.", "Next.js 14 / TypeScript / Tailwind / PostgreSQL / Cloudflare", "start-visa.svg", False),
    ("04", "E-COMMERCE  /  FASHION", "House of Vaz", "Luxury storefront with sub-second checkout, dynamic filtering and a persistent cart.", "Next.js / React / Tailwind / Zustand / Stripe", "house-of-vaz.svg", False),
    ("05", "SOCIAL  /  COMMUNITY", "Yuva Paripalan", "Empowerment portal for volunteer onboarding, events and community hubs.", "Next.js / TypeScript / Tailwind / PostgreSQL / Vercel", "yuva-paripalan.svg", False),
    ("06", "HEALTHCARE  /  CLINICAL", "Palana Neuro Sync", "Clinical platform syncing neurological telemetry and rehabilitation progress.", "React / Next.js / TypeScript / Tailwind / REST", "palana-neuro-sync.svg", False),
    ("07", "HEALTHCARE  /  OPERATIONS", "HOSFACE", "Infrastructure and clinic-setup platform for integrated healthcare operations.", "Next.js / Django / PostgreSQL / Docker", "hosface.svg", False),
    ("08", "FINTECH  /  HR", "Finwage", "Enterprise payroll and HR automation with scheduled async workers.", "React / Django REST / Celery / Redis", "finwage.svg", False),
    ("09", "ENTERPRISE  /  ERP", "Enterprise ERP", "Resource planning system covering inventory, finance and HR.", "React / Next.js", "enterprise-erp.svg", False),
    ("10", "TRAVEL  /  OPERATIONS", "Somans Leisure", "Travel management platform with role-based dashboards.", "React / Next.js", "somans.svg", False),
    ("11", "EDUCATION  /  VIDEO", "Steyp", "Video-led platform for learning to code.", "React / Next.js", "steyp.svg", False),
    ("12", "COMPANY  /  COMMUNITY", "Tegain", "Company and community hub built with an SEO focus.", "React / Next.js", "tegain.svg", False),
    ("13", "REAL ESTATE", "Golden Acres", "Website for a real estate consultant in Trivandrum.", "Next.js / Framer Motion / GSAP / Firebase", "golden-acres.svg", False),
    ("14", "FITNESS  /  PWA", "ForgeFit", "Offline-first strength training app: plan, log and analyze workouts.", "Next.js / Firebase / Recharts / PWA", "forgefit.svg", False),
    ("15", "FINANCE  /  TRACKER", "Money View", "Income tracking app with charts and a statistics dashboard.", "Next.js / Firebase / shadcn/ui", "money-view.svg", False),
    ("16", "3D  /  INTERACTIVE", "Stadium Designer", "Interactive 3D stadium designer in the browser.", "Next.js / React Three Fiber / TanStack Query", "stadium.svg", False),
    ("17", "E-COMMERCE  /  FRAGRANCE", "Perfume Network", "Perfume storefront with cart, favorites and WhatsApp checkout.", "React / Vite / React Router", "perfume-network.svg", False),
    ("18", "PRODUCTIVITY", "Weekly Habits", "Habit tracker with weekly reports and CSV export.", "Next.js / Firebase / shadcn/ui", "weekly-habits.svg", False),
]


def card(i, num, meta, title, desc, stack, new=False):
    W, H = 600, 330
    ds = "".join(f'<text x="36" y="{176+j*26}" font-family="{SANS}" font-size="16" fill="{G2}">{html.escape(l)}</text>' for j, l in enumerate(textwrap.wrap(desc, 56)))
    st = textwrap.wrap(stack, 60)
    sts = "".join(f'<text x="{36 if j==0 else 36}" y="{262+j*18}" font-family="{MONO}" font-size="11" fill="{G3}"><tspan fill="{GOLD}" font-weight="600">{"BUILT  >  " if j==0 else "            "}</tspan>{html.escape(l)}</text>' for j, l in enumerate(st))
    badge = (f'<rect x="{W-128}" y="34" width="58" height="24" rx="12" fill="{GOLD}"/>'
             f'<text x="{W-99}" y="50" text-anchor="middle" font-family="{MONO}" font-size="11" font-weight="600" letter-spacing="2" fill="#07070c">NEW</text>') if new else ""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">
<defs><radialGradient id="gl" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="{GOLD}" stop-opacity="{.26 if new else .14}"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient>
<linearGradient id="ed" x1="0" x2="1"><stop offset="0" stop-color="{GOLD}" stop-opacity="0"/><stop offset=".5" stop-color="{GOLD_HI}"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></linearGradient>
<clipPath id="c"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="24"/></clipPath></defs>
<style>.g{{animation:g 9s ease-in-out infinite alternate;animation-delay:{-i*1.5}s}}@keyframes g{{to{{transform:translate(-300px,40px)}}}}
.e{{animation:e 5s linear infinite;animation-delay:{-i*.8}s}}@keyframes e{{from{{transform:translateX(-200px)}}to{{transform:translateX({W}px)}}}}
.ar{{animation:ar 2s ease-in-out infinite}}@keyframes ar{{50%{{transform:translate(4px,-4px)}}}}</style>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="24" fill="#050505" stroke="{GOLD if new else "#262626"}" stroke-opacity="{.55 if new else 1}"/>
<g clip-path="url(#c)"><circle class="g" cx="560" cy="40" r="220" fill="url(#gl)"/><rect class="e" y="1" width="200" height="2" fill="url(#ed)"/></g>
<text x="36" y="52" font-family="{MONO}" font-size="11" letter-spacing="2.5" fill="{G3}">{num}  /  {meta}</text>
<text x="36" y="128" font-family="{SERIF}" font-size="54" fill="#fff">{html.escape(title)}</text>{ds}{sts}
<g class="ar"><text x="{W-36}" y="54" font-family="{SANS}" font-size="22" fill="{GOLD}" text-anchor="end">↗</text></g>{badge}</svg>'''


# ----------------------------------------------------------------- CTA
def cta():
    W, H = 1200, 360
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><style>{SWEEP_CSS}
.ar{{animation:ar 2s ease-in-out infinite}}@keyframes ar{{50%{{transform:translate(8px,-8px)}}}}
.u{{animation:u 3s ease-in-out infinite}}@keyframes u{{0%{{transform:scaleX(0)}}60%,100%{{transform:scaleX(1)}}}}</style>
<defs><radialGradient id="g" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="{GOLD}" stop-opacity=".14"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>
<ellipse cx="600" cy="180" rx="560" ry="150" fill="url(#g)"/>
<text x="70" y="40" font-family="{MONO}" font-size="12" letter-spacing="3" fill="{G3}">03  /  LET'S TALK</text>
<rect x="70" y="54" width="1060" height="1" fill="{G5}"/><clipPath id="swc"><rect x="70" y="50" width="1060" height="10"/></clipPath><g clip-path="url(#swc)"><rect class="sweep" x="70" y="53" width="160" height="3" fill="{GOLD}"/></g>
<text x="70" y="160" font-family="{SERIF}" font-size="96" fill="#fff" letter-spacing="-1">Have an idea?</text>
<text x="70" y="262" font-family="{SERIF}" font-size="96" font-style="italic" fill="{GOLD}" letter-spacing="-1">Let's ship it.</text>
<text x="1130" y="262" font-family="{MONO}" font-size="20" fill="#fff" text-anchor="end">abisolutions.in</text>
<rect class="u" x="940" y="276" width="190" height="2" fill="{GOLD}" style="transform-box:fill-box;transform-origin:right"/>
<g class="ar"><text x="1130" y="210" font-family="{SANS}" font-size="56" fill="{GOLD}" text-anchor="end">↗</text></g></svg>'''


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
                  f'.u{i}{{opacity:0;animation:u{i} {D}s infinite}}@keyframes u{i}{{0%{{opacity:0}}{max(a-0.01,0):.2f}%{{opacity:0;transform:translateX(0)}}{a:.2f}%{{opacity:1;transform:translateX(0);animation-timing-function:steps({n})}}{b:.2f}%{{opacity:1;transform:translateX({wpx:.0f}px)}}{b+.01:.2f}%,100%{{opacity:0;transform:translateX({wpx:.0f}px)}}}}')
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
    A, B, C = GOLD, "#1c170e", GCYAN
    r1 = [("React 19", A), ("Next.js 16", B), ("TypeScript", C), ("Tailwind", A), ("Three.js", B), ("GSAP", C), ("Zustand", A),
          ("Django REST", B), ("Python", C), ("PostgreSQL", A), ("Redis", B), ("Celery", C)]
    r2 = [("Swift", A), (".NET", B), ("AWS EC2 / S3", C), ("Docker", A), ("Nginx", B), ("GitHub Actions", C), ("CI/CD", A),
          ("LLM Agents", B), ("RAG", C), ("WhatsApp Bots", A), ("Telegram Bots", B), ("Vercel", C)]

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
<defs><linearGradient id="m" x1="0" x2="1"><stop offset="0" stop-color="#fffffe" stop-opacity="0"/><stop offset=".08" stop-color="#fffffe"/><stop offset=".92" stop-color="#fffffe"/><stop offset="1" stop-color="#fffffe" stop-opacity="0"/></linearGradient>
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




ALL = ("is", "isi", "in4", "jb4", "jb6")
CARD = ("is", "in4", "jb4", "jb6")
w("hero.svg", hero(), ALL)
w("about.svg", about(), ALL)
w("proof.svg", proof(), ALL)
w("cta.svg", cta(), ALL)
w("h-work.svg", heading("03  /  SELECTED WORK", [("Products, not ", False), ("assignments.", True)]), ("is", "isi", "jb4"))
w("h-stack.svg", heading("04  /  TOOLKIT", [("The ", False), ("toolkit.", True)]), ("is", "isi", "jb4"))
w("h-live.svg", heading("05  /  TELEMETRY", [("Live ", False), ("numbers.", True)]), ("is", "isi", "jb4"))
os.makedirs(os.path.join(OUT, "work"), exist_ok=True)
for i, (n, m, t, d, st, f, new) in enumerate(PROJECTS):
    with open(os.path.join(OUT, "work", f), "w") as fh:
        fh.write(tint(pad(card(i, n, m, t, d, st, new).replace("<style>", "<style>" + fontcss(CARD), 1), 14, 14)))
w("marquee.svg", marquee(), ("jb4",))
print("ok")
