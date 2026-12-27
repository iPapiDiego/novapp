"""Animaciones ligeras: solo gastan mientras se ven."""
import math, time
from PySide6.QtCore import QEasingCurve, QPropertyAnimation, QRectF, Qt, QTimer
from PySide6.QtGui import QPainter, QPen
from PySide6.QtWidgets import QGraphicsOpacityEffect, QWidget
from .tema import q


class Animado(QWidget):
    def __init__(self, cada=33):
        super().__init__(); self.t = QTimer(self); self.t.setInterval(cada); self.t.timeout.connect(self.update)

    def showEvent(self, e):
        self.t.start(); super().showEvent(e)

    def hideEvent(self, e):
        self.t.stop(); super().hideEvent(e)


class Anillo(Animado):
    """Gira mientras no se sabe cuánto falta; con `parte` (0 a 1) muestra el porcentaje."""
    def __init__(self, lado=40, color="acc"):
        super().__init__(); self.setFixedSize(lado, lado); self.color = color; self.parte = None

    def paintEvent(self, _):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        grosor = max(2.5, self.width() / 11); r = QRectF(self.rect()).adjusted(grosor, grosor, -grosor, -grosor)
        p.setPen(QPen(q("chip"), grosor)); p.drawEllipse(r)
        p.setPen(QPen(q(self.color), grosor, Qt.SolidLine, Qt.RoundCap))
        if self.parte is None:
            p.drawArc(r, int(-time.monotonic() * 320 % 360 * 16), 100 * 16)
        else:
            p.drawArc(r, 90 * 16, int(-self.parte * 360 * 16))
            f = p.font(); f.setPixelSize(int(self.width() * 0.26)); f.setBold(True); p.setFont(f)
            p.setPen(q("text")); p.drawText(self.rect(), Qt.AlignCenter, f"{self.parte * 100:.0f}%")


class Esqueleto(Animado):
    """Hueco que late donde va a aparecer una tarjeta."""
    def __init__(self, alto=68):
        super().__init__(50); self.setFixedHeight(alto)

    def paintEvent(self, _):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing); p.setPen(Qt.NoPen)
        p.setOpacity(0.55 + 0.35 * math.sin(time.monotonic() * 4))
        p.setBrush(q("card")); p.drawRoundedRect(self.rect(), 18, 18)
        p.setBrush(q("chip"))
        for x, y, w, h in ((18, 15, 38, 38), (70, 19, 200, 11), (70, 39, 130, 9)):
            p.drawRoundedRect(x, y, w, h, 6, 6)


def aparecer(widget, retraso=0):
    """Fundido de entrada; el efecto se quita al terminar para no encarecer el dibujo."""
    efecto = QGraphicsOpacityEffect(widget); efecto.setOpacity(0); widget.setGraphicsEffect(efecto)
    a = QPropertyAnimation(efecto, b"opacity", efecto)
    a.setDuration(220); a.setStartValue(0.0); a.setEndValue(1.0); a.setEasingCurve(QEasingCurve.OutCubic)
    a.finished.connect(lambda: widget.setGraphicsEffect(None))
    QTimer.singleShot(retraso, efecto, a.start)
