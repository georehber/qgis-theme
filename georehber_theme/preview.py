from qgis.PyQt.QtCore import QPointF, QRectF, QSize, Qt
from qgis.PyQt.QtGui import QColor, QIcon, QPainter, QPainterPath, QPen, QPixmap, QPolygonF, QTextOption
from qgis.PyQt.QtWidgets import QSizePolicy, QWidget

from .common import tr
from .core.palettes import mix


def follow_icon():
    return theme_icon({"bg": "#f3f6f9", "highlight": "#1f5fae", "on_highlight": "#ffffff", "muted": "#7d8a99",
                       "split": "#151d27"})


def option_icon():
    return theme_icon({"bg": "#f3f6f9", "highlight": "#1f5fae", "on_highlight": "#ffffff", "muted": "#7d8a99",
                       "split": "#f3f6f9"})


def theme_icon(theme):
    result = QIcon()
    for size in (16, 32, 48):
        for state, checked in ((QIcon.State.Off, False), (QIcon.State.On, True)):
            pix = QPixmap(size, size)
            pix.fill(Qt.GlobalColor.transparent)
            p = QPainter(pix)
            p.setRenderHint(QPainter.RenderHint.Antialiasing)
            p.scale(size / 16, size / 16)
            _swatch(p, theme, checked)
            p.end()
            result.addPixmap(pix, QIcon.Mode.Normal, state)
    return result


def _swatch(p, t, checked):
    path = QPainterPath()
    path.addRoundedRect(QRectF(0.75, 0.75, 14.5, 14.5), 3, 3)
    p.save()
    p.setClipPath(path)
    p.fillRect(QRectF(0, 0, 16, 16), QColor(t["highlight"] if checked else t["bg"]))
    if not checked and "split" in t:
        p.fillRect(QRectF(8, 0, 8, 16), QColor(t["split"]))
    elif not checked:
        p.fillRect(QRectF(0, 0, 16, 5), QColor(t["highlight"]))
    p.restore()
    p.setPen(QPen(QColor(mix(t["muted"], t["bg"], 0.2)), 1))
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.drawPath(path)
    if checked:
        p.setPen(QPen(QColor(t["on_highlight"]), 2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap,
                      Qt.PenJoinStyle.RoundJoin))
        p.drawPolyline(QPolygonF([QPointF(4.2, 8.3), QPointF(6.9, 11), QPointF(11.8, 5.4)]))


class Preview(QWidget):
    def __init__(self, theme, parent=None):
        super().__init__(parent)
        self.theme = theme
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setFixedHeight(190)
        self.setAccessibleName(tr("Önizleme"))

    def sizeHint(self):
        return QSize(260, 190)

    def minimumSizeHint(self):
        return self.sizeHint()

    def show_theme(self, theme):
        self.theme = theme
        self.update()

    def paintEvent(self, _event):
        t, w, h = self.theme, self.width(), self.height()
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(QPen(QColor(t["line"]), 1))
        p.setBrush(QColor(t["bg"]))
        p.drawRoundedRect(QRectF(0.5, 0.5, w - 1, h - 1), 6, 6)
        p.fillRect(QRectF(1, 10, w - 2, 24), QColor(t["dock"]))
        self._text(p, QRectF(12, 10, w - 24, 24), tr("Katmanlar"), "ink")
        p.setPen(QPen(QColor(t["line"]), 1))
        p.setBrush(QColor(t["panel"]))
        p.drawRect(QRectF(10.5, 42.5, w - 21, 84))
        for i, (text, color) in enumerate(((tr("İlçeler"), "ink"), (tr("Yollar"), "on_highlight"),
                                           (tr("Göller"), "muted"))):
            row = QRectF(11, 43 + i * 28, w - 22, 27)
            if color == "on_highlight":
                p.fillRect(row, QColor(t["highlight"]))
            self._text(p, row.adjusted(10, 0, -10, 0), text, color)
        self._text(p, QRectF(12, h - 48, w / 2, 36), tr("Bağlantı"), "link")
        button = QRectF(w - 100.5, h - 46.5, 90, 32)
        p.setPen(QPen(QColor(t["accent"]), 1.5))
        p.setBrush(QColor(t["button"]))
        p.drawRoundedRect(button, 4, 4)
        self._text(p, button, tr("Tamam"), "ink", Qt.AlignmentFlag.AlignCenter)
        p.end()

    def _text(self, p, rect, text, color, align=Qt.AlignmentFlag.AlignVCenter):
        p.setPen(QColor(self.theme[color]))
        option = QTextOption(align)
        option.setWrapMode(QTextOption.WrapMode.NoWrap)
        p.drawText(rect, text, option)
