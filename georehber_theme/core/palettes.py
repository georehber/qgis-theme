PREFIX = "GeoRehber "

TOKENS = ("bg", "panel", "alt", "ink", "muted", "line", "button", "accent", "highlight",
          "on_highlight", "link", "tip_bg", "tip_fg", "dock", "hover")

THEMES = (
    {
        "key": "acik", "name": "GeoRehber Açık", "label": "GeoRehber Açık", "dark": False,
        "bg": "#f3f6f9", "panel": "#ffffff", "alt": "#f5f8fb", "ink": "#1b2533",
        "muted": "#5c6878", "line": "#ccd6e1", "button": "#fbfcfd", "accent": "#004aad",
        "highlight": "#004aad", "on_highlight": "#ffffff", "link": "#004aad",
        "tip_bg": "#1b2533", "tip_fg": "#ffffff", "dock": "#e6edf4", "hover": "#e4edf8",
    },
    {
        "key": "koyu", "name": "GeoRehber Koyu", "label": "GeoRehber Koyu", "dark": True,
        "bg": "#151d27", "panel": "#0e141c", "alt": "#141c26", "ink": "#e4ebf3",
        "muted": "#93a1b3", "line": "#2c3a4a", "button": "#1f2a37", "accent": "#4895df",
        "highlight": "#1f5fae", "on_highlight": "#ffffff", "link": "#6db0f0",
        "tip_bg": "#e4ebf3", "tip_fg": "#0e141c", "dock": "#1b2531", "hover": "#22303f",
    },
    {
        "key": "normal", "name": "GeoRehber Normal", "label": "Normal", "dark": False,
        "bg": "#f2f2f7", "panel": "#ffffff", "alt": "#f7f7fa", "ink": "#1c1c1e",
        "muted": "#636366", "line": "#d1d1d6", "button": "#ffffff", "accent": "#007aff",
        "highlight": "#0062cc", "on_highlight": "#ffffff", "link": "#0062cc",
        "tip_bg": "#1c1c1e", "tip_fg": "#ffffff", "dock": "#e5e5ea", "hover": "#e5f0ff",
    },
    {
        "key": "gece", "name": "GeoRehber Gece", "label": "Koyu", "dark": True,
        "bg": "#1c1c1e", "panel": "#000000", "alt": "#111113", "ink": "#f2f2f7",
        "muted": "#9a9aa0", "line": "#38383a", "button": "#2c2c2e", "accent": "#0a84ff",
        "highlight": "#0060df", "on_highlight": "#ffffff", "link": "#409cff",
        "tip_bg": "#f2f2f7", "tip_fg": "#000000", "dock": "#242426", "hover": "#2c2c2e",
    },
    {
        "key": "kiraz", "name": "GeoRehber Kiraz Çiçeği", "label": "Kiraz Çiçeği", "dark": False,
        "bg": "#fff4f7", "panel": "#ffffff", "alt": "#fdedf2", "ink": "#3a2230",
        "muted": "#7a5866", "line": "#f5dbe4", "button": "#ffffff", "accent": "#e0507c",
        "highlight": "#b8325c", "on_highlight": "#ffffff", "link": "#b8325c",
        "tip_bg": "#3a2230", "tip_fg": "#ffffff", "dock": "#fbe6ee", "hover": "#fde3ec",
    },
    {
        "key": "bej", "name": "GeoRehber Bej", "label": "Bej", "dark": False,
        "bg": "#f4ede2", "panel": "#fffaf2", "alt": "#f9f2e7", "ink": "#3b3124",
        "muted": "#6e604c", "line": "#e7dac6", "button": "#fffaf2", "accent": "#9c7445",
        "highlight": "#7f5c33", "on_highlight": "#ffffff", "link": "#7f5c33",
        "tip_bg": "#3b3124", "tip_fg": "#fffaf2", "dock": "#ece2d2", "hover": "#efe3d0",
    },
    {
        "key": "siyah", "name": "GeoRehber Siyah Premium", "label": "Siyah Premium", "dark": True,
        "bg": "#0a0a0b", "panel": "#161618", "alt": "#1b1b1e", "ink": "#f2eee4",
        "muted": "#a39e92", "line": "#2a2a2e", "button": "#1e1e21", "accent": "#d4af37",
        "highlight": "#d4af37", "on_highlight": "#0a0a0b", "link": "#d4af37",
        "tip_bg": "#f2eee4", "tip_fg": "#0a0a0b", "dock": "#141416", "hover": "#232326",
    },
)

