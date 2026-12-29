"""Small one-colour ASCII icons from symbolic.txt, plus battery and signal levels."""
import re
from pathlib import Path

from .common import DIST, P, outline, text_path

TABLE = Path(__file__).with_name("symbolic.txt")


def place(chars):
    """[(char, x, y, w, h)] -> list of (op, points) in icon units."""
    out = []
    for ch, x, y, w, h in chars:
        ops = [(op, [(x + pts[i] * w / 600, y + pts[i + 1] * h / 1200) for i in range(0, len(pts), 2)])
               for op, pts in outline(ch)]
        out += [o for o, nxt in zip(ops, ops[1:] + [None]) if not (o[0] == 0 and nxt is None)]
    return out


# full-colour names that stay with their own icon (apps, settings pages) rather than a plain glyph
KEEP = re.compile(r"org\.|com\.|io\.|goa-|libreoffice|lang-|completion-|preferences-|applications-|accessories-"
                  r"|(utilities-terminal|web-browser|text-editor|system-file-manager|help-browser|firefox|blender|orca|abrt|resources|"
                  r"system-software-install|setroubleshoot_icon|start-here|gnome-|multimedia-volume-control)")


def svg(body, fill="#2e3436"):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 16 16">'
            + body.replace("@FILL@", fill) + "</svg>\n")


def text(rows):
    """Text in the normal font, centred."""
    ops = place(art(rows))
    pts = [p for _, ps in ops for p in ps]
    lo = [min(p[i] for p in pts) for i in (0, 1)]
    hi = [max(p[i] for p in pts) for i in (0, 1)]
    k = min(1, 15.4 / max(hi[0] - lo[0], hi[1] - lo[1]))
    x0, y0 = ((lo[i] + hi[i]) / 2 for i in (0, 1))
    d = "".join("MLCZ"[op] + " ".join(f"{8 + (x - x0) * k:.2f} {8 + (y - y0) * k:.2f}" for x, y in ps) for op, ps in ops)
    return f'<path fill="@FILL@" d="{d}"/>'


def key(ch):
    """One letter where the font puts it: _ sits low and ^ high, as in [_][^][x]."""
    return f'<path fill="@FILL@" d="{text_path(ch, 2.5, -4, 11, 22)}"/>'


def art(rows):
    n, m = max(map(len, rows)), len(rows)
    w = {1: 11, 2: 8.6, 3: 6, 4: 4.6}.get(n, 16 / n)
    h = {1: {1: 22, 2: 17.2, 3: 15}.get(n, 14), 2: 11, 3: 8}[m]
    if n == 1 and m > 1:
        w = {2: 9, 3: 15}[m]
        h = {2: 11, 3: 15}[m]
    step = {1: 0, 2: 7.6, 3: 4.6}[m]
    return [(ch, c * w, r * step, w, h) for r, row in enumerate(rows) for c, ch in enumerate(row.ljust(n)) if ch != " "]


# Line characters as strokes in a 1 x 1 cell. Drawn heavier than the font, whose lines
# would be half a pixel wide here, and reaching the cell edges so / | \ _ join up.
LINES = {
    "|": [(.5, .02, .5, .98)], "/": [(.97, .03, .03, .97)], "\\": [(.03, .03, .97, .97)],
    "_": [(.04, .8, .96, .8)], "-": [(.06, .5, .94, .5)], "=": [(.06, .24, .94, .24), (.06, .76, .94, .76)],
    "+": [(.5, .04, .5, .96), (.04, .5, .96, .5)], "x": [(.1, .1, .9, .9), (.9, .1, .1, .9)],
    "<": [(.85, .08, .2, .5, .85, .92)], ">": [(.15, .08, .8, .5, .15, .92)],
    "^": [(.03, .97, .5, .3, .97, .97)], "v": [(.03, .03, .5, .75, .97, .03)],
    "(": [(.85, .04, .4, .3, .4, .7, .85, .96)], ")": [(.15, .04, .6, .3, .6, .7, .15, .96)],
    "[": [(.92, .12, .3, .12, .3, .88, .92, .88)], "]": [(.08, .12, .7, .12, .7, .88, .08, .88)],
    "o": [(.3, .2, .7, .2, .88, .5, .7, .8, .3, .8, .12, .5, .3, .2)],
    "O": [(.3, .1, .7, .1, .92, .35, .92, .65, .7, .9, .3, .9, .08, .65, .08, .35, .3, .1)],
    ".": [(.5, .4, .5, .75)], ":": [(.5, .1, .5, .3), (.5, .7, .5, .9)], "'": [(.5, .05, .5, .5)],
    "#": [(.3, .02, .3, .98), (.72, .02, .72, .98), (.02, .28, .98, .28), (.02, .74, .98, .74)],
}
THIN = "=#:"


