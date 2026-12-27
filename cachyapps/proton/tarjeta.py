"""Piezas de la lista: tarjeta de versión y casilla de resumen."""
from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout
from ..comun.piezas import baldosa, boton
from ..comun.tema import C
from ..comun.widgets import card, lbl

# color e icono de cada variante
ASPECTO = {"ge": ("mor", "llama"), "cachyos": ("acc", "rayo"), "dw": ("rosa", "estrella"), "mias": ("acc2", "caja")}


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
