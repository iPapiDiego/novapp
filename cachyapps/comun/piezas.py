"""Piezas con icono que comparten las apps."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QPushButton
from .iconos import pixmap, qicono
from .tema import q


def baldosa(icono, color, lado=40):
    """Icono sobre un cuadro del mismo color, muy suave."""
    c = q(color); l = QLabel(); l.setFixedSize(lado, lado); l.setAlignment(Qt.AlignCenter)
    l.setStyleSheet(f"background: rgba({c.red()},{c.green()},{c.blue()},36); border-radius: {lado // 3}px;")
    l.setPixmap(pixmap(icono, color, lado // 2))
    return l


def boton(texto, icono, al_pulsar, principal=False, color=None):
    b = QPushButton(texto); b.setCursor(Qt.PointingHandCursor)
    if principal: b.setObjectName("primario")
    b.setIcon(qicono(icono, color or ("#06201c" if principal else "text")))
    b.clicked.connect(lambda _=False: al_pulsar())
    return b
