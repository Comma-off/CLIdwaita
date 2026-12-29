"""Mouse cursors drawn from line characters, one set per accent (Xcursor format, no xcursorgen needed)."""
import math
import struct

import cairo

from .common import ACCENTS, DIST, outline, palette
from .symbolic import LINES

SIZES = (24, 32, 48, 64, 96)
ARROW = ["|\\", "| \\", "|  \\", "|   \\", "| --_\\", "|/"]
ARROW_FILL = [(.5, .1), (1, .1), (6, 5), (2.3, 4.5), (1, 6), (.5, 6)]
LENS = [(1, .8), (3, .8), (3.9, 2), (3.9, 3), (3, 3.8), (1, 3.8), (.1, 3), (.1, 2)]

# name: drawing, cell size, top left corner, hot spot, solid background, options (canvas is 24 x 24)
SHAPES = {
    "default": (ARROW, 3, (1, 1), (2.5, 1.5), ARROW_FILL, {}),
    "pointer": (["  _", " | |", " | |_ _", " | | | |", "/|     |", "\\      |", " \\____/"], 3, (0, 0), (7.5, 1.8),
                [(2, .8), (3, .8), (3.5, 1.2), (3.5, 2.7), (7.5, 2.7), (7.5, 6), (6.5, 6.8), (1.8, 6.8), (.1, 5), (1.5, 4), (1.5, 1.2)], {}),
    "text": (["-|-", " |", " |", " |", "-|-"], 3.8, (6.3, 2.5), (12, 12), None, {}),
    "crosshair": (["  |", "  |", "-- --", "  |", "  |"], 4, (2, 2), (12, 12), None, {}),
    "ew-resize": (["<--->"], 4.4, (1, 9.8), (12, 12), None, {}),
    "col-resize": (["<-||->"], 3.8, (.6, 10.1), (12, 12), None, {}),
    "all-scroll": (["  ^", "  |", "<-+->", "  |", "  v"], 4.4, (1, 1), (12, 12), None, {}),
    "not-allowed": ([" __", "/ /\\", "|/ |", "\\__/"], 5, (2, 0), (12, 12), LENS, {"colour": "red"}),
    "grab": ([" _ _ _", "| | | |", "| | | |", "|     |/", "\\     /", " \\___/"], 2.8, (.8, 2.8), (12, 12),
             [(.5, 1), (6.5, 1), (6.6, 4.4), (5, 5.8), (2, 5.8), (.5, 4.4)], {}),
    "grabbing": ([" _ _ _", "|_|_|_|", "|     |", " \\___/"], 2.8, (2, 6.5), (12, 12), [(.5, 1), (6.5, 1), (6.5, 3), (5, 3.8), (2, 3.8), (.5, 3)], {}),
    "zoom-in": ([" __", "/  \\", "|  |", "\\__/", "    \\"], 4.3, (1, 0), (9, 10), LENS, {"badge": "+", "at": (6.2, 7.2, 5.6)}),
    "zoom-out": ([" __", "/  \\", "|  |", "\\__/", "    \\"], 4.3, (1, 0), (9, 10), LENS, {"badge": "-", "at": (6.2, 7.2, 5.6)}),
    "cell": ([" |", "-+-", " |"], 5.6, (3.6, 3.6), (12, 12), None, {}),
    "X_cursor": (["\\ /", " x", "/ \\"], 5, (4.5, 4.5), (12, 12), None, {}),
    "wait": (["[ ]"], 7, (1.5, 8.5), (12, 12), [(.3, .1), (2.7, .1), (2.7, .9), (.3, .9)], {"spin": (8.5, 8.5, 7)}),
}
SHAPES |= {name: (*SHAPES["default"][:5], extra) for name, extra in {
    "progress": {"spin": (14.5, 13.5, 7.5)}, "help": {"badge": "?"}, "context-menu": {"badge": "="}, "copy": {"badge": "+"},
    "alias": {"badge": ">"}, "no-drop": {"badge": "x", "badge_colour": "red"}}.items()}
SHAPES |= {new: (*SHAPES[old][:5], {"turn": deg}) for new, old, deg in (
    ("ns-resize", "ew-resize", 90), ("nwse-resize", "ew-resize", 45), ("nesw-resize", "ew-resize", -45),
    ("row-resize", "col-resize", 90), ("vertical-text", "text", 90))}

