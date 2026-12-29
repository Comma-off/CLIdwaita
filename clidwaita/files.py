"""Folder and file-type icons, drawn as ASCII by hand. Folders come in every accent colour."""
import re

from gi.repository import Gio

from .common import ACCENTS, DIST, P, glyph_path, mix, palette
from .icons import TIERS

PAD = 6

# ---------------------------------------------------------------- folders
FOLDER = {
    22: ["  ________",
         " /        \\__________",
         "|                    |",
         "|====================|",
         "|                    |",
         "|                    |",
         "|                    |",
         "|                    |",
         "|                    |",
         "|____________________|"],
    14: ["  _____",
         " /     \\______",
         "|============|",
         "|            |",
         "|            |",
         "|            |",
         "|____________|"],
    8: [" ___",
        "/   \\___",
        "|      |",
        "|______|"],
}
# emblem: big (3 rows), and a short one for small sizes; icon names that use it
EMBLEMS = {
    "": ([], "", "folder inode-directory folder-open"),
    "documents": (["=======", "=====  ", "=======" ], "===", "folder-documents folder-document"),
    "download": (["  | |  ", " \\   / ", "  \\ /  "], "\\|/", "folder-download folder-downloads"),
    "music": ([" ,---, ", " |   | ", "()  () "], "d b", "folder-music folder-sound folder-audio"),
    "pictures": (["  o  /\\", " /\\ /  ", "/  V   "], "/\\^", "folder-pictures folder-image folder-images folder-photo"),
    "videos": ([" |\\    ", " | >>  ", " |/    "], "|>", "folder-videos folder-video"),
    "templates": (["+ - - +", "|     |", "+ - - +"], "[ ]", "folder-templates"),
    "public": ([" o   o ", "/|\\-/|\\", "/ \\ / \\"], "o-o", "folder-publicshare folder-public folder-network"),
    "projects": ([" /  / \\ ", "<  /   >", " \\/  / "], "</>", "folder-projects folder-development folder-script"),
    "remote": (["[_] [_]", " |   | ", " +-+-+ "], "[-]", "folder-remote"),
    "home": (["  /^\\  ", " /   \\ ", " |[ ]| "], "/^\\", "user-home folder-home"),
    "desktop": (["[-----]", "[ >_  ]", "[_____]"], ">_", "user-desktop"),
    "bookmarks": (["  .^.  ", "<     >", "  /^\\  "], "*", "user-bookmarks folder-bookmark folder-favorites"),
    "drop": (["  | |  ", " \\   / ", "  \\ /  "], "\\|/", "folder-drag-accept"),
}

