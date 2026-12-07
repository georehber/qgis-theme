import traceback

from qgis.core import Qgis, QgsApplication, QgsSettings
from qgis.PyQt.QtCore import QTimer
from qgis.PyQt.QtGui import QPalette
from qgis.PyQt.QtWidgets import QAction, QActionGroup, QApplication, QMenu

from . import common, installer
from .common import tr
from .core import palettes

TITLE = "GeoRehber Tema"
KEY_ACTIVE = "georehber/theme/active"
KEY_PREVIOUS = "georehber/theme/previous"
KEY_UI = "UI/UITheme"
OFF = ""


def repolish():
    QTimer.singleShot(0, _repolish_now)


def _repolish_now():
    for w in QApplication.topLevelWidgets():
        sheet = w.styleSheet()
        if sheet:
            w.setStyleSheet("")
            w.setStyleSheet(sheet)


class ThemePlugin:
    def __init__(self, iface):
        self.iface = iface
        self.menu = None
        self.group = None
        self.actions = {}
        self.base_palette = None

    def initGui(self):
        if not palettes.is_ours(QgsApplication.themeName()):
            self.base_palette = QPalette(QApplication.palette())
        parent = self.iface.mainWindow()
        self.menu = QMenu(tr("Tema"), parent)
        self.menu.setObjectName("GeoRehberThemeMenu")
        self.menu.setIcon(common.icon())
        self.menu.menuAction().setObjectName("GeoRehberThemeAction")
        self.menu.menuAction().setToolTip(tr("GeoRehber arayüz temaları"))
        self.group = QActionGroup(self.menu)
        self.group.setExclusive(True)
        for theme in palettes.THEMES:
            self._add_choice(theme["label"], theme["name"])
        self.menu.addSeparator()
        self._add_choice(tr("Kapalı"), OFF)
        self.menu.aboutToShow.connect(self.refresh_checks)
        common.add_menu_action(self.iface, self.menu.menuAction())
        self._restore()
        self.refresh_checks()

    def unload(self):
        if self.menu is not None:
            self.menu.aboutToShow.disconnect(self.refresh_checks)
            common.remove_menu_action(self.iface, self.menu.menuAction())
            self.menu.deleteLater()
            self.menu = None
        self.group = None
        self.actions = {}

    def _add_choice(self, label, name):
        action = QAction(label, self.menu)
        action.setCheckable(True)
        action.setData(name)
        action.triggered.connect(lambda checked=False, n=name: self.choose(n))
        self.group.addAction(action)
        self.menu.addAction(action)
        self.actions[name] = action

    def refresh_checks(self):
        current = QgsApplication.themeName()
        key = current if palettes.is_ours(current) else OFF
        for name, action in self.actions.items():
            action.setChecked(name == key)

    def choose(self, name):
        try:
            if name == OFF:
                self.turn_off()
            else:
                self.apply(name)
        except Exception as e:
            common.log(traceback.format_exc(), Qgis.MessageLevel.Critical)
            self.iface.messageBar().pushMessage(
                TITLE, tr("Tema uygulanamadı: {e}").format(e=e), Qgis.MessageLevel.Critical, 8)
        self.refresh_checks()

    def apply(self, name):
        if not palettes.is_ours(name):
            return
        settings = QgsSettings()
        current = QgsApplication.themeName()
        if not palettes.is_ours(current):
            settings.setValue(KEY_PREVIOUS, current or "default")
            if current in ("", "default"):
                self.base_palette = QPalette(QApplication.palette())
        installer.install()
        QgsApplication.setUITheme(name)
        repolish()
        settings.setValue(KEY_UI, name)
        settings.setValue(KEY_ACTIVE, name)
        common.log(tr("Tema uygulandı: {n}").format(n=name), Qgis.MessageLevel.Success)

    def turn_off(self):
        settings = QgsSettings()
        previous = settings.value(KEY_PREVIOUS, "default") or "default"
        if palettes.is_ours(previous) or not installer.available(previous):
            previous = "default"
        if palettes.is_ours(QgsApplication.themeName()):
            QgsApplication.setUITheme("default")
            QApplication.setPalette(self.base_palette or QApplication.style().standardPalette())
            if previous != "default":
                QgsApplication.setUITheme(previous)
            repolish()
        if palettes.is_ours(settings.value(KEY_UI, "default")):
            settings.setValue(KEY_UI, previous)
        installer.uninstall()
        settings.remove(KEY_ACTIVE)
        settings.remove(KEY_PREVIOUS)
        common.log(tr("GeoRehber temaları kaldırıldı, {n} temasına dönüldü.").format(n=previous),
                   Qgis.MessageLevel.Info)

    def _restore(self):
        settings = QgsSettings()
        active = settings.value(KEY_ACTIVE, OFF) or OFF
        ui = settings.value(KEY_UI, "default") or "default"
        if active and active != ui:
            settings.remove(KEY_ACTIVE)
            active = OFF
        if not palettes.is_ours(ui):
            return
        try:
            installer.install()
            if QgsApplication.themeName() != ui:
                QgsApplication.setUITheme(ui)
                repolish()
            settings.setValue(KEY_ACTIVE, ui)
        except Exception:
            common.log(traceback.format_exc(), Qgis.MessageLevel.Critical)
