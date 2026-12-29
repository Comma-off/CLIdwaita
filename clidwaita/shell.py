"""GNOME Shell theme: the installed stock stylesheet recoloured, plus TUI rules."""
import re
import subprocess

from .common import ACCENTS, DIST, fill, mix, palette, rgb

RES = "/usr/share/gnome-shell/gnome-shell-theme.gresource"
CSS = "/org/gnome/shell/theme/gnome-shell-dark.css"

EXTRA = """
/* ---- CLIdwaita ---- */
stage { font-family: "@{font}", monospace; color: @{fg}; }

/* top bar: a status line */
#panel { background-color: @{bg}; box-shadow: inset 0 -1px 0 0 @{accent}; font-weight: normal; }
#panel .panel-button, #panel .panel-button.clock-display { border: 0px; border-radius: 0; color: @{fg}; font-weight: normal; box-shadow: none; }
#panel .panel-button:hover, #panel .panel-button:focus { background-color: @{raised}; color: @{accent}; box-shadow: inset 0 -1px 0 0 @{accent}; }
#panel .panel-button:active, #panel .panel-button:checked,
#panel .panel-button:active:hover, #panel .panel-button:checked:hover { background-color: @{accent}; color: @{bg}; box-shadow: inset 0 -1px 0 0 @{accent}; }
#panel .panel-button.clock-display .clock { border: 0px; padding: 0 10px; }   /* fills the bar, like the other buttons */
#panel .panel-button.clock-display:hover .clock, #panel .panel-button.clock-display:focus .clock { background-color: @{raised}; color: @{accent}; box-shadow: inset 0 -1px 0 0 @{accent}; }
#panel .panel-button.clock-display:checked .clock, #panel .panel-button.clock-display:active .clock { background-color: @{accent}; color: @{bg}; box-shadow: inset 0 -1px 0 0 @{accent}; }
#panel .panel-button#panelActivities .workspace-dot { border-radius: 0; background-color: @{accent}; }
#panel .panel-button#panelActivities:checked .workspace-dot { background-color: @{bg}; }
#panel .panel-button.screen-recording-indicator, #panel .panel-button.screen-recording-indicator:hover, #panel .panel-button.screen-recording-indicator:focus, #panel .panel-button.screen-recording-indicator:active, #panel .panel-button.screen-recording-indicator:checked, #panel .panel-button.screen-recording-indicator:active:hover, #panel .panel-button.screen-recording-indicator:checked:hover,
#panel .panel-button.screen-sharing-indicator, #panel .panel-button.screen-sharing-indicator:hover, #panel .panel-button.screen-sharing-indicator:focus, #panel .panel-button.screen-sharing-indicator:active, #panel .panel-button.screen-sharing-indicator:checked, #panel .panel-button.screen-sharing-indicator:active:hover, #panel .panel-button.screen-sharing-indicator:checked:hover { border: 0px; background-color: @{red}; color: @{bg}; box-shadow: inset 0 -1px 0 0 @{accent}; }

/* frames */
.popup-menu-content, .candidate-popup-content, .quick-settings, .quick-toggle-menu, .datemenu-popover,
.modal-dialog, .osd-window, .switcher-list, .workspace-switcher, .resize-popup, .screenshot-ui-panel, .app-folder-dialog {
  background-color: @{bg}; border: 1px solid @{accent}; border-radius: 0; box-shadow: none; color: @{fg};
}
.notification-banner, .message, .calendar, .datemenu-today-button, .world-clocks-button, .weather-button, .events-button {
  background-color: @{surface}; border: 1px solid @{line}; border-radius: 0; box-shadow: none;
}
.notification-banner { border-color: @{accent}; background-color: @{bg}; }
.message:hover, .notification-banner:hover, .world-clocks-button:hover, .weather-button:hover, .events-button:hover { background-color: @{raised}; }
.dash-label, .window-caption, .screenshot-ui-tooltip { background-color: @{bg}; color: @{fg}; border: 1px solid @{yellow}; border-radius: 0; }

/* menus: inverse video selection */
.popup-menu-item { border-radius: 0; }
.popup-menu-item:hover, .popup-menu-item:focus, .popup-menu-item.selected { background-color: @{accent}; color: @{bg}; }
.popup-menu-item:active { background-color: @{white}; color: @{bg}; }
.popup-sub-menu { background-color: @{surface}; border-radius: 0; box-shadow: none; }
.popup-separator-menu-item .popup-separator-menu-item-separator { background-color: @{line}; }

/* [ buttons ] */
.modal-dialog .modal-dialog-button-box .modal-dialog-button, .notification-button, .button {
  background-color: transparent; border-image: url("brackets.svg") 6; border-radius: 0; box-shadow: none; color: @{fg}; font-weight: normal;
}
.modal-dialog .modal-dialog-button-box .modal-dialog-button:hover, .modal-dialog .modal-dialog-button-box .modal-dialog-button:focus,
.notification-button:hover, .notification-button:focus, .button:hover, .button:focus {
  background-color: @{raised}; color: @{accent}; border-image: url("brackets-accent.svg") 6; box-shadow: none;
}
.modal-dialog .modal-dialog-button-box .modal-dialog-button:default { background-color: @{accent}; color: @{bg}; border-image: none; font-weight: bold; }
.message-dialog-title, .run-dialog .run-dialog-description, .end-session-dialog-title { color: @{accent}; }

/* quick settings */
.quick-toggle, .quick-toggle.button, .quick-toggle:hover, .quick-toggle:focus, .quick-toggle.button:hover, .quick-toggle.button:focus,
.icon-button, .icon-button:hover, .icon-button:focus, .quick-toggle-menu-button { border-image: none; }
.quick-toggle, .quick-toggle-has-menu { background-color: @{surface}; border: 1px solid @{line}; border-radius: 0; color: @{fg}; box-shadow: none; }
.quick-toggle-has-menu .quick-toggle, .quick-toggle-has-menu .quick-toggle-menu-button { border: 0px; border-radius: 0; background-color: transparent; }
.quick-toggle:hover, .quick-toggle:focus, .quick-toggle-has-menu .quick-toggle:hover, .quick-toggle-has-menu .quick-toggle-menu-button:hover { background-color: @{raised}; color: @{accent}; }
.quick-toggle:checked, .quick-toggle-has-menu:checked { background-color: @{accent}; border-color: @{accent}; color: @{bg}; }
.quick-toggle-has-menu .quick-toggle:checked, .quick-toggle-has-menu:checked .quick-toggle-menu-button { background-color: @{accent}; color: @{bg}; }
.quick-toggle:checked:hover, .quick-toggle-has-menu .quick-toggle:checked:hover, .quick-toggle-has-menu:checked .quick-toggle-menu-button:hover { background-color: @{white}; color: @{bg}; }
.quick-settings .icon-button, .quick-settings-system-item .icon-button { background-color: @{surface}; border: 1px solid @{line}; border-radius: 0; color: @{fg}; box-shadow: none; }
.quick-settings .icon-button:hover { background-color: @{raised}; color: @{accent}; }

.toggle-switch { border-radius: 0; background-color: @{bg}; border: 1px solid @{line}; box-shadow: none; }
.toggle-switch .handle { border-radius: 0; background-color: @{dim}; box-shadow: none; }
.toggle-switch:checked { background-color: @{accent_dark}; border-color: @{accent}; }
.toggle-switch:checked .handle { background-color: @{accent}; }
.slider { color: @{accent}; -barlevel-active-background-color: @{accent}; -barlevel-background-color: @{line}; }
.check-box StBin { border-radius: 0; box-shadow: none; border: 1px solid @{fg}; background-color: @{bg}; }
.check-box:checked StBin { background-color: @{accent}; border-color: @{accent}; }

/* input */
StEntry, .search-entry, .run-dialog StEntry { background-color: @{bg}; border: 1px solid @{line}; border-radius: 0; box-shadow: none; color: @{fg}; caret-color: @{accent}; selection-background-color: @{accent}; selected-color: @{bg}; }
StEntry:focus, .search-entry:focus { border: 1px solid @{accent}; box-shadow: none; }
StEntry:hover { background-color: @{surface}; }
.search-entry .search-entry-icon { color: @{accent}; }

/* calendar */
.calendar .calendar-day { border-radius: 0; color: @{fg}; }
.calendar .calendar-day:hover, .calendar .calendar-day:focus { background-color: @{raised}; color: @{accent}; }
.calendar .calendar-day:selected, .calendar .calendar-today, .calendar .calendar-today:selected { background-color: @{accent}; color: @{bg}; }
.calendar .calendar-day-heading, .calendar .calendar-week-number { color: @{dim}; background: none; }
.calendar .calendar-month-label { color: @{accent}; }

/* overview */
#overviewGroup { background-color: @{bg}; }
.dash-background { background-color: @{bg}; border: 1px solid @{accent}; border-radius: 0; }
.app-folder, .overview-tile, .grid-search-result, .list-search-result, .search-provider-icon { border-radius: 0; color: @{fg}; }
.overview-tile:hover, .overview-tile:focus, .overview-tile:selected, .grid-search-result:hover, .grid-search-result:focus,
.list-search-result:hover, .list-search-result:focus, .app-folder:hover, .app-folder:focus { background-color: @{raised}; color: @{accent}; box-shadow: inset 0 0 0 1px @{accent}; }
#dash .dash-item-container .overview-tile:hover, #dash .dash-item-container .overview-tile:focus { background: none; box-shadow: none; }
#dash .dash-item-container .overview-tile:hover .overview-icon, #dash .dash-item-container .show-apps:hover .overview-icon { background-color: @{raised}; box-shadow: inset 0 0 0 1px @{accent}; }
#dash .dash-item-container .overview-tile .overview-icon, #dash .dash-item-container .show-apps .overview-icon { background-color: transparent; }
.app-folder { background-color: @{surface}; border: 1px solid @{line}; }
.show-apps, .show-apps .overview-icon, .show-apps .show-apps-icon { color: @{accent}; }
.app-grid-running-dot { background-color: @{accent}; border-radius: 0; width: 14px; height: 2px; }
.search-section-content { background-color: @{bg}; border: 1px solid @{line}; border-radius: 0; box-shadow: none; }
.workspace-background { border-radius: 0; box-shadow: 0 0 0 1px @{accent}; background-color: @{bg}; }
.workspace-thumbnail-indicator { border: 2px solid @{accent}; border-radius: 0; }
.page-indicator .page-indicator-icon { background-color: @{accent}; border-radius: 0; }
.window-close, .screenshot-ui-close-button { background-color: @{bg}; color: @{red}; border: 1px solid @{red}; border-radius: 0; box-shadow: none; }
.window-close:hover, .screenshot-ui-close-button:hover { background-color: @{red}; color: @{bg}; }
.switcher-list .item-box { border-radius: 0; }
.switcher-list .item-box:selected { background-color: @{raised}; box-shadow: inset 0 0 0 1px @{accent}; color: @{accent}; }
.tile-preview { background-color: @{accent_a}; border: 2px solid @{accent}; border-radius: 0; }

/* lock screen */
.unlock-dialog-clock .unlock-dialog-clock-time { color: @{accent}; font-weight: bold; }
.unlock-dialog-clock .unlock-dialog-clock-date { color: @{fg}; }

/* Dash to Dock */
#dashtodockContainer .dash-background, #dashtodockContainer.extended .dash-background { background-color: @{bg}; border: 1px solid @{accent}; border-radius: 0; box-shadow: none; }
"""


