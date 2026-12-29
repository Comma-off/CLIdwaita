#!/usr/bin/env python3
"""Install CLIdwaita for the current user.   ./install.py   |   ./install.py --uninstall

No root needed. Previous settings are saved on first install and put back by --uninstall.
"""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clidwaita.common import ACCENTS, DIST, FONT  # noqa: E402
from clidwaita.ghostty import LABEL  # noqa: E402
from clidwaita.logo import show  # noqa: E402

HOME = Path.home()
CONF = Path(os.environ.get("XDG_CONFIG_HOME") or HOME / ".config")
DATA = Path(os.environ.get("XDG_DATA_HOME") or HOME / ".local/share")
STATE = Path(os.environ.get("XDG_STATE_HOME") or HOME / ".local/state") / "clidwaita/previous.json"

UNIT = "clidwaita-accent.service"
WALLS = DATA / "backgrounds/clidwaita"
COPIES = {
    **{DIST / f"themes/CLIdwaita-{a}": HOME / f".themes/CLIdwaita-{a}" for a in ACCENTS},          # GTK 3 and GNOME Shell
    **{DIST / f"Kvantum/CLIdwaita-{a}": CONF / f"Kvantum/CLIdwaita-{a}" for a in ACCENTS},         # Qt
    DIST / "gtk-4.0/clidwaita": CONF / "gtk-4.0/clidwaita",                                        # libadwaita
    DIST / "icons/CLIdwaita": DATA / "icons/CLIdwaita",
    **{DIST / f"icons/CLIdwaita-{a}": DATA / f"icons/CLIdwaita-{a}" for a in ACCENTS},             # folders per accent
    DIST / "backgrounds/clidwaita": WALLS,
}
OLD = [HOME / ".themes/CLIdwaita", CONF / "Kvantum/CLIdwaita"]   # from the first, green-only version
UI = "org.gnome.desktop.interface"
UT = "org.gnome.shell.extensions.user-theme"
BG = "org.gnome.desktop.background"


def accent():
    a = gsettings("get", UI, "accent-color").stdout.strip().strip("'")
    return a if a in ACCENTS else "blue"


def settings(a):
    wall = f"'{(WALLS / f'{a}.png').as_uri()}'"
    return {(UI, "gtk-theme"): f"'CLIdwaita-{a}'", (UI, "icon-theme"): f"'CLIdwaita-{a}'", (UI, "cursor-theme"): f"'CLIdwaita-{a}'",
            (UI, "color-scheme"): "'prefer-dark'",
            (UI, "font-name"): f"'{FONT} 10'", (UT, "name"): f"'CLIdwaita-{a}'",
            (BG, "picture-uri"): wall, (BG, "picture-uri-dark"): wall}


INI = {
    "qt5ct/qt5ct.conf": {"style": "kvantum", "icon_theme": "CLIdwaita",
                         "general": f'"{FONT},10,-1,5,50,0,0,0,0,0"', "fixed": f'"{FONT},10,-1,5,50,0,0,0,0,0"'},
    "qt6ct/qt6ct.conf": {"style": "kvantum", "icon_theme": "CLIdwaita",
                         "general": f'"{FONT},10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"',
                         "fixed": f'"{FONT},10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"'},
    "Kvantum/kvantum.kvconfig": {"theme": None},
}
SECTION = {"style": "Appearance", "icon_theme": "Appearance", "general": "Fonts", "fixed": "Fonts", "theme": "General"}
GHOSTTY = CONF / "ghostty/config"
IMPORT = '@import url("clidwaita/gtk.css"); /* CLIdwaita */'


def gsettings(*args, schema=None):
    cmd = ["gsettings"]
    if schema == UT:
        for base in (DATA, Path("/usr/share")):
            d = base / "gnome-shell/extensions/user-theme@gnome-shell-extensions.gcampax.github.com/schemas"
            if (d / "gschemas.compiled").exists():
                cmd += ["--schemadir", str(d)]
                break
    return subprocess.run(cmd + list(args), capture_output=True, text=True)