CUSTOM_LIGHT, CUSTOM_DARK = "GeoRehber Kendi Rengim Açık", "GeoRehber Kendi Rengim Koyu"
PLAIN = "GeoRehber QGIS Renkleri"
NAMES = tuple(t["name"] for t in THEMES) + (CUSTOM_LIGHT, CUSTOM_DARK, PLAIN)


def by_name(name):
    for t in THEMES:
        if t["name"] == name:
            return t
    return None


def is_ours(name):
    return name in NAMES


def _rgb(color):
    c = color.lstrip("#")
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def _hex(rgb):
    return "#" + "".join(f"{max(0, min(255, round(v))):02x}" for v in rgb)


def mix(a, b, t):
    ra, rb = _rgb(a), _rgb(b)
    return _hex(tuple(x + (y - x) * t for x, y in zip(ra, rb)))


def luminance(color):
    out = []
    for v in _rgb(color):
        s = v / 255
        out.append(s / 12.92 if s <= 0.04045 else ((s + 0.055) / 1.055) ** 2.4)
    return 0.2126 * out[0] + 0.7152 * out[1] + 0.0722 * out[2]


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def shades(t):
    if t["dark"]:
        return {
            "light": mix(t["button"], "#ffffff", 0.18),
            "midlight": mix(t["button"], "#ffffff", 0.09),
            "shade": mix(t["bg"], "#000000", 0.5),
            "mid": mix(t["button"], "#000000", 0.25),
            "shadow": "#000000",
        }
    return {
        "light": "#ffffff",
        "midlight": mix(t["bg"], "#ffffff", 0.5),
        "shade": mix(t["bg"], "#000000", 0.35),
        "mid": mix(t["bg"], "#000000", 0.18),
        "shadow": mix(t["bg"], "#000000", 0.6),
    }


def palette_roles(t):
    s = shades(t)
    return (
        (0, t["ink"]), (1, t["button"]), (2, s["light"]), (3, s["midlight"]), (4, s["shade"]),
        (5, s["mid"]), (6, t["ink"]), (7, t["on_highlight"]), (8, t["ink"]), (9, t["panel"]),
        (10, t["bg"]), (11, s["shadow"]), (12, t["highlight"]), (13, t["on_highlight"]),
        (14, t["link"]), (15, t["link"]), (16, t["alt"]), (18, t["tip_bg"]), (19, t["tip_fg"]),
        (20, t["muted"]),
    )


BLACK_CONTRAST = 3.2

STYLE = """QToolTip {
    color: @tip_fg;
    background-color: @tip_bg;
    border: 1px solid @line;
    padding: 4px;
}
QDockWidget::title {
    background-color: @dock;
    padding: 5px 6px;
    text-align: left;
}
QTabBar::tab:top, QTabBar::tab:bottom {
    background-color: @bg;
    color: @muted;
    padding: 5px 12px;
    border: 0px;
    border-top: 2px solid transparent;
    border-bottom: 2px solid transparent;
}
QTabBar::tab:top:selected {
    background-color: @panel;
    color: @ink;
    border-bottom: 2px solid @accent;
}
QTabBar::tab:bottom:selected {
    background-color: @panel;
    color: @ink;
    border-top: 2px solid @accent;
}
QTabBar::tab:top:hover:!selected, QTabBar::tab:bottom:hover:!selected {
    background-color: @hover;
    color: @ink;
}
QStatusBar {
    border-top: 1px solid @line;
}
QWidget:disabled {
    color: @disabled;
}
QgsFeaturePickerWidget QComboBox, QgsFeaturePickerWidget QLineEdit {
    color: @ink;
}
QListView#viewSymbols, QListView#listItems {
    background-color: @stage;
}
"""

