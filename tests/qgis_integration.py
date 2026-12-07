import os
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from qgis.core import Qgis, QgsApplication, QgsSettings
from qgis.PyQt.QtCore import QDir, QDirIterator, QFile, QObject, pyqtSignal
from qgis.PyQt.QtGui import QIcon, QPalette
from qgis.PyQt.QtWidgets import QApplication, QLabel, QMainWindow, QMenu, QSpinBox, QTextBrowser, QToolBar

app = QgsApplication([], True)
app.initQgis()

from georehber_theme import classFactory, common, installer, system
from georehber_theme.core import custom, palettes
from georehber_theme.dialog import CustomDialog
from georehber_theme.core import icons
from georehber_theme.plugin import (KEY_ACTIVE, KEY_COLOR, KEY_DARK, KEY_FOLLOW, KEY_ICONS, KEY_LIGHT, KEY_PREVIOUS,
                                    KEY_SHAPES, KEY_UI, ThemePlugin)
from georehber_theme.swap import DEFAULT, _drawn, _print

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
OURS = (KEY_SHAPES, KEY_ICONS, KEY_ACTIVE, KEY_PREVIOUS, KEY_COLOR, KEY_DARK, KEY_FOLLOW, KEY_LIGHT)
for key in OURS:
    settings.remove(key)
saved_language = settings.value(common.LANGUAGE_KEY, None)
settings.setValue(common.LANGUAGE_KEY, "tr")
print("system dark:", system.is_dark())
system_state = [False]
system.is_dark = lambda: system_state[0]
settings.setValue(KEY_UI, "default")
QgsApplication.setUITheme("default")
pal0 = QApplication.instance().palette()
base0 = pal0.color(QPalette.ColorRole.Base).name()
window0 = pal0.color(QPalette.ColorRole.Window).name()
sheet0 = QApplication.instance().styleSheet()


class Bar:
    def pushMessage(self, *a):
        print("   messageBar:", a[1])


class FakeIface(QObject):
    initializationCompleted = pyqtSignal()

    def __init__(self):
        super().__init__()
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
check(len(p.actions) == 9, "seven themes, QGIS colours and Off")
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

side = "QListWidget#mOptionsListWidget::item {    color: white;    padding: 3px;}"
iface.win.setStyleSheet("QGroupBox { font-weight: 600; }" + side)
SAVE = DEFAULT + "mActionFileSave.svg"
save = iface.win.addToolBar("test").addAction(QIcon(SAVE), "save")
before = _print(QIcon(SAVE))


def drawn(name):
    return _print(QIcon(os.path.join(installer.theme_folder(name), "icons", "mActionFileSave.svg")))


for name in ("GeoRehber Bej", "GeoRehber Koyu", "GeoRehber Siyah Premium"):
    p.choose(name)
    app.processEvents()
    check(_print(save.icon()) == drawn(name) != before, f"{name}: icon replaced")
    check("mOptionsListWidget" not in iface.win.styleSheet(), f"{name}: fixed grey side list removed")
    count = sum(len(f) for _, _, f in os.walk(os.path.join(installer.theme_folder(name), "icons")))
    check(count == len(icons.ICON) + 10, f"{name}: icon files written")
black_icons = os.path.join(installer.theme_folder("GeoRehber Siyah Premium"), "icons")
broken = [n for n in icons.ICON if QIcon(os.path.join(black_icons,
                                                      *n.split("/"))).pixmap(24, 24).isNull()]
same = [n for n, text in icons.files(palettes.by_name("GeoRehber Siyah Premium")).items() if "param(" not in text
        and _print(QIcon(os.path.join(installer.theme_folder("GeoRehber Siyah Premium"), "icons", *n.split("/"))))
        != _drawn(text)]
p.choose(palettes.PLAIN)
folder = installer.theme_folder(palettes.PLAIN)
check(QgsApplication.themeName() == palettes.PLAIN and not os.path.exists(os.path.join(folder, "palette.txt")),
      "QGIS colours: theme applied without a palette")
check(QApplication.palette().color(QPalette.ColorRole.Window) == p._base().color(QPalette.ColorRole.Window)
      and QApplication.palette().color(QPalette.ColorRole.Highlight) == p._base().color(QPalette.ColorRole.Highlight),
      "QGIS colours: palette unchanged")
