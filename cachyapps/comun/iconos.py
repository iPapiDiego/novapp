"""Iconos de línea propios, pintados en el color que haga falta."""
from PySide6.QtCore import QByteArray, QRectF, Qt
from PySide6.QtGui import QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QApplication
from .tema import C

TRAZOS = {
    "caja": "M3 8l9-5 9 5v8l-9 5-9-5z M3 8l9 5 9-5 M12 13v8",
    "llama": "M12 3c1 4 6 6 6 11a6 6 0 0 1-12 0c0-3 2-4 3-6 1 1 1 2 2 3 2-2 2-5 1-8z",
    "rayo": "M13 2L4 14h7l-1 8 9-12h-7z",
    "estrella": "M12 3l2.7 5.8 6.3.7-4.7 4.3 1.3 6.2-5.6-3.2-5.6 3.2 1.3-6.2L3 9.5l6.3-.7z",
    "bajar": "M12 4v11 M7 11l5 5 5-5 M5 20h14",
    "papelera": "M4 7h16 M10 4h4 M6 7l1 13h10l1-13 M10 11v5 M14 11v5",
    "enlace": "M14 4h6v6 M20 4l-9 9 M19 14v6H4V5h6",
    "refrescar": "M20 11a8 8 0 1 0-1.5 5.5 M20 5v6h-6",
    "disco": "M4 6c0-4 16-4 16 0s-16 4-16 0v12c0 4 16 4 16 0V6 M4 12c0 4 16 4 16 0",
    "subir": "M12 20V6 M6 12l6-6 6 6",
    "notas": "M6 3h9l4 4v14H6z M14 3v5h5 M9 12h7 M9 16h7",
    "izquierda": "M15 5l-7 7 7 7",
    "derecha": "M9 5l7 7-7 7",
    "pantalla": "M3 5h18v12H3z M8 21h8 M12 17v4",
    "mando": "M7 7h10a5 5 0 0 1 4 8c-1 3-3 3-5 0H8c-2 3-4 3-5 0a5 5 0 0 1 4-8z M8 10v3 M6.5 11.5h3 M16 11h.01",
    "copiar": "M9 9h11v11H9z M5 15H4V4h11v1",
    "bien": "M5 13l4 4 10-10",
    "audifonos": "M4 15v-3a8 8 0 0 1 16 0v3 M4 14h3v6H5a1 1 0 0 1-1-1z M20 14h-3v6h2a1 1 0 0 0 1-1z",
    "sonido": "M4 9h4l5-4v14l-5-4H4z M17 9a4 4 0 0 1 0 6",
    "equis": "M6 6l12 12 M18 6L6 18",
}


def pixmap(nombre, color="muted", lado=18, escala=None):
    escala = escala or QApplication.instance().devicePixelRatio()
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="{C.get(color, color)}" '
           f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="{TRAZOS[nombre]}"/></svg>')
    pix = QPixmap(round(lado * escala), round(lado * escala)); pix.fill(Qt.transparent)
    p = QPainter(pix); QSvgRenderer(QByteArray(svg.encode())).render(p, QRectF(0, 0, pix.width(), pix.height())); p.end()
    pix.setDevicePixelRatio(escala)
    return pix


def qicono(nombre, color="muted", lado=18):
    return QIcon(pixmap(nombre, color, lado))