ALIASES = {
    "default": "arrow left_ptr top_left_arrow dnd-move move", "pointer": "hand2 pointing_hand", "text": "xterm ibeam",
    "crosshair": "cross cross_reverse diamond_cross tcross", "wait": "watch", "progress": "left_ptr_watch half-busy",
    "help": "question_arrow whats_this", "context-menu": "dnd-ask", "copy": "dnd-copy", "alias": "dnd-link link", "no-drop": "dnd-no-drop dnd-none",
    "all-scroll": "all-resize fleur size_all", "not-allowed": "forbidden crossed_circle", "grab": "hand1 openhand", "grabbing": "closedhand",
    "ew-resize": "e-resize w-resize left_side right_side sb_h_double_arrow size_hor", "col-resize": "split_h",
    "ns-resize": "n-resize s-resize top_side bottom_side sb_v_double_arrow size_ver", "row-resize": "split_v",
    "nwse-resize": "nw-resize se-resize top_left_corner bottom_right_corner bd_double_arrow size_fdiag",
    "nesw-resize": "ne-resize sw-resize top_right_corner bottom_left_corner fd_double_arrow size_bdiag",
}


def trace(c, ch, x, y, s):
    """Add one character as an open path; returns False if it came from the font (to be filled)."""
    if ch in LINES:
        for line in LINES[ch]:
            for i in range(0, len(line), 2):
                (c.line_to if i else c.move_to)(x + line[i] * s, y + line[i + 1] * s)
        return True
    for op, p in outline(ch):
        q = [(x + p[i] * s / 600, y - s * .25 + p[i + 1] * s * 1.5 / 1200) for i in range(0, len(p), 2)]
        (c.move_to, c.line_to, c.curve_to, c.close_path)[op](*(v for pt in q for v in pt))
    return False


def layer(c, chars, colour, back, width):
    """Dark edge first, colour on top, so it shows on any background."""
    for edge, col in ((2.2, back), (0, colour)):
        c.set_source_rgb(*col)
        for ch, x, y, s in chars:
            c.new_path()
            if trace(c, ch, x, y, s):
                c.set_line_width(width + edge)
                c.stroke()
            else:
                if edge:
                    c.set_line_width(edge)
                    c.stroke_preserve()
                c.fill()


def frame(shape, size, pal, step):
    art, cell, (ox, oy), _, solid, o = shape
    col = lambda k: tuple(int(pal[k][i:i + 2], 16) / 255 for i in (1, 3, 5))
    im = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size)
    c = cairo.Context(im)
    c.scale(size / 24, size / 24)
    c.set_line_cap(cairo.LINE_CAP_BUTT)
    c.set_line_join(cairo.LINE_JOIN_MITER)
    c.save()
    if "turn" in o:
        c.translate(12, 12)
        c.rotate(math.radians(o["turn"]))
        c.translate(-12, -12)
    if solid:
        for i, (x, y) in enumerate(solid):
            (c.line_to if i else c.move_to)(ox + x * cell, oy + y * cell)
        c.close_path()
        c.set_source_rgb(*col("bg"))
        c.fill()
    chars = [(ch, ox + k * cell, oy + r * cell, cell) for r, row in enumerate(art) for k, ch in enumerate(row) if ch != " "]
    layer(c, chars, col(o.get("colour", "accent")), col("bg"), 1.5)
    c.restore()
    if "badge" in o:
        layer(c, [(o["badge"], *o.get("at", (15, 14, 7.5)))], col(o.get("badge_colour", "white")), col("bg"), 1.7)
    if "spin" in o:
        x, y, s = o["spin"]
        layer(c, [("|/-\\"[step], x, y, s)], col("white"), col("bg"), 1.7)
    im.flush()
    return im


def xcursor(shape, pal):
    images = []
    for size in SIZES:
        for step in range(4 if "spin" in shape[5] else 1):
            im = frame(shape, size, pal, step)
            hot = [min(size - 1, int(v * size / 24)) for v in shape[3]]
            images.append((size, struct.pack("<9I", 36, 0xfffd0002, size, 1, size, size, *hot, 130 if "spin" in shape[5] else 0)
                           + bytes(im.get_data())))
    pos, toc = 16 + 12 * len(images), b""
    for size, data in images:
        toc += struct.pack("<3I", 0xfffd0002, size, pos)
        pos += len(data)
    return b"Xcur" + struct.pack("<3I", 16, 0x10000, len(images)) + toc + b"".join(d for _, d in images)


def build():
    for accent in ACCENTS:
        out, pal = DIST / f"icons/CLIdwaita-{accent}/cursors", palette(accent)
        out.mkdir(parents=True, exist_ok=True)
        for name, shape in SHAPES.items():
            (out / name).write_bytes(xcursor(shape, pal))
            for alias in ALIASES.get(name, "").split():
                (out / alias).unlink(missing_ok=True)
                (out / alias).symlink_to(name)
    print(f"cursors: {len(SHAPES)} shapes in {len(ACCENTS)} colours")
