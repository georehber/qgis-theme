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
NAMES = tuple(t["name"] for t in THEMES) + (CUSTOM_LIGHT, CUSTOM_DARK)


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


def variables(t):
    values = {k: t[k] for k in TOKENS}
    values["disabled"] = mix(t["muted"], t["bg"], 0.35)
    return values


def files(t):
    v = variables(t)
    out = {
        "variables.qss": "".join(f"@{k}: {v[k]}\n" for k in sorted(v, key=len, reverse=True)),
        "style.qss": STYLE,
        "palette.txt": "".join(f"{role}:{color}\n" for role, color in palette_roles(t)),
    }
    if t["dark"]:
        lines = []
        for section, keys in EDITOR_KEYS:
            lines.append(f"[{section}]")
            for key, ref in keys:
                lines.append(f"{key}={ref if ref.startswith('#') else t[ref]}")
            lines.append("")
        out["qscintilla.ini"] = "\n".join(lines)
    return out