def strokes(lines, size=0, dim=None):
    """Drawing -> path data on a 16 x 16 canvas; dim = cells to fade, returned separately."""
    n, m = max(map(len, lines)), len(lines)
    w = size or min(16 / n, 5)
    h = size or min(16 / m, 5 if m > 2 else 6.5)
    parts, box = {False: [], True: []}, [99, 99, -99, -99]
    for r, line in enumerate(lines):
        for c, ch in enumerate(line):
            if ch == " ":
                continue
            faded, x0, y0 = bool(dim and (r, c) in dim), c * w, r * h
            if ch not in LINES:         # letters and digits come from the font
                for op, ps in place([(ch, x0 - w * .1, y0 - h * .3, w * 1.2, h * 1.55)]):
                    parts[faded].append((op, ps))
                continue
            t = max(1.1, min(1.6, .37 * min(w, h))) * (.72 if ch in THIN else 1) / 2
            for line_ in LINES[ch]:
                pts = [(x0 + line_[i] * w, y0 + line_[i + 1] * h) for i in range(0, len(line_), 2)]
                for (ax, ay), (bx, by) in zip(pts, pts[1:]):
                    d = ((bx - ax) ** 2 + (by - ay) ** 2) ** .5
                    ux, uy = (bx - ax) / d * t, (by - ay) / d * t
                    k = .4 if len(pts) > 2 else 0      # overlap the joints of bent characters
                    ax, ay, bx, by = ax - ux * k, ay - uy * k, bx + ux * k, by + uy * k
                    quad = [(ax - uy, ay + ux), (bx - uy, by + ux), (bx + uy, by - ux), (ax + uy, ay - ux)]
                    parts[faded] += [(0, quad[:1]), *((1, [q]) for q in quad[1:]), (3, [])]
    pts = [p for v in parts.values() for _, ps in v for p in ps]
    lo = [min(p[i] for p in pts) for i in (0, 1)]
    hi = [max(p[i] for p in pts) for i in (0, 1)]
    k = min(1, 15.8 / max(hi[0] - lo[0], hi[1] - lo[1]))
    # centred, on half pixels so upright lines stay sharp
    off = [round((8 - (lo[i] + hi[i]) / 2 * k) * 2) / 2 for i in (0, 1)]
    data = lambda v: "".join("MLCZ"[op] + " ".join(f"{x * k + off[0]:.2f} {y * k + off[1]:.2f}" for x, y in ps) for op, ps in v)
    return data(parts[False]), data(parts[True])


def drawn(lines, size=0, dim=None):
    solid, faded = strokes(lines, size, dim)
    return (f'<path fill="@FILL@" d="{solid}"/>' if solid else "") + (
        f'<path fill="@FILL@" fill-opacity="0.35" d="{faded}"/>' if faded else "")


def battery(level, charging):
    steps = round(level / 100 * 6)
    rows = ["##" if steps >= 2 * i + 2 else "__" if steps == 2 * i + 1 else "  " for i in (2, 1, 0)]
    return drawn([" __ " + (" +" if charging else ""), *(f"|{r}|" for r in rows), "'--'"])


def wifi(level, mark=""):
    """Two arcs and a dot. 0 none, 1 dot, 2 inner arc, 3 outer arc half, 4 all."""
    art = [" ____ ", "/ __ \\", " /  \\ ", "  ()  "]
    if mark:
        art[3] = "   " + mark
    part = lambda r, c: 1 if r == 3 else 2 if r == 2 or (r == 1 and c in (2, 3)) else 3 if c < 3 else 4
    return drawn(art, dim={(r, c) for r in range(4) for c in range(6) if part(r, c) > level and not (mark and r == 3)})


