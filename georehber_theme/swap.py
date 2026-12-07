import os

from qgis.core import QgsApplication
from qgis.PyQt import sip
from qgis.PyQt.QtCore import QByteArray, QCoreApplication, QEvent, QFile, QObject, QSize, Qt, QTimer
from qgis.PyQt.QtGui import (
    QBrush, QColor, QIcon, QImage, QPainter, QStandardItemModel, QTextCursor, QTextFormat, QTextTable,
)
from qgis.PyQt.QtSvg import QSvgRenderer
from qgis.PyQt.QtWidgets import (
    QAbstractButton, QAbstractSpinBox, QAction, QApplication, QComboBox, QDialog, QLabel, QListView, QListWidget,
    QStyle, QStyledItemDelegate, QStyleOptionComboBox, QStylePainter, QTabBar, QTableWidget, QTextBrowser, QTreeView,
)

from . import installer
from .core import icons
from .core.palettes import contrast, luminance, mix

DEFAULT = ":/images/themes/default/"
VIEWS = ("QgsDockBrowserTreeView", "QgsBrowserTreeView", "QgsProcessingToolboxTreeView", "QgsExpressionTreeView",
         "QgsAttributesDnDTree", "QgsAttributesAvailableWidgetsView", "QgsAttributesFormTreeView")
PLUGIN_LIST = "vwPlugins"
SIDE_LISTS = ("mOptionsListWidget",)
SIDE_TREES = ("mOptionsTreeView",)
SIDE = 24
DELAY_MS = 60
MAX_ITEMS = 60
MAX_ROWS = 300
PAINTED = "georehberPainted"
POLL_MS = 400
MARK = "georehberSwept"
PLAIN = "georehberPlain"
GREY_TITLE = "rgb(200, 200, 200)"
TEXT_MARGIN = 5
WATCHED = "georehberWatched"
OWN_TEXT = ("MapTip", "MessageBar", "Preview")
PARENTS = 5
MIN_CONTRAST = 4.5
REPORT_COLORS = ("#589632", "#93b023")

KINDS = (QAction, QAbstractButton, QTabBar, QComboBox, QAbstractSpinBox, QLabel, QTextBrowser, QTableWidget, QListView,
         QTreeView)


def _known(name):
    return QFile.exists(DEFAULT + name)


def _print(icon):
    return _bits(icon.pixmap(QSize(SIDE, SIDE)).toImage())


def _drawn(text):
    image = QImage(SIDE, SIDE, QImage.Format.Format_ARGB32_Premultiplied)
    image.fill(0)
    painter = QPainter(image)
    QSvgRenderer(QByteArray(text.encode("utf-8"))).render(painter)
    painter.end()
    return _bits(image)


def _bits(image):
    image = image.convertToFormat(QImage.Format.Format_ARGB32_Premultiplied)
    if image.isNull():
        return None
    bits = image.constBits()
    bits.setsize(image.sizeInBytes())
    return image.width(), bytes(bits)


def _readable(color, colors):
    if color in REPORT_COLORS:
        return colors["link"]
    if contrast(color, colors["panel"]) >= MIN_CONTRAST:
        return color
    if QColor(color).saturation() < 40:
        return colors["ink"]
    step = 0.0
    while contrast(color, colors["panel"]) < MIN_CONTRAST and step < 1:
        step += 0.1
        color = mix(color, colors["ink"], step)
    return color


