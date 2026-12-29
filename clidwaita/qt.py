"""Kvantum theme (used by both qt5ct and qt6ct)."""
from .common import ACCENTS, DIST, mix, palette, text_path

SIDES = ["topleft", "top", "topright", "left", "", "right", "bottomleft", "bottom", "bottomright"]


class Sheet:
    """Lays the theme's SVG elements out on one page."""

    def __init__(self):
        self.x = self.y = 10
        self.out = []

    def slot(self, w, h):
        if self.x + w > 1180:
            self.x, self.y = 10, self.y + 44
        p = (self.x, self.y)
        self.x += w + 8
        return p

    def g(self, id_, x, y, w, h, body=""):
        self.out.append(f'<g id="{id_}"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#000" fill-opacity="0"/>{body}</g>')

    def box(self, id_, f, fill=None, line=None, lw=1, style="frame", centre=True):
        """Nine-patch: frame (closed box), brackets, underline or plain."""
        m = 10
        x0, y0 = self.slot(2 * f + m, 2 * f + m)
        xs, ws = [x0, x0 + f, x0 + f + m], [f, m, f]
        ys = [y0, y0 + f, y0 + f + m]
        r = lambda x, y, w, h, c: f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>'
        for i, side in enumerate(SIDES):
            c, w = xs[i % 3], ws[i % 3]
            t, h = ys[i // 3], ws[i // 3]
            if side == "" and not centre:
                continue
            b = r(c, t, w, h, fill) if fill else ""
            if line:
                top, bot, left, right = i < 3, i > 5, i % 3 == 0, i % 3 == 2
                corner = left or right
                if style == "underline":
                    b += r(c, t + h - lw, w, lw, line) if bot else ""
                else:
                    if style == "frame" or corner:
                        b += r(c, t, w, lw, line) if top else ""
                        b += r(c, t + h - lw, w, lw, line) if bot else ""
                    b += r(c, t, lw, h, line) if left else ""
                    b += r(c + w - lw, t, lw, h, line) if right else ""
            self.g(f"{id_}-{side}" if side else id_, c, t, w, h, b)

    def glyph(self, id_, text, colour, size=16, bg=None):
        x, y = self.slot(size, size)
        n = len(text)
        w = size / max(n, 1.6)
        b = f'<rect x="{x}" y="{y}" width="{size}" height="{size}" fill="{bg}"/>' if bg else ""
        d = text_path(text, x + (size - n * w) / 2, y + size / 2 - w, w, 2 * w)
        self.g(id_, x, y, size, size, b + f'<path fill="{colour}" d="{d}"/>')

    def rect(self, id_, colour, w=10, h=10):
        x, y = self.slot(w, h)
        self.g(id_, x, y, w, h, f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{colour}"/>' if colour else "")

    def svg(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" version="1.1" width="1200" height="{self.y + 60}">\n'
                + "\n".join(self.out) + "\n</svg>\n")


def sheet(P):
    s = Sheet()
    bg, sf, hi, ln, dim, fg, ac, wh = (P[k] for k in ("bg", "surface", "raised", "line", "dim", "fg", "accent", "white"))

    for el in ("button", "combo", "tbutton"):
        s.box(f"{el}-normal", 6, bg, fg, 2, "brackets")
        s.box(f"{el}-focused", 6, hi, ac, 2, "brackets")
        s.box(f"{el}-pressed", 6, ac)
        s.box(f"{el}-toggled", 6, ac)
        s.box(f"{el}-focus", 6, None, ac, 1, centre=False)
    s.glyph("button-default-indicator", "*", ac)
    s.box("flatbutton-normal", 6)
    for st, c in (("focused", hi), ("pressed", ac), ("toggled", ac)):
        s.box(f"flatbutton-{st}", 6, c)

    s.box("lineedit-normal", 6, bg, ln)
    s.box("lineedit-focused", 6, bg, ac)
    for st in ("normal", "focused", "pressed", "toggled"):
        s.box(f"spin-{st}", 6)
    s.box("common-normal", 2, None, ln)
    s.box("common-focused", 2, None, ac)
    s.box("focus", 2, None, ac, centre=False)
    s.box("tabframe-normal", 6, None, ln, centre=False)
    s.box("dock-normal", 2, bg, ln)
    s.box("group-normal", 12, sf, ln)
    s.box("menu-normal", 10, sf, ac)
    s.box("tooltip-normal", 8, bg, P["yellow"])
    # popups get no soft shadow in a terminal, but Kvantum expects the parts
    for kind, inner in (("menu", 10), ("tooltip", 8)):
        s.box(f"{kind}-shadow", inner, None, ac if kind == "menu" else P["yellow"], centre=False)
        for side in ("top", "bottom", "left", "right"):
            s.rect(f"{kind}-shadow-hint-{side}", None, 1, 1)

    for el, f in (("menuitem", 6), ("menubaritem", 8)):
        if el == "menuitem":
            s.box("menuitem-normal", f)
        for st in ("focused", "pressed", "toggled"):
            s.box(f"{el}-{st}", f, ac)
    x, y = s.slot(20, 9)
    s.g("menuitem-separator", x, y, 20, 9, f'<rect x="{x}" y="{y + 4}" width="20" height="1" fill="{ln}"/>')
    for st in ("normal", "focused"):
        s.rect(f"menuitem-tearoff-{st}", ln, 20, 2)

    s.box("itemview-normal", 3)
    s.box("itemview-focused", 3, hi)
    s.box("itemview-pressed", 3, ac)
    s.box("itemview-toggled", 3, ac)
    s.rect("expand-itemview-normal", None)
    for st, c in (("normal", bg), ("focused", hi), ("pressed", hi), ("toggled", hi)):
        s.box(f"header-{st}", 2, c, ln, 1, "underline")
    s.rect("header-separator", ln, 1, 10)

    s.box("tab-normal", 8, bg)
    s.box("tab-focused", 8, hi)
    s.box("tab-pressed", 8, ac)
    s.box("tab-toggled", 8, ac)
    s.box("tab-focus", 8, centre=False)
    s.rect("tab-tear", ln, 2, 10)

    s.box("toolbar-normal", 2, bg, ln, 1, "underline")
    s.box("toolbar-normal-inactive", 2, bg, ln, 1, "underline")
    x, y = s.slot(9, 16)
    s.g("toolbar-separator", x, y, 9, 16, f'<rect x="{x + 4}" y="{y}" width="1" height="16" fill="{ln}"/>')
    s.glyph("toolbar-handle", ":", ln)
    s.box("titlebar-normal", 2, bg, ln)
    s.box("titlebar-focused", 2, bg, ac)

    # progress and slider: ######....
    s.box("progress-normal", 3, bg, ln)
    for st, c in (("normal", ac), ("focused", ac), ("disabled", dim)):
        x, y = s.slot(8, 10)
        s.g(f"progress-pattern-{st}", x, y, 8, 10, f'<rect x="{x}" y="{y}" width="6" height="10" fill="{c}"/>')
        for side in SIDES:
            if side:
                s.rect(f"progress-pattern-{st}-{side}", c if side in ("top", "bottom") else None, 3, 3)
    s.box("slider-normal", 2, ln)
    s.box("slider-toggled", 2, ac)
    s.rect("slider-topglow-normal", None)
    s.rect("slider-bottomglow-normal", None)
    s.rect("slider-tick-normal", dim, 1, 6)
    for kind in ("slidercursor", "slidercursor-tickless"):
        for st, c in (("normal", ac), ("focused", wh), ("pressed", wh), ("disabled", dim)):
            x, y = s.slot(18, 18)
            s.g(f"{kind}-{st}", x, y, 18, 18, f'<rect x="{x + 5}" y="{y}" width="8" height="18" fill="{c}"/>')

    s.box("scrollbargroove-normal", 2)
    s.rect("scrollbargroove-topglow-normal", None)
    s.rect("scrollbargroove-bottomglow-normal", None)
    for el in ("scrollbarslider", "tslider"):
        for st, c in (("normal", ln), ("focused", ac), ("pressed", ac)):
            s.box(f"{el}-{st}", 3, c)
    for st in ("normal", "focused", "pressed"):
        s.rect(f"grip-{st}", None)

    # [ ] [x] [-]   ( ) (*)
    for pre in ("", "menu-"):
        for st, c, on in (("normal", fg, ac), ("focused", wh, wh), ("pressed", ac, ac)):
            if pre and st != "normal":
                c = on = bg          # on top of an inverse-video row
            s.glyph(f"{pre}checkbox-{st}", "[ ]", c, 24)
            s.glyph(f"{pre}checkbox-checked-{st}", "[x]", on, 24)
            s.glyph(f"{pre}checkbox-tristate-{st}", "[-]", on, 24)
            s.glyph(f"{pre}radio-{st}", "( )", c, 24)
            s.glyph(f"{pre}radio-checked-{st}", "(*)", on, 24)

    st_col = (("normal", fg), ("focused", ac), ("pressed", bg), ("toggled", bg), ("disabled", ln))
    for name, ch in (("arrow-down", "v"), ("arrow-up", "^"), ("arrow-left", "<"), ("arrow-right", ">"),
                     ("arrow-plus", "+"), ("arrow-minus", "-"), ("carrow", "v"),
                     ("spin-up", "^"), ("spin-down", "v"), ("spin-left", "<"), ("spin-right", ">"),
                     ("spin-plus", "+"), ("spin-minus", "-")):
        for st, c in st_col:
            s.glyph(f"{name}-{st}", ch, ac if name.startswith("spin") and c == bg else c)
    for name, ch in (("tree-plus", "+"), ("tree-minus", "-")):
        for st, c in (("normal", ac), ("focused", ac), ("pressed", ac), ("toggled", ac), ("disabled", ln)):
            s.glyph(f"{name}-{st}", ch, c)
    for d, ch in (("left", "<"), ("right", ">")):
        for st, c in (("normal", dim), ("focused", bg), ("disabled", ln)):
            s.glyph(f"menuitem-{d}-{st}", ch, c)
    for name, ch in (("close", "x"), ("maximize", "^"), ("minimize", "_"), ("restore", "v"), ("shade", "=")):
        for st, c in (("normal", fg), ("focused", P["red"] if name == "close" else ac), ("pressed", wh), ("disabled", ln)):
            s.glyph(f"mdi-{name}-{st}", ch, c)
    s.glyph("mdi-menu-normal", "=", fg)
    for st, c in (("normal", fg), ("focused", P["red"]), ("pressed", P["red"]), ("disabled", ln)):
        s.glyph(f"tab-close-{st}", "x", c)
    s.glyph("dock-close", "x", fg)
    s.glyph("dock-restore", "^", fg)
    for i in ("resize-grip-normal", "resize-grip-focused", "sizegrip-normal"):
        s.glyph(i, "/", ln)

    for st, c in (("normal", ln), ("focused", ac), ("pressed", ac)):
        s.rect(f"splitter-{st}", c)
        s.rect(f"splitter-grip-{st}", None)
    x, y = s.slot(34, 34)
    s.g("dial", x, y, 34, 34, f'<circle cx="{x + 17}" cy="{y + 17}" r="16" fill="{bg}" stroke="{ln}"/>')
    x, y = s.slot(34, 34)
    s.g("dial-focus", x, y, 34, 34, f'<circle cx="{x + 17}" cy="{y + 17}" r="16" fill="none" stroke="{ac}"/>')
    s.rect("dial-handle", ac, 8, 8)
    s.rect("dial-notches", None, 34, 34)
    return s.svg()


def config(P):
    bg, sf, hi, ln, dim, fg, ac = (P[k] for k in ("bg", "surface", "raised", "line", "dim", "fg", "accent"))
    text = lambda n=fg, f=fg, p=bg, t=bg: (f"text.normal.color={n}\ntext.focus.color={f}\n"
                                           f"text.press.color={p}\ntext.toggle.color={t}\n")

    def sec(name, el=None, f=None, inh="PanelButtonCommand", **kw):
        out = [f"[{name}]"] + ([f"inherits={inh}"] if inh else [])
        if el:
            out += [f"frame.element={el}", f"interior.element={el}"]
        if f is not None:
            out += [f"frame.{s}={f}" for s in ("top", "bottom", "left", "right")]
        colours = kw.pop("colours", "")
        out += [f"{k.replace('__', '.')}={v}" for k, v in kw.items()]
        return "\n".join(out) + "\n" + colours

    general = f"""[%General]
author=CLIdwaita
comment=Looks like a terminal
x11drag=menubar_and_primary_toolbar
alt_mnemonic=true
respect_DE=true
dark_titlebar=true
left_tabs=true
attach_active_tab=false
no_inactive_tab_expansion=true
toolbar_item_spacing=2
toolbar_interior_spacing=3
toolbar_separator_thickness=5
toolbutton_style=0
spread_progressbar=true
progressbar_thickness=14
spread_header=true
menubar_mouse_tracking=true
merge_menubar_with_toolbar=true
composite=true
menu_shadow_depth=0
tooltip_shadow_depth=0
spread_menuitems=true
menu_separator_height=9
submenu_overlap=0
scrollable_menu=true
shadowless_popup=true
translucent_windows=false
blurring=false
popup_blurring=false
animate_states=false
no_inactiveness=true
splitter_width=1
scroll_width=10
scroll_min_extent=40
scroll_arrows=false
scrollbar_in_view=false
transient_scrollbar=false
tree_branch_line=true
groupbox_top_label=true
slider_width=4
slider_handle_width=18
slider_handle_length=18
tickless_slider_handle_size=18
check_size=24
inline_spin_indicators=true
vertical_spin_indicators=false
spin_button_width=24
combo_as_lineedit=true
combo_menu=true
hide_combo_checkboxes=true
layout_spacing=6
layout_margin=9
small_icon_size=16
large_icon_size=32
button_icon_size=16
toolbar_icon_size=16
click_behavior=0
opaque=kaffeine,kmplayer,kdenlive,vlc,smplayer,kamoso,QtCreator,VirtualBox,VirtualBoxVM,dragon,digikam

[GeneralColors]
window.color={bg}
inactive.window.color={bg}
base.color={bg}
alt.base.color={sf}
button.color={sf}
light.color={ln}
mid.light.color={hi}
dark.color={mix(bg, '#000000', .4)}
mid.color={sf}
shadow.color=#000000
highlight.color={ac}
inactive.highlight.color={ac}
tooltip.base.color={bg}
text.color={fg}
window.text.color={fg}
button.text.color={fg}
disabled.text.color={dim}
tooltip.text.color={fg}
highlight.text.color={bg}
link.color={P['cyan']}
link.visited.color={P['magenta']}
progress.indicator.text.color={P['white']}

[Hacks]
respect_darkness=true
transparent_ktitle_label=true
transparent_menutitle=true
kcapacitybar_as_progressbar=true
no_selection_tint=true
normal_default_pushbutton=true
transparent_arrow_button=true
single_top_toolbar=true
disabled_icon_opacity=50
"""
    hover = text(fg, ac)
    inverse = text(fg, bg)
    parts = [
        general,
        sec("PanelButtonCommand", "button", 6, None, frame="true", interior="true", focusFrame="false",
            indicator__element="arrow", indicator__size=12, text__shadow="false", text__bold="false", text__margin="true",
            text__margin__top=3, text__margin__bottom=3, text__margin__left=8, text__margin__right=8,
            text__iconspacing=6, frame__expansion=0, colours=hover),
        sec("PanelButtonTool", "tbutton", text__margin__left=4, text__margin__right=4),
        sec("ToolbarButton", "flatbutton", None, None, indicator__element="arrow", colours=hover),
        sec("Dock", "dock", frame="false", interior="false", indicator__element="dock"),
        sec("DockTitle", frame="false", interior="false", text__bold="true", colours=text(ac, ac)),
        sec("IndicatorSpinBox", "spin", frame="false", interior="false", indicator__element="spin", indicator__size=12),
        sec("RadioButton", frame="false", interior__element="radio", colours=text(fg, ac, ac, ac)),
        sec("CheckBox", frame="false", interior__element="checkbox", colours=text(fg, ac, ac, ac)),
        sec("Focus", None, 2, frame="true", interior="false", frame__element="focus", frame__patternsize=0),
        sec("GenericFrame", "common", 1, frame="true", interior="false"),
        sec("LineEdit", "lineedit", 6, text__margin__top=2, text__margin__bottom=2, text__margin__left=4, text__margin__right=4),
        sec("ToolbarLineEdit", "lineedit", None, None),
        sec("DropDownButton", indicator__element="arrow-down", indicator__size=12),
        sec("IndicatorArrow", None, None, None, indicator__element="arrow", indicator__size=12),
        sec("ToolboxTab", colours=hover),
        sec("Tab", "tab", 8, indicator__element="tab", indicator__size=12, text__margin__top=0, text__margin__bottom=0,
            text__margin__left=6, text__margin__right=6, colours=text(P["dim"], ac)),
        sec("TabFrame", "tabframe", 6, frame="true", interior="false"),
        sec("TabBarFrame", None, None, "GenericFrame", frame="false", interior="false"),
        sec("TreeExpander", frame="false", interior="false", indicator__element="tree", indicator__size=14),
        sec("HeaderSection", "header", None, frame__top=0, frame__bottom=1, frame__left=0, frame__right=1,
            text__margin__top=4, text__margin__bottom=4, text__margin__left=6, text__margin__right=6,
            text__bold="true", colours=text(ac, P["white"], ac, ac)),
        sec("SizeGrip", None, None, None, indicator__element="resize-grip", indicator__size=13),
        sec("Toolbar", "toolbar", 1, indicator__element="toolbar", indicator__size=5, text__margin=0, colours=hover),
        sec("MenuBar", "toolbar", None, "Toolbar"),
        sec("MenuBarItem", "menubaritem", 8, text__margin__top=0, text__margin__bottom=0, text__margin__left=2,
            text__margin__right=2, colours=inverse),
        sec("Scrollbar", indicator__element="arrow", indicator__size=10),
        sec("ScrollbarSlider", "scrollbarslider", 3, indicator__element="grip", indicator__size=12),
        sec("ScrollbarTransientSlider", "tslider", 3, None, frame="true", interior="true"),
        sec("ScrollbarGroove", "scrollbargroove", frame="false", interior="false"),
        sec("Slider", "slider", 2),
        sec("SliderCursor", frame="false", interior="true", interior__element="slidercursor"),
        sec("Progressbar", "progress", 3, text__margin=0, text__bold="true", colours=text(P["white"], P["white"], P["white"], P["white"])),
        sec("ProgressbarContents", "progress-pattern", None, frame="false", interior="true", interior__x__patternsize=8),
        sec("ItemView", "itemview", None, frame__top=1, frame__bottom=1, frame__left=3, frame__right=3,
            text__margin__top=0, text__margin__bottom=0, text__margin__left=4, text__margin__right=4,
            min_height="+0.4font", colours=text(fg, ac)),
        sec("Splitter", None, None, None, frame="false", interior="true", interior__element="splitter",
            indicator__element="splitter-grip", indicator__size=0),
        sec("Menu", "menu", 4, colours=inverse),
        sec("MenuItem", "menuitem", 4, indicator__element="menuitem", indicator__size=12, text__margin__top=1,
            text__margin__bottom=1, text__margin__left=6, text__margin__right=6, colours=inverse),
        sec("TitleBar", "titlebar", None, frame="false", indicator__element="mdi", indicator__size=16, text__bold="true",
            colours=text(P["dim"], ac)),
        sec("ComboBox", "combo", indicator__element="carrow", indicator__size=12, colours=hover),
        sec("GroupBox", "group", 8, "GenericFrame", frame="true", interior="true", text__bold="true", text__margin=0,
            colours=text(ac, ac, ac, ac)),
        sec("ToolTip", "tooltip", 4, "GenericFrame", frame="true", interior="true", text__margin="true", text__margin__left=4,
            text__margin__right=4, text__margin__top=2, text__margin__bottom=2, colours=text(fg, fg)),
        sec("StatusBar", None, None, "GenericFrame", frame="false", interior="false"),
        sec("Window", None, None, None, interior="false", frame="false"),
        sec("Dialog", None, None, None, interior="false", frame="false"),
    ]
    return "\n".join(parts)


def build():
    for name in ACCENTS:
        P = palette(name)
        out = DIST / f"Kvantum/CLIdwaita-{name}"
        out.mkdir(parents=True, exist_ok=True)
        (out / f"CLIdwaita-{name}.svg").write_text(sheet(P))
        (out / f"CLIdwaita-{name}.kvconfig").write_text(config(P))
    print("qt: a Kvantum theme per accent")
