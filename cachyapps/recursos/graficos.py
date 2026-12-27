"""Anillo, gráfica, núcleos y barra."""
import math, time
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QFont, QLinearGradient, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QSizePolicy, QWidget
from ..comun.tema import q
from .datos import N_HIST, RELOJ, SEG_HIST, pct


def color_uso(v, base="acc"):
    return q("red") if v >= 90 else q("yel") if v >= 72 else q(base)


# ---------------------------------------------------------------- widgets de dibujo
class Anillo(QWidget):
    """Medidor circular de 0 a 100 con valor central."""
    def __init__(self, base="acc", etiqueta="", tam=104, umbral=True):
        super().__init__()
        self.v, self.obj, self.base, self.eti, self.umbral = 0.0, 0.0, base, etiqueta, umbral
        self.texto = None
        self.setFixedSize(tam, tam)

    def poner(self, v, texto=None):
        self.obj = max(0.0, min(100.0, v)); self.texto = texto; self.update()

    def animar(self, dt):
        d = self.obj - self.v
        if abs(d) < 0.04:
            if self.v != self.obj: self.v = self.obj; self.update()
            return
        self.v += d * (1 - math.exp(-dt * 11)); self.update()

    def paintEvent(self, _):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        s = min(self.width(), self.height()); m = s * 0.11
        r = QRectF(m, m, s - 2 * m, s - 2 * m)
        ancho = s * 0.095
        p.setPen(QPen(q("off"), ancho, Qt.SolidLine, Qt.RoundCap)); p.drawArc(r, 225 * 16, -270 * 16)
        col = color_uso(self.v, self.base) if self.umbral else q(self.base)
        if self.v > 0.3:
            p.setPen(QPen(col, ancho, Qt.SolidLine, Qt.RoundCap)); p.drawArc(r, 225 * 16, int(-270 * 16 * self.v / 100))
        f = QFont(); f.setBold(True); f.setPixelSize(int(s * 0.21)); p.setFont(f); p.setPen(q("text"))
        txt = self.texto if self.texto is not None else f"{self.obj:.0f}%"
        p.drawText(QRectF(0, s * 0.30, s, s * 0.26), Qt.AlignCenter, txt)
        if self.eti:
            f2 = QFont(); f2.setPixelSize(int(s * 0.115)); p.setFont(f2); p.setPen(q("muted"))
            p.drawText(QRectF(0, s * 0.56, s, s * 0.18), Qt.AlignCenter, self.eti)


class Grafica(QWidget):
    """Gráfica de área suave con historial; escala fija (porcentaje) o automática (velocidades)."""
    def __init__(self, series, colores, maximo=100.0, auto=False, fmt=pct, minimo=1.0, alto=110):
        super().__init__()
        self.series, self.colores, self.maximo, self.auto, self.fmt, self.minimo = series, colores, maximo, auto, fmt, minimo
        self.setMinimumHeight(alto)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self._mx = None; self._t_ant = 0.0; self._cache = {}

    def animar(self, dt): self.update()

    def techo(self):
        m = max((max(s) for s in self.series if s), default=0) * 1.15
        m = max(m, self.minimo)
        base = 1024 if self.auto else 1                    # velocidades: escalones redondos en KB, MB, GB...
        u = 1
        while self.auto and m >= u * 1024: u *= 1024
        x = m / u
        e = 10 ** math.floor(math.log10(x))
        for f in (1, 2, 5, 10):
            if x <= f * e: return f * e * u
        return m

    def paintEvent(self, _):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        W, Hh = self.width(), self.height()
        ahora = time.monotonic()
        frac = min(1.0, (ahora - RELOJ[0]) / RELOJ[1]) if RELOJ[0] else 1.0     # avance entre muestra y muestra
        dt = min(0.1, ahora - self._t_ant) if self._t_ant else 0.0; self._t_ant = ahora
        obj = self.techo() if self.auto else self.maximo
        if self._mx is None or not self.auto: self._mx = obj
        else: self._mx += (obj - self._mx) * (1 - math.exp(-dt * (14 if obj > self._mx else 3)))   # sube rápido, baja despacio
        mx = self._mx
        p.setPen(QPen(q("line"), 1))
        for k in range(1, 4):
            y = int(Hh * k / 4); p.drawLine(0, y, W, y)
        dx = W / (N_HIST - 1)
        clave = (RELOJ[0], round(mx, 6), W, Hh)
        for k, (s, col) in enumerate(zip(self.series, self.colores)):
            n = len(s)
            if n < 3: continue
            yv = lambda v: Hh - 3 - min(v, mx) / mx * (Hh - 8)
            c = self._cache.get(k)
            if c is None or c[0] != clave:                              # el historial solo se reconstruye con cada muestra nueva
                vals = list(s)[:-1]; m_ = len(vals)
                pts = [QPointF(W - (m_ - 1 - i) * dx, yv(v)) for i, v in enumerate(vals)]
                path = QPainterPath(pts[0]); ext = [pts[0]] + pts + [pts[-1]]
                for i in range(1, len(ext) - 2):                        # curva suave Catmull-Rom (sin tramos planos ni rebases)
                    p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
                    lo, hi = min(p1.y(), p2.y()), max(p1.y(), p2.y())
                    c1y = min(max(p1.y() + (p2.y() - p0.y()) / 6, lo), hi)
                    c2y = min(max(p2.y() - (p3.y() - p1.y()) / 6, lo), hi)
                    path.cubicTo(p1.x() + (p2.x() - p0.x()) / 6, c1y, p2.x() - (p3.x() - p1.x()) / 6, c2y, p2.x(), p2.y())
                area = QPainterPath(path); area.lineTo(pts[-1].x(), Hh); area.lineTo(pts[0].x(), Hh); area.closeSubpath()
                c = self._cache[k] = (clave, path, area, pts[-1].y(), vals[-1], list(s)[-1])
            _, path, area, y_fin, v_a, v_b = c
            x_fin = W - frac * dx                                       # donde queda la última muestra completa
            y_cab = yv(v_a + (v_b - v_a) * frac)                        # cabeza interpolada, en el borde derecho
            c1 = q(col); c1.setAlpha(105); c2 = q(col); c2.setAlpha(0)
            g = QLinearGradient(0, 0, 0, Hh); g.setColorAt(0, c1); g.setColorAt(1, c2)
            p.save(); p.translate(-frac * dx, 0)                        # toda la línea se desliza a la izquierda
            p.setPen(Qt.NoPen); p.setBrush(g); p.drawPath(area)
            p.setPen(QPen(q(col), 2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)); p.setBrush(Qt.NoBrush); p.drawPath(path)
            p.restore()
            p.setPen(Qt.NoPen); p.setBrush(g)
            p.drawPolygon([QPointF(x_fin, y_fin), QPointF(W, y_cab), QPointF(W, Hh), QPointF(x_fin, Hh)])
            p.setPen(QPen(q(col), 2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)); p.setBrush(Qt.NoBrush)
            p.drawLine(QPointF(x_fin, y_fin), QPointF(W, y_cab))
        f = QFont(); f.setPixelSize(10); p.setFont(f); p.setPen(q("muted"))
        p.drawText(QRectF(6, 3, 120, 14), Qt.AlignLeft, self.fmt(mx))
        p.drawText(QRectF(W - 66, Hh - 16, 60, 14), Qt.AlignRight, "ahora")
        p.drawText(QRectF(6, Hh - 16, 80, 14), Qt.AlignLeft, f"-{SEG_HIST} s")


