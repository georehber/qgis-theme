import math

from .icon_data import BADGES, GLYPHS, ICONS, LETTERS
from .palettes import luminance, mix

PREFIXES = {"A.": "mAction", "I.": "mIcon", "G.": "algorithms/mAlgorithm", "P.": "propertyicons/",
            "C.": "console/icon", "W.": "mEditorWidget", "L.": "mLayoutItem", "N.": "mIndicator"}
NARROW = {"1": 5.4, "i": 3.6, ".": 3.6, ":": 3.6, "!": 3.6, ",": 4.2, "[": 4.8, "]": 4.8, "/": 5.6, "f": 5.8, "t": 5.8}
WIDGET_DIR = "georehber"
LOW, HIGH = 0.15, 0.28
DARK_NEUTRAL = (0.32, 0.4)


def _entries(text, sep):
    out = {}
    for line in text.strip().splitlines():
        name, value = line.split(sep, 1)
        out[name.strip()] = value.strip()
    return out


GLYPH = _entries(GLYPHS, ":")
BADGE = _entries(BADGES, ":")
LETTER = _entries(LETTERS, " ")


def _full_name(short):
    for prefix, full in PREFIXES.items():
        if short.startswith(prefix):
            return full + short[len(prefix):]
    return short


def _icons():
    out = {}
    for word in ICONS.split():
        name, value = word.split("=", 1)
        out[_full_name(name) + ".svg"] = value
    return out


ICON = _icons()


def readable(color, low=LOW, high=HIGH):
    for step in range(41):
        for target in ("#ffffff", "#000000"):
            value = mix(color, target, step / 40)
            if low <= luminance(value) <= high:
                return value
    return color


def colors(theme):
    neutral = mix(theme["muted"], theme["accent"], 0.12)
    return {"n": readable(neutral, *(DARK_NEUTRAL if theme["dark"] else (LOW, HIGH))),
            "a": readable(theme.get("icon", theme["accent"])),
            "g": readable("#2f9d5b"), "r": readable("#d9463d"), "y": readable("#d98200"),
            "p": readable("#8b5fc7"), "w": "#ffffff",
            "o": "param(outline) #888a85", "f": "param(fill) #eeeeee"}


def _num(value):
    return f"{value:.2f}".rstrip("0").rstrip(".")


def _ring(cx, cy, points):
    return "M" + "L".join(f"{_num(cx + x)} {_num(cy + y)}" for x, y in points) + "z"


def _macro(body):
    kind, rest = body[0], body[1:]
    if kind not in "oqks*" or not rest.startswith(" "):
        return body
    v = [float(x) for x in rest.split()]
    if kind == "o":
        x, y, r = v
        return f"M{_num(x - r)} {_num(y)}a{r} {r} 0 1 0 {_num(2 * r)} 0a{r} {r} 0 1 0 {_num(-2 * r)} 0z"
    if kind == "q":
        x, y, w, h, r = v
        return (f"M{_num(x + r)} {_num(y)}h{_num(w - 2 * r)}a{r} {r} 0 0 1 {r} {r}v{_num(h - 2 * r)}"
                f"a{r} {r} 0 0 1 {-r} {r}h{_num(2 * r - w)}a{r} {r} 0 0 1 {-r} {-r}v{_num(2 * r - h)}"
                f"a{r} {r} 0 0 1 {r} {-r}z")
    if kind == "k":
        x, y = v
        return f"M{_num(x - 1.3)} {_num(y - 1.3)}h2.6v2.6h-2.6z"
    cx, cy, big, small, n = v
    n = int(n)
    points = []
    for i in range(n):
        a = 2 * math.pi * i / n - math.pi / 2
        if kind == "s":
            spots = ((0, big), (math.pi / n, small))
        else:
            t = math.pi / n
            spots = ((-0.52 * t, big), (0.52 * t, big), (0.8 * t, small), (1.2 * t, small))
        points += [(math.cos(a + d) * r, math.sin(a + d) * r) for d, r in spots]
    return _ring(cx, cy, points)


def _shape(style, body, palette, width=None):
    stroke, fill = style[0], style[1]
    size = width or {"1": 1.2, "2": 2.2, "3": 2.8}.get(style[2:3], 1.6)
    out = f'<path d="{_macro(body)}"'
    if fill == "-":
        out += ' fill="none"'
    else:
        out += f' fill="{palette[fill.lower()]}"'
        if fill.islower():
            out += ' fill-opacity="0.2"'
    if stroke == "-":
        out += ' stroke="none"'
    else:
        out += (f' stroke="{palette[stroke]}" stroke-width="{_num(size)}"'
                ' stroke-linecap="round" stroke-linejoin="round"')
    if style.endswith("~"):
        out += ' stroke-dasharray="2.4 2.4"'
    return out + "/>"


def _text(style, body, palette):
    x, y, scale, text = body.split(" ", 3)
    x, y, scale = float(x), float(y), float(scale)
    size = {"1": 1.2, "2": 2.1}.get(style[2:3], 1.6)
    out = []
    for ch in text:
        out.append(f'<g transform="translate({_num(x)} {_num(y)}) scale({scale})">'
                   + _shape(style, LETTER[ch], palette, size / scale) + "</g>")
        x += NARROW.get(ch, 8.4) * scale
    return "".join(out)


def draw(text, palette):
    out = []
    for item in text.split("|"):
        item = item.strip()
        if item.startswith("@"):
            name, *place = item[1:].split()
            inner = draw(GLYPH[name], palette)
            if place:
                x, y, scale = place
                inner = f'<g transform="translate({x} {y}) scale({scale})">{inner}</g>'
            out.append(inner)
            continue
        style, body = item.split(" ", 1)
        out.append(_text(style, body[2:], palette) if body.startswith("t ") else _shape(style, body, palette))
    return "".join(out)


def svg(recipe, palette):
    glyph, *badges = recipe.split("+")
    body = draw(GLYPH[glyph], palette) + "".join(draw(BADGE[b], palette) for b in badges)
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24">{body}</svg>\n'


def files(theme):
    palette = colors(theme)
    made = {}
    out = {}
    for name, recipe in ICON.items():
        if recipe not in made:
            made[recipe] = svg(recipe, palette)
        out[name] = made[recipe]
    return out


def _part(body, color, width):
    return (f'<path d="{body}" fill="none" stroke="{color}" stroke-width="{width}"'
            ' stroke-linecap="round" stroke-linejoin="round"/>')


def widget_files(values):
    down, up = "M2.5 4.5L6 8l3.5-3.5", "M2.5 7.5L6 4l3.5 3.5"
    tick = "M2.8 6.2L5 8.5l4.2-4.7"
    parts = {
        "down": _part(down, values["muted"], 1.5), "down_off": _part(down, values["disabled"], 1.5),
        "up": _part(up, values["muted"], 1.5), "up_off": _part(up, values["disabled"], 1.5),
        "check": _part(tick, values["on_highlight"], 1.8), "check_off": _part(tick, values["bg"], 1.8),
        "part": _part("M3 6h6", values["on_highlight"], 1.8),
        "dot": f'<circle cx="6" cy="6" r="2.5" fill="{values["on_highlight"]}"/>',
        "dot_off": f'<circle cx="6" cy="6" r="2.5" fill="{values["bg"]}"/>',
    }
    return {f"{WIDGET_DIR}/{name}.svg": '<svg xmlns="http://www.w3.org/2000/svg" width="12" height="12" '
            f'viewBox="0 0 12 12">{body}</svg>\n' for name, body in parts.items()}
