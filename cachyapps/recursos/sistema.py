"""Páginas Discos y Red."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout
from ..comun.tema import C
from ..comun.widgets import card, lbl
from .bloques import Dato, Pagina, Velocidades, fila_datos
from .datos import fb, fv
from .graficos import Barra, Grafica


# ---------------------------------------------------------------- Discos
class PaginaDiscos(Pagina):
    def __init__(self, m):
        super().__init__("Discos")
        c = card(); cl = QVBoxLayout(c); cl.setContentsMargins(22, 18, 22, 16); cl.setSpacing(8)
        cab = QHBoxLayout(); self.v = Velocidades("Lectura", "acc", "Escritura", "yel")
        cab.addWidget(self.v); self.graf = Grafica([m.dr, m.dw], ["acc", "yel"], auto=True, fmt=fv, minimo=1e6, alto=150)
        cab.addWidget(self.graf, 1); cl.addLayout(cab); self.lay.addWidget(c, 2)
        self.contenedor = QVBoxLayout(); self.contenedor.setSpacing(12); self.lay.addLayout(self.contenedor)
        self.tarjetas = {}
        self.lay.addStretch()

    def actualizar(self, m):
        self.v.poner(fv(m.v_dr), fv(m.v_dw))
        for punto, nombre, dev, uso in m.discos():
            if punto not in self.tarjetas:
                c = card(); l = QVBoxLayout(c); l.setContentsMargins(22, 14, 22, 14); l.setSpacing(6)
                cab = QHBoxLayout(); t = QLabel(nombre); t.setObjectName("h2"); sub = lbl(f"{punto}   ·   {dev}")
                info = lbl(""); info.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
                cab.addWidget(t); cab.addWidget(sub); cab.addStretch(); cab.addWidget(info); l.addLayout(cab)
                b = Barra(); l.addWidget(b); self.contenedor.addWidget(c); self.tarjetas[punto] = (b, info)
            b, info = self.tarjetas[punto]
            b.poner(uso.percent); info.setText(f"{fb(uso.used)} de {fb(uso.total)}  ·  {uso.percent:.0f}%  ·  libre {fb(uso.free)}")


# ---------------------------------------------------------------- Red
class PaginaRed(Pagina):
    def __init__(self, m):
        super().__init__("Red")
        c = card(); cl = QVBoxLayout(c); cl.setContentsMargins(22, 18, 22, 16); cl.setSpacing(10)
        fila = QHBoxLayout(); self.dn = QLabel("↓ —"); self.dn.setObjectName("grande"); self.dn.setStyleSheet(f"color: {C['acc2']};")
        self.upl = QLabel("↑ —"); self.upl.setObjectName("grande"); self.upl.setStyleSheet(f"color: {C['rosa']};")
        fila.addWidget(self.dn); fila.addSpacing(30); fila.addWidget(self.upl); fila.addStretch(); cl.addLayout(fila)
        self.graf = Grafica([m.down, m.up], ["acc2", "rosa"], auto=True, fmt=fv, minimo=100e3, alto=190)
        cl.addWidget(self.graf, 1); self.lay.addWidget(c, 2)
        self.d = [Dato(t) for t in ("Conexión", "Dirección IP", "Velocidad del enlace")]
        self.d2 = [Dato(t) for t in ("Recibido (desde el arranque)", "Enviado (desde el arranque)")]
        fila_datos(*self.d, lay=self.lay); fila_datos(*self.d2, lay=self.lay)
        self.lay.addStretch()

    def actualizar(self, m):
        self.dn.setText("↓ " + fv(m.v_down)); self.upl.setText("↑ " + fv(m.v_up))
        nic = m.interfaz_activa()
        if nic:
            nombre, ip, vel = nic
            self.d[0].poner(nombre); self.d[1].poner(ip or "—"); self.d[2].poner(f"{vel} Mb/s" if vel else "—")
        self.d2[0].poner(fb(m.net_tot[0])); self.d2[1].poner(fb(m.net_tot[1]))
