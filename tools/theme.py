"""Shared theme: warm white + champagne gold, dark-brown ink.
Every pure-grey hex in the generated SVGs is remapped onto the white -> ink ramp (inverted: black becomes paper, white becomes ink), so the
layout code can keep using neutral greys while the output gets a warm, premium tone."""
import re

INK = (255, 253, 248)     # paper (was black)
IVORY = (28, 23, 14)      # ink (was white)
GOLD = "#b8862b"      # accent text / lines
GOLD_HI = "#e9b949"   # Pac-Man, highlights
GOLD_LO = "#8a6118"   # deep gold
ROSE, CYAN, ORANGE = "#2b2417", "#d9c08a", "#e3a977"   # ghosts: ink, champagne, rose-gold
VIOLET = "#c9a45c"

_HEX = re.compile(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")


def _one(m):
    h = m.group(1)
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    if not (r == g == b):
        return m.group(0)
    t = r / 255
    return "#%02x%02x%02x" % tuple(round(INK[i] + (IVORY[i] - INK[i]) * t) for i in range(3))


def tint(s):
    return _HEX.sub(_one, s)
