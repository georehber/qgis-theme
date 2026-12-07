import os
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from qgis.core import Qgis, QgsApplication, QgsSettings
from qgis.PyQt.QtGui import QPalette
from qgis.PyQt.QtWidgets import QApplication, QMainWindow, QMenu, QToolBar

app = QgsApplication([], True)
app.initQgis()

from georehber_theme import classFactory, common, installer
from georehber_theme.core import palettes
from georehber_theme.plugin import KEY_ACTIVE, KEY_PREVIOUS, KEY_UI, ThemePlugin

failures = []


def check(cond, label):
    print(("OK   " if cond else "FAIL ") + label)
    if not cond:
        failures.append(label)


def finish():
    print("\nRESULT:", "FAIL " + str(failures) if failures else "ALL OK")
    for w in QApplication.topLevelWidgets():
        w.close()
        w.deleteLater()
    app.processEvents()
    sys.stdout.flush()
    sys.stderr.flush()
    app.exitQgis()
    os._exit(1 if failures else 0)


print("QGIS", Qgis.QGIS_VERSION)
real = [os.path.normcase(os.path.join(os.environ.get("APPDATA", "/nonexistent"), "QGIS", v))
        for v in ("QGIS3", "QGIS4")]
settings_file = os.path.normcase(QgsSettings().fileName())
themes_dir = os.path.normcase(installer.themes_root())
print("settings:", settings_file)
print("themes:", themes_dir)
if any(settings_file.startswith(r) or themes_dir.startswith(r) for r in real):
    check(False, "test profile is separate from the real QGIS profile")
    finish()

installer.uninstall()
settings = QgsSettings()
saved_ui = settings.value(KEY_UI, None)
for key in (KEY_ACTIVE, KEY_PREVIOUS):
    settings.remove(key)
settings.setValue(KEY_UI, "default")
QgsApplication.setUITheme("default")
pal0 = QApplication.instance().palette()
base0 = pal0.color(QPalette.ColorRole.Base).name()
window0 = pal0.color(QPalette.ColorRole.Window).name()
sheet0 = QApplication.instance().styleSheet()


class Bar:
    def pushMessage(self, *a):
        print("   messageBar:", a[1])


class FakeIface:
    def __init__(self):
        self.win = QMainWindow()
        self.help = self.win.menuBar().addMenu("Help")

    def mainWindow(self):
        return self.win

    def helpMenu(self):
        return self.help

    def addToolBar(self, name):
        return self.win.addToolBar(name)

    def messageBar(self):
        return Bar()


def color(role):
    return QApplication.instance().palette().color(role).name()


def checked(p):
    return [n for n, a in p.actions.items() if a.isChecked()]


iface = FakeIface()
iface.win.setStyleSheet("QGroupBox { font-weight: 600; }")
p = classFactory(iface)
check(isinstance(p, ThemePlugin), "classFactory")
p.initGui()
menus = iface.win.menuBar().findChildren(QMenu, common.MENU_NAME)
check(len(menus) == 1, "GeoRehber menu created")
sub = [a.menu() for a in menus[0].actions() if a.menu() is not None]
check(len(sub) == 1 and sub[0].title() == "Tema", "Tema submenu")
check(len(p.actions) == 8, "seven themes and Off")
check(checked(p) == [""], "Off checked at start")
check(not any(os.path.isdir(installer.theme_folder(n)) for n in palettes.NAMES),
      "nothing installed before a choice")

