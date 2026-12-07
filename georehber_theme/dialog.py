from qgis.gui import QgsColorButton
from qgis.PyQt.QtGui import QColor
from qgis.PyQt.QtWidgets import (
    QButtonGroup,
    QDialog,
    QDialogButtonBox,
    QHBoxLayout,
    QLabel,
    QLayout,
    QRadioButton,
    QVBoxLayout,
)

from .common import tr
from .core import custom
from .preview import Preview


WIDTH = 320


class CustomDialog(QDialog):
    def __init__(self, color, dark, both, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("Kendi Rengim"))
        self.button = QgsColorButton()
        self.button.setAllowOpacity(False)
        self.button.setColorDialogTitle(tr("Renk seç"))
        self.button.setColor(QColor(color))
        self.button.setMinimumWidth(130)
        self.button.colorChanged.connect(self._refresh)
        self.light, self.dark = QRadioButton(tr("Açık")), QRadioButton(tr("Koyu"))
        self.modes = QButtonGroup(self)
        for rb in (self.light, self.dark):
            self.modes.addButton(rb)
        (self.dark if dark else self.light).setChecked(True)
        self.preview = Preview(self.theme())
        self.dark.toggled.connect(self._refresh)
        self.note = QLabel()
        self.note.setWordWrap(True)
        self.note.setFixedWidth(WIDTH)
        self.note.setFixedHeight(self.note.fontMetrics().lineSpacing() * 2 + 4)
        row = QHBoxLayout()
        row.addWidget(QLabel(tr("Renk:")))
        row.addWidget(self.button)
        row.addStretch(1)
        row.addWidget(self.light)
        row.addWidget(self.dark)
        box = QVBoxLayout(self)
        box.setSizeConstraint(QLayout.SizeConstraint.SetFixedSize)
        box.addLayout(row)
        box.addWidget(self.preview)
        box.addWidget(self.note)
        if both:
            hint = QLabel(tr("Sistem ayarı izlendiği için bu renk hem açık hem koyu temada kullanılır."))
            hint.setWordWrap(True)
            hint.setFixedWidth(WIDTH)
            hint.setMinimumHeight(hint.heightForWidth(WIDTH))
            box.addWidget(hint)
        buttons = QDialogButtonBox()
        buttons.addButton(tr("Uygula"), QDialogButtonBox.ButtonRole.AcceptRole)
        buttons.addButton(tr("Vazgeç"), QDialogButtonBox.ButtonRole.RejectRole)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        box.addWidget(buttons)
        self._refresh()

    def color(self):
        return self.button.color().name()

    def is_dark(self):
        return self.dark.isChecked()

    def theme(self):
        return custom.build(self.color(), self.is_dark())

    def _refresh(self, *_):
        theme = self.theme()
        self.preview.show_theme(theme)
        changed = theme["highlight"] != self.color()
        self.note.setText("" if not changed else tr("Renk, okunabilmesi için bu temada biraz açıldı.")
                          if self.is_dark() else tr("Renk, okunabilmesi için bu temada biraz koyulaştırıldı."))