SHAPES = """QPushButton {
    background-color: @soft;
    color: @ink;
    border: 1px solid @soft;
    border-radius: 8px;
    padding: 3px 12px;
    min-height: 20px;
}
QDialogButtonBox QPushButton {
    min-width: 64px;
}
QgsExpressionBuilderWidget QPushButton {
    padding: 2px 8px;
}
QPushButton:hover {
    background-color: @press;
    border-color: @press;
}
QPushButton:pressed, QPushButton:checked {
    background-color: @press;
    border-color: @accent;
}
QPushButton:default {
    border-color: @accent;
}
QDialogButtonBox QPushButton:default {
    background-color: @highlight;
    color: @on_highlight;
    border-color: @highlight;
}
QDialogButtonBox QPushButton:default:hover {
    border-color: @ink;
}
QPushButton:focus {
    border-color: @accent;
}
QPushButton:disabled, QDialogButtonBox QPushButton:default:disabled {
    background-color: @bg;
    color: @disabled;
    border-color: @line;
}
QPushButton:flat {
    background-color: transparent;
    border-color: transparent;
}
QToolButton {
    background-color: @soft;
    border: 1px solid @soft;
    border-radius: 7px;
    padding: 3px;
}
QToolButton:hover {
    background-color: @press;
    border-color: @press;
}
QToolButton:pressed, QToolButton:checked {
    background-color: @press;
    border-color: @accent;
}
QToolButton:disabled {
    background-color: @bg;
    border-color: @line;
}
QToolButton[autoRaise="true"] {
    background-color: transparent;
    border-color: transparent;
}
QToolButton[autoRaise="true"]:hover {
    background-color: @hover;
    border-color: @hover;
}
QToolButton[autoRaise="true"]:pressed, QToolButton[autoRaise="true"]:checked {
    background-color: @press;
    border-color: @press;
}
QToolButton[popupMode="1"] {
    padding-right: 14px;
}
QgsColorButton[popupMode="1"], QgsColorRampButton[popupMode="1"],
QgsSymbolButton[popupMode="1"], QgsFontButton[popupMode="1"] {
    padding: 2px 14px 2px 2px;
}
QToolButton::menu-button {
    border: 0px;
    width: 13px;
}
QToolButton::menu-arrow {
    image: url("@widgets/down.svg");
    width: 9px;
    height: 9px;
}
QToolButton::menu-arrow:disabled {
    image: url("@widgets/down_off.svg");
}
QToolButton[popupMode="2"]::menu-indicator, QToolButton[popupMode="0"]::menu-indicator {
    image: url("@widgets/down.svg");
    subcontrol-origin: border;
    subcontrol-position: bottom right;
    width: 7px;
    height: 7px;
}
QPushButton::menu-indicator {
    image: url("@widgets/down.svg");
    subcontrol-origin: border;
    subcontrol-position: center right;
    right: 2px;
    width: 7px;
    height: 7px;
}
QToolBar {
    background-color: @bg;
    border: 0px;
    spacing: 1px;
    padding: 2px;
}
QToolBar::separator:horizontal {
    background-color: @line;
    width: 1px;
    margin: 6px 4px;
}
QToolBar::separator:vertical {
    background-color: @line;
    height: 1px;
    margin: 4px 6px;
}
QLineEdit, QComboBox, QAbstractSpinBox {
    background-color: @panel;
    border: 1px solid @edge;
    border-radius: 8px;
    padding: 3px 7px;
    min-height: 20px;
    selection-background-color: @highlight;
    selection-color: @on_highlight;
}
QLineEdit:hover, QComboBox:hover, QAbstractSpinBox:hover {
    border-color: @muted;
}
QLineEdit:focus, QComboBox:focus, QAbstractSpinBox:focus {
    border-color: @accent;
}
QLineEdit:disabled, QComboBox:disabled, QAbstractSpinBox:disabled {
    background-color: @bg;
    border-color: @line;
    color: @disabled;
}
QComboBox QLineEdit, QAbstractSpinBox QLineEdit, QAbstractItemView QLineEdit {
    border: 0px;
    border-radius: 0px;
    padding: 0px;
    min-height: 0px;
}
QComboBox QLineEdit, QAbstractSpinBox QLineEdit {
    background-color: transparent;
}
QListWidget#mOptionsListWidget, QTreeView#mOptionsTreeView {
    background-color: transparent;
    border: 0px;
    outline: 0;
}
QListWidget#mOptionsListWidget::item {
    padding: 5px 4px;
    margin: 1px 2px;
    border-radius: 8px;
}
QListWidget#mOptionsListWidget::item:hover {
    background-color: @hover;
}
QListWidget#mOptionsListWidget::item:selected {
    background-color: @press;
    color: @ink;
}
QDateTimeEdit::drop-down {
    border: 0px;
    width: 18px;
}
QDateTimeEdit::down-arrow {
    image: url("@widgets/down.svg");
    width: 10px;
    height: 10px;
}
QComboBox::drop-down {
    border: 0px;
    width: 18px;
}
QComboBox::down-arrow {
    image: url("@widgets/down.svg");
    width: 10px;
    height: 10px;
}
QComboBox::down-arrow:disabled {
    image: url("@widgets/down_off.svg");
}
QAbstractSpinBox::up-button, QAbstractSpinBox::down-button {
    border: 0px;
    background-color: transparent;
    width: 16px;
}
QAbstractSpinBox::up-arrow {
    image: url("@widgets/up.svg");
    width: 9px;
    height: 9px;
}
QAbstractSpinBox::down-arrow {
    image: url("@widgets/down.svg");
    width: 9px;
    height: 9px;
}
QAbstractSpinBox::up-arrow:disabled, QAbstractSpinBox::up-arrow:off {
    image: url("@widgets/up_off.svg");
}
QAbstractSpinBox::down-arrow:disabled, QAbstractSpinBox::down-arrow:off {
    image: url("@widgets/down_off.svg");
}
QCheckBox::indicator, QGroupBox::indicator, QAbstractItemView::indicator, QRadioButton::indicator {
    width: 13px;
    height: 13px;
    border: 1px solid @muted;
    border-radius: 4px;
    background-color: @panel;
}
QRadioButton::indicator {
    border-radius: 7px;
}
QCheckBox::indicator:hover, QGroupBox::indicator:hover, QRadioButton::indicator:hover {
    border-color: @accent;
}
QCheckBox::indicator:checked, QGroupBox::indicator:checked, QAbstractItemView::indicator:checked {
    background-color: @highlight;
    border-color: @highlight;
    image: url("@widgets/check.svg");
}
QCheckBox::indicator:indeterminate, QAbstractItemView::indicator:indeterminate {
    background-color: @highlight;
    border-color: @highlight;
    image: url("@widgets/part.svg");
}
QTreeView#layersTree::indicator:indeterminate {
    background-color: transparent;
    border-color: transparent;
    image: none;
}
QRadioButton::indicator:checked {
    background-color: @highlight;
    border-color: @highlight;
    image: url("@widgets/dot.svg");
}
QCheckBox::indicator:disabled, QGroupBox::indicator:disabled, QRadioButton::indicator:disabled {
    background-color: @bg;
    border-color: @disabled;
}
QCheckBox::indicator:checked:disabled, QGroupBox::indicator:checked:disabled {
    background-color: @disabled;
    image: url("@widgets/check_off.svg");
}
QRadioButton::indicator:checked:disabled {
    background-color: @disabled;
    image: url("@widgets/dot_off.svg");
}
QMenu {
    background-color: @panel;
    border: 1px solid @line;
    padding: 5px;
}
QMenu::item {
    background-color: transparent;
    border: 1px solid transparent;
    border-radius: 6px;
    padding: 5px 26px 5px 8px;
}
QMenu::item:selected {
    background-color: @press;
    color: @ink;
}
QMenu::item:disabled {
    color: @disabled;
}
QMenu::separator {
    background-color: @line;
    height: 1px;
    margin: 4px 8px;
}
QMenuBar {
    background-color: @bg;
}
QMenuBar::item {
    background-color: transparent;
    border-radius: 6px;
    padding: 5px 9px;
}
QMenuBar::item:selected {
    background-color: @press;
    color: @ink;
}
QGroupBox {
    background-color: @card;
    border: 1px solid @line;
    border-radius: 10px;
    margin-top: 24px;
    padding: 6px;
}
QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 3px 4px;
}
QgsCollapsibleGroupBox, QgsCollapsibleGroupBoxBasic {
    margin-top: 20px;
}
QgsCollapsibleGroupBox::title, QgsCollapsibleGroupBoxBasic::title {
    padding: 0px;
}
QGroupBox QGroupBox {
    background-color: transparent;
}
QTabWidget::pane {
    background-color: @bg;
    border: 1px solid @line;
    border-radius: 10px;
}
QTabBar {
    qproperty-drawBase: 0;
}
QTabBar::tab:top, QTabBar::tab:bottom {
    background-color: transparent;
    border: 0px;
    border-radius: 8px;
    padding: 6px 14px;
    margin: 3px 2px;
}
QTabBar::tab:top:selected, QTabBar::tab:bottom:selected {
    background-color: @press;
    color: @ink;
    border: 0px;
}
QAbstractItemView {
    selection-background-color: @press;
    selection-color: @ink;
}
QTreeView, QListView, QTableView, QTextEdit, QPlainTextEdit {
    background-color: @panel;
    border: 1px solid @line;
    border-radius: 8px;
    padding: 2px;
}
QTreeView::item {
    padding: 3px 1px;
}
QTreeView::item:hover, QListView::item:hover {
    background-color: @hover;
    color: @ink;
}
QTreeView::item:selected, QListView::item:selected {
    background-color: @press;
    color: @ink;
}
QTextBrowser#wvDetails {
    border: 0px;
}
QgsMessageBar QTextEdit {
    background-color: transparent;
    border: 0px;
    padding: 0px;
}
QHeaderView {
    background-color: @panel;
}
QHeaderView::section {
    background-color: @dock;
    color: @ink;
    border: 0px;
    border-right: 1px solid @line;
    border-bottom: 1px solid @line;
    padding: 4px 6px;
}
QHeaderView::up-arrow {
    image: url("@widgets/up.svg");
    width: 9px;
    height: 9px;
}
QHeaderView::down-arrow {
    image: url("@widgets/down.svg");
    width: 9px;
    height: 9px;
}
QDockWidget::title {
    background-color: @bg;
    padding: 8px;
}
QMainWindow::separator {
    background-color: @bg;
    width: 5px;
    height: 5px;
}
QMainWindow::separator:hover {
    background-color: @press;
}
QSplitter::handle {
    background-color: transparent;
}
QStatusBar::item {
    border: 0px;
}
QScrollArea {
    border: 0px;
}
QProgressBar {
    background-color: @soft;
    color: @ink;
    border: 0px;
    border-radius: 6px;
    text-align: center;
    min-height: 14px;
}
QProgressBar::chunk {
    background-color: @accent;
    border-radius: 6px;
}
QSlider::groove:horizontal {
    background-color: @edge;
    border-radius: 2px;
    height: 4px;
}
QSlider::sub-page:horizontal {
    background-color: @accent;
    border-radius: 2px;
}
QSlider::handle:horizontal {
    background-color: @accent;
    border: 2px solid @panel;
    border-radius: 8px;
    width: 12px;
    margin: -6px 0px;
}
QSlider::handle:horizontal:disabled, QSlider::sub-page:horizontal:disabled {
    background-color: @disabled;
}
QScrollBar:vertical {
    background-color: transparent;
    width: 12px;
    margin: 0px;
}
QScrollBar:horizontal {
    background-color: transparent;
    height: 12px;
    margin: 0px;
}
QScrollBar::handle {
    background-color: @edge;
    border-radius: 4px;
    margin: 2px;
}
QScrollBar::handle:vertical {
    min-height: 28px;
}
QScrollBar::handle:horizontal {
    min-width: 28px;
}
QScrollBar::handle:hover {
    background-color: @muted;
}
QScrollBar::add-line, QScrollBar::sub-line {
    width: 0px;
    height: 0px;
}
QScrollBar::add-page, QScrollBar::sub-page {
    background-color: transparent;
}
"""

