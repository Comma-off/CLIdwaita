"""The banner: preview/logo.svg for the README, and the same letters in the terminal."""
import os
import shutil
import sys

from .common import ACCENTS, P, ROOT, glyph_path, lift, mix, rgb, text_path

BANNER = r"""
  ____ _     ___    _               _ _
 / ___| |   |_ _|__| |_      ____ _(_) |_ __ _
| |   | |    | |/ _` \ \ /\ / / _` | | __/ _` |
| |___| |___ | | (_| |\ V  V / (_| | | || (_| |
 \____|_____|___\__,_| \_/\_/ \__,_|_|\__\__,_|
""".strip("\n").split("\n")
CW, CH, W, H = 17, 34, 880, 330
COLS = max(map(len, BANNER))
STOPS = [lift(ACCENTS[a]) for a in ("teal", "blue", "purple", "pink", "red", "orange", "yellow", "green")]


def colour(c):
    """The rainbow at column c of the banner."""
    t = c / (COLS - 1) * (len(STOPS) - 1)
    i = min(int(t), len(STOPS) - 2)
    return mix(STOPS[i], STOPS[i + 1], round((t - i) * 6) / 6)


def show(command):
    """Print the banner above a script's own output; left out of pipes, logs and narrow terminals."""
    if not sys.stdout.isatty() or shutil.get_terminal_size().columns < COLS:
        return
    env = os.environ
    plain = "NO_COLOR" in env or env.get("COLORTERM") not in ("truecolor", "24bit")
    paint = lambda ch, c: ch if plain or ch == " " else "\033[38;2;%d;%d;%dm%s" % (*rgb(colour(c)), ch)
    rows = ["".join(paint(ch, c) for c, ch in enumerate(row)) for row in BANNER]
    print("\n" + "\n".join(rows) + ("" if plain else "\033[0m") + f"\n\n> {command}\n", flush=True)


def build():
    x0 = (W - COLS * CW) / 2
    paths = {}
    for r, row in enumerate(BANNER):
        for c, ch in enumerate(row):
            if ch != " ":
                paths.setdefault(colour(c), []).append(
                    glyph_path(ch, x0 + c * CW, 88 + r * CH, CW, CH, nd=1))
    line = lambda text, x, y, col: f'<path fill="{col}" d="{text_path(text, x, y, 9.6, 19.2)}"/>'
    tag = "GNOME, but make it a terminal"
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="CLIdwaita">',
           "<style>@keyframes b{50%{opacity:0}}.c{animation:b 1.1s steps(1) infinite}</style>",
           f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" fill="{P["bg"]}" stroke="{P["line"]}" stroke-width="2"/>',
           f'<path d="M1 42H{W - 1}" stroke="{P["line"]}" stroke-width="2"/>',
           line("- CLIdwaita -", (W - 13 * 9.6) / 2, 12, P["fg"]), line("[_][^][x]", W - 9 * 9.6 - 16, 12, P["dim"]),
           line("$", x0, 58, P["green"]), line("./install.py", x0 + 19.2, 58, P["fg"])]
    svg += [f'<path fill="{k}" d="{"".join(v)}"/>' for k, v in paths.items()]
    svg += [line(">", x0, 280, P["green"]), line(tag, x0 + 19.2, 280, P["fg"]),
            f'<rect class="c" x="{x0 + 19.2 + (len(tag) + .5) * 9.6:.1f}" y="281" width="9.6" height="18" fill="{STOPS[0]}"/>', "</svg>"]
    (ROOT / "preview/logo.svg").write_text("\n".join(svg) + "\n")
    print("logo: preview/logo.svg")