for theme in palettes.THEMES:
    name = theme["name"]
    p.choose(name)
    app.processEvents()
    k = theme["key"]
    check(QgsApplication.themeName() == name, f"{k}: active")
    check(name in QgsApplication.uiThemes(), f"{k}: listed in QGIS themes")
    check(color(QPalette.ColorRole.Base) == theme["panel"], f"{k}: Base")
    check(color(QPalette.ColorRole.Window) == theme["bg"], f"{k}: Window")
    check(color(QPalette.ColorRole.Text) == theme["ink"], f"{k}: Text")
    check(color(QPalette.ColorRole.Highlight) == theme["highlight"], f"{k}: Highlight")
    check(color(QPalette.ColorRole.HighlightedText) == theme["on_highlight"], f"{k}: HighlightedText")
    check(iface.win.palette().color(QPalette.ColorRole.WindowText).name() == theme["ink"],
          f"{k}: main window repolished")
    sheet = QApplication.instance().styleSheet()
    check(theme["dock"] in sheet and theme["accent"] in sheet, f"{k}: style sheet applied")
    used = [v for v in palettes.variables(theme) if "@" + v in sheet]
    check(not used, f"{k}: no unresolved variables")
    check(settings.value(KEY_UI) == name and settings.value(KEY_ACTIVE) == name, f"{k}: saved")
    ini = os.path.join(installer.theme_folder(name), "qscintilla.ini")
    check(os.path.exists(ini) == theme["dark"], f"{k}: editor colours only for dark")
    p.refresh_checks()
    check(checked(p) == [name], f"{k}: menu check")

check(settings.value(KEY_PREVIOUS) == "default", "previous theme remembered")
p.choose("")
app.processEvents()
check(QgsApplication.themeName() == "default", "off: default theme")
check(color(QPalette.ColorRole.Base) == base0 and color(QPalette.ColorRole.Window) == window0,
      "off: original palette")
check(QApplication.instance().styleSheet() == sheet0, "off: original style sheet")
check(iface.win.palette().color(QPalette.ColorRole.Base).name() == base0, "off: main window restored")
check(iface.win.styleSheet() == "QGroupBox { font-weight: 600; }", "main window style sheet kept")
check(not any(os.path.isdir(installer.theme_folder(n)) for n in palettes.NAMES), "off: files removed")
check(not any(n in QgsApplication.uiThemes() for n in palettes.NAMES), "off: not listed")
check(settings.value(KEY_UI) == "default", "off: UI setting reset")
check(settings.value(KEY_ACTIVE) is None and settings.value(KEY_PREVIOUS) is None, "off: keys cleared")
check(checked(p) == [""], "off: menu check")

QgsApplication.setUITheme("Night Mapping")
settings.setValue(KEY_UI, "Night Mapping")
p.choose("GeoRehber Bej")
p.choose("GeoRehber Kiraz Çiçeği")
p.choose("")
check(QgsApplication.themeName() == "Night Mapping", "off returns to the user's previous theme")
check(settings.value(KEY_UI) == "Night Mapping", "previous theme saved again")

p.choose("GeoRehber Açık")
QgsApplication.setUITheme("Blend of Gray")
settings.setValue(KEY_UI, "Blend of Gray")
p.unload()
p.unload()
app.processEvents()
check(not iface.win.menuBar().findChildren(QMenu, common.MENU_NAME), "unload removes menu")
check(not iface.win.findChildren(QToolBar), "no toolbar is created")
p = classFactory(iface)
p.initGui()
check(QgsApplication.themeName() == "Blend of Gray", "user's own choice is not overridden")
check(settings.value(KEY_ACTIVE) is None, "active key cleared after user's own choice")

p.choose("GeoRehber Koyu")
p.unload()
installer.uninstall()
QgsApplication.setUITheme("default")
check(QgsApplication.themeName() == "default", "simulated start without registered theme")
p = classFactory(iface)
p.initGui()
check(QgsApplication.themeName() == "GeoRehber Koyu", "theme restored at start")
check(color(QPalette.ColorRole.Base) == palettes.by_name("GeoRehber Koyu")["panel"], "restored palette")
check(checked(p) == ["GeoRehber Koyu"], "restored menu check")

os.makedirs(installer.theme_folder("GeoRehber Bej"), exist_ok=True)
extra = os.path.join(installer.theme_folder("GeoRehber Bej"), "user_file.txt")
with open(extra, "w") as f:
    f.write("x")
p.choose("")
check(os.path.exists(extra), "unknown files are never deleted")
os.remove(extra)
installer.uninstall()
check(not os.path.isdir(installer.theme_folder("GeoRehber Bej")), "folder removed when empty")

p.unload()
for key in (KEY_ACTIVE, KEY_PREVIOUS):
    settings.remove(key)
if saved_ui is None:
    settings.remove(KEY_UI)
else:
    settings.setValue(KEY_UI, saved_ui)
QgsApplication.setUITheme("default")
finish()