EDITOR_KEYS = (
    ("general", (
        ("cursorColor", "ink"), ("caretLineColor", "alt"), ("marginBackgroundColor", "bg"),
        ("marginForegroundColor", "muted"), ("selectionBackgroundColor", "highlight"),
        ("selectionForegroundColor", "on_highlight"), ("matchedBraceColor", "hover"),
        ("stderrFontColor", "#ff6b6b"), ("edgeColor", "line"), ("foldColor", "bg"),
    )),
    ("python", (
        ("paperBackgroundColor", "panel"), ("defaultFontColor", "ink"),
        ("classFontColor", "#b3e765"), ("keywordFontColor", "#6cbcf7"),
        ("decoratorFontColor", "#6cbcf7"), ("numberFontColor", "#f08a5d"),
        ("methodFontColor", "#f08a5d"), ("commentFontColor", "#9aa0a6"),
        ("commentBlockFontColor", "#9aa0a6"), ("singleQuoteFontColor", "#8bd17c"),
        ("doubleQuoteFontColor", "#8bd17c"), ("tripleSingleQuoteFontColor", "#8bd17c"),
        ("tripleDoubleQuoteFontColor", "#8bd17c"),
    )),
    ("sql", (
        ("paperBackgroundColor", "panel"), ("defaultFontColor", "ink"),
        ("commentFontColor", "#9aa0a6"), ("commentLineFontColor", "#9aa0a6"),
        ("numberFontColor", "#f08a5d"), ("keywordFontColor", "#6cbcf7"),
        ("singleQuoteFontColor", "#8bd17c"), ("doubleQuoteFontColor", "#d6c56a"),
        ("operatorFontColor", "#6cbcf7"), ("identifierFontColor", "#b3e765"),
        ("QuotedIdentifierFontColor", "#f08a5d"), ("QuotedOperatorFontColor", "#f08a5d"),
    )),
    ("html", (
        ("paperBackgroundColor", "panel"), ("defaultFontColor", "ink"),
        ("tagFontColor", "#6cbcf7"), ("unknownTagFontColor", "#ff6b6b"),
        ("numberFontColor", "#f08a5d"), ("singleQuoteFontColor", "#8bd17c"),
        ("doubleQuoteFontColor", "#d6c56a"), ("commentFontColor", "#9aa0a6"),
    )),
)