# ---------------------------------------------------------------- files
PAGE = {
    22: ["    ____________",
         "   |            |\\",
         "   |            |_\\",
         "   |               |",
         "   |               |",
         "   |               |",
         "   |               |",
         "   |               |",
         "   |               |",
         "   |               |",
         "   |_______________|"],
    14: ["   ________",
         "  |        |\\",
         "  |         |",
         "  |         |",
         "  |         |",
         "  |         |",
         "  |_________|"],
    8: ["  ____",
        " |    \\",
        " |    |",
        " |____|"],
}
# colour, six lines for large, four for medium, small label, icon names
KINDS = [
    ("fg", ["============", "========", "===========", "=========", "============", "====="],
     ["=====", "=======", "====", "======"], "==", "text-x-generic text-plain text-x-preview text-x-generic-template text-x-readme text-x-log"),
    ("green", ["#!/bin/sh", "", "if [ -f $1 ]", "then", "  run $1", "fi"],
     ["#!/sh", "if [ ]", "  run", "fi"], "#!", "text-x-script text-x-shellscript application-x-shellscript text-x-python text-x-c text-x-c++ text-x-java text-rust application-javascript text-javascript application-json application-toml application-yaml text-css text-x-makefile"),
    ("orange", ["<html>", " <body>", "  <h1>...", " </body>", "</html>", ""],
     ["<html>", " <b>", " </b>", "</html>"], "<>", "text-html application-xml text-xml application-xhtml+xml text-markdown"),
    ("magenta", ["         ()", "    /\\", "   /  \\  /\\", "  /    \\/  \\", " /      \\   \\", "------------"],
     ["     o", "  /\\", " /  \\/\\", "/    \\ \\"], "/\\", "image-x-generic image-png image-jpeg image-svg+xml image-gif image-webp x-office-drawing"),
    ("cyan", ["      |", "  |   |  |", "| | | | || |", "| | | | || |", "  |   |  |", "      |"],
     ["  |  |", "| || ||", "| || ||", "  |  |"], "|:", "audio-x-generic audio-mpeg audio-flac audio-x-wav audio-ogg"),
    ("red", ["#   |\\     #", "    | \\", "#   |  \\   #", "    |  /", "#   | /    #", "    |/"],
     ["# |\\  #", "  | \\", "  | /", "# |/  #"], "|>", "video-x-generic video-mp4 video-x-matroska video-webm"),
    ("yellow", ["     []", "    []", "     []", "    []", "   [__]", "   [__]"],
     ["   []", "  []", "   []", "  [_]"], "[]", "package-x-generic application-zip application-x-tar application-x-compressed-tar application-x-7z-compressed application-vnd.rar application-gzip application-x-rpm application-x-deb x-package-repository"),
    ("red", ["PPP  DD  FFF", "P P  D D F", "PPP  D D FF", "P    D D F", "P    DD  F", ""],
     ["", " PDF", " ---", ""], "PD", "application-pdf application-postscript"),
    ("blue", ["TITLE", "-----", "============", "===========", "============", "======="],
     ["TITLE", "=======", "======", "======="], "W=", "x-office-document x-office-document-template application-msword application-rtf application-epub+zip"),
    ("green", ["__|___|___|_", "__|_$_|_$_|_", "__|___|_%_|_", "__|_$_|___|_", "__|___|_$_|_", "  |   |   |"],
     ["_|__|__", "_|$_|%_", "_|__|$_", " |  |"], "++", "x-office-spreadsheet x-office-spreadsheet-template text-csv application-vnd.ms-excel"),
    ("orange", ["          _", "       _ | |", "   _  | || |", "  | | | || |", "  | | | || |", "------------"],
     ["     _", "  _ | |", " | || |", "-------"], "_|", "x-office-presentation x-office-presentation-template application-vnd.ms-powerpoint"),
    ("green", ["$ ./run", "[##........]", "[#####.....]", "[##########]", "", "$ _"],
     ["$ ./run", "[##...]", "[#####]", "$ _"], "$_", "application-x-executable application-x-ms-dos-executable application-x-msdownload application-vnd.appimage application-vnd.microsoft.portable-executable application-x-firmware"),
    ("dim", ["", "", "  (empty)", "", "", ""], ["", "(empty)", "", ""], "", "application-x-zerosize"),
    ("dim", ["01101100 010", "11010010 110", "00101101 001", "10110100 101", "01001011 010", "1101"],
     ["0110110", "1101001", "0010110", "1011"], "01", "application-x-generic application-octet-stream unknown application-x-sharedlib application-x-object application-vnd.efi.img inode-x-generic x-scheme-handler-x-generic application-x-trash"),
    ("white", ["   __", "  /  \\   __", " / /\\ \\ /  \\", "/ ____ \\ () |", "\\/    \\/\\__/", "------------"],
     ["", " /\\   _", "/--\\ (_|", ""], "Aa", "font-x-generic font-ttf font-otf font-woff"),
    ("yellow", ["   .---.", "  /     \\", "  |     |", " [=======]", " [== o ==]", " [=======]"],
     ["  .-.", "  | |", " [===]", " [=o=]"], "o-", "application-certificate application-pgp-encrypted application-pgp-keys application-pgp-signature text-x-ssh-public-key application-x-x509-ca-cert application-pkix-cert"),
    ("magenta", ["    _( )_", "   |     |_", "   |      _)", "   |_   _|", "     ( )", ""],
     ["  _()_", " |   _)", " |_ _|", "   ()"], "+)", "application-x-addon"),
    ("cyan", ["     /\\", "   /    \\", "  |\\    /|", "  |  \\/  |", "   \\  | /", "     \\|/"],
     ["   /\\", " |\\  /|", " | \\/ |", "  \\|/"], "[/", "model model-x-generic"),
    ("cyan", ["    ____", "   /    \\", "  ( o  o )", "   \\____/", "  /      \\", " /        \\"],
     ["   __", "  (oo)", "  /  \\", " /    \\"], "@", "x-office-addressbook x-office-address-book text-vcard"),
    ("white", ["    ______", "   /      \\", "  /   __   \\", " |   (__)   |", "  \\        /", "   \\______/"],
     ["   ____", "  / __ \\", " | (__) |", "  \\____/"], "()", "media-optical media-floppy x-content-x-generic application-x-cd-image"),
    ("blue", ["+----------+", "|\\        /|", "| \\      / |", "|  \\_  _/  |", "|    \\/    |", "+----------+"],
     [".------.", "|\\    /|", "| \\__/ |", "'------'"], "M", "message-rfc822 application-mbox multipart-x-generic"),
    ("cyan", ["      ___", "     |_  |", "      /| |", "   __/ |_|", "  /", " |"],
     ["    ___", "   _  |", "  / |_|", " |"], "->", "inode-symlink application-x-ms-shortcut application-x-mswinurl application-x-desktop"),
    ("red", ["[1][2][3][4]", "[5][6][7][8]", "[9][ ][ ][ ]", "[ ][ ][#][ ]", "[ ][ ][ ][ ]", ""],
     ["1 2 3 4", "5 6 7 8", "9 . # .", ". . . ."], "31", "x-office-calendar text-calendar"),
]


