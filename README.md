<h1 align="center"><img src="preview/logo.svg" alt="CLIdwaita" width="760"></h1>

Makes GNOME look like a terminal: libadwaita, GTK 3, GNOME Shell, Qt 5/6 (through Kvantum), an icon
theme that redraws the icon of every installed app as coloured ASCII art (folders and file types too),
Ghostty themes, mouse cursors, and ASCII wallpapers.
Everything follows the accent colour you pick in Settings > Appearance.

![Files and Text Editor with CLIdwaita](preview/desktop.png)

## Install

Made and tested on Fedora 45 with GNOME 51. On Fedora:

```bash
sudo dnf install python3-numpy python3-pillow python3-cairo python3-gobject librsvg2-tools glib2-devel adw-gtk3-theme kvantum qt5ct qt6ct jetbrains-mono-fonts
```

You also need the [User Themes](https://extensions.gnome.org/extension/19/user-themes/) extension for the
Shell theme. Then, in this folder:

```bash
./build.py                 # draw everything into dist/, including icons for your own apps
./install.py               # install for your user and switch to it (no root)
./install.py --uninstall   # remove it and put your previous settings back
```

App icons are drawn on your computer from the apps you have. About 50 popular apps also have a simple
stand-in, so they fit in before you install them; an installed app's own artwork wins at the next build.

![Small icons](preview/small-icons.png)
![Mouse cursors](preview/cursors.png)
![One wallpaper per accent colour](preview/wallpapers.jpg)

## How it works

- **Accent colour:** libadwaita apps follow it by themselves. For the rest, the user service
  `clidwaita-accent` (`follow-accent.sh`) switches to the matching variant. It leaves a setting alone
  once you point it at something other than CLIdwaita. Running Qt apps need a restart.
- **Wallpapers:** all nine are listed in Settings > Appearance. Pick any of them and the service keeps
  it matched to the accent; pick another picture and it stays.
- **Ghostty:** `CLI-blue`, `CLI-teal`, `CLI-green`, `CLI-yellow`, `CLI-orange`, `CLI-red`, `CLI-pink`,
  `CLI-purple` and `CLI-gray` (GNOME's "slate"). While the config uses one of these, it follows the accent
  and open windows recolour. Text and greys are shades of the accent, the background matches GTK 4 windows, and red and green stay
  recognisable for errors and diffs. Set any other theme and it is left alone.
- **Small icons:** toolbar, menu and top bar icons are drawings of about 4 x 4 characters in
  `clidwaita/symbolic.txt`. Edit one, then run `./build.py icons && ./install.py`.
- **Cursors:** drawn in `clidwaita/cursors.py`, in every accent and in sizes 24 to 96. The loading cursor is a
  `| / - \` spinner.
- **Drives and USB sticks:** drawn in `clidwaita/devices.py`.
- **Colours and font:** edit `palette.toml`, then build and install again.
- **Popular apps:** the stand-ins are a few shapes each in `clidwaita/popular.py`; adding one takes a line or two.
- **New apps:** `./build.py icons && ./install.py` draws icons for anything installed since.
- **After a GNOME upgrade:** build again; the Shell theme is derived from the installed version.
- Plain-text versions of the icons are in `dist/ascii/`.

## Credits and licence

The code and drawings in this repository are under Apache-2.0, see `LICENSE`.

Some files that `build.py` generates on your computer are derived from other projects and keep their
licences: the GTK 3 theme from [adw-gtk3](https://github.com/lassekongo83/adw-gtk3) (LGPL-2.1) and the Shell
theme from GNOME Shell's stylesheet (GPL-2.0-or-later). Icon outlines come from JetBrains Mono (OFL-1.1).
App names and logos belong
to their owners; the stand-in icons are our own drawings and not official.
