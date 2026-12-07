import math

from .palettes import CUSTOM_DARK, CUSTOM_LIGHT, PLAIN, contrast, luminance, mix

DEFAULT_COLOR = "#004aad"
TEXT, SHAPE = 4.6, 3.05
PLAIN_ICON = "#2f72b8"


def _linear(v):
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def _gamma(v):
    return v * 12.92 if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055


def to_oklch(color):
    r, g, b = (_linear(int(color[i:i + 2], 16) / 255) for i in (1, 3, 5))
    l_ = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m_ = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s_ = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    lightness = 0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_
    a = 1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_
    b = 0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_
    return lightness, math.hypot(a, b), math.atan2(b, a)


def _channels(lightness, chroma, hue):
    a, b = chroma * math.cos(hue), chroma * math.sin(hue)
    l3 = (lightness + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m3 = (lightness - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s3 = (lightness - 0.0894841775 * a - 1.2914855480 * b) ** 3
    return (4.0767416621 * l3 - 3.3077115913 * m3 + 0.2309699292 * s3,
            -1.2684380046 * l3 + 2.6097574011 * m3 - 0.3413193965 * s3,
            -0.0041960863 * l3 - 0.7034186147 * m3 + 1.7076147010 * s3)


def from_oklch(lightness, chroma, hue):
    lightness = min(max(lightness, 0.0), 1.0)
    low, high = 0.0, chroma
    if not all(-1e-4 <= v <= 1.0001 for v in _channels(lightness, chroma, hue)):
        for _ in range(20):
            middle = (low + high) / 2
            if all(-1e-4 <= v <= 1.0001 for v in _channels(lightness, middle, hue)):
                low = middle
            else:
                high = middle
        chroma = low
    return "#" + "".join(f"{round(255 * _gamma(min(max(v, 0.0), 1.0))):02x}"
                         for v in _channels(lightness, chroma, hue))


def readable(color, backgrounds, minimum, dark):
    if all(contrast(color, b) >= minimum for b in backgrounds):
        return color
    lightness, chroma, hue = to_oklch(color)
    step = 0.005 if dark else -0.005
    while 0 < lightness < 1:
        lightness += step
        found = from_oklch(lightness, chroma, hue)
        if all(contrast(found, b) >= minimum for b in backgrounds):
            return found
    return "#ffffff" if dark else "#000000"


def build(color, dark):
    color = color.lower()
    _, chroma, hue = to_oklch(color)
    strength = min(chroma / 0.12, 1.0)

    def tone(lightness, amount):
        return from_oklch(lightness, amount * strength, hue)

    if dark:
        t = {"bg": tone(0.225, 0.022), "panel": tone(0.180, 0.018), "alt": tone(0.212, 0.020),
             "ink": tone(0.935, 0.012), "muted": tone(0.720, 0.025), "line": tone(0.345, 0.030),
             "button": tone(0.285, 0.028), "dock": tone(0.262, 0.026), "hover": tone(0.310, 0.036)}
    else:
        t = {"bg": tone(0.968, 0.010), "panel": "#ffffff", "alt": tone(0.978, 0.007),
             "ink": tone(0.260, 0.030), "muted": tone(0.500, 0.030), "line": tone(0.870, 0.022),
             "button": tone(0.992, 0.003), "dock": tone(0.938, 0.018), "hover": tone(0.935, 0.030)}
    surfaces = (t["bg"], t["panel"], t["alt"])
    t["accent"] = readable(color, surfaces, SHAPE, dark)
    t["link"] = readable(color, surfaces, TEXT, dark)
    t["highlight"] = t["accent"] if dark else t["link"]
    t["on_highlight"] = "#ffffff" if contrast("#ffffff", t["highlight"]) >= 4.5 else "#000000"
    t["tip_bg"], t["tip_fg"] = t["ink"], t["panel"]
    t.update(key="ozel_koyu" if dark else "ozel_acik", name=CUSTOM_DARK if dark else CUSTOM_LIGHT,
             label="Kendi Rengim (koyu)" if dark else "Kendi Rengim (açık)", dark=dark)
    return t


def from_system(window, base, alternate, text, button, highlight):
    dark = luminance(window) < 0.2
    t = {"bg": window, "panel": base, "alt": alternate, "button": button, "line": mix(window, text, 0.17),
         "dock": mix(window, text, 0.05), "hover": mix(window, highlight, 0.14)}
    surfaces = (window, base, alternate)
    t["ink"] = readable(text, (*surfaces, button), TEXT, dark)
    t["muted"] = readable(mix(text, window, 0.35), surfaces, TEXT, dark)
    t["accent"] = readable(highlight, surfaces, SHAPE, dark)
    t["link"] = readable(highlight, surfaces, TEXT, dark)
    t["highlight"] = t["accent"] if dark else t["link"]
    t["on_highlight"] = "#ffffff" if contrast("#ffffff", t["highlight"]) >= 4.5 else "#000000"
    t["tip_bg"], t["tip_fg"] = t["ink"], t["panel"]
    t.update(key="qgis", name=PLAIN, label="QGIS renkleri", dark=dark, icon=PLAIN_ICON)
    return t
