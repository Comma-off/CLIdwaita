"""Turn the icon of every installed app into coloured ASCII art."""
import colorsys
import configparser
import io
import os
import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cairo
import numpy as np
from PIL import Image, ImageFilter

from .common import DIST, P, glyph_path, mix, outline, rgb

HOME = Path.home()
DATA = [HOME / ".local/share", HOME / ".local/share/flatpak/exports/share",
        Path("/var/lib/flatpak/exports/share"), Path("/usr/local/share"), Path("/usr/share")]
# Original artwork first. The user's own icon packs are not used as a source on
# purpose: they put a tile behind each logo, which muddies the ASCII version.
THEMES = ["hicolor", "Adwaita", "breeze", "breeze-dark", "AdwaitaLegacy", "gnome", "oxygen"]
# name, columns, smallest and largest pixel size it serves
TIERS = [("small", 8, 8, 36), ("medium", 14, 37, 72), ("large", 22, 73, 1024)]
SHARE = .03                          # how much of a pale icon must be drawing, not plate
CW, CH = 8, 16                       # analysis resolution of one character
CHARS = [chr(c) for c in range(33, 127)]


def desktop_icons():
    """{icon name: [desktop ids]} for every launcher that declares an icon."""
    seen, found = set(), {}
    for d in DATA:
        for f in sorted((d / "applications").rglob("*.desktop")):
            if f.name in seen:
                continue
            seen.add(f.name)
            cp = configparser.RawConfigParser(strict=False, interpolation=None)
            cp.optionxform = str
            try:
                cp.read(f, encoding="utf-8")
                icon = cp.get("Desktop Entry", "Icon", fallback="").strip()
            except (configparser.Error, UnicodeDecodeError):
                continue
            # apps recolour -symbolic icons as flat masks, so a tile would turn into a solid square
            if icon and not icon.endswith("-symbolic"):
                found.setdefault(icon, []).append(f.name)
    return found


def _index():
    idx = {}
    for rank, theme in enumerate(THEMES):
        for base in [*(d / "icons" for d in DATA), HOME / ".icons"]:
            root = base / theme
            if not root.is_dir():
                continue
            for dp, _, files in os.walk(root, followlinks=True):
                if "symbolic" in dp:
                    continue
                size = next((int(s.split("x")[0]) for s in Path(dp).parts[::-1]
                             if s.split("x")[0].split("@")[0].isdigit() and "@" not in s), 0)
                for n in files:
                    stem, ext = os.path.splitext(n)
                    if ext in (".svg", ".png", ".svgz"):
                        size_ = 4096 if ext != ".png" and "scalable" in dp else size
                        idx.setdefault(stem, []).append((-rank, "apps" in dp, size_, os.path.join(dp, n)))
    for folder in [*(d / "pixmaps" for d in DATA), *(d / "icons" for d in DATA)]:
        for f in folder.glob("*") if folder.is_dir() else []:
            if f.suffix in (".svg", ".png", ".xpm"):
                idx.setdefault(f.stem, []).append((-len(THEMES), True, 0, str(f)))
    return idx