def volume(level, mark=""):
    """Speaker with an inner wave (1) and an outer one, half (2) or whole (3)."""
    art = [" /| \\ ", "| |\\ |", "| |/ |", " \\| / "]
    if mark == "x":
        art = [" /|   ", "| |\\/ ", "| |/\\ ", " \\|   "]
    elif mark:
        art = [r[:4] + (mark if i in (1, 2) else " ") for i, r in enumerate(art)]
    outer = {(0, 4): 3, (1, 5): 3, (2, 5): 2, (3, 4): 2}
    inner = {(1, 3): 1, (2, 3): 1}
    return drawn(art, dim=None if mark else {k for k, v in (outer | inner).items() if v > level})


def bars(level, mark=""):
    art = ["   |", "  ||", " |||", "||||"]
    if mark:
        art[0] = mark + "  |"
    return drawn(art, dim={(r, c) for r in range(4) for c in range(4) if c >= level and not (mark and (r, c) == (0, 0))})


def levels():
    out = {}
    for l in range(0, 101, 10):
        for suffix, plug in (("", False), ("-charging", True), ("-plugged-in", True), ("-charged", True)):
            out[f"battery-level-{l}{suffix}"] = battery(l, plug)
    for n, l in {"empty": 0, "caution": 15, "low": 30, "good": 65, "full": 100}.items():
        out[f"battery-{n}"] = battery(l, False)
        out[f"battery-{n}-charging"] = out[f"battery-{n}-charged"] = battery(l, True)
    out["battery"] = out["battery-action"] = battery(100, False)
    out["battery-missing"] = drawn([" __ ", "|\\/|", "|/\\|", "|__|"])
    for kind, f in (("network-wireless", wifi), ("network-cellular", bars)):
        for n, b in {"none": 0, "weak": 1, "ok": 2, "good": 3, "excellent": 4}.items():
            out[f"{kind}-signal-{n}"] = f(b)
        for n in ("", "-connected", "-hotspot"):
            out[kind + n] = f(4)
        out[f"{kind}-acquiring"] = f(0)
        for n in ("-disabled", "-hardware-disabled", "-offline"):
            out[kind + n] = f(0, "x")
        out[f"{kind}-no-route"] = f(4, "?")
    for n, t in {"2g": "2G", "3g": "3G", "4g": "4G", "5g": "5G", "edge": "E", "gprs": "G", "hspa": "H"}.items():
        out[f"network-cellular-{n}"] = text([t])
    for n, b in {"low": 1, "medium": 2, "high": 3, "off": 0}.items():
        out[f"audio-volume-{n}"] = volume(b)
    out["audio-volume-muted"], out["audio-volume-overamplified"] = volume(0, "x"), volume(3, "!")
    out["multimedia-volume-control"] = out["org.gnome.Settings-sound"] = volume(3)
    out["org.gnome.Settings-mobile-network"] = bars(4)
    return out


def table():
    """{icon name: svg body} from symbolic.txt."""
    out = {}
    for block in re.split(r"\n\s*\n", re.sub(r"(?m)^#( .*)?\n", "", TABLE.read_text())):
        lines = block.strip("\n").split("\n")
        if not lines[0]:
            continue
        head = re.fullmatch(r"@(text|key|[\d.]*) (.+)", lines[0])
        if not head or len(lines) < 2:
            raise SystemExit(f"symbolic.txt: expected '@ names' and a drawing, got: {lines[0]}")
        mode, names = head[1], head[2].replace("S:", "org.gnome.Settings-").split()
        body = text(lines[1:]) if mode == "text" else key(lines[1]) if mode == "key" else drawn([l.rstrip() for l in lines[1:]], float(mode or 0))
        for n in names:
            out.setdefault(n, body)
    return out


def build():
    d = DIST / "icons/CLIdwaita/symbolic/all"
    d.mkdir(parents=True, exist_ok=True)
    icons = table() | levels()
    icons.pop("view-app-grid", None)     # the framed app grid button is drawn in icons.py
    # Qt asks for "list-add", not "list-add-symbolic", and does not recolour: give it a light copy
    base, plain = d.parent.parent, d.parent / "plain"
    plain.mkdir(exist_ok=True)
    have = {f.stem for t in ("apps", "devices", "mimetypes") for f in (base / "large" / t).glob("*.svg")}
    have |= {f.stem for f in DIST.glob("icons/CLIdwaita-blue/large/places/*.svg")}
    for name, body in icons.items():
        (d / f"{name}-symbolic.svg").write_text(svg(body))
        if name not in have and not KEEP.match(name):
            (plain / f"{name}.svg").write_text(svg(body, P["fg"]))
    print(f"symbolic: {len(icons)} icons")
    return set(icons)