def _stage(t):
    color, step = t["panel"], 0.0
    while t["dark"] and contrast(color, "#000000") < BLACK_CONTRAST:
        step += 0.02
        color = mix(t["panel"], "#ffffff", step)
    return color


def variables(t):
    values = {k: t[k] for k in TOKENS}
    values["disabled"] = mix(t["muted"], t["bg"], 0.35)
    values["edge"] = mix(t["line"], t["muted"], 0.35)
    values["press"] = mix(t["hover"], t["highlight"], 0.18)
    values["soft"] = mix(t["bg"], t["accent"], 0.18 if t["dark"] else 0.09)
    values["card"] = mix(t["bg"], t["button"], 0.5) if t["dark"] else t["panel"]
    values["stage"] = _stage(t)
    return values


def files(t, shapes=True, widgets="icons/georehber"):
    v = variables(t)
    plain = t["name"] == PLAIN
    style = "" if plain and not shapes else STYLE
    out = {
        "variables.qss": "".join(f"@{k}: {v[k]}\n" for k in sorted(v, key=len, reverse=True)),
        "style.qss": style + SHAPES.replace("@widgets", widgets) if shapes else style,
    }
    if not plain:
        out["palette.txt"] = "".join(f"{role}:{color}\n" for role, color in palette_roles(t))
    if t["dark"] and (shapes or not plain):
        lines = []
        for section, keys in EDITOR_KEYS:
            lines.append(f"[{section}]")
            for key, ref in keys:
                lines.append(f"{key}={ref if ref.startswith('#') else t[ref]}")
            lines.append("")
        out["qscintilla.ini"] = "\n".join(lines)
    return out
