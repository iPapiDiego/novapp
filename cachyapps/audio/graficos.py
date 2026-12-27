"""Medidor, espectro, iconos y controles dibujados."""
import math
import numpy as np
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QButtonGroup, QGridLayout, QLabel, QPushButton, QSizePolicy, QWidget
from ..comun.tema import q
from .captura import BANDAS


# ---------------------------------------------------------------- widgets propios
class Medidor(QWidget):
    """Medidor de nivel segmentado, estéreo (o mono) con retención de pico."""
    SEG = 42

    def __init__(self, canales=2):
        super().__init__()
        self.canales = canales
        self.n = [0.0, 0.0]; self.pico = [0.0, 0.0]
        self.setMinimumHeight(40 if canales == 2 else 22)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

    def poner_canales(self, c):
        if c != self.canales:
            self.canales = c; self.setFixedHeight(40 if c == 2 else 22); self.update()

    @staticmethod
    def frac(x): return min(1.0, max(0.0, (20 * math.log10(max(x, 1e-5)) + 60) / 60))

    def poner(self, l, r):
        for i, v in enumerate((l, r)):
            f = self.frac(v)
            self.n[i] = f if f > self.n[i] else self.n[i] * 0.80 + f * 0.20
            self.pico[i] = max(self.pico[i] - 0.012, self.n[i])
        self.update()

    def reposo(self):
        self.n = [0.0, 0.0]; self.pico = [0.0, 0.0]; self.update()

    def paintEvent(self, _):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        filas = self.canales
        gap, alto_f = 3, (self.height() - 4) / filas
        ancho = (self.width() - 22 - gap * (self.SEG - 1)) / self.SEG
        for fi in range(filas):
            y = fi * (alto_f + 4)
            p.setPen(q("muted")); f = QFont(); f.setPixelSize(10); p.setFont(f)
            p.drawText(QRectF(0, y, 16, alto_f), Qt.AlignVCenter | Qt.AlignLeft, ("L", "R")[fi] if filas == 2 else "M")
            nivel, pico = self.n[fi], self.pico[fi]
            for i in range(self.SEG):
                x = 22 + i * (ancho + gap); fr = i / self.SEG
                encendido = fr < nivel
                es_pico = int(pico * self.SEG) == i and pico > 0.02
                if encendido or es_pico:
                    col = q("grn") if fr < 0.62 else q("yel") if fr < 0.86 else q("red")
                    if not encendido: col = col.lighter(120)
                else:
                    col = q("off")
                p.setPen(Qt.NoPen); p.setBrush(col)
                p.drawRoundedRect(QRectF(x, y, ancho, alto_f), 2.5, 2.5)


class Espectro(QWidget):
    """Analizador de espectro: barras con degradado y retención de pico."""
    def __init__(self):
        super().__init__()
        self.v = np.zeros(BANDAS); self.pico = np.zeros(BANDAS)
        self.setMinimumHeight(110)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

    def poner(self, bandas):
        self.v = np.where(bandas > self.v, bandas, self.v * 0.84 + bandas * 0.16)
        self.pico = np.maximum(self.pico - 0.015, self.v)
        self.update()

    def reposo(self):
        self.v = np.zeros(BANDAS); self.pico = np.zeros(BANDAS); self.update()

    def paintEvent(self, _):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        W, Hh = self.width(), self.height() - 16
        p.setPen(QPen(q("line"), 1))
        for k in range(1, 4):
            y = Hh * k / 4
            p.drawLine(0, int(y), W, int(y))
        gap = 3; bw = (W - gap * (BANDAS - 1)) / BANDAS
        for i in range(BANDAS):
            x = i * (bw + gap); h = max(3.0, self.v[i] * (Hh - 2))
            g = QLinearGradient(0, Hh, 0, Hh - h)
            g.setColorAt(0, q("acc2")); g.setColorAt(1, q("acc"))
            p.setPen(Qt.NoPen); p.setBrush(g)
            p.drawRoundedRect(QRectF(x, Hh - h, bw, h), 2.5, 2.5)
            if self.pico[i] > 0.04:
                p.setBrush(QColor(255, 255, 255, 190))
                p.drawRoundedRect(QRectF(x, Hh - self.pico[i] * (Hh - 2) - 3, bw, 2), 1, 1)
        f = QFont(); f.setPixelSize(10); p.setFont(f); p.setPen(q("muted"))
        for hz, txt in ((40, "40 Hz"), (100, "100"), (500, "500"), (1000, "1 kHz"), (5000, "5 kHz"), (16000, "16 kHz")):
            xf = math.log(hz / 40) / math.log(16000 / 40) * (W - bw) + bw / 2
            xf = min(max(xf, 24), W - 24)
            p.drawText(QRectF(xf - 30, Hh + 2, 60, 14), Qt.AlignHCenter | Qt.AlignTop, txt)


