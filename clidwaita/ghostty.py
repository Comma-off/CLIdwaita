"""Ghostty themes: CLI-blue, CLI-teal ... CLI-gray (GNOME calls its gray accent "slate")."""
from .common import ACCENTS, DIST, mix, palette

LABEL = {"slate": "gray"}
# the ANSI slot that takes the accent itself, so prompts and ls match the desktop
SLOT = {"blue": "blue", "teal": "cyan", "green": "green", "yellow": "yellow", "orange": "yellow",
        "red": "red", "pink": "magenta", "purple": "magenta", "slate": "blue"}


def theme(name):
    P = palette(name)
    P[SLOT[name]] = P["accent"]
    normal = [P["raised"], *(P[c] for c in ("red", "green", "yellow", "blue", "magenta", "cyan")), P["fg"]]
    bright = [P["dim"], *(mix(P[c], P["white"], .35) for c in ("red", "green", "yellow", "blue", "magenta", "cyan")), P["white"]]
    lines = [f"palette = {i}={c}" for i, c in enumerate(normal + bright)]
    lines += [f"background = {P['bg']}", f"foreground = {P['fg']}",
              f"cursor-color = {P['accent']}", f"cursor-text = {P['bg']}",
              f"selection-background = {P['accent']}", f"selection-foreground = {P['bg']}"]
    return "\n".join(lines) + "\n"


def build():
    out = DIST / "ghostty/themes"
    out.mkdir(parents=True, exist_ok=True)
    for name in ACCENTS:
        (out / f"CLI-{LABEL.get(name, name)}").write_text(theme(name))
    print(f"ghostty: {len(ACCENTS)} themes")