def ini_set(path, key, value):
    """Set (or with None remove) one key, leaving the rest of the file alone. Returns the old value."""
    text = path.read_text() if path.exists() else ""
    pat = re.compile(rf"^{key}=(.*)\n?", re.M)
    m = pat.search(text)
    if value is None:
        text = pat.sub("", text, count=1)
    elif m:
        text = text[:m.start()] + f"{key}={value}\n" + text[m.end():]
    else:
        head = f"[{SECTION[key]}]"
        if head not in text:
            text = text.rstrip("\n") + ("\n\n" if text.strip() else "") + head + "\n"
        text = text.replace(head + "\n", f"{head}\n{key}={value}\n", 1)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return m[1] if m else None


def ghostty_theme(value=...):
    """Read the theme line of Ghostty's config, or set it (None removes it)."""
    text = GHOSTTY.read_text() if GHOSTTY.exists() else ""
    m = re.search(r"^theme *=[ \t]*(.*)\n?", text, re.M)
    if value is not ...:
        line = f"theme = {value}\n" if value else ""
        text = text[:m.start()] + line + text[m.end():] if m else text + ("\n" if text and text[-1] != "\n" else "") + line
        GHOSTTY.write_text(text)
    return m[1].strip() if m else None


def systemctl(*args):
    return subprocess.run(["systemctl", "--user", *args], capture_output=True, text=True)


def install():
    if missing := [str(s) for s in COPIES if not s.is_dir()]:
        sys.exit("Run ./build.py first. Missing: " + ", ".join(missing[:3]))
    acc = accent()
    wanted = settings(acc)
    INI["Kvantum/kvantum.kvconfig"]["theme"] = f"CLIdwaita-{acc}"
    for rel in ("qt5ct/qt5ct.conf", "qt6ct/qt6ct.conf"):
        INI[rel]["icon_theme"] = f"CLIdwaita-{acc}"

    # record everything before changing anything; later installs only add settings not recorded yet
    prev = json.loads(STATE.read_text()) if STATE.exists() else {"gsettings": [], "ini": []}
    new_wall = not any(s == BG for s, _, _ in prev["gsettings"])
    known = {(s, k) for s, k, _ in prev["gsettings"]}
    for schema, key in wanted:
        r = gsettings("get", schema, key, schema=schema)
        if (schema, key) not in known and r.returncode == 0:
            prev["gsettings"].append([schema, key, r.stdout.strip()])
    known = {(rel, k) for rel, k, _ in prev["ini"]}
    for rel, keys in INI.items():
        text = (CONF / rel).read_text() if (CONF / rel).exists() else ""
        for k in keys:
            if (rel, k) not in known:
                m = re.search(rf"^{k}=(.*)$", text, re.M)
                prev["ini"].append([rel, k, m[1] if m else None])
    use_ghostty = GHOSTTY.exists() and "ghostty" not in prev      # first time only: later choices are yours
    if use_ghostty:
        prev["ghostty"] = ghostty_theme()
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(prev, indent=1))

    for src, dst in COPIES.items():
        shutil.copytree(src, dst, dirs_exist_ok=True, ignore=shutil.ignore_patterns("cursors"))
        if (src / "cursors").is_dir():       # mostly links, which copytree cannot overwrite
            shutil.rmtree(dst / "cursors", ignore_errors=True)
            shutil.copytree(src / "cursors", dst / "cursors", symlinks=True)
    for d in DIST.glob("icons/*"):
        (DATA / "icons" / d.name).touch()
    if GHOSTTY.parent.is_dir():
        shutil.copytree(DIST / "ghostty/themes", GHOSTTY.parent / "themes", dirs_exist_ok=True)
    if use_ghostty:
        ghostty_theme("CLI-" + LABEL.get(acc, acc))
    xml = DATA / "gnome-background-properties/clidwaita.xml"     # lists the set in Settings > Appearance
    xml.parent.mkdir(parents=True, exist_ok=True)
    xml.write_text((DIST / "backgrounds/clidwaita.xml").read_text().replace("@DIR@", str(WALLS)))

    css = CONF / "gtk-4.0/gtk.css"
    text = css.read_text() if css.exists() else ""
    if IMPORT not in text:   # goes after existing imports, before any rules
        ends = [m.end() for m in re.finditer(r"^@import[^\n]*\n?", text, re.M)]
        at = ends[-1] if ends else 0
        css.write_text(text[:at] + ("\n" if at and text[at - 1] != "\n" else "") + IMPORT + "\n" + text[at:])

    for rel, keys in INI.items():
        for k, v in keys.items():
            ini_set(CONF / rel, k, v)
    for (schema, key), value in wanted.items():
        if schema == BG and not new_wall and "/backgrounds/clidwaita/" not in gsettings("get", schema, key).stdout:
            continue         # you chose another wallpaper since: keep it
        if schema == UT and gsettings("get", schema, key, schema=schema).stdout.strip() == value:
            gsettings("set", schema, key, "''", schema=schema)     # same name as before: makes the Shell load it again
        r = gsettings("set", schema, key, value, schema=schema)
        if r.returncode:
            print(f"could not set {key}: {r.stderr.strip()}")

    script = DATA / "clidwaita/follow-accent.sh"
    script.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(Path(__file__).resolve().parent / "follow-accent.sh", script)
    unit = CONF / "systemd/user" / UNIT
    unit.parent.mkdir(parents=True, exist_ok=True)
    unit.write_text("[Unit]\nDescription=Match the CLIdwaita theme and wallpaper to the GNOME accent colour\n"
                    "PartOf=graphical-session.target\nAfter=graphical-session.target\n\n"
                    f'[Service]\nExecStart="{script}"\nRestart=on-failure\n\n'
                    "[Install]\nWantedBy=graphical-session.target\n")
    if "--no-service" not in sys.argv:
        systemctl("daemon-reload")
        systemctl("enable", UNIT)
        r = systemctl("restart", UNIT)
        if r.returncode:
            print(f"could not start {UNIT}: {r.stderr.strip()}")
    print(f"CLIdwaita installed ({acc}). Restart open apps to see it. Undo with ./install.py --uninstall")


