"""Página Calidad."""
import subprocess, time
from PySide6.QtCore import QTimer, Qt
from PySide6.QtWidgets import QApplication, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget
from ..comun.tema import C
from ..comun.widgets import card
from .graficos import Chips, Icono, etiqueta
from .sistema import DEVS, NOTAS, REMUESTREO, actual, calidad_remuestreo_actual, escribir, khz, reloj


def reiniciar_audio(esperar=True):
    QApplication.setOverrideCursor(Qt.WaitCursor)
    subprocess.run(["systemctl", "--user", "restart", "pipewire", "pipewire-pulse", "wireplumber"])
    if esperar:
        for _ in range(20):
            time.sleep(0.3)
            if all(actual(d) for d in DEVS.values()): break
    QApplication.restoreOverrideCursor()


# ---------------------------------------------------------------- página Calidad
class PaginaCalidad(QWidget):
    def __init__(self, ventana):
        super().__init__()
        self.v = ventana
        lay = QVBoxLayout(self); lay.setContentsMargins(26, 22, 26, 22); lay.setSpacing(16)
        h = QLabel("Calidad de audio"); h.setObjectName("h1"); lay.addWidget(h)
        self.ui = {}
        cols = QHBoxLayout(); cols.setSpacing(16)
        for k, d in DEVS.items():
            c = card(); cl = QVBoxLayout(c); cl.setContentsMargins(22, 20, 22, 20); cl.setSpacing(12)
            cab = QHBoxLayout(); cab.setSpacing(12)
            tt = QVBoxLayout(); tt.setSpacing(2)
            t = QLabel(d["nombre"]); t.setObjectName("h2")
            ahora = etiqueta("")
            tt.addWidget(t); tt.addWidget(ahora)
            cab.addWidget(Icono(d["icono"], 40)); cab.addLayout(tt, 1); cl.addLayout(cab)
            cl.addWidget(etiqueta("Profundidad de bits"))
            bits = Chips([(b, f"{b} bits") for b in d["bits"]], 3); cl.addWidget(bits)
            cl.addWidget(etiqueta("Frecuencia de muestreo"))
            rates = Chips([(r, khz(r) + (" ★" if r == d["rec"][1] else "")) for r in d["rates"]], 4)
            for i, r in enumerate(d["rates"]):
                if r in NOTAS: rates.g.button(i).setToolTip(NOTAS[r])
            cl.addWidget(rates)
            cl.addStretch()
            cols.addWidget(c, 1); self.ui[k] = (bits, rates, ahora)
        lay.addLayout(cols)
        c = card(); cl = QVBoxLayout(c); cl.setContentsMargins(22, 18, 22, 18); cl.setSpacing(10)
        t = QLabel("Sistema de audio"); t.setObjectName("h2"); cl.addWidget(t)
        cl.addWidget(etiqueta("Calidad de remuestreo: lo que no está a la frecuencia del DAC se convierte. «Máxima» usa más CPU y suena mejor."))
        self.rem = Chips([(q_, n) for q_, n in REMUESTREO], 4); cl.addWidget(self.rem)
        lay.addWidget(c)
        lay.addStretch()
        pie = QHBoxLayout()
        self.msg = QLabel(""); self.msg.setObjectName("muted")
        b_rec = QPushButton("Recomendado"); b_ok = QPushButton("Aplicar"); b_ok.setObjectName("primario")
        b_rec.clicked.connect(self.recomendado); b_ok.clicked.connect(self.aplicar)
        pie.addWidget(self.msg, 1); pie.addWidget(b_rec); pie.addWidget(b_ok)
        lay.addLayout(pie)
        lay.addWidget(etiqueta("Al aplicar, el sonido se corta ~2 segundos. Si una app ya estaba sonando, reábrela."))
        self.cargar()

    def cargar(self):
        for k, d in DEVS.items():
            bits, rates, _ = self.ui[k]
            a = actual(d); b, r = a if a else d["rec"]
            bits.poner(b); rates.poner(r)
        self.rem.poner(calidad_remuestreo_actual())
        self.refrescar()

    def refrescar(self):
        for k, d in DEVS.items():
            a = actual(d)
            self.ui[k][2].setText(f"En uso ahora: {a[0]} bits · {khz(a[1])}" if a else "Dispositivo no conectado")

    def recomendado(self):
        for k, d in DEVS.items():
            self.ui[k][0].poner(d["rec"][0]); self.ui[k][1].poner(d["rec"][1])
        self.rem.poner(14)

    def aplicar(self):
        for k, d in DEVS.items():
            b, r = self.ui[k][0].valor(), self.ui[k][1].valor()
            if b and r: escribir(d, b, r)
        r = (self.ui["salida"][1].valor() if "salida" in self.ui else 0) or 48000
        reloj(r, self.rem.valor() or 14)
        reiniciar_audio()
        self.v.refrescar_todo()
        self.msg.setText("✓ Aplicado")
        self.msg.setStyleSheet(f"color: {C['grn']}; font-weight: 600;")
        QTimer.singleShot(5000, lambda: self.msg.setText(""))
