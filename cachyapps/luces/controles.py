"""Barra de carga, tarjeta de aparato y paleta."""
from PySide6.QtCore import QPointF, QRectF, QTimer, Qt, Signal
from PySide6.QtGui import QColor, QLinearGradient, QPainter, QPen, QPixmap, QRadialGradient
from PySide6.QtWidgets import QFrame, QWidget
from ..comun.tema import C
from .fichas import EFECTOS, ruta_foto


CON_VELOCIDAD, CON_BRILLO, COLOR_LED, COLOR_MODO = 1, 16, 32, 64


class Cargador(QWidget):
    """Círculo que gira + barra de avance."""
    def __init__(self):
        super().__init__(); self.setFixedHeight(58)
        self.meta, self.valor, self.texto, self.giro = 4, 0.0, "Conectando con OpenRGB", 0
        self.t = QTimer(self); self.t.timeout.connect(self.paso); self.t.start(16)

    def poner(self, meta, texto):
        if meta >= self.meta: self.meta, self.texto = meta, texto

    def empezar(self):
        self.meta, self.valor, self.texto = 4, 0.0, "Conectando con OpenRGB"; self.t.start(16); self.show()

    def terminar(self):
        self.t.stop(); self.hide()

    def paso(self):
        self.giro = (self.giro + 6) % 360; self.valor += (self.meta - self.valor) * 0.08; self.update()

    def paintEvent(self, _):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing); w, h = self.width(), self.height()
        p.setPen(Qt.NoPen); p.setBrush(QColor(C["card"])); p.drawRoundedRect(QRectF(0, 0, w, h), 14, 14)
        r = QRectF(16, 14, 28, 28)
        p.setPen(QPen(QColor(C["chip"]), 4)); p.drawEllipse(r)
        p.setPen(QPen(QColor(C["acc"]), 4, Qt.SolidLine, Qt.RoundCap)); p.drawArc(r, -self.giro * 16, 100 * 16)
        p.setPen(QColor(C["text"])); p.drawText(QRectF(58, 9, w - 130, 22), Qt.AlignVCenter, self.texto + "…")
        p.setPen(QColor(C["muted"])); p.drawText(QRectF(w - 70, 9, 54, 22), Qt.AlignRight | Qt.AlignVCenter, f"{self.valor:.0f}%")
        p.setPen(Qt.NoPen); p.setBrush(QColor(C["chip"])); p.drawRoundedRect(QRectF(58, 37, w - 74, 6), 3, 3)
        p.setBrush(QColor(C["acc"])); p.drawRoundedRect(QRectF(58, 37, (w - 74) * self.valor / 100, 6), 3, 3)


