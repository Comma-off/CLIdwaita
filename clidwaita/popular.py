"""Icons for popular apps that are not installed (yet).

Each one is a few simple shapes on a 64 x 64 canvas, drawn here from scratch to suggest the
app, and turned into ASCII like every other icon. An installed app's own artwork always wins.
"""
import shutil
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from .common import DIST

W, K = "#ffffff", "#0d0d0e"          # K cuts holes: on the dark icon tile it disappears


def tile(c, r=12):
    return f'<rect x="2" y="2" width="60" height="60" rx="{r}" fill="{c}"/>'


def disc(c, r=30, x=32, y=32):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'


def shape(d, c=W):
    return f'<path d="{d}" fill="{c}"/>'


def line(d, c=W, w=6):
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def rect(x, y, w, h, c=W, r=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>'


def bubble(c):
    return shape("M32 4a27 25 0 1 1-13 47L5 58l5-14A27 25 0 0 1 32 4Z", c)


# icon names (native, Flatpak and Snap spellings): shapes
APPS = {
    # --- chat and calls
    "discord com.discordapp.Discord discord-canary vesktop dev.vencord.Vesktop":
        shape("M12 12Q32 4 52 12Q62 30 61 48Q54 55 45 56L41 49H23L19 56Q10 55 3 48Q2 30 12 12Z", "#7f8bff") + disc(K, 8.5, 21, 32) + disc(K, 8.5, 43, 32),
    "slack com.slack.Slack": rect(4, 23, 32, 9, "#36c5f0", 4) + rect(32, 4, 9, 28, "#2eb67d", 4) + rect(28, 34, 32, 9, "#ecb22e", 4) + rect(22, 34, 9, 27, "#e01e5a", 4),
    "zoom Zoom us.zoom.Zoom": tile("#2d6cff", 18) + rect(11, 21, 27, 22, W, 5) + shape("M41 29L53 21V43L41 35Z"),
    "teams teams-for-linux com.github.IsmaelMartinez.teams_for_linux com.microsoft.Teams":
        disc("#7b83eb", 9, 47, 14) + rect(30, 24, 31, 30, "#7b83eb", 8) + rect(3, 14, 38, 38, "#5059c9", 4) + line("M12 24H32M22 24V44", W, 6),
    "signal-desktop org.signal.Signal signal": bubble("#6f9dff") + line("M20 24H44M20 35H37", K, 5),
    "whatsapp whatsapp-for-linux com.rtosta.zapzap io.github.mimbrero.WhatsAppDesktop":
        bubble("#3be07a") + line("M23 19Q19 39 43 42", K, 8),
    "element-desktop element im.riot.Riot": disc("#0dbd8b") + line("M27 15Q43 15 43 29M49 27Q49 43 35 43M37 49Q21 49 21 35M15 37Q15 21 29 21", W, 6),
    "skypeforlinux com.skype.Client skype": disc("#00aff0") + line("M42 22Q32 13 23 21Q19 30 32 32Q46 35 41 44Q32 52 21 42", W, 7),
    # --- browsers and mail
    "google-chrome com.google.Chrome google-chrome-stable google-chrome-beta":
        shape("M32 32L6 17A30 30 0 0 1 58 17Z", "#ea4335") + shape("M32 32L58 17A30 30 0 0 1 32 62Z", "#fbbc05") + shape("M32 32L32 62A30 30 0 0 1 6 17Z", "#34a853") + disc(W, 14) + disc("#4285f4", 10),
    "brave-browser com.brave.Browser brave": shape("M20 4H44L58 16L52 44L32 61L12 44L6 16Z", "#fb542b") + shape("M18 18L28 20H36L46 18L42 34L32 48L22 34Z") + shape("M27 28H37L32 38Z", "#fb542b"),
    "microsoft-edge com.microsoft.Edge microsoft-edge-stable": disc("#0f7fd6") + shape("M4 26A29 29 0 0 1 61 28Q60 42 42 40Q46 22 30 21Q12 20 4 26Z", "#35c98a") + shape("M26 32Q24 50 46 52Q30 60 20 48Q15 38 26 32Z"),
    "opera com.opera.Opera opera-stable": '<ellipse cx="32" cy="32" rx="23" ry="24" fill="none" stroke="#ff1b2d" stroke-width="13"/>',
    "vivaldi com.vivaldi.Vivaldi vivaldi-stable": tile("#ef3939", 20) + line("M18 20L32 46L46 20", W, 9),
    "zen-browser app.zen_browser.zen zen": disc("#f76f53", 30) + disc(K, 23) + disc("#f76f53", 16) + disc(K, 9),
    "torbrowser-launcher org.torproject.torbrowser-launcher tor-browser torbrowser": disc("#7d4698") + shape("M32 2A30 30 0 0 1 32 62Z", K) + line("M32 5A27 27 0 0 1 32 59M32 16A16 16 0 0 1 32 48M32 27A5 5 0 0 1 32 37", "#c08ae0", 5),
    "thunderbird org.mozilla.Thunderbird org.mozilla.thunderbird net.thunderbird.Thunderbird": disc("#1f7fe8") + rect(13, 21, 38, 26, W, 3) + line("M14 23L32 37L50 23", "#1f7fe8", 5),
    # --- music, video and graphics
    "spotify spotify-client com.spotify.Client spotify-launcher": disc("#1ed760") + line("M15 23Q33 16 50 26M18 34Q33 28 46 36M20 44Q32 40 42 46", K, 6),
    "com.obsproject.Studio obs": disc("#d8d8d8", 30) + disc("#1c1b20", 26) + line("M32 32Q22 24 30 13M32 32Q44 28 49 38M32 32Q30 45 18 44", "#ffffff", 8),
    "krita org.kde.krita": tile("#3b9cff", 14) + line("M50 10L30 34", "#ffd23e", 9) + shape("M31 29Q18 30 17 41Q17 50 9 53Q33 58 37 36Z", "#ff5cc0"),
    "inkscape org.inkscape.Inkscape": shape("M32 3L61 33Q58 41 44 40L50 48Q42 56 32 61Q22 56 14 48L20 40Q6 41 3 33Z", "#d0d0d0") + shape("M32 7L47 23L39 21L34 28L28 20L18 23Z", K),
    "audacity org.audacityteam.Audacity": line("M9 42V32A23 23 0 0 1 55 32V42", "#90a8ff", 7) + rect(3, 34, 12, 22, "#90a8ff", 4) + rect(49, 34, 12, 22, "#90a8ff", 4) + line("M20 44L26 34L32 54L38 34L44 44", "#ff9a20", 5),
    "kdenlive org.kde.kdenlive": rect(3, 10, 58, 44, "#4c9be8", 5) + "".join(rect(8 + i * 11, y, 6, 6, K) for i in range(5) for y in (13, 45)) + shape("M25 22L43 32L25 42Z"),
    "handbrake fr.handbrake.ghb": shape("M32 24Q10 -4 8 22Q8 34 22 34Q4 44 20 56Q30 60 32 44Q34 60 44 56Q60 44 42 34Q56 34 56 22Q54 -4 32 24Z", "#ff7468") + rect(29, 22, 6, 36, "#8ae88a", 3),
    "mpv io.mpv.Mpv": disc("#8e4a9e") + disc("#e9d8ee", 21) + disc("#5a2268", 16) + shape("M27 22L43 32L27 42Z"),
    "shotcut org.shotcut.Shotcut": tile("#1fa3c4", 10) + line("M14 18L50 46M14 46L50 18", W, 6) + disc(W, 8, 14, 18) + disc(W, 8, 14, 46),
    "com.stremio.Stremio stremio": shape("M32 2L62 32L32 62L2 32Z", "#a27bff") + shape("M25 19L46 32L25 45Z", K),
    "plex tv.plex.PlexDesktop plexmediaplayer": tile("#282a2d", 12) + shape("M20 8H34L48 32L34 56H20L34 32Z", "#ebaf00"),
    "figma figma-linux io.github.Figma_Linux.figma_linux": shape("M32 2H22A10 10 0 0 0 22 22H32Z", "#f24e1e") + shape("M32 2H42A10 10 0 0 1 42 22H32Z", "#ff7262") + shape("M32 22H22A10 10 0 0 0 22 42H32Z", "#a259ff") + disc("#1abcfe", 10, 42, 32) + shape("M32 42H22A10 10 0 1 0 32 52Z", "#0acf83"),
    # --- coding
    "code visual-studio-code com.visualstudio.code vscode": shape("M46 3L61 10V54L46 61L20 37L9 46L3 43V21L9 18L20 27Z", "#2aa5f2") + shape("M46 20V44L30 32Z", K),
    "vscodium codium com.vscodium.codium": disc("#2f80ed") + line("M13 40Q22 50 28 34Q32 18 40 18M28 34Q38 50 51 28", W, 7),
    "sublime-text sublime_text com.sublimetext.three": tile("#4a4a4a", 12) + shape("M12 22L52 10V22L12 34ZM12 32L52 44V54L12 42Z", "#ff9800"),
    "dev.zed.Zed zed": tile("#1b4fd8", 12) + line("M17 18H47L17 46H47", W, 8),
    "nvim neovim io.neovim.nvim": shape("M6 14L18 3V61L6 50Z", "#2a8fd6") + shape("M58 14L46 3V61L58 50Z", "#5fb336") + shape("M18 3L46 45V61L18 19Z", "#8fd05a"),
    "intellij-idea jetbrains-idea jetbrains-idea-ce com.jetbrains.IntelliJ-IDEA-Community com.jetbrains.IntelliJ-IDEA-Ultimate idea":
        shape("M2 12L30 2L62 20L52 62H12Z", "#fe2f6d") + shape("M30 2L62 20L52 62L32 40Z", "#1f8cff") + rect(13, 13, 38, 38, "#000000") + line("M20 21H27M23.5 21V35M20 35H27M40 21V32Q39 37 33 35M20 45H32", W, 4),
    "pycharm jetbrains-pycharm jetbrains-pycharm-ce com.jetbrains.PyCharm-Community com.jetbrains.PyCharm-Professional":
        shape("M2 14L34 2L62 22L50 62H10Z", "#21d789") + shape("M34 2L62 22L50 62L34 40Z", "#fcf84a") + rect(13, 13, 38, 38, "#000000") + line("M20 36V21H25Q30 25 25 29H20M44 23Q34 18 34 28Q34 39 44 34M20 45H32", W, 4),
    "docker-desktop docker com.docker.desktop": shape("M2 32H50Q50 25 55 22Q57 27 56 30Q60 28 63 31Q60 37 54 37Q46 56 24 56Q3 56 2 32Z", "#2496ed") + "".join(rect(x, y, 7, 7, "#2496ed") for x, y in ((7, 22), (16, 22), (25, 22), (34, 22), (16, 13), (25, 13), (34, 13), (34, 4))),
    "postman com.getpostman.Postman": disc("#ff6c37") + line("M18 46L40 24", W, 8) + disc(W, 7, 44, 20),
    "github-desktop io.github.shiftey.Desktop": disc("#8957e5") + shape("M15 14L25 19H39L49 14Q51 22 50 27Q54 45 39 46V58H25V46Q10 45 14 27Q13 22 15 14Z"),
    "Alacritty alacritty org.alacritty.Alacritty": shape("M32 3L58 61H45L32 30L19 61H6Z", "#ffa040") + shape("M32 36L38 52L32 61L26 52Z", "#ff6a3a"),
    # --- notes, passwords and files
    "obsidian md.obsidian.Obsidian": shape("M34 2L52 14L56 38L42 61L20 56L8 38L18 16Z", "#a47dff") + line("M18 16L30 30L52 14M30 30L26 57", K, 4),
    "notion notion-app notion-app-enhanced": line("M5 5H59V59H5Z", W, 6) + line("M21 46V19L43 46V19", W, 8),
    "bitwarden com.bitwarden.desktop": tile("#175ddc", 12) + shape("M14 10H50V34Q48 46 32 55Q16 46 14 34Z") + shape("M32 17H43V33Q42 40 32 46Z", "#175ddc"),
    "keepassxc org.keepassxc.KeePassXC": disc("#5fa52f") + disc("#123", 22) + disc("#9be15d", 9, 32, 23) + rect(29, 28, 6, 22, "#9be15d") + rect(35, 38, 8, 5, "#9be15d"),
    "anki net.ankiweb.Anki": rect(4, 4, 56, 56, "#3d8bd8", 10) + shape("M32 10L38 25L54 26L42 37L46 53L32 44L18 53L22 37L10 26L26 25Z"),
    "com.nextcloud.desktopclient.nextcloud Nextcloud nextcloud": '<g fill="none" stroke="#1c9be6" stroke-width="7"><circle cx="32" cy="32" r="13"/><circle cx="11" cy="32" r="7.5"/><circle cx="53" cy="32" r="7.5"/></g>',
    "dropbox com.dropbox.Client": shape("M17 6L32 16L17 26L2 16ZM47 6L62 16L47 26L32 16ZM17 27L32 37L17 47L2 37ZM47 27L62 37L47 47L32 37ZM32 40L46 49L32 59L18 49Z", "#1a7bff"),
    "qbittorrent org.qbittorrent.qBittorrent": disc("#3b8fd9") + line("M27 22A10 10 0 1 0 27 42M27 20V54M38 10V42M38 22A10 10 0 1 1 38 42", W, 5),
    "transmission transmission-gtk com.transmissionbt.Transmission": rect(8, 38, 48, 22, "#c9c9c9", 5) + rect(27, 12, 10, 34, "#d8372c", 3) + rect(16, 4, 32, 12, "#ff5a4a", 5),
    "calibre calibre-gui com.calibre_ebook.calibre": rect(6, 6, 14, 52, "#b5651d", 2) + rect(22, 12, 12, 46, "#3f9e5b", 2) + rect(36, 4, 12, 54, "#3a78c9", 2) + shape("M50 14L58 12L63 57L54 58Z", "#d0453b"),
    # --- games
    "lutris net.lutris.Lutris": disc("#ff8a00") + disc(K, 21, 36, 28) + disc("#ffc04d", 9, 38, 26),
    "heroic com.heroicgameslauncher.hgl": shape("M32 2L58 14V36Q54 52 32 62Q10 52 6 36V14Z", "#2bc4d9") + line("M22 17V46M42 17V46M22 32H42", W, 7),
    "com.usebottles.bottles bottles": rect(25, 2, 14, 12, "#ff7a80", 3) + shape("M26 14H38V24Q49 28 49 38V56Q49 62 43 62H21Q15 62 15 56V38Q15 28 26 24Z", "#7ab0ff") + rect(20, 38, 24, 12, K),
    "minecraft-launcher minecraft com.mojang.Minecraft": rect(4, 4, 56, 56, "#c98a50") + rect(4, 4, 56, 20, "#74d84c") + "".join(rect(x, 24, 8, h, "#74d84c") for x, h in ((4, 8), (20, 6), (36, 10), (52, 5))),
    "retroarch org.libretro.RetroArch com.libretro.RetroArch": shape("M12 14H20V22H44V14H52V22H60V46H50V54H42V46H22V54H14V46H4V22H12Z", "#d8d8d8") + rect(18, 28, 8, 8, K) + rect(38, 28, 8, 8, K),
    "dolphin-emu org.DolphinEmu.dolphin-emu": shape("M3 40Q12 12 40 14L50 5L51 19Q62 28 61 38Q48 28 36 32Q30 44 18 45L21 58Q9 52 3 40Z", "#28b4f0"),
    "itch io.itch.itch": shape("M8 8H56L62 22Q58 32 52 28Q46 34 39 28Q32 34 25 28Q18 34 12 28Q6 32 2 22Z", "#fa5c5c") + shape("M8 32H56V58H40L32 48L24 58H8Z", "#fa5c5c"),
}


def build(taken):
    """taken: icon names already drawn from an installed app."""
    from .icons import TIERS, draw
    out, jobs, count = DIST / "icons/CLIdwaita", [], 0
    with tempfile.TemporaryDirectory() as tmp:
        for i, (names, body) in enumerate(APPS.items()):
            names = [n for n in names.split() if n not in taken]
            if names:
                src = Path(tmp) / f"{i}.svg"
                src.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="512" height="512">{body}</svg>')
                jobs.append((names, str(src)))
        with ProcessPoolExecutor(4) as pool:
            errors = list(pool.map(draw, [(names[0], src) for names, src in jobs], chunksize=4))
    for (names, _), why in zip(jobs, errors):
        if why:
            raise SystemExit(f"popular.py: {names[0]}: {why}")
        for tier, _, _, _ in TIERS:
            for n in names[1:]:
                shutil.copyfile(out / tier / "apps" / f"{names[0]}.svg", out / tier / "apps" / f"{n}.svg")
        count += len(names)
    print(f"popular: {len(jobs)} more apps under {count} names")