class Icono(QWidget):
    """Icono redondo dibujado (auriculares / micrófono / altavoz) para no depender del tema de iconos."""
    def __init__(self, tipo, tam=44, color="acc"):
        super().__init__()
        self.tipo, self.color = tipo, color
        self.setFixedSize(tam, tam)

    def paintEvent(self, _):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        s = self.width(); col = q(self.color)
        fondo = QColor(col); fondo.setAlpha(38)
        p.setPen(Qt.NoPen); p.setBrush(fondo); p.drawEllipse(0, 0, s, s)
        pen = QPen(col, s * 0.07, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin); p.setPen(pen); p.setBrush(Qt.NoBrush)
        if self.tipo == "auriculares":
            p.drawArc(QRectF(s * .24, s * .22, s * .52, s * .5), 0, 180 * 16)
            p.setBrush(col)
            p.drawRoundedRect(QRectF(s * .22, s * .50, s * .12, s * .22), s * .04, s * .04)
            p.drawRoundedRect(QRectF(s * .66, s * .50, s * .12, s * .22), s * .04, s * .04)
        elif self.tipo == "microfono":
            p.setBrush(col)
            p.drawRoundedRect(QRectF(s * .40, s * .20, s * .20, s * .34), s * .10, s * .10)
            p.setBrush(Qt.NoBrush)
            p.drawArc(QRectF(s * .30, s * .30, s * .40, s * .34), 180 * 16, 180 * 16)
            p.drawLine(QPointF(s * .5, s * .64), QPointF(s * .5, s * .76))
            p.drawLine(QPointF(s * .40, s * .76), QPointF(s * .60, s * .76))
        else:                                                      # altavoz
            p.setBrush(col)
            path = QPainterPath(); path.moveTo(s * .28, s * .42); path.lineTo(s * .40, s * .42)
            path.lineTo(s * .54, s * .30); path.lineTo(s * .54, s * .70); path.lineTo(s * .40, s * .58)
            path.lineTo(s * .28, s * .58); path.closeSubpath(); p.drawPath(path)


class BotonSilencio(QPushButton):
    def __init__(self):
        super().__init__()
        self.setCheckable(True); self.setFixedSize(38, 38); self.setCursor(Qt.PointingHandCursor)
        self.setToolTip("Silenciar")

    def paintEvent(self, _):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        silenciado = self.isChecked()
        p.setPen(Qt.NoPen); p.setBrush(q("red") if silenciado else (q("chiph") if self.underMouse() else q("chip")))
        p.drawEllipse(self.rect())
        s = self.width(); col = QColor("white")
        p.setBrush(col)
        path = QPainterPath(); path.moveTo(s * .26, s * .42); path.lineTo(s * .38, s * .42)
        path.lineTo(s * .52, s * .29); path.lineTo(s * .52, s * .71); path.lineTo(s * .38, s * .58)
        path.lineTo(s * .26, s * .58); path.closeSubpath(); p.drawPath(path)
        p.setBrush(Qt.NoBrush); p.setPen(QPen(col, s * .06, Qt.SolidLine, Qt.RoundCap))
        if silenciado:
            p.drawLine(QPointF(s * .60, s * .40), QPointF(s * .76, s * .60))
            p.drawLine(QPointF(s * .76, s * .40), QPointF(s * .60, s * .60))
        else:
            p.drawArc(QRectF(s * .52, s * .38, s * .16, s * .24), -60 * 16, 120 * 16)
            p.drawArc(QRectF(s * .52, s * .30, s * .28, s * .40), -60 * 16, 120 * 16)


class Escala(QWidget):
    """Escala de latencia en milisegundos con las opciones marcadas y el valor actual."""
    MAXMS = 12.0

    def __init__(self):
        super().__init__()
        self.ms = None; self.marcas = []; self.sel = None
        self.setFixedHeight(86)

    def poner(self, ms, marcas, seleccion):
        self.ms, self.marcas, self.sel = ms, marcas, seleccion; self.update()

    def paintEvent(self, _):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        W = self.width() - 30; x0, y = 15, 46
        g = QLinearGradient(x0, 0, x0 + W, 0)
        g.setColorAt(0, q("grn")); g.setColorAt(0.5, q("acc2")); g.setColorAt(1, q("yel"))
        p.setPen(Qt.NoPen); p.setBrush(q("off")); p.drawRoundedRect(QRectF(x0, y, W, 10), 5, 5)
        if self.ms is not None:
            wv = min(W, W * self.ms / self.MAXMS)
            p.setBrush(g); p.drawRoundedRect(QRectF(x0, y, max(10, wv), 10), 5, 5)
        f = QFont(); f.setPixelSize(10); p.setFont(f)
        for ms, txt in self.marcas:
            x = x0 + W * ms / self.MAXMS
            p.setPen(q("muted")); p.drawLine(QPointF(x, y + 14), QPointF(x, y + 20))
            p.drawText(QRectF(x - 40, y + 22, 80, 14), Qt.AlignHCenter, txt)
        if self.ms is not None:
            x = x0 + min(W, W * self.ms / self.MAXMS)
            p.setPen(Qt.NoPen); p.setBrush(QColor("white")); p.drawEllipse(QPointF(x, y + 5), 9, 9)
            f2 = QFont(); f2.setPixelSize(12); f2.setBold(True); p.setFont(f2); p.setPen(q("text"))
            p.drawText(QRectF(x - 40, 8, 80, 18), Qt.AlignHCenter, f"{self.ms:.1f} ms")


def pill(texto, acento=False):
    l = QLabel(texto); l.setObjectName("pillacc" if acento else "pill"); return l


def etiqueta(texto, nombre="muted"):
    l = QLabel(texto); l.setObjectName(nombre); l.setWordWrap(True); return l


class Chips(QWidget):
    """Grupo de botones-chip excluyentes."""
    def __init__(self, opciones, columnas=4):
        super().__init__()
        self.vals = [v for v, _ in opciones]
        self.g = QButtonGroup(self); self.g.setExclusive(True)
        lay = QGridLayout(self); lay.setContentsMargins(0, 0, 0, 0); lay.setSpacing(8)
        for i, (v, t) in enumerate(opciones):
            b = QPushButton(t); b.setCheckable(True); b.setProperty("chip", True); b.setCursor(Qt.PointingHandCursor)
            self.g.addButton(b, i); lay.addWidget(b, i // columnas, i % columnas)

    def valor(self):
        i = self.g.checkedId(); return self.vals[i] if i >= 0 else None

    def poner(self, v):
        if v in self.vals: self.g.button(self.vals.index(v)).setChecked(True)

    def conectar(self, fn): self.g.idClicked.connect(lambda _: fn())