# file types that deserve a better picture than their generic one: pattern -> an icon name above
RULES = [
    (r"pem|pkcs|pkix|x509|pgp|keystore|credential|public-key|ssh", "application-certificate"),
    (r"iso(?!9660-app)|cd-image|cue|nrg|disc|floppy|/x-content", "media-optical"),
    (r"message/|mbox|mail|rmail", "message-rfc822"),
    (r"text/(x-)?(?!(generic|readme|log|plain|markdown|csv|html|vcard|calendar|x-?tex|x-bibtex|richtext|rtf))"
     r".*(src|sh|python|java|script|c\+\+|csrc|chdr|rust|go|ruby|perl|lua|kotlin|swift|css|sql|diff|patch|make|cmake|meson|haskell|php|asm|vala|dart|scala|typescript)",
     "text-x-script"),
    (r"json|yaml|toml|javascript|x-php|x-ruby|x-perl|sqlite|x-shellscript", "text-x-script"),
    (r"flatpak|snap|appimage|x-executable|msi\b", "application-x-executable"),
]


def every_type():
    """{icon name: icon name of ours} for each file type the system knows.

    Inherited themes are searched for the specific name before our generic one is
    considered, so each type needs its own entry or foreign icons leak through.
    """
    have = {n for k in KINDS for n in k[4].split()} | {n for e in EMBLEMS.values() for n in e[2].split()}
    out = {}
    for t in Gio.content_types_get_registered():
        names = [n for n in Gio.content_type_get_icon(t).get_names() if not n.endswith("-symbolic")]
        if names and names[0] not in have:
            rule = next((target for pat, target in RULES if re.search(pat, t)), None)
            out[names[0]] = rule or next((n for n in names if n in have), "application-x-generic")
    return out


def svg(cells, cols, silhouette, back):
    """cells: {(row, col): (char, colour)}. The shape is filled so it stays readable on wallpapers."""
    w = (128 - 2 * PAD) / cols
    rows = max(r for r, _ in cells) + 1
    top = (128 - rows * 2 * w) / 2
    at = lambda c, r: f"{PAD + c * w:.1f} {top + r * 2 * w:.1f}"
    paths = {}
    for (r, c), (ch, colour) in cells.items():
        paths.setdefault(colour, []).append(glyph_path(ch, PAD + c * w, top + r * 2 * w, w, 2 * w, nd=1))
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 128 128">'
            f'<path fill="{back}" d="M{"L".join(at(c, r) for c, r in silhouette)}Z"/>'
            + "".join(f'<path fill="{k}" d="{"".join(v)}"/>' for k, v in paths.items()) + "</svg>\n")


def put(cells, lines, row, col, colour):
    for r, line in enumerate(lines):
        for c, ch in enumerate(line):
            if ch != " ":
                cells[row + r, col + c] = (ch, colour)


