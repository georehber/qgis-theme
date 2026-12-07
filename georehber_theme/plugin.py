import traceback

from qgis.core import Qgis, QgsApplication, QgsSettings
from qgis.PyQt.QtCore import Qt, QTimer
from qgis.PyQt.QtGui import QColor, QPalette
from qgis.PyQt.QtWidgets import QAction, QActionGroup, QApplication, QDialog, QMenu

from . import common, installer, system
from .common import tr
from .core import custom, palettes
from .dialog import CustomDialog
from .preview import follow_icon, theme_icon

KEY_ACTIVE = "georehber/theme/active"
KEY_PREVIOUS = "georehber/theme/previous"
KEY_COLOR = "georehber/theme/color"
KEY_FOLLOW = "georehber/theme/follow"
KEY_LIGHT = "georehber/theme/light"
KEY_DARK = "georehber/theme/dark"
KEY_UI = "UI/UITheme"
OFF = ""
CHECK_MS = 30000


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
        self.timer = None
        self.scheme_signal = None
        self.custom_action = None
        self.follow_action = None
        self.language_action = None

    def initGui(self):
        if not palettes.is_ours(QgsApplication.themeName()):
            self.base_palette = QPalette(QApplication.palette())
        self.menu = QMenu(self.iface.mainWindow())
        self.menu.setObjectName("GeoRehberThemeMenu")
        self.menu.setIcon(common.icon())
        self.menu.menuAction().setObjectName("GeoRehberThemeAction")
        self.menu.aboutToShow.connect(self.refresh_checks)
        self._fill_menu()
        common.add_menu_action(self.iface, self.menu.menuAction())
        self.timer = QTimer(self.menu)
        self.timer.setInterval(CHECK_MS)
        self.timer.timeout.connect(self.sync)
        QApplication.instance().applicationStateChanged.connect(self._state_changed)
        self.scheme_signal = system.scheme_signal()
        if self.scheme_signal is not None:
            self.scheme_signal.connect(self._scheme_changed)
        self._restore()
        self._watch()
        self.sync()
        self.refresh_checks()

    def unload(self):
        if self.menu is not None:
            self.timer.stop()
            QApplication.instance().applicationStateChanged.disconnect(self._state_changed)
            if self.scheme_signal is not None:
                self.scheme_signal.disconnect(self._scheme_changed)
                self.scheme_signal = None
            self.menu.aboutToShow.disconnect(self.refresh_checks)
            common.remove_menu_action(self.iface, self.menu.menuAction())
            self.menu.deleteLater()
            self.menu = None
        self.group = None
        self.actions = {}

    def _fill_menu(self):
        self.menu.clear()
        self.actions = {}
        self.menu.setTitle(tr("Tema"))
        self.menu.menuAction().setToolTip(tr("GeoRehber arayüz temaları"))
        self.group = QActionGroup(self.menu)
        self.group.setExclusive(True)
        for theme in palettes.THEMES:
            self._add_choice(theme["label"], theme["name"], theme)
        if self.color():
            for theme in self.custom_themes():
                self._add_choice(theme["label"], theme["name"], theme)
        self.custom_action = self.menu.addAction(tr("Kendi rengini seç..."))
        self.custom_action.triggered.connect(lambda *_: self.pick_color())
        self.menu.addSeparator()
        self._add_choice("Kapalı", OFF)
        self.follow_action = self.menu.addAction(tr("Sistemin açık/koyu ayarını izle"))
        self.follow_action.setIcon(follow_icon())
        self.follow_action.setIconVisibleInMenu(True)
        self.follow_action.setCheckable(True)
        self.follow_action.setVisible(system.is_dark() is not None)
        self.follow_action.triggered.connect(lambda checked=False: self.set_follow(checked))
        self.menu.addSeparator()
        other = "en" if common.ui_language() == "tr" else "tr"
        self.language_action = self.menu.addAction("English" if other == "en" else "Türkçe")
        self.language_action.triggered.connect(lambda *_: self.change_language(other))

    def change_language(self, language):
        common.set_ui_language(language)
        QTimer.singleShot(0, self._refill)

    def _refill(self):
        if self.menu is not None:
            self._fill_menu()
            self.refresh_checks()

    def _add_choice(self, label, name, theme=None):
        action = QAction(tr(label), self.menu)
        if theme is not None:
            action.setIcon(theme_icon(theme))
            action.setIconVisibleInMenu(True)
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
        self.follow_action.setChecked(self.follows())

    @staticmethod
    def color():
        value = QColor(str(QgsSettings().value(KEY_COLOR, "") or ""))
        return value.name() if value.isValid() else ""

    def custom_themes(self):
        color = self.color() or custom.DEFAULT_COLOR
        return custom.build(color, False), custom.build(color, True)

    def _extras(self, name):
        needed = self.color() or name in (palettes.CUSTOM_LIGHT, palettes.CUSTOM_DARK)
        return self.custom_themes() if needed else ()

    def find(self, name):
        return palettes.by_name(name) or next((t for t in self.custom_themes() if t["name"] == name), None)

    @staticmethod
    def follows():
        return str(QgsSettings().value(KEY_FOLLOW, "false")).lower() == "true"

    def slot(self, dark):
        saved = QgsSettings().value(KEY_DARK if dark else KEY_LIGHT, "") or ""
        theme = self.find(saved) if palettes.is_ours(saved) else None
        if theme is not None and theme["dark"] == dark:
            return saved
        return "GeoRehber Koyu" if dark else "GeoRehber Açık"

    def _remember(self, theme):
        QgsSettings().setValue(KEY_DARK if theme["dark"] else KEY_LIGHT, theme["name"])

    def set_follow(self, on):
        settings = QgsSettings()
        if on:
            current = self.find(QgsApplication.themeName())
            if current is not None:
                self._remember(current)
            if current is not None and current["key"].startswith("ozel"):
                for theme in self.custom_themes():
                    self._remember(theme)
            settings.setValue(KEY_FOLLOW, "true")
            self._guard(lambda: self.apply(self.slot(bool(system.is_dark()))))
        else:
            settings.setValue(KEY_FOLLOW, "false")
        self._watch()
        self.refresh_checks()

    def _watch(self):
        if self.follows():
            self.timer.start()
        else:
            self.timer.stop()

    def _state_changed(self, state):
        if state == Qt.ApplicationState.ApplicationActive:
            self.sync()

    def _scheme_changed(self, *_):
        self.sync()

    def sync(self):
        if not self.follows():
            return
        dark, current = system.is_dark(), QgsApplication.themeName()
        if dark is None or not palettes.is_ours(current):
            return
        wanted = self.slot(dark)
        if wanted != current:
            self._guard(lambda: self.apply(wanted))

    def pick_color(self):
        current = self.find(QgsApplication.themeName())
        dark = current["dark"] if current is not None else bool(system.is_dark())
        dialog = CustomDialog(self.color() or custom.DEFAULT_COLOR, dark, self.follows(), self.iface.mainWindow())
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.use_color(dialog.color(), dialog.is_dark())
        dialog.deleteLater()

    def use_color(self, color, dark):
        QgsSettings().setValue(KEY_COLOR, color)
        light_theme, dark_theme = self.custom_themes()
        if self.follows():
            self._remember(light_theme)
            self._remember(dark_theme)
            dark = bool(system.is_dark())
        self._fill_menu()
        self._guard(lambda: self.apply((dark_theme if dark else light_theme)["name"]))

    def choose(self, name):
        theme = self.find(name)
        if theme is not None and self.follows() and system.is_dark() is not None:
            self._remember(theme)
            if theme["dark"] != system.is_dark():
                text = tr("{t}, sistem koyu ayara geçince kullanılacak.") if theme["dark"] else tr(
                    "{t}, sistem açık ayara geçince kullanılacak.")
                self.iface.messageBar().pushMessage(
                    tr("GeoRehber Tema"), text.format(t=tr(theme["label"])), Qgis.MessageLevel.Info, 8)
                self.refresh_checks()
                return
        self._guard(self.turn_off if name == OFF else lambda: self.apply(name))

    def _guard(self, work):
        try:
            work()
        except Exception as e:
            common.log(traceback.format_exc(), Qgis.MessageLevel.Critical)
            self.iface.messageBar().pushMessage(
                tr("GeoRehber Tema"), tr("Tema uygulanamadı: {e}").format(e=e), Qgis.MessageLevel.Critical, 8)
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
        installer.install(self._extras(name))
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
        settings.setValue(KEY_FOLLOW, "false")
        self._watch()
        common.log(tr("GeoRehber temaları kaldırıldı, {n} temasına dönüldü.").format(n=previous),
                   Qgis.MessageLevel.Info)

    def _restore(self):
        settings = QgsSettings()
        active = settings.value(KEY_ACTIVE, OFF) or OFF
        ui = settings.value(KEY_UI, "default") or "default"
        if active and active != ui:
            settings.remove(KEY_ACTIVE)
            settings.setValue(KEY_FOLLOW, "false")
        if not palettes.is_ours(ui):
            return
        try:
            installer.install(self._extras(ui))
            if QgsApplication.themeName() != ui:
                QgsApplication.setUITheme(ui)
                repolish()
            settings.setValue(KEY_ACTIVE, ui)
        except Exception:
            common.log(traceback.format_exc(), Qgis.MessageLevel.Critical)
