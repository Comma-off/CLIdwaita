"""Palette loading and glyph-outline helpers shared by every generator."""
import math
import re
import tomllib
from functools import lru_cache
from pathlib import Path

import cairo

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
CFG = tomllib.loads((ROOT / "palette.toml").read_text())
FONT = CFG["font"]
# the accents GNOME offers in Settings, as defined by libadwaita
ACCENTS = {"blue": "#3584e4", "teal": "#2190a4", "green": "#3a944a", "yellow": "#c88800", "orange": "#ed5b00",
           "red": "#e62d42", "pink": "#d56199", "purple": "#9141ac", "slate": "#6f8396"}


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    """t=0 gives a, t=1 gives b."""
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(rgb(a), rgb(b)))


def oklch(h, light=None, chroma=1, turn=0):
    """CSS oklch(from h L calc(c * chroma) calc(h + turn)), clipped to sRGB. light=None keeps the lightness."""
    lin = [(v / 255 / 12.92 if v <= 10.31 else ((v / 255 + .055) / 1.055) ** 2.4) for v in rgb(h)]
    M1 = ((.4122214708, .5363325363, .0514459929), (.2119034982, .6806995451, .1073969566), (.0883024619, .2817188376, .6299787005))
    l, m, s = (sum(a * b for a, b in zip(row, lin)) ** (1 / 3) for row in M1)
    L = .2104542553 * l + .7936177850 * m - .0040720468 * s if light is None else light
    a = chroma * (1.9779984951 * l - 2.4285922050 * m + .4505937099 * s)
    b = chroma * (.0259040371 * l + .7827717662 * m - .8086757660 * s)
    c, d = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    a, b = a * c - b * d, a * d + b * c
    l, m, s = (v ** 3 for v in (L + .3963377774 * a + .2158037573 * b, L - .1055613458 * a - .0638541728 * b,
                                L - .0894841775 * a - 1.2914855480 * b))
    out = (4.0767416621 * l - 3.3077115913 * m + .2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - .3413193965 * s,
           -.0041960863 * l - .7034186147 * m + 1.7076147010 * s)
    f = lambda v: 12.92 * v if v <= .0031308 else 1.055 * v ** (1 / 2.4) - .055
    return "#%02x%02x%02x" % tuple(round(255 * min(1, max(0, f(max(0, v))))) for v in out)


def lift(h):
    """Same hue at terminal brightness."""
    return oklch(h, CFG["accent"]["lightness"], CFG["accent"]["chroma"])


def palette(name):
    accent = lift(ACCENTS[name])
    return {**CFG["ansi"], "accent": accent, **{k: mix(c, accent, t) for k, (c, t) in CFG["neutral"].items()}}


def fill(template, vals, **extra):
    """Replace @{name} with palette values."""
    vals = {**vals, "font": FONT, **extra}
    return re.sub(r"@\{(\w+)\}", lambda m: str(vals[m.group(1)]), template)


# used where nothing should follow the accent (icons)
P = {**CFG["ansi"], **{k: c for k, (c, _) in CFG["neutral"].items()}}


def _ctx(bold):
    c = cairo.Context(cairo.ImageSurface(cairo.FORMAT_A8, 8, 8))
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL,
                       cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    o = cairo.FontOptions()
    o.set_hint_style(cairo.HINT_STYLE_NONE)
    o.set_hint_metrics(cairo.HINT_METRICS_OFF)
    c.set_font_options(o)
    c.set_font_size(1000)
    return c


@lru_cache(None)
def outline(ch, bold=True):
    """Glyph outline in a 600x1200 cell (origin top left), so no font is needed at runtime."""
    c = _ctx(bold)
    c.move_to(0, 930)
    c.text_path(ch)
    return tuple((op, tuple(pts)) for op, pts in c.copy_path())


def glyph_path(ch, x, y, w, h, bold=True, nd=2):
    """SVG path data for one character fitted to the cell x,y,w,h."""
    sx, sy = w / 600, h / 1200
    out = []
    for op, pts in outline(ch, bold):
        xy = " ".join(f"{(x + v * sx) if i % 2 == 0 else (y + v * sy):.{nd}f}".rstrip("0").rstrip(".")
                      for i, v in enumerate(pts))
        out.append("MLCZ"[op] + xy)
    # cairo leaves a trailing move after each close
    return re.sub(r"M[^MLCZ]*(?=M|$)", "", "".join(out))


def text_path(text, x, y, w, h, bold=True):
    return "".join(glyph_path(c, x + i * w, y, w, h, bold) for i, c in enumerate(text) if c != " ")
