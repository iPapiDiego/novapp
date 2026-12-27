"""Panel de la descarga en curso y de su resultado."""
import time
from PySide6.QtCore import Signal
from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout
from ..comun.animacion import Anillo, aparecer
from ..comun.widgets import card, lbl
from .tarjeta import boton


class Panel(object):
    """Envuelve una tarjeta: anillo, nombre, velocidad y cancelar."""
    def __init__(self, al_cancelar):
        self.caja = card(); h = QHBoxLayout(self.caja); h.setContentsMargins(14, 10, 14, 10); h.setSpacing(14)
        self.anillo = Anillo(46); h.addWidget(self.anillo)
        v = QVBoxLayout(); v.setSpacing(2); self.titulo = lbl("", "h2"); self.estado = lbl("", wrap=True)
        v.addWidget(self.titulo); v.addWidget(self.estado); h.addLayout(v, 1)
        self.b_cancelar = boton("Cancelar", "equis", al_cancelar); h.addWidget(self.b_cancelar)
        self.caja.hide(); self.peso = 0; self.inicio = 0

    def empezar(self, nombre, peso):
        self.peso, self.inicio = peso, time.monotonic()
        self.titulo.setText(nombre); self.estado.setText("Preparando…")
        self.anillo.parte = None; self.anillo.show(); self.b_cancelar.show(); self.caja.show(); aparecer(self.caja)

    def avance(self, texto, parte):
        self.anillo.parte = parte
        if parte is None: return self.estado.setText(f"{texto}… suele tardar un minuto")
        hecho, seg = parte * self.peso, time.monotonic() - self.inicio
        extra = ""
        if seg > 1.5 and hecho:
            vel = hecho / seg; falta = (self.peso - hecho) / vel
            extra = f" · {vel / 1e6:.1f} MB/s · quedan " + (f"{falta / 60:.0f} min" if falta > 90 else f"{falta:.0f} s")
        self.estado.setText(f"{texto}: {hecho / 1e6:.0f} de {self.peso / 1e6:.0f} MB{extra}")

    def terminar(self, titulo, texto):
        self.titulo.setText(titulo); self.estado.setText(texto)
        self.anillo.hide(); self.b_cancelar.hide(); self.caja.show()
