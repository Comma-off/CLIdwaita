"""One ASCII landscape per GNOME accent, plus the XML that lists them in Settings."""
import colorsys
from concurrent.futures import ProcessPoolExecutor

import cairo
import numpy as np

from .common import ACCENTS, DIST, FONT, palette, rgb

W, H = 3440, 1440
CW, CH = 10, 20
RAMP = " .`:-=+*cox#%@"
STEPS = 28


def noise(rng, x, y, base, octaves=5):
    """Smooth value noise summed over octaves."""
    out, amp, total = np.zeros_like(x), 1.0, 0.0
    for o in range(octaves):
        f = base * 2 ** o
        gx, gy = x * f, y * f
        g = rng.random((int(gy.max()) + 3, int(gx.max()) + 3))
        i, j = gx.astype(int), gy.astype(int)
        u, v = gx - i, gy - j
        u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
        out += amp * ((g[j, i] * (1 - u) + g[j, i + 1] * u) * (1 - v) + (g[j + 1, i] * (1 - u) + g[j + 1, i + 1] * u) * v)
        total += amp
        amp *= .5
    return out / total


def scene(seed):
    """Brightness (0..1) and ridge number for every character cell."""
    rng = np.random.default_rng(seed)
    cols, rows = W // CW, H // CH
    x, y = np.meshgrid(np.arange(cols) / rows / 2, np.arange(rows) / rows)
    lum = np.zeros((rows, cols))
    depth = np.zeros((rows, cols))
    # sky: scattered stars and a banded sun
    lum[rng.random(lum.shape) > .988] = .22
    sx, sy, r = rng.uniform(.75, 1.65), rng.uniform(.27, .36), rng.uniform(.17, .22)
    d = np.hypot(x - sx, y - sy)
    sun = (d < r) & ~((y > sy) & (np.arange(rows)[:, None] % 4 == 0))
    lum = np.where(sun, .95 - .55 * np.clip((y - sy + r) / (2 * r), 0, 1), lum)
    halo = (d >= r) & (d < r * 1.7)
    lum = np.where(halo, np.maximum(lum, .20 * (1 - (d - r) / (.7 * r))), lum)
    # ridges, far to near
    for k in range(5):
        top = .44 + .115 * k - (.24 - .02 * k) * (noise(rng, x[0], x[0] * 0, 1.6 + .5 * k) - .32)
        below = y - top[None, :]
        tex = noise(rng, x + k, y * 1.6, 7)
        edge = np.exp(-np.clip(below, 0, None) * 38)
        body = np.clip((.10 + .06 * k) * (tex * 1.9 - .35) + edge * (.42 + .11 * k), 0, 1)
        m = below >= 0
        lum, depth = np.where(m, body, lum), np.where(m, k + 1, depth)
    return lum, depth


def draw(job):
    name, seed = job
    P = palette(name)
    lum, depth = scene(seed)
    a = np.array(rgb(P["accent"])) / 255
    h, s, v = colorsys.rgb_to_hsv(*a)
    bg = np.array(rgb(P["bg"])) / 255
    surface = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(surface)
    c.set_source_rgb(*bg)
    c.paint()
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(CW / .6)
    font = c.get_scaled_font()
    glyph = {ch: font.text_to_glyphs(0, 0, ch, False)[0].index for ch in set(RAMP)}
    level = np.clip((lum * STEPS).round().astype(int), 0, STEPS)
    for k in np.unique(depth).astype(int):
        # hue drifts a little from the far ridge to the near one
        col = np.array(colorsys.hsv_to_rgb((h + (k - 2.5) * .009) % 1, s, v))
        for n in range(1, STEPS + 1):
            ys, xs = np.nonzero((depth == k) & (level == n))
            t = n / STEPS
            ch = RAMP[min(len(RAMP) - 1, max(1, round(t ** .8 * (len(RAMP) - 1))))]
            if len(xs):
                c.set_source_rgb(*(bg + (col - bg) * min(1, .10 + t * .95)))
                c.show_glyphs([cairo.Glyph(glyph[ch], float(i * CW), float(j * CH + CH * .78)) for i, j in zip(xs, ys)])
    path = DIST / f"backgrounds/clidwaita/{name}.png"
    surface.write_to_png(str(path))
    return name


def build():
    (DIST / "backgrounds/clidwaita").mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(4) as pool:
        done = list(pool.map(draw, [(n, 40 + i) for i, n in enumerate(ACCENTS)]))
    items = "".join(f"""  <wallpaper deleted="false">
    <name>CLIdwaita {n}</name>
    <filename>@DIR@/{n}.png</filename>
    <options>zoom</options>
    <shade_type>solid</shade_type>
    <pcolor>{palette(n)['bg']}</pcolor>
    <scolor>{palette(n)['bg']}</scolor>
  </wallpaper>
""" for n in done)
    (DIST / "backgrounds/clidwaita.xml").write_text(
        f'<?xml version="1.0"?>\n<!DOCTYPE wallpapers SYSTEM "gnome-wp-list.dtd">\n<wallpapers>\n{items}</wallpapers>\n')
    print(f"wallpapers: {len(done)} drawn at {W}x{H}")
