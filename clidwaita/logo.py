"""The README logo: preview/logo.svg."""
from .common import ACCENTS, P, ROOT, glyph_path, lift, mix, text_path

BANNER = r"""
  ____ _     ___    _               _ _
 / ___| |   |_ _|__| |_      ____ _(_) |_ __ _
| |   | |    | |/ _` \ \ /\ / / _` | | __/ _` |
| |___| |___ | | (_| |\ V  V / (_| | | || (_| |
 \____|_____|___\__,_| \_/\_/ \__,_|_|\__\__,_|
""".strip("\n").split("\n")
CW, CH, W, H = 17, 34, 880, 330


def build():
    cols = max(map(len, BANNER))
    x0 = (W - cols * CW) / 2
    stops = [lift(h) for h in ACCENTS.values() if h != ACCENTS["slate"]]
    order = [stops[i] for i in (1, 0, 7, 6, 5, 4, 3, 2)]       # round the colour wheel
    paths = {}
    for r, row in enumerate(BANNER):
        for c, ch in enumerate(row):
            if ch != " ":
                t = c / (cols - 1) * (len(order) - 1)
                i = min(int(t), len(order) - 2)
                paths.setdefault(mix(order[i], order[i + 1], round((t - i) * 6) / 6), []).append(
                    glyph_path(ch, x0 + c * CW, 88 + r * CH, CW, CH, nd=1))
    line = lambda text, x, y, col: f'<path fill="{col}" d="{text_path(text, x, y, 9.6, 19.2)}"/>'
    tag = "GNOME, but make it a terminal"
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="CLIdwaita">',
           "<style>@keyframes b{50%{opacity:0}}.c{animation:b 1.1s steps(1) infinite}</style>",
           f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" fill="{P["bg"]}" stroke="{P["line"]}" stroke-width="2"/>',
           f'<path d="M1 42H{W - 1}" stroke="{P["line"]}" stroke-width="2"/>',
           line("- CLIdwaita -", (W - 13 * 9.6) / 2, 12, P["fg"]), line("[_][ ][x]", W - 9 * 9.6 - 16, 12, P["dim"]),
           line("$", x0, 58, P["green"]), line("./install.py", x0 + 19.2, 58, P["fg"])]
    svg += [f'<path fill="{k}" d="{"".join(v)}"/>' for k, v in paths.items()]
    svg += [line(">", x0, 280, P["green"]), line(tag, x0 + 19.2, 280, P["fg"]),
            f'<rect class="c" x="{x0 + 19.2 + (len(tag) + .5) * 9.6:.1f}" y="281" width="9.6" height="18" fill="{order[0]}"/>', "</svg>"]
    (ROOT / "preview/logo.svg").write_text("\n".join(svg) + "\n")
    print("logo: preview/logo.svg")