def uninstall():
    if not STATE.exists():
        sys.exit("Nothing to undo: no saved settings found.")
    prev = json.loads(STATE.read_text())
    if "--no-service" not in sys.argv:
        systemctl("disable", "--now", UNIT)
    keep_wall = "/backgrounds/clidwaita/" not in gsettings("get", BG, "picture-uri-dark").stdout
    for schema, key, value in prev["gsettings"]:
        if key != "accent-color" and not (schema == BG and keep_wall):   # those are your own choice by now
            gsettings("set", schema, key, value, schema=schema)
    for rel, key, value in prev["ini"]:
        ini_set(CONF / rel, key, value)
    if "ghostty" in prev and (ghostty_theme() or "").startswith("CLI-"):
        ghostty_theme(prev["ghostty"])
    for a in ACCENTS:
        (GHOSTTY.parent / "themes" / f"CLI-{LABEL.get(a, a)}").unlink(missing_ok=True)
    css = CONF / "gtk-4.0/gtk.css"
    if css.exists():
        css.write_text(css.read_text().replace(IMPORT + "\n", ""))
    for dst in [*COPIES.values(), *OLD, DATA / "clidwaita"]:
        shutil.rmtree(dst, ignore_errors=True)
    for f in (DATA / "gnome-background-properties/clidwaita.xml", CONF / "systemd/user" / UNIT, STATE):
        f.unlink(missing_ok=True)
    if "--no-service" not in sys.argv:
        systemctl("daemon-reload")
    print("CLIdwaita removed and your previous settings are back.")


removing = "--uninstall" in sys.argv[1:]
show("removing the theme" if removing else "installing for your user")
uninstall() if removing else install()
