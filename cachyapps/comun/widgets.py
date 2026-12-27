"""Piezas de interfaz comunes."""
import os
from PySide6.QtCore import QRectF
from PySide6.QtGui import QPainter
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QFrame, QLabel, QWidget


def card():
    f = QFrame(); f.setObjectName("card"); return f


def lbl(texto="", nombre="muted", wrap=False):
    l = QLabel(texto); l.setObjectName(nombre); l.setWordWrap(wrap); return l


def pill(texto=""):
    l = QLabel(texto); l.setObjectName("pill"); return l


def vaciar(lay):
    """Quita todo lo que haya dentro de un layout."""
    while lay.count():
        x = lay.takeAt(0)
        if x.widget(): x.widget().hide(); x.widget().deleteLater()
        elif x.layout(): vaciar(x.layout())


class Logo(QWidget):
    def __init__(self, ruta):
        super().__init__(); self.setFixedSize(30, 30)
        self.r = QSvgRenderer(ruta) if os.path.exists(ruta) else None

    def paintEvent(self, _):
        if self.r:
            p = QPainter(self); p.setRenderHint(QPainter.Antialiasing); self.r.render(p, QRectF(0, 0, 30, 30))