check("border-radius" in app.styleSheet(), "QGIS colours: new interface on")
check(_print(save.icon()) != before, "QGIS colours: new icons on")
p.set_option(KEY_SHAPES, False)
check("border-radius" not in app.styleSheet() and "mOptionsListWidget" in iface.win.styleSheet(),
      "QGIS colours: interface off returns the original look")
check(_print(save.icon()) != before, "QGIS colours: icons stay on")
p.set_option(KEY_SHAPES, True)
p.choose("GeoRehber Siyah Premium")
check(QApplication.palette().color(QPalette.ColorRole.Window).name() == "#0a0a0b", "back to a colour theme")
check(not same, f"icons drawn in memory match the files {len(same)} {same[:3]}")
native = iface.win.addToolBar("native").addAction(QgsApplication.getThemeIcon("/mActionAddRing.svg"), "about")
p.choose("GeoRehber Bej")
bej = _print(QIcon(os.path.join(installer.theme_folder("GeoRehber Bej"), "icons", "mActionAddRing.svg")))
check(_print(native.icon()) == bej, "icons loaded by QGIS follow the next theme")
p.choose("GeoRehber Siyah Premium")
check(not broken, f"every icon renders {broken[:3]}")
known = [n for n in icons.ICON if QFile.exists(DEFAULT + n)]
walk = QDirIterator(DEFAULT, ["*.svg"], QDir.Filter.Files, QDirIterator.IteratorFlag.Subdirectories)
present = set()
while walk.hasNext():
    present.add(walk.next()[len(DEFAULT):])
print(f"icons: {len(known)} of {len(icons.ICON)} exist here, {len(present - set(icons.ICON))} without a new drawing")
print("   ", sorted(present - set(icons.ICON))[:60])
check(len(known) == len(icons.ICON) if Qgis.QGIS_VERSION_INT >= 40400 else len(known) > 800, "icon names")
check(all(QIcon(DEFAULT + n).pixmap(24, 24).width() for n in known), "original icons load")
check(set(p.swapper.prints.values()) <= set(known), "no icon returns to a missing original")
report = QTextBrowser(iface.win)
report.setHtml('<html><body style="background: white; color: black"><h1 style="color:#589632">T</h1>'
               '<p style="color:#000000">x</p></body></html>')
own = QTextBrowser(iface.win)
own.setObjectName("mMapTipPreview")
own.setHtml('<p style="color:#000000">x</p>')
own_html = own.toHtml()
title = QLabel("t", iface.win)
title.setStyleSheet("background-color: rgb(200, 200, 200);")
number = QSpinBox(iface.win)
p.swapper.sweep(iface.win)
black = palettes.by_name("GeoRehber Siyah Premium")
check("#000000" not in report.toHtml() and black["link"] in report.toHtml(), "report text follows the theme")
check(report.document().rootFrame().frameFormat().background().color().name() in (black["panel"], "#000000"),
      "report background follows the theme")
report.setHtml('<p style="color:#000000">y</p>')
app.processEvents()
app.processEvents()
check("#000000" not in report.toHtml(), "new report text is recoloured")
check(own.toHtml() == own_html, "the user's own map tip is not recoloured")
check(black["dock"] in title.styleSheet() and number.lineEdit().textMargins().left() == 5, "fixed grey title replaced")
p.set_option(KEY_ICONS, False)
check(_print(save.icon()) == before, "icons off: original icon")
check("border-radius: 6px" in QApplication.instance().styleSheet(), "icons off: shapes stay")
p.set_option(KEY_SHAPES, False)
check("border-radius: 6px" not in QApplication.instance().styleSheet(), "shapes off")
check(color(QPalette.ColorRole.Window) == palettes.by_name("GeoRehber Siyah Premium")["bg"], "options keep the colours")
p.refresh_checks()
check(not p.icons_action.isChecked() and not p.shapes_action.isChecked(), "options shown in the menu")
p.set_option(KEY_ICONS, True)
p.set_option(KEY_SHAPES, True)
check(_print(save.icon()) == drawn("GeoRehber Siyah Premium"), "icons on again")
p.choose("")
check(_print(save.icon()) == before, "off: original icon")
check("rgb(200, 200, 200)" in title.styleSheet() and number.lineEdit().textMargins().left() == 0,
      "off: title and number box returned")
check(side in iface.win.styleSheet(), "off: side list style returned")
check(not any(os.path.isdir(installer.theme_folder(n)) for n in palettes.NAMES), "off: icon files removed")
iface.win.setStyleSheet("QGroupBox { font-weight: 600; }")

