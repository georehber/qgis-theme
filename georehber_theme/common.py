import os

from qgis.core import Qgis, QgsApplication, QgsMessageLog, QgsSettings
from qgis.PyQt.QtCore import QLocale
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QMenu

from .core.english import STRINGS

MENU_NAME = "GeoRehberMenu"
LOG_TAG = "GeoRehber"
LANGUAGE_KEY = "georehber/language"

_DIR = os.path.dirname(__file__)
ICON_DIR = os.path.join(_DIR, "resources", "icons")


def ui_language():
    chosen = QgsSettings().value(LANGUAGE_KEY, "") or ""
    if chosen in ("tr", "en"):
        return chosen
    names = [str(QgsApplication.locale())] + list(QLocale.system().uiLanguages())
    return "tr" if any(n.lower().startswith("tr") for n in names) else "en"


def set_ui_language(language):
    QgsSettings().setValue(LANGUAGE_KEY, language)


def tr(text):
    return text if ui_language() == "tr" else STRINGS.get(text, text)


def icon(name="icon.svg"):
    return QIcon(os.path.join(ICON_DIR, name))


def log(message, level=Qgis.MessageLevel.Info):
    QgsMessageLog.logMessage(str(message), LOG_TAG, level)


def _menu(iface, create=True):
    bar = iface.mainWindow().menuBar()
    for m in bar.findChildren(QMenu, MENU_NAME):
        return m
    if not create:
        return None
    m = QMenu("GeoRehber", bar)
    m.setObjectName(MENU_NAME)
    help_menu = iface.helpMenu()
    if help_menu is not None:
        bar.insertMenu(help_menu.menuAction(), m)
    else:
        bar.addMenu(m)
    return m


def add_menu_action(iface, action):
    _menu(iface).addAction(action)


def remove_menu_action(iface, action):
    m = _menu(iface, create=False)
    if m is None:
        return
    m.removeAction(action)
    if not m.actions():
        iface.mainWindow().menuBar().removeAction(m.menuAction())
        m.setObjectName("")
        m.deleteLater()