def folder(cols, big, short, pal):
    art, cells = FOLDER[cols], {}
    n = len(art)
    front = next(i for i, l in enumerate(art) if l.startswith("|=")) if cols > 8 else 1
    fillc, edge = mix(pal["accent"], pal["bg"], .62), pal["accent"]
    for r in range(front + 1, n):            # textured front
        for c in range(1, cols - 1):
            if art[r].ljust(cols)[c] == " ":
                cells[r, c] = (":", fillc)
    put(cells, art, 0, 0, edge)
    lines = {22: big, 14: [short] if short else [], 8: [short] if short else []}[cols]
    if lines:
        wd = max(map(len, lines))
        row, col = {22: 5, 14: 4, 8: 2}[cols], (cols - wd) // 2
        for r in range(len(lines)):          # clear a margin so the emblem stands out
            for c in range(col - 1, col + wd + 1):
                if cells.get((row + r, c), ("",))[0] == ":":
                    del cells[row + r, c]
        put(cells, [l.ljust(wd) for l in lines], row, col, pal["white"])
    tab = {22: 11, 14: 8, 8: 5}[cols]
    return svg(cells, cols, [(.5, 1), (1.5, .8), (tab - 1, .8), (tab, 1.8), (cols - .5, 1.8), (cols - .5, n), (.5, n)], pal["bg"])


def page(cols, big, mid, short, colour):
    art, cells = PAGE[cols], {}
    n = len(art)
    put(cells, art, 0, 0, mix(colour, P["fg"], .35))
    lines, row, col = {22: (big, 3, 5), 14: (mid, 2, 4), 8: ([short], 2, 3)}[cols]
    put(cells, lines, row, col, colour)
    left, fold, right = {22: (3.5, 16.5, 19.5), 14: (2.5, 11.5, 12.5), 8: (1.5, 6, 6.5)}[cols]
    return svg(cells, cols, [(left, .8), (fold, .8), (right, {22: 2.9, 14: 1.9, 8: 1.8}[cols]), (right, n), (left, n)], P["bg"])


def write(root, tier, context, names, text):
    d = root / tier / context
    d.mkdir(parents=True, exist_ok=True)
    for n in names.split():
        (d / f"{n}.svg").write_text(text)


def index(name, comment, inherits, contexts, symbolic=False):
    kinds = {"apps": "Applications", "places": "Places", "mimetypes": "MimeTypes", "devices": "Devices"}
    out = ["[Icon Theme]", f"Name={name}", f"Comment={comment}", f"Inherits={inherits}",
           "Directories=" + ",".join(f"{t[0]}/{c}" for c in contexts for t in TIERS), ""]
    for c in contexts:
        for tier, _, lo, hi in TIERS:
            size = {"small": 24, "medium": 48, "large": 128}[tier]
            out += [f"[{tier}/{c}]", f"Context={kinds[c]}", "Type=Scalable", f"Size={size}", f"MinSize={lo}", f"MaxSize={hi}", ""]
    if symbolic:
        for d in ("symbolic/all", "symbolic/plain"):
            out[4] += f",{d}"
            out += [f"[{d}]", "Context=Actions", "Type=Scalable", "Size=16", "MinSize=8", "MaxSize=1024", ""]
    return "\n".join(out)


def build():
    base = DIST / "icons/CLIdwaita"
    alias = every_type()
    for tier, cols, _, _ in TIERS:
        for colour, big, mid, short, names in KINDS:
            also = " ".join(n for n, target in alias.items() if target in names.split())
            write(base, tier, "mimetypes", f"{names} {also}", page(cols, big, mid, short, P[colour]))
    (base / "index.theme").write_text(index("CLIdwaita", "Your apps and files as ASCII art",
                                            "Adwaita,breeze-dark,hicolor", ["apps", "devices", "mimetypes"], symbolic=True))
    # one thin theme per accent: only the folders, everything else comes from CLIdwaita
    for accent in ACCENTS:
        root, pal = DIST / f"icons/CLIdwaita-{accent}", palette(accent)
        for tier, cols, _, _ in TIERS:
            for big, short, names in EMBLEMS.values():
                write(root, tier, "places", names, folder(cols, big, short, pal))
        (root / "index.theme").write_text(index(f"CLIdwaita-{accent}", f"CLIdwaita with {accent} folders",
                                                "CLIdwaita,Adwaita,breeze-dark,hicolor", ["places"]))
    print(f"files: {len(EMBLEMS)} folders in {len(ACCENTS)} colours, {len(KINDS)} drawings for {len(alias)}+ file types")