LIGHT, DARK = palettes.CUSTOM_LIGHT, palettes.CUSTOM_DARK
check(LIGHT not in p.actions, "no custom entries before a colour is chosen")
dialog = CustomDialog("#ffd400", False, False)
check(dialog.color() == "#ffd400" and not dialog.is_dark() and dialog.note.text() != "", "pale colour is explained")
dialog.dark.setChecked(True)
check(dialog.is_dark() and dialog.note.text() == "" and dialog.preview.theme["dark"], "preview follows the choice")
check(not dialog.grab().isNull(), "dialog paints")
for picked in ("#0a7d4f", "#c2185b"):
    for dark in (False, True):
        p.use_color(picked, dark)
        app.processEvents()
        theme = custom.build(picked, dark)
        check(QgsApplication.themeName() == theme["name"], f"custom {picked} dark={dark}: active")
        check(color(QPalette.ColorRole.Window) == theme["bg"] and color(QPalette.ColorRole.Highlight)
              == theme["highlight"], f"custom {picked} dark={dark}: palette")
        check(theme["dock"] in QApplication.instance().styleSheet(), f"custom {picked} dark={dark}: style sheet")
        check(checked(p) == [theme["name"]], f"custom {picked} dark={dark}: menu check")
p.use_color("#0a7d4f", True)
check(color(QPalette.ColorRole.Window) == custom.build("#0a7d4f", True)["bg"], "same theme with another colour")
p.unload()
installer.uninstall()
QgsApplication.setUITheme("default")
p = classFactory(iface)
p.initGui()
check(QgsApplication.themeName() == DARK and color(QPalette.ColorRole.Window) == custom.build("#0a7d4f", True)["bg"],
      "custom theme restored at start")

p.choose("GeoRehber Bej")
p.set_follow(True)
check(QgsApplication.themeName() == "GeoRehber Bej" and p.timer.isActive(), "follow keeps the matching theme")
system_state[0] = True
p.sync()
check(QgsApplication.themeName() == "GeoRehber Koyu", "system dark: dark theme")
p.choose("GeoRehber Siyah Premium")
check(QgsApplication.themeName() == "GeoRehber Siyah Premium", "dark choice applied while dark")
p.choose("GeoRehber Kiraz Çiçeği")
check(QgsApplication.themeName() == "GeoRehber Siyah Premium", "light choice waits for the system")
system_state[0] = False
p.sync()
check(QgsApplication.themeName() == "GeoRehber Kiraz Çiçeği", "system light: chosen light theme")
p.unload()
system_state[0] = True
p = classFactory(iface)
p.initGui()
check(QgsApplication.themeName() == "GeoRehber Siyah Premium" and p.follow_action.isChecked(), "follow at start")
p.use_color("#c2185b", False)
check(QgsApplication.themeName() == DARK, "custom colour uses both slots")
system_state[0] = False
p.sync()
check(QgsApplication.themeName() == LIGHT, "custom colour in light")
QgsApplication.setUITheme("Night Mapping")
p.sync()
check(QgsApplication.themeName() == "Night Mapping", "another theme is never replaced")
p.choose(LIGHT)
p.set_follow(False)
system_state[0] = True
p.sync()
check(QgsApplication.themeName() == LIGHT and not p.timer.isActive(), "follow off")
p.set_follow(True)
p.choose("")
check(QgsApplication.themeName() == "Night Mapping" and not p.follows(), "off stops following")
check(not any(os.path.isdir(installer.theme_folder(n)) for n in palettes.NAMES), "custom files removed")
QgsApplication.setUITheme("default")
system.is_dark = lambda: None
p.change_language("en")
app.processEvents()
check(p.menu.title() == "Theme" and p.actions["GeoRehber Koyu"].text() == "GeoRehber Dark", "English menu")
check(not p.follow_action.isVisible(), "follow hidden when the system setting is unknown")
p.change_language("tr")
app.processEvents()
check(p.menu.title() == "Tema" and p.language_action.text() == "English", "Turkish menu")
if saved_language is None:
    settings.remove(common.LANGUAGE_KEY)
else:
    settings.setValue(common.LANGUAGE_KEY, saved_language)

p.unload()
for key in OURS:
    settings.remove(key)
if saved_ui is None:
    settings.remove(KEY_UI)
else:
    settings.setValue(KEY_UI, saved_ui)
QgsApplication.setUITheme("default")
finish()