def recolor(browser, colors):
    document = browser.document()
    root = document.rootFrame()
    page = root.frameFormat()
    if page.background().style() != Qt.BrushStyle.NoBrush and page.background().color().name() != colors["panel"]:
        page.setBackground(QBrush(QColor(colors["panel"])))
        root.setFrameFormat(page)
    for frame in root.childFrames():
        if isinstance(frame, QTextTable):
            for row in range(frame.rows()):
                for column in range(frame.columns()):
                    cell = frame.cellAt(row, column)
                    style = cell.format()
                    brush = style.background()
                    if brush.style() != Qt.BrushStyle.NoBrush and (luminance(brush.color().name()) > 0.5) != (
                            luminance(colors["panel"]) > 0.5):
                        style.setBackground(QBrush(QColor(colors["alt"])))
                        cell.setFormat(style)
    changes = []
    block = document.begin()
    while block.isValid():
        walk = block.begin()
        while not walk.atEnd():
            part = walk.fragment()
            style = part.charFormat()
            if style.hasProperty(QTextFormat.Property.ForegroundBrush):
                old = style.foreground().color().name()
                new = _readable(old, colors)
                if new != old:
                    style.setForeground(QBrush(QColor(new)))
                    changes.append((part.position(), part.length(), style))
            walk += 1
        block = block.next()
    if changes:
        cursor = QTextCursor(document)
        cursor.beginEditBlock()
        for start, length, style in changes:
            cursor.setPosition(start)
            cursor.setPosition(start + length, QTextCursor.MoveMode.KeepAnchor)
            cursor.setCharFormat(style)
        cursor.endEditBlock()


class IconDelegate(QStyledItemDelegate):
    def __init__(self, swapper, parent):
        super().__init__(parent)
        self.swapper = swapper

    def initStyleOption(self, option, index):
        super().initStyleOption(option, index)
        if not option.icon.isNull():
            fresh = self.swapper.fresh(option.icon)
            if fresh is not None:
                option.icon = fresh
        colors = self.swapper.colors
        brush = option.backgroundBrush
        if colors and brush.style() != Qt.BrushStyle.NoBrush and brush.color().saturation() < 12:
            option.backgroundBrush = QBrush(QColor(colors["dock"]))


class ComboPainter(QObject):
    def __init__(self, swapper):
        super().__init__()
        self.swapper = swapper

    def eventFilter(self, box, event):
        if event.type() != QEvent.Type.Paint or not self.swapper.folder:
            return False
        icon = box.itemIcon(box.currentIndex())
        fresh = None if icon.isNull() else self.swapper.fresh(icon)
        if fresh is None:
            return False
        option = QStyleOptionComboBox()
        option.initFrom(box)
        option.editable = box.isEditable()
        option.frame = box.hasFrame()
        option.currentText = box.currentText()
        option.currentIcon = fresh
        option.iconSize = box.iconSize()
        option.subControls = QStyle.SubControl.SC_All
        painter = QStylePainter(box)
        painter.drawComplexControl(QStyle.ComplexControl.CC_ComboBox, option)
        painter.drawControl(QStyle.ControlElement.CE_ComboBoxLabel, option)
        painter.end()
        return True


