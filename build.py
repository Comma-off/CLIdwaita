#!/usr/bin/env python3
"""Build everything into dist/. Pass any of: gtk shell qt icons cursors wallpapers ghostty logo  to build only those."""
import importlib
import sys

PARTS = ["gtk", "shell", "qt", "icons", "cursors", "wallpapers", "ghostty", "logo"]

if __name__ == "__main__":
    names = sys.argv[1:] or PARTS
    if bad := [n for n in names if n not in PARTS]:
        sys.exit(f"unknown part: {', '.join(bad)}")
    from clidwaita.logo import show
    show("drawing " + ("everything" if names == PARTS else ", ".join(names)))
    for n in names:
        importlib.import_module(f"clidwaita.{n}").build()
