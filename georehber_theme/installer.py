import os

from qgis.core import QgsApplication

from .core import palettes

KNOWN_FILES = ("style.qss", "variables.qss", "palette.txt", "qscintilla.ini")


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


def install(extra=()):
    registry = _registry()
    registered = set(registry.themes()) if registry is not None else set()
    for theme in palettes.THEMES + tuple(extra):
        folder = theme_folder(theme["name"])
        os.makedirs(folder, exist_ok=True)
        content = palettes.files(theme)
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
        try:
            os.rmdir(folder)
        except OSError:
            pass


def available(name):
    return name == "default" or name in QgsApplication.uiThemes()