class IconSwapper:
    def __init__(self):
        self.on = False
        self.folder = ""
        self.colors = None
        self.shapes = False
        self.current = ("", "")
        self.prints = {}
        self.last = {}
        self.theme = None
        self.made = {}
        self.known = {}
        self.views = []
        self.boxes = []
        self.painter = ComboPainter(self)
        self.timer = QTimer()
        self.timer.setSingleShot(True)
        self.timer.setInterval(DELAY_MS)
        self.timer.timeout.connect(self._sweep_active)
        self.connected = False
        self.round = 0
        self.poll = QTimer()
        self.poll.setInterval(POLL_MS)
        self.poll.timeout.connect(self._sweep_new)

    def start(self, folder, stamp=""):
        if not self.on or (folder, stamp) != self.current:
            self.current = (folder, stamp)
            self.folder = folder
            self.made = {}
            self.known = {k: v for k, v in self.known.items() if v is not None}
            self.on = True
            self._learn_default()
            self._learn_last()
            self.last = icons.files(self.theme) if folder and self.theme else {}
        if not self.connected:
            app = QApplication.instance()
            app.focusChanged.connect(self._focus_changed)
            app.focusWindowChanged.connect(self._window_changed)
            self.connected = True
        self.round += 1
        self.poll.start()
        self.sweep_all()

    def stop(self):
        if self.connected:
            app = QApplication.instance()
            app.focusChanged.disconnect(self._focus_changed)
            app.focusWindowChanged.disconnect(self._window_changed)
            self.connected = False
        self.timer.stop()
        self.poll.stop()
        if self.on:
            self.folder = ""
            self.made = {}
            self.sweep_all()
            self.on = False
        for box in self.boxes:
            try:
                box.removeEventFilter(self.painter)
                box.setProperty(PAINTED, None)
            except RuntimeError:
                pass
        self.boxes = []
        for view, old, mine in self.views:
            try:
                if view.itemDelegate() is mine:
                    view.setItemDelegate(old)
                mine.deleteLater()
            except RuntimeError:
                pass
        self.views = []

    def _learn_default(self):
        if not self.prints:
            for name in filter(_known, icons.ICON):
                key = _print(QIcon(DEFAULT + name))
                if key is not None:
                    self.prints.setdefault(key, name)

    def _learn_last(self):
        done = set()
        for name, text in self.last.items():
            if text not in done and _known(name):
                done.add(text)
                self.prints.setdefault(_drawn(text), name)
        self.last = {}

    def _name(self, icon):
        key = icon.cacheKey()
        if key in self.known:
            return self.known[key]
        name = self.prints.get(_print(icon))
        if len(self.known) > 20000:
            self.known = {}
        self.known[key] = name
        return name

    def _target(self, name):
        icon = self.made.get(name)
        if icon is None:
            path = os.path.join(self.folder, *name.split("/")) if self.folder else ""
            icon = QIcon(path if path and os.path.exists(path) else DEFAULT + name)
            self.made[name] = icon
            self.known[icon.cacheKey()] = name
        return icon

    def fresh(self, icon):
        name = self._name(icon)
        if name is None:
            return None
        target = self._target(name)
        return None if target.cacheKey() == icon.cacheKey() else target

    def _focus_changed(self, *_):
        if not self.timer.isActive():
            self.timer.start()

    def _window_changed(self, *_):
        self._focus_changed()

    def _sweep_active(self):
        if not self.on or QCoreApplication.closingDown():
            return
        window = QApplication.activeModalWidget() or QApplication.activeWindow()
        if window is not None:
            self.sweep(window)

    def _sweep_new(self):
        if QCoreApplication.closingDown():
            return
        for window in QApplication.topLevelWidgets():
            if not window.isVisible():
                continue
            if window.property(MARK) != self.round:
                self.sweep(window)
            elif isinstance(window, QDialog):
                view = window.findChild(QListView, PLUGIN_LIST)
                if view is not None and view.model() is not None and view.property(MARK) != view.model().rowCount():
                    view.setProperty(MARK, view.model().rowCount())
                    self._model(view)

    def sweep_all(self):
        for window in QApplication.topLevelWidgets():
            self.sweep(window)

    def sweep(self, window):
        window.setProperty(MARK, self.round)
        for item in window.findChildren(KINDS):
            if isinstance(item, (QAction, QAbstractButton)):
                self._replace(item.icon(), item.setIcon)
            elif isinstance(item, QTabBar):
                for i in range(item.count()):
                    self._replace(item.tabIcon(i), lambda icon, b=item, n=i: b.setTabIcon(n, icon))
            elif isinstance(item, QComboBox):
                self._combo(item)
            elif isinstance(item, QAbstractSpinBox):
                self._margin(item)
            elif isinstance(item, QLabel):
                self._title(item)
            elif isinstance(item, QTextBrowser):
                if self.colors:
                    self._watch_text(item)
            elif isinstance(item, QTableWidget):
                self._table(item)
            elif isinstance(item, QListWidget):
                if item.objectName() in SIDE_LISTS:
                    for i in range(item.count()):
                        self._replace(item.item(i).icon(), item.item(i).setIcon)
            elif isinstance(item, QListView):
                if item.objectName() == PLUGIN_LIST:
                    self._model(item)
            elif isinstance(item, QTreeView):
                self._tree(item)

    def _combo(self, box):
        if not isinstance(box.model(), QStandardItemModel):
            self._box(box)
        elif box.count() <= MAX_ITEMS:
            for i in range(box.count()):
                self._replace(box.itemIcon(i), lambda icon, n=i: box.setItemIcon(n, icon))

    def _margin(self, box):
        if box.lineEdit() is None:
            return
        margins = box.lineEdit().textMargins()
        wanted = TEXT_MARGIN if self.shapes else 0
        if margins.left() in (0, TEXT_MARGIN) and margins.left() != wanted:
            box.lineEdit().setTextMargins(wanted, margins.top(), margins.right(), margins.bottom())

    def _table(self, table):
        blocked = table.blockSignals(True)
        for i in range(min(table.rowCount(), MAX_ROWS)):
            for j in range(table.columnCount()):
                item = table.item(i, j)
                if item is not None:
                    self._replace(item.icon(), item.setIcon)
        table.blockSignals(blocked)

    def _watch_text(self, browser):
        if browser.property(WATCHED) is None:
            parent, own = browser, False
            for _ in range(PARENTS):
                if parent is None:
                    break
                label = parent.objectName() + " " + parent.metaObject().className()
                own = own or any(word in label for word in OWN_TEXT)
                parent = parent.parentWidget()
            browser.setProperty(WATCHED, not own)
            if not own:
                browser.textChanged.connect(lambda b=browser: QTimer.singleShot(0, lambda: self._recolor(b)))
        if browser.property(WATCHED):
            self._recolor(browser)

    def _recolor(self, browser):
        if self.colors:
            try:
                recolor(browser, self.colors)
            except RuntimeError:
                pass

    def _title(self, label):
        plain = label.property(PLAIN)
        if plain is None and GREY_TITLE in label.styleSheet():
            plain = label.styleSheet()
            label.setProperty(PLAIN, plain)
        if plain:
            sheet = plain.replace(GREY_TITLE, self.colors["dock"]) if self.colors else plain
            if sheet != label.styleSheet():
                label.setStyleSheet(sheet)

    def _model(self, view):
        model = view.model()
        while hasattr(model, "sourceModel"):
            model = model.sourceModel()
        if isinstance(model, QStandardItemModel):
            self._items(model.invisibleRootItem())

    def _tree(self, tree):
        if tree.objectName() in SIDE_TREES:
            self._model(tree)
        elif tree.metaObject().className() in VIEWS:
            self._delegate(tree, ("QStyledItemDelegate",))

    def _delegate(self, view, kinds):
        delegate = view.itemDelegate()
        if delegate is not None and delegate.metaObject().className() in kinds and not isinstance(
                delegate, IconDelegate):
            mine = IconDelegate(self, view)
            self.views.append((view, delegate, mine))
            view.setItemDelegate(mine)

    def _box(self, box):
        if box.property(PAINTED) is None:
            box.setProperty(PAINTED, True)
            box.installEventFilter(self.painter)
            box.destroyed.connect(self._forget)
            self.boxes.append(box)
            self._delegate(box.view(), ("QStyledItemDelegate", "QComboBoxDelegate"))

    def _forget(self, *_):
        self.boxes = [b for b in self.boxes if not sip.isdeleted(b)]
        self.views = [v for v in self.views if not sip.isdeleted(v[0])]

    def _items(self, parent):
        for i in range(parent.rowCount()):
            item = parent.child(i)
            if item is not None:
                self._replace(item.icon(), item.setIcon)
                self._items(item)

    def _replace(self, icon, put):
        if not icon.isNull():
            fresh = self.fresh(icon)
            if fresh is not None:
                put(fresh)


def active_icons():
    base = os.path.join(installer.theme_folder(QgsApplication.themeName()), installer.ICON_DIR)
    try:
        with open(os.path.join(base, installer.STAMP), encoding="utf-8") as f:
            stamp = f.read()
    except OSError:
        stamp = ""
    return base.replace("\\", "/"), stamp
