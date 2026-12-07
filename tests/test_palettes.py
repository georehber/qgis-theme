import ast
import os
import random
import re
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from georehber_theme.core import custom
from georehber_theme.core import palettes as p
from georehber_theme.core.english import STRINGS

TEXT_PAIRS = (
    ("ink", "bg"), ("ink", "panel"), ("ink", "alt"), ("ink", "button"), ("ink", "dock"),
    ("ink", "hover"), ("muted", "bg"), ("muted", "panel"), ("on_highlight", "highlight"),
    ("link", "panel"), ("link", "bg"), ("tip_fg", "tip_bg"),
)
UI_PAIRS = (("accent", "bg"), ("accent", "panel"))


@pytest.mark.parametrize("theme", p.THEMES, ids=lambda t: t["key"])
def test_text_contrast(theme):
    for fg, bg in TEXT_PAIRS:
        ratio = p.contrast(theme[fg], theme[bg])
        assert ratio >= 4.5, f"{theme['key']} {fg}/{bg} {ratio:.2f}"


@pytest.mark.parametrize("theme", p.THEMES, ids=lambda t: t["key"])
def test_ui_contrast(theme):
    for fg, bg in UI_PAIRS:
        ratio = p.contrast(theme[fg], theme[bg])
        assert ratio >= 3, f"{theme['key']} {fg}/{bg} {ratio:.2f}"


@pytest.mark.parametrize("theme", p.THEMES, ids=lambda t: t["key"])
def test_tokens_are_colors(theme):
    for k in p.TOKENS:
        assert re.fullmatch(r"#[0-9a-f]{6}", theme[k]), (theme["key"], k)


@pytest.mark.parametrize("theme", p.THEMES, ids=lambda t: t["key"])
def test_dark_flag_matches_background(theme):
    assert (p.luminance(theme["bg"]) < 0.2) == theme["dark"]


@pytest.mark.parametrize("theme", p.THEMES, ids=lambda t: t["key"])
def test_style_variables_defined(theme):
    out = p.files(theme)
    defined = set(re.findall(r"^@(\w+):", out["variables.qss"], re.M))
    used = set(re.findall(r"@(\w+)", out["style.qss"]))
    assert used <= defined


@pytest.mark.parametrize("theme", p.THEMES, ids=lambda t: t["key"])
def test_palette_file(theme):
    out = p.files(theme)
    rows = [line.split(":") for line in out["palette.txt"].splitlines()]
    roles = [int(r) for r, _ in rows]
    assert len(roles) == len(set(roles))
    assert {0, 6, 9, 10, 12, 13}.issubset(roles)
    assert all(re.fullmatch(r"#[0-9a-f]{6}", c) for _, c in rows)


def test_variable_names_do_not_overlap():
    names = ["@" + k for k in p.variables(p.THEMES[0])]
    for a in names:
        for b in names:
            if a != b:
                assert b not in a or not a.startswith(b), (a, b)


def test_editor_colors_only_for_dark_themes():
    for t in p.THEMES:
        out = p.files(t)
        assert ("qscintilla.ini" in out) == t["dark"]
        if t["dark"]:
            assert f"paperBackgroundColor={t['panel']}" in out["qscintilla.ini"]


def test_names_unique_and_prefixed():
    assert len(set(p.NAMES)) == len(p.NAMES) == 9
    assert all(n.startswith(p.PREFIX) for n in p.NAMES)
    assert len({t["key"] for t in p.THEMES}) == 7
    assert p.is_ours("GeoRehber Bej") and not p.is_ours("Night Mapping")
    assert p.by_name("GeoRehber Koyu")["dark"]


def test_mix_and_contrast():
    assert p.mix("#000000", "#ffffff", 0.5) == "#808080"
    assert round(p.contrast("#000000", "#ffffff"), 1) == 21.0
    assert p.contrast("#123456", "#123456") == 1


COLORS = ["#000000", "#ffffff", "#808080", "#ffff00", "#0000ff", "#00ff00", "#ff0000", "#004aad"] + [
    f"#{n:06x}" for n in random.Random(7).sample(range(1 << 24), 400)]


@pytest.mark.parametrize("dark", [False, True])
def test_any_color_gives_a_readable_theme(dark):
    for color in COLORS:
        theme = custom.build(color, dark)
        test_tokens_are_colors(theme)
        test_text_contrast(theme)
        test_ui_contrast(theme)
        test_dark_flag_matches_background(theme)
        test_style_variables_defined(theme)
        test_palette_file(theme)
        assert p.contrast(theme["muted"], theme["dock"]) >= 4.5
        assert theme["name"] in p.NAMES and p.is_ours(theme["name"])


def test_readable_color_is_kept():
    assert custom.build("#004AAD", False)["accent"] == "#004aad"
    assert custom.build("#ffd400", True)["accent"] == "#ffd400"
    assert custom.build("#ffd400", False)["accent"] != "#ffd400"


def test_oklch_round_trip():
    for color in COLORS:
        assert custom.from_oklch(*custom.to_oklch(color)) == color


def test_every_text_has_english():
    used = {t["label"] for t in p.THEMES} | {custom.build("#004aad", d)["label"] for d in (True, False)}
    folder = os.path.join(ROOT, "georehber_theme")
    for name in os.listdir(folder):
        if name.endswith(".py"):
            with open(os.path.join(folder, name), encoding="utf-8") as f:
                tree = ast.parse(f.read())
            for node in ast.walk(tree):
                if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "tr" and isinstance(
                        node.args[0], ast.Constant):
                    used.add(node.args[0].value)
    assert used | {"Kapalı"} == set(STRINGS)
