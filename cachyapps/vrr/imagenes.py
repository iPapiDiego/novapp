"""Portadas que Steam ya tiene en el disco e iconos de programas."""
import glob
from PySide6.QtCore import QRectF, QSize, Qt
from PySide6.QtGui import QIcon, QPainter, QPainterPath, QPixmap
from PySide6.QtWidgets import QApplication, QLabel

PREFERIDAS = ("library_600x900.jpg", "library_capsule.jpg", "header.jpg", "library_header.jpg")


def portada(steam, appid):
    base = f"{glob.escape(steam)}/appcache/librarycache/{appid}"
    for nombre in PREFERIDAS:
        hay = glob.glob(f"{base}/**/{nombre}", recursive=True)
        if hay: return hay[0]
    hay = glob.glob(f"{base}/*.jpg")
    return hay[0] if hay else None


def cuadro(ruta, ancho=44, alto=62):
    """La imagen recortada al centro y con esquinas redondeadas; None si no se puede abrir."""
    original = QPixmap(ruta) if ruta else QPixmap()
    if original.isNull(): return None
    k = QApplication.instance().devicePixelRatio(); w, h = round(ancho * k), round(alto * k)
    grande = original.scaled(w, h, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
    pix = QPixmap(w, h); pix.fill(Qt.transparent)
    p = QPainter(pix); p.setRenderHint(QPainter.Antialiasing)
    c = QPainterPath(); c.addRoundedRect(QRectF(0, 0, w, h), 8 * k, 8 * k); p.setClipPath(c)
    p.drawPixmap((w - grande.width()) // 2, (h - grande.height()) // 2, grande); p.end()
    pix.setDevicePixelRatio(k)
    l = QLabel(); l.setFixedSize(ancho, alto); l.setPixmap(pix)
    return l


def de_programa(icono, lado=44):
    """Icono de un programa del menú; None si el tema no lo tiene."""
    i = QIcon(icono) if icono.startswith("/") else QIcon.fromTheme(icono)
    pix = i.pixmap(QSize(lado - 8, lado - 8), QApplication.instance().devicePixelRatio())
    if pix.isNull(): return None
    l = QLabel(); l.setFixedSize(lado, lado); l.setAlignment(Qt.AlignCenter); l.setPixmap(pix)
    return l
