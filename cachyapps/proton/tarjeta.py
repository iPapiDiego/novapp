"""Piezas de la lista: tarjeta de versión y casilla de resumen."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QVBoxLayout
from ..comun.iconos import pixmap, qicono
from ..comun.tema import C, q
from ..comun.widgets import card, lbl

# color e icono de cada variante
ASPECTO = {"ge": ("mor", "llama"), "cachyos": ("acc", "rayo"), "dw": ("rosa", "estrella"), "mias": ("acc2", "caja")}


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


def tarjeta(titulo, detalle, aspecto, etiqueta="", botones=()):
    color, icono = aspecto
    f = card(); h = QHBoxLayout(f); h.setContentsMargins(14, 12, 14, 12); h.setSpacing(14)
    h.addWidget(baldosa(icono, color))
    textos = QVBoxLayout(); textos.setSpacing(3)
    arriba = QHBoxLayout(); arriba.addWidget(lbl(titulo, "h2"))
    if etiqueta:
        e = lbl(etiqueta, "pill"); e.setStyleSheet(f"color: {C[color]};"); arriba.addWidget(e)
    arriba.addStretch(); textos.addLayout(arriba); textos.addWidget(lbl(detalle, wrap=True))
    h.addLayout(textos, 1)
    for b in botones: h.addWidget(b)
    return f


def resumen(valor, texto, icono, color):
    f = card(); h = QHBoxLayout(f); h.setContentsMargins(14, 12, 14, 12); h.setSpacing(12)
    h.addWidget(baldosa(icono, color))
    v = QVBoxLayout(); v.setSpacing(0); v.addWidget(lbl(valor, "grande")); v.addWidget(lbl(texto)); h.addLayout(v, 1)
    return f