def load(path, size=512):
    if path.endswith((".svg", ".svgz")):
        png = subprocess.run(["rsvg-convert", "-a", "-w", str(size), "-h", str(size), path],
                             capture_output=True, check=True).stdout
        im = Image.open(io.BytesIO(png))
    else:
        im = Image.open(path)
    im = im.convert("RGBA")
    box = im.getchannel("A").point(lambda a: 255 if a > 24 else 0).getbbox()
    if not box:
        raise ValueError("empty image")
    im = im.crop(box)
    side = max(im.size)
    sq = Image.new("RGBA", (side, side))
    sq.paste(im, ((side - im.width) // 2, (side - im.height) // 2))
    return sq


def _glyph_bitmaps():
    out = []
    for ch in CHARS:
        s = cairo.ImageSurface(cairo.FORMAT_A8, CW * 4, CH * 4)
        c = cairo.Context(s)
        c.scale(CW * 4 / 600, CH * 4 / 1200)
        for op, p in outline(ch):
            [c.move_to, c.line_to, c.curve_to, lambda: c.close_path()][op](*p)
        c.fill()
        a = np.ndarray((CH * 4, s.get_stride()), np.uint8, s.get_data())[:, :CW * 4]
        im = Image.fromarray(a.copy()).resize((CW, CH), Image.BOX).filter(ImageFilter.GaussianBlur(1.1))
        out.append(np.asarray(im, float) / 255)
    return np.stack(out)


GLYPHS = _glyph_bitmaps()
ANSI = {n: rgb(P[n]) for n in ("red", "yellow", "orange", "blue", "magenta", "cyan", "green")}


def ansi(c, mono_dark=False):
    """Nearest terminal colour, judged by hue so dark brand colours stay readable."""
    r, g, b = (float(v) / 255 for v in c)
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    if s < 0.18 or v < 0.12:
        lum = .3 * r + .59 * g + .11 * b
        return P["white"] if lum > .72 else P["fg"] if lum > .42 or mono_dark else P["dim"]
    def dist(n):
        hh = colorsys.rgb_to_hsv(*(x / 255 for x in ANSI[n]))[0]
        return min(abs(h - hh), 1 - abs(h - hh))
    best = P[min(ANSI, key=dist)]
    return mix(best, P["bg"], .38) if v < .5 else mix(best, P["white"], .45) if s < .42 else best


def on_pale_plate(alpha, col, lum):
    """Ink map for artwork sitting on a white or light grey plate, else None.

    Drawn by brightness the plate would be a solid wall of @ hiding the picture,
    so only its outline is kept and the density goes to what differs from it.
    """
    opaque = alpha > .5
    chroma = col.max(-1) - col.min(-1)
    pale = opaque & (chroma < .12) & (lum > .72)
    if not opaque.any() or pale.sum() < .33 * opaque.sum():
        return None
    differs = np.clip(np.maximum(chroma * 1.5, np.abs(lum - np.median(lum[pale])) * 2) - .12, 0, 1)
    solid = Image.fromarray(np.pad((alpha * 255).astype(np.uint8), 24))  # so edges touching the border count
    shrink = lambda n: np.asarray(solid.filter(ImageFilter.MinFilter(n)), float)[24:-24, 24:-24] / 255
    if (differs[shrink(25) > .5] > .3).sum() < SHARE * opaque.sum():
        return None                      # only its rim is shaded: the shape itself is the picture
    inner = shrink(9)
    return alpha * np.maximum(differs, .9 * np.clip(alpha - inner, 0, 1))


def ascii_art(im, cols):
    """Rows of (char, colour): shape matched against real glyph bitmaps."""
    rows = cols // 2
    a = np.asarray(im.resize((cols * CW, rows * CH), Image.LANCZOS), float) / 255
    alpha, col = a[..., 3], a[..., :3]
    lum = col @ [.3, .59, .11]
    solid = lum[alpha > .5]
    lo, hi = np.percentile(solid, [4, 96]) if solid.size else (0, 1)
    tone = np.clip((lum - lo) / (hi - lo), 0, 1) if hi - lo > .08 else np.ones_like(lum)
    mono_dark = hi < .42          # black-only artwork: draw it in normal text colour
    ink = alpha * (.22 + .78 * tone)
    drawing = on_pale_plate(alpha, col, lum)
    if drawing is not None:
        ink, mono_dark = drawing, True
    grid = []
    for r in range(rows):
        line = []
        for c in range(cols):
            sl = np.s_[r * CH:(r + 1) * CH, c * CW:(c + 1) * CW]
            t = ink[sl]
            if t.mean() < .07:
                line.append((" ", None))
                continue
            cost = ((GLYPHS - t * .62) ** 2).mean((1, 2)) + .5 * (GLYPHS.mean((1, 2)) - t.mean() * .5) ** 2
            w = (t ** 2)[..., None]
            line.append((CHARS[int(cost.argmin())], ansi((col[sl] * w).sum((0, 1)) / w.sum() * 255, mono_dark)))
        grid.append(line)
    return grid


def svg(grid):
    cols = len(grid[0])
    pad = 10
    w = (128 - 2 * pad) / cols
    paths = {}
    for r, line in enumerate(grid):
        for c, (ch, colour) in enumerate(line):
            if ch != " ":
                paths.setdefault(colour, []).append(glyph_path(ch, pad + c * w, pad + r * 2 * w, w, 2 * w, nd=1))
    body = "".join(f'<path fill="{k}" d="{"".join(v)}"/>' for k, v in paths.items())
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 128 128">'
            f'<rect x="2" y="2" width="124" height="124" fill="{P["bg"]}" stroke="{P["line"]}" stroke-width="2"/>'
            f'{body}</svg>\n')


def draw(job):
    """Render one icon at every tier; returns an error message or None."""
    name, src = job
    try:
        if not src or not os.path.exists(src):
            raise ValueError("no artwork found")
        im = load(src)
        for tier, cols, _, _ in TIERS:
            grid = ascii_art(im, cols)
            (DIST / "icons/CLIdwaita" / tier / "apps" / f"{name}.svg").write_text(svg(grid))
        (DIST / "ascii" / f"{name}.txt").write_text(
            "\n".join("".join(c for c, _ in l).rstrip() for l in grid) + "\n")
    except Exception as e:
        return str(e)


# Drawn by hand: the originals differ too little to tell apart as ASCII.
# Colour key: w = white, d = dim, y/c/g/m = paper colours.
TRASH = {
    "user-trash": {
        22: ["", "        ______", "  _____/______\\_____", " [____________________]", "   |  |   ||   |  |", "   |  |   ||   |  |",
             "   |  |   ||   |  |", "   |  |   ||   |  |", "   |  |   ||   |  |", "   \\________________/", ""],
        14: ["     ____", " ___/____\\___", "[____________]", "  | |  | | |", "  | |  | | |", "  | |  | | |", "  \\________/"],
        8: ["  ____", "[______]", " |_||_|", ""],
    },
    "user-trash-full": {
        22: ["      _@@%_  *##*", "   %@#(@@@@)#@%%@#_", "  *@%@@#%@@*@@#@@%*@", " [____________________]", "   |##|###||###|##|", "   |##|###||###|##|",
             "   |##|###||###|##|", "   |##|###||###|##|", "   |##|###||###|##|", "   \\________________/", ""],
        14: ["   _@%_ *#*", " %@#@@%@@#@%", "[____________]", "  |#|##|#|#|", "  |#|##|#|#|", "  |#|##|#|#|", "  \\________/"],
        8: [" @%*#@%", "[______]", " |#||#|", ""],
    },
}


def by_hand():
    out = DIST / "icons/CLIdwaita"
    paper = [P["yellow"], P["cyan"], P["magenta"], P["orange"]]
    for name, sizes in TRASH.items():
        for tier, cols, _, _ in TIERS:
            rows = sizes[cols]
            lid = next(i for i, r in enumerate(rows) if r.startswith(("[", " [")))
            grid = [[(ch, P["fg"] if ch in "[]_|/\\" and i >= lid or name == "user-trash" else
                      P["dim"] if i > lid else paper[(c // 3 + i) % 4]) for c, ch in enumerate(r.ljust(cols))]
                    for i, r in enumerate(rows)]
            (out / tier / "apps" / f"{name}.svg").write_text(svg(grid))
    # The app grid button is a symbolic icon: apps recolour it, so it is one colour on no background.
    for tier, _, _, _ in TIERS:
        framed = tier != "small"
        w = 14 if framed else 21
        x0, y0 = (128 - 7 * w * .9) / 2, (128 - 3 * w * 2.05) / 2
        d = "".join(glyph_path(ch, x0 + (c * 2.5 + i) * w * .9, y0 + r * w * 2.05, w, 2 * w, nd=1)
                    for r in range(3) for c in range(3) for i, ch in enumerate("[]"))
        if framed:
            d += "M1 1H127V127H1ZM3 3V125H125V3Z"
        (out / tier / "apps/view-app-grid-symbolic.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 128 128">'
            f'<path fill="#2e3436" d="{d}"/></svg>\n')


def build():
    out = DIST / "icons/CLIdwaita"
    for name, _, _, _ in TIERS:
        (out / name / "apps").mkdir(parents=True, exist_ok=True)
    (DIST / "ascii").mkdir(parents=True, exist_ok=True)

    idx, jobs, users = _index(), [], []
    for icon, launchers in sorted(desktop_icons().items()):
        if icon.startswith("/"):
            jobs.append((Path(icon).stem, icon))
        else:
            stem = icon[:-4] if icon.endswith((".png", ".svg", ".xpm")) else icon
            cand = idx.get(icon) or idx.get(stem)
            jobs.append((icon, max(cand)[3] if cand else None))
        users.append(launchers)
    with ProcessPoolExecutor(max(1, (os.cpu_count() or 2) // 2)) as pool:
        errors = list(pool.map(draw, jobs, chunksize=4))

    by_hand()
    print(f"icons: {errors.count(None)} apps drawn, {len(errors) - errors.count(None)} skipped")
    for (name, _), who, why in zip(jobs, users, errors):
        if why:
            print(f"  skipped {name} ({', '.join(who)}): {why}")
    from . import devices, files, popular, symbolic
    popular.build({name for (name, _), why in zip(jobs, errors) if not why})
    devices.build()
    files.build()
    symbolic.build()     # last: it skips names that already have a picture