def recolour(css, P):
    """Map the stock greys onto the palette by brightness and square everything off."""
    ramp = [(0, P["bg"]), (38, P["bg"]), (50, P["surface"]), (62, P["raised"]), (90, P["line"]),
            (160, P["dim"]), (235, P["fg"]), (255, P["fg"])]

    def grey(l):
        for (a, ca), (b, cb) in zip(ramp, ramp[1:]):
            if l <= b:
                return mix(ca, cb, (l - a) / (b - a))
        return P["fg"]

    def tone(r, g, b):
        if max(r, g, b) - min(r, g, b) <= 12:
            return grey((r + g + b) / 3)
        if r > 170 and g < 80:
            return P["red"]
        return P["yellow"] if r > g > b else mix("#%02x%02x%02x" % (r, g, b), P["accent"], .5)

    css = re.sub(r"#([0-9a-fA-F]{6})\b", lambda m: tone(*rgb(m[1])), css)

    def rgba(m):
        r, g, b, a = m[1], m[2], m[3], m[4]
        c = rgb(tone(int(r), int(g), int(b)))
        return "rgba(%d, %d, %d, %s)" % (*c, a)
    css = re.sub(r"rgba\((\d+), (\d+), (\d+), ([\d.]+)\)", rgba, css)
    css = css.replace("-st-accent-fg-color", P["bg"]).replace("-st-accent-color", P["accent"])
    css = re.sub(r"border-radius:[^;}]+", "border-radius: 0", css)
    return css


def bracket_svg(colour):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24">'
            f'<path fill="{colour}" d="M0 0H6V2H2V22H6V24H0zM24 0H18V2H22V22H18V24H24z"/></svg>\n')


def build():
    stock = subprocess.run(["gresource", "extract", RES, CSS], capture_output=True, text=True, check=True).stdout
    for name in ACCENTS:
        P = palette(name)
        out = DIST / f"themes/CLIdwaita-{name}/gnome-shell"
        out.mkdir(parents=True, exist_ok=True)
        css = recolour(stock, P) + fill(EXTRA, P, accent_dark=mix(P["bg"], P["accent"], .25),
                                        accent_a="rgba(%d, %d, %d, 0.2)" % rgb(P["accent"]))
        (out / "gnome-shell.css").write_text(css)
        (out / "brackets.svg").write_text(bracket_svg(P["fg"]))
        (out / "brackets-accent.svg").write_text(bracket_svg(P["accent"]))
    print("shell: a theme per accent, from the installed GNOME Shell stylesheet")