class Tarjeta(QFrame):
    """Un aparato: foto, nombre, modelo, color y efecto. Se marca para elegirlo."""
    pulsada = Signal()
    foto_pedida = Signal()

    def __init__(self, g, elegida):
        super().__init__(); self.g, self.elegida = g, elegida
        a = g["miembros"][0]
        r = ruta_foto(a["foto"]) if a["foto"] else ""
        self.pix = QPixmap(r) if r else QPixmap()
        self.setFixedHeight(232); self.setCursor(Qt.PointingHandCursor)
        self.setToolTip("Clic: elegir o quitar · Clic derecho: cambiar la foto")

    def mousePressEvent(self, e):
        (self.foto_pedida if e.button() == Qt.RightButton else self.pulsada).emit()

    def paintEvent(self, _):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing); p.setRenderHint(QPainter.SmoothPixmapTransform)
        a = self.g["miembros"][0]; w, h = self.width(), self.height()
        p.setPen(QPen(QColor(C["acc"]), 2) if self.elegida else Qt.NoPen); p.setBrush(QColor(C["card"]))
        p.drawRoundedRect(QRectF(1, 1, w - 2, h - 2), 18, 18)
        marco = QRectF(10, 10, w - 20, 138)
        fondo = QLinearGradient(marco.topLeft(), marco.bottomLeft())
        fondo.setColorAt(0, QColor("#2b2b35")); fondo.setColorAt(1, QColor("#141418"))
        p.setPen(Qt.NoPen); p.setBrush(fondo); p.drawRoundedRect(marco, 12, 12)
        luz = QColor(a["color"])
        if luz.value() < 30: luz = QColor("#8a8a9a")                      # apagado: luz neutra de estudio
        halo = QRadialGradient(marco.center().x(), marco.bottom(), marco.width() * 0.55)
        luz.setAlpha(95); halo.setColorAt(0, luz); luz.setAlpha(0); halo.setColorAt(1, luz)
        p.setBrush(halo); p.drawRoundedRect(marco, 12, 12)
        if self.pix.isNull():
            f = p.font(); f.setPointSizeF(34); f.setBold(True); p.setFont(f); p.setPen(QColor("#6a6a78"))
            p.drawText(marco, Qt.AlignCenter, self.g["nombre"][:1].upper())
        else:
            dpr = self.devicePixelRatioF()                                # nítido con la escala al 150 %
            caja = marco.adjusted(14, 10, -14, -12)
            im = self.pix.scaled((caja.size() * dpr).toSize(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
            im.setDevicePixelRatio(dpr)
            aw, ah = im.width() / dpr, im.height() / dpr
            suelo = QRadialGradient(0, 0, 1); suelo.setColorAt(0, QColor(0, 0, 0, 170)); suelo.setColorAt(1, QColor(0, 0, 0, 0))
            p.save(); p.translate(marco.center().x(), caja.center().y() + ah / 2); p.scale(aw * 0.5, 7)
            p.setBrush(suelo); p.drawEllipse(QPointF(0, 0), 1, 1); p.restore()
            p.drawPixmap(QPointF(caja.center().x() - aw / 2, caja.center().y() - ah / 2), im)
        casilla = QRectF(w - 40, 18, 22, 22)
        p.setPen(QPen(QColor("#ffffff"), 1.5)); p.setBrush(QColor(C["acc"]) if self.elegida else QColor(0, 0, 0, 120))
        p.drawEllipse(casilla)
        if self.elegida:
            p.setPen(QPen(QColor("#06201c"), 2.5))
            p.drawPolyline([QPointF(w - 34, 29), QPointF(w - 30, 33), QPointF(w - 23, 25)])
        ancho = w - 32
        f = p.font(); f.setPointSizeF(11); f.setBold(True); p.setFont(f); p.setPen(QColor(C["text"]))
        p.drawText(QRectF(16, 155, ancho, 22), Qt.AlignVCenter, self.g["nombre"])
        f.setPointSizeF(8.5); f.setBold(False); p.setFont(f); p.setPen(QColor(C["muted"]))
        p.drawText(QRectF(16, 177, ancho, 18), Qt.AlignVCenter, p.fontMetrics().elidedText(a["modelo"], Qt.ElideRight, ancho))
        x = 16
        for m in self.g["miembros"]:
            p.setPen(QPen(QColor("#66666f"), 1)); p.setBrush(QColor(m["color"])); p.drawEllipse(QRectF(x, 204, 14, 14)); x += 19
        p.setPen(QColor(C["muted"])); p.drawText(QRectF(x + 4, 201, w - x - 16, 20), Qt.AlignVCenter, EFECTOS.get(a["modo"], a["modo"]))


class Paleta(QWidget):
    """Matiz en horizontal, intensidad del color en vertical."""
    elegido = Signal(str)

    def __init__(self):
        super().__init__(); self.setFixedHeight(130); self.setCursor(Qt.CrossCursor); self.punto = None

    def paintEvent(self, _):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing); p.setPen(Qt.NoPen)
        r = QRectF(self.rect())
        g = QLinearGradient(0, 0, r.width(), 0)
        for k in range(7): g.setColorAt(k / 6, QColor.fromHsvF((k / 6) % 1, 1, 1))
        p.setBrush(g); p.drawRoundedRect(r, 10, 10)
        g = QLinearGradient(0, 0, 0, r.height()); g.setColorAt(0, QColor(255, 255, 255, 0)); g.setColorAt(1, QColor("white"))
        p.setBrush(g); p.drawRoundedRect(r, 10, 10)
        if self.punto:
            p.setBrush(Qt.NoBrush); p.setPen(QPen(QColor("black"), 2)); p.drawEllipse(self.punto, 7, 7)

    def _color(self, pos):
        x = max(0.0, min(1.0, pos.x() / max(1, self.width()))); y = max(0.0, min(1.0, pos.y() / max(1, self.height())))
        self.punto = QPointF(x * self.width(), y * self.height()); self.update()
        return QColor.fromHsvF(min(x, 0.999), 1 - y, 1).name()

    def mousePressEvent(self, e): self._color(e.position())
    def mouseMoveEvent(self, e): self._color(e.position())
    def mouseReleaseEvent(self, e): self.elegido.emit(self._color(e.position()))
