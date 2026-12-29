"""Ghostty themes: CLI-blue, CLI-teal ... CLI-gray (GNOME calls its gray accent "slate")."""
from .common import ACCENTS, DIST, mix, palette, rgb

LABEL = {"slate": "gray"}
# the ANSI slot that takes the accent itself, so prompts and ls match the desktop
SLOT = {"blue": "blue", "teal": "cyan", "green": "green", "yellow": "yellow", "orange": "yellow",
        "red": "red", "pink": "magenta", "purple": "magenta", "slate": "blue"}


# how far each ANSI colour leans towards the accent; red and green stay closest to
# themselves, so errors and diffs still read as such
LEAN = {"red": .15, "green": .2, "yellow": .35, "blue": .45, "magenta": .45, "cyan": .45}


def contrast(a, b):
    lum = [sum(k * (v / 3294.6 if v <= 10.31 else ((v / 255 + .055) / 1.055) ** 2.4)
               for k, v in zip((.2126, .7152, .0722), rgb(c))) for c in (a, b)]
    return (max(lum) + .05) / (min(lum) + .05)


def theme(name):
    """Like a one-colour monitor: text and greys are shades of the accent."""
    P = palette(name)
    accent, bg = P["accent"], P["bg"]         # the same background as GTK 4 windows
    # paler text with the red accent, or errors would not stand out from it
    text, bold = mix(accent, P["white"], .55 if name == "red" else .3), mix(accent, P["white"], .7)
    comment = next(c for t in range(50, 101) if contrast(c := mix(bg, accent, t / 100), bg) >= 4.6)
    ansi = {c: mix(P[c], accent, t) for c, t in LEAN.items()}
    ansi[SLOT[name]] = accent
    normal = [mix(bg, accent, .16), *(ansi[c] for c in LEAN), text]
    bright = [comment, *(mix(ansi[c], P["white"], .4) for c in LEAN), bold]
    lines = [f"palette = {i}={c}" for i, c in enumerate(normal + bright)]
    lines += [f"background = {bg}", f"foreground = {text}", f"cursor-color = {accent}", f"cursor-text = {bg}",
              f"selection-background = {accent}", f"selection-foreground = {bg}"]
    return "\n".join(lines) + "\n"


def build():
    out = DIST / "ghostty/themes"
    out.mkdir(parents=True, exist_ok=True)
    for name in ACCENTS:
        (out / f"CLI-{LABEL.get(name, name)}").write_text(theme(name))
    print(f"ghostty: {len(ACCENTS)} themes")
