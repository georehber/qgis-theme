import hashlib
import os

from qgis.core import QgsApplication

from .core import icons, palettes

KNOWN_FILES = ("style.qss", "variables.qss", "palette.txt", "qscintilla.ini")
ICON_DIR = "icons"
STAMP = "georehber.txt"


def _registry():
    getter = getattr(QgsApplication, "applicationThemeRegistry", None)
    return getter() if getter is not None else None


def themes_root():
    return QgsApplication.userThemesFolder()


def theme_folder(name):
    return os.path.join(themes_root(), name)


def _write(path, text):
    try:
        with open(path, encoding="utf-8") as f:
            if f.read() == text:
                return
    except OSError:
        pass
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def _remove(path):
    try:
        os.remove(path)
    except OSError:
        pass


def _icon_folders(folder):
    base = os.path.join(folder, ICON_DIR)
    names = {name.rpartition("/")[0] for name in icons.ICON} | {icons.WIDGET_DIR}
    return [os.path.join(base, *n.split("/")) for n in sorted(names, reverse=True) if n] + [base]


def clear_icons(folder):
    base = os.path.join(folder, ICON_DIR)
    if not os.path.isdir(base):
        return
    widgets = icons.widget_files(palettes.variables(palettes.THEMES[0]))
    for name in (*icons.ICON, *widgets, STAMP):
        _remove(os.path.join(base, *name.split("/")))
    for sub in _icon_folders(folder):
        try:
            os.rmdir(sub)
        except OSError:
            pass


def _widget_path(folder):
    return os.path.normpath(os.path.join(folder, ICON_DIR, icons.WIDGET_DIR)).replace("\\", "/")


def write_icons(theme, full):
    folder = theme_folder(theme["name"])
    content = icons.widget_files(palettes.variables(theme))
    if full:
        content.update(icons.files(theme))
    joined = "".join(name + text for name, text in content.items())
    stamp = hashlib.sha256(joined.encode("utf-8")).hexdigest()
    base = os.path.join(folder, ICON_DIR)
    try:
        with open(os.path.join(base, STAMP), encoding="utf-8") as f:
            if f.read() == stamp:
                return
    except OSError:
        pass
    clear_icons(folder)
    for sub in _icon_folders(folder) if full else _icon_folders(folder)[-1:]:
        os.makedirs(sub, exist_ok=True)
    os.makedirs(os.path.join(base, icons.WIDGET_DIR), exist_ok=True)
    for name, text in content.items():
        with open(os.path.join(base, *name.split("/")), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    _write(os.path.join(base, STAMP), stamp)


def install(extra=(), active="", shapes=True, new_icons=True):
    registry = _registry()
    registered = set(registry.themes()) if registry is not None else set()
    for theme in palettes.THEMES + tuple(extra):
        folder = theme_folder(theme["name"])
        os.makedirs(folder, exist_ok=True)
        content = palettes.files(theme, shapes, _widget_path(folder))
        if theme["name"] == active:
            write_icons(theme, new_icons)
        elif not os.path.isdir(os.path.join(folder, ICON_DIR)):
            write_icons(theme, False)
        for name, text in content.items():
            _write(os.path.join(folder, name), text)
        for name in KNOWN_FILES:
            if name not in content and os.path.exists(os.path.join(folder, name)):
                os.remove(os.path.join(folder, name))
        if registry is not None and theme["name"] not in registered:
            registry.addTheme(theme["name"], folder)


def uninstall():
    registry = _registry()
    if registry is not None:
        registered = set(registry.themes())
        for name in palettes.NAMES:
            if name in registered:
                registry.removeTheme(name)
    for name in palettes.NAMES:
        folder = theme_folder(name)
        if not os.path.isdir(folder):
            continue
        for f in KNOWN_FILES:
            path = os.path.join(folder, f)
            if os.path.exists(path):
                os.remove(path)
        clear_icons(folder)
        try:
            os.rmdir(folder)
        except OSError:
            pass


def available(name):
    return name == "default" or name in QgsApplication.uiThemes()