class Nucleos(QWidget):
    """Una barra vertical por núcleo."""
    def __init__(self, n):
        super().__init__()
        self.v = [0.0] * n; self.obj = [0.0] * n
        self.setMinimumHeight(150)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

    def poner(self, v): self.obj = list(v)

    def animar(self, dt):
        k = 1 - math.exp(-dt * 11); cambio = False
        for i, o in enumerate(self.obj):
            d = o - self.v[i]
            if abs(d) < 0.04:
                if self.v[i] != o: self.v[i] = o; cambio = True
            else: self.v[i] += d * k; cambio = True
        if cambio: self.update()

    def paintEvent(self, _):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        n = len(self.v); W, Hh = self.width(), self.height() - 18
        gap = 8; bw = (W - gap * (n - 1)) / n
        f = QFont(); f.setPixelSize(10); p.setFont(f)
        for i, v in enumerate(self.v):
            x = i * (bw + gap)
            p.setPen(Qt.NoPen); p.setBrush(q("off")); p.drawRoundedRect(QRectF(x, 0, bw, Hh), 5, 5)
            h = max(4.0, Hh * v / 100)
            g = QLinearGradient(0, Hh, 0, Hh - h); c = color_uso(v)
            g.setColorAt(0, c.darker(140)); g.setColorAt(1, c)
            p.setBrush(g); p.drawRoundedRect(QRectF(x, Hh - h, bw, h), 5, 5)
            p.setPen(q("muted")); p.drawText(QRectF(x - 4, Hh + 3, bw + 8, 14), Qt.AlignHCenter, str(i + 1))


class Barra(QWidget):
    def __init__(self, base="acc"):
        super().__init__()
        self.v, self.obj, self.base = 0.0, 0.0, base
        self.setFixedHeight(10); self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

    def poner(self, v): self.obj = max(0.0, min(100.0, v))

    def animar(self, dt):
        d = self.obj - self.v
        if abs(d) < 0.04:
            if self.v != self.obj: self.v = self.obj; self.update()
            return
        self.v += d * (1 - math.exp(-dt * 11)); self.update()

    def paintEvent(self, _):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing); p.setPen(Qt.NoPen)
        p.setBrush(q("off")); p.drawRoundedRect(self.rect(), 5, 5)
        if self.v > 0:
            p.setBrush(color_uso(self.v, self.base))
            p.drawRoundedRect(QRectF(0, 0, max(10.0, self.width() * self.v / 100), self.height()), 5, 5)
