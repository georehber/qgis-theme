import sys

from qgis.PyQt.QtCore import QSettings, Qt
from qgis.PyQt.QtGui import QGuiApplication

REGISTRY = r"HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"


def _scheme_hints():
    hints = QGuiApplication.styleHints()
    return hints if hasattr(hints, "colorScheme") and hasattr(Qt, "ColorScheme") else None


def is_dark():
    if sys.platform == "win32":
        value = QSettings(REGISTRY, QSettings.Format.NativeFormat).value("AppsUseLightTheme")
        if value is not None:
            return int(value) == 0
    hints = _scheme_hints()
    if hints is None or hints.colorScheme() == Qt.ColorScheme.Unknown:
        return None
    return hints.colorScheme() == Qt.ColorScheme.Dark


def scheme_signal():
    hints = _scheme_hints()
    return getattr(hints, "colorSchemeChanged", None) if hints is not None else None
