#!/bin/bash
# Keeps CLIdwaita in step with the GNOME accent colour (Settings > Appearance).
# Runs as the user service clidwaita-accent. Each setting is only changed while
# it still points at CLIdwaita, so your own theme or wallpaper choice is kept.
#   follow-accent.sh          apply now, then watch for changes
#   follow-accent.sh --once   apply now and exit
ui=org.gnome.desktop.interface
bg=org.gnome.desktop.background
ut=org.gnome.shell.extensions.user-theme
data=${XDG_DATA_HOME:-$HOME/.local/share}
conf=${XDG_CONFIG_HOME:-$HOME/.config}
walls=$data/backgrounds/clidwaita

dir=()
for d in "$data" /usr/share; do
  s=$d/gnome-shell/extensions/user-theme@gnome-shell-extensions.gcampax.github.com/schemas
  [ -f "$s/gschemas.compiled" ] && { dir=(--schemadir "$s"); break; }
done

apply() {
  local a cur k
  a=$(gsettings get $ui accent-color | tr -d "'")
  [ -d "$HOME/.themes/CLIdwaita-$a" ] || return
  [[ $(gsettings get $ui gtk-theme) == "'CLIdwaita"* ]] && gsettings set $ui gtk-theme "CLIdwaita-$a"
  [[ $(gsettings get $ui icon-theme) == "'CLIdwaita"* ]] && gsettings set $ui icon-theme "CLIdwaita-$a"
  [[ $(gsettings get $ui cursor-theme) == "'CLIdwaita"* ]] && gsettings set $ui cursor-theme "CLIdwaita-$a"
  [[ $(gsettings "${dir[@]}" get $ut name 2>/dev/null) == "'CLIdwaita"* ]] && gsettings "${dir[@]}" set $ut name "CLIdwaita-$a"
  for k in picture-uri picture-uri-dark; do
    cur=$(gsettings get $bg $k)
    [[ $cur == *"/backgrounds/clidwaita/"* ]] && gsettings set $bg $k "file://$walls/$a.png"
  done
  [ -f "$conf/Kvantum/kvantum.kvconfig" ] && sed -i "s/^theme=CLIdwaita.*/theme=CLIdwaita-$a/" "$conf/Kvantum/kvantum.kvconfig"
  for k in "$conf"/qt[56]ct/qt[56]ct.conf; do
    [ -f "$k" ] && sed -i "s/^icon_theme=CLIdwaita.*/icon_theme=CLIdwaita-$a/" "$k"
  done
  terminal "$a"
}

# Ghostty: only while its config uses one of the CLI-<colour> themes
terminal() {
  local t=$1 file=$conf/ghostty/config new v
  [ "$t" = slate ] && t=gray
  grep -qE '^theme *= *CLI-' "$file" 2>/dev/null || return
  new=$(sed -E "s/^theme *= *CLI-.*/theme = CLI-$t/" "$file")
  [ "$new" = "$(cat "$file")" ] && return
  printf '%s\n' "$new" > "$file"
  # open windows reload on SIGUSR2 (Ghostty 1.2 and later; older ones would quit)
  v=$(command ghostty +version 2>/dev/null </dev/null | sed -nE '1s/^Ghostty ([0-9.]+).*/\1/p')
  [ -n "$v" ] && [ "$(printf '1.2\n%s\n' "$v" | sort -V | head -1)" = 1.2 ] && pkill -USR2 -u "$(id -u)" -x ghostty
}

apply
[ "$1" = --once ] && exit
gsettings monitor $ui accent-color | while read -r _; do apply; done
