"""Páginas Latencia y Estado."""
import subprocess
from PySide6.QtCore import QTimer, Qt
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QScrollArea, QVBoxLayout, QWidget
from ..comun.tema import C
from ..comun.widgets import card
from .calidad import reiniciar_audio
from .graficos import Chips, Escala, Icono, etiqueta, pill
from .sistema import BUFERES, ajuste_pw, bufer_actual, flujos, khz, latencia, lista, pactl, volumen


# ---------------------------------------------------------------- página Latencia
class PaginaLatencia(QWidget):
    def __init__(self, ventana):
        super().__init__()
        self.v = ventana
        lay = QVBoxLayout(self); lay.setContentsMargins(26, 22, 26, 22); lay.setSpacing(16)
        h = QLabel("Latencia"); h.setObjectName("h1"); lay.addWidget(h)
        c = card(); cl = QVBoxLayout(c); cl.setContentsMargins(24, 20, 24, 20); cl.setSpacing(14)
        self.grande = QLabel("—"); self.grande.setObjectName("grande")
        cl.addWidget(self.grande)
        self.det = etiqueta(""); cl.addWidget(self.det)
        self.escala = Escala(); cl.addWidget(self.escala)
        lay.addWidget(c)
        c2 = card(); c2l = QVBoxLayout(c2); c2l.setContentsMargins(24, 20, 24, 20); c2l.setSpacing(12)
        t = QLabel("Tamaño del búfer"); t.setObjectName("h2"); c2l.addWidget(t)
        self.rate = ajuste_pw("clock.rate") or 192000
        self.chips = Chips([(n, ("Auto" if n == 0 else f"{n}\n{n / self.rate * 1000:.1f} ms")) for n in BUFERES], 5)
        for b in self.chips.g.buttons(): b.setMinimumHeight(54)
        c2l.addWidget(self.chips)
        c2l.addWidget(etiqueta("Un búfer pequeño reduce el retraso entre lo que pasa en el juego y lo que oyes, pero si el PC va "
                               "justo aparecen chasquidos. Competitivo: 256 o 512. Música y video: 1024 o más. «Auto» deja que "
                               "PipeWire elija según cada app."))
        lay.addWidget(c2)
        lay.addStretch()
        pie = QHBoxLayout(); self.msg = QLabel(""); self.msg.setObjectName("muted")
        b = QPushButton("Aplicar latencia"); b.setObjectName("primario"); b.clicked.connect(self.aplicar)
        pie.addWidget(self.msg, 1); pie.addWidget(b); lay.addLayout(pie)
        self.chips.poner(bufer_actual()); self.refrescar()

    def refrescar(self):
        qn, r = ajuste_pw("clock.quantum"), ajuste_pw("clock.rate")
        if qn and r:
            ms = qn / r * 1000
            self.grande.setText(f"{ms:.1f} ms"); self.det.setText(f"{qn} muestras a {khz(r)}")
            marcas = [(n / r * 1000, str(n)) for n in BUFERES if n]
            self.escala.poner(ms, marcas, None)
        else:
            self.grande.setText("—")

    def aplicar(self):
        latencia(self.chips.valor() or 0)
        reiniciar_audio()
        self.v.refrescar_todo()
        self.msg.setText("✓ Aplicado"); self.msg.setStyleSheet(f"color: {C['grn']}; font-weight: 600;")
        QTimer.singleShot(5000, lambda: self.msg.setText(""))


# ---------------------------------------------------------------- página Estado
class Fila(QWidget):
    def __init__(self, tipo, nombre, detalle, estado, vol):
        super().__init__()
        lay = QHBoxLayout(self); lay.setContentsMargins(0, 6, 0, 6); lay.setSpacing(12)
        lay.addWidget(Icono(tipo, 34, "acc2" if tipo == "altavoz" else "acc"))
        tt = QVBoxLayout(); tt.setSpacing(0)
        n = QLabel(nombre); n.setObjectName("h2"); n.setStyleSheet("font-size: 10.5pt;")
        tt.addWidget(n); tt.addWidget(etiqueta(detalle)); lay.addLayout(tt, 1)
        if estado:
            lay.addWidget(pill(estado, estado == "Activo"))
        v = QLabel(vol); v.setObjectName("muted"); v.setMinimumWidth(56); v.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        lay.addWidget(v)


class PaginaEstado(QWidget):
    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self); lay.setContentsMargins(26, 22, 26, 22); lay.setSpacing(12)
        h = QLabel("Estado"); h.setObjectName("h1"); lay.addWidget(h)
        self.sc = QScrollArea(); self.sc.setWidgetResizable(True); self.sc.setFrameShape(QFrame.NoFrame)
        self.cont = QWidget(); self.cl = QVBoxLayout(self.cont); self.cl.setContentsMargins(0, 0, 8, 0); self.cl.setSpacing(14)
        self.sc.setWidget(self.cont); lay.addWidget(self.sc, 1)
        bl = QHBoxLayout()
        for texto, fn in (("Mezclador por app", lambda: subprocess.Popen(["pavucontrol"], stderr=subprocess.DEVNULL)),
                          ("Ajustes de sonido de KDE", lambda: subprocess.Popen(["systemsettings", "kcm_pulseaudio"], stderr=subprocess.DEVNULL)),
                          ("Reiniciar audio", self.reiniciar)):
            b = QPushButton(texto); b.clicked.connect(fn); bl.addWidget(b)
        bl.addStretch(); lay.addLayout(bl)
        self.firma = None

    def reiniciar(self):
        reiniciar_audio(); self.firma = None; self.refrescar()

    def refrescar(self):
        r, qn = ajuste_pw("clock.rate"), ajuste_pw("clock.quantum")
        grupos = []
        for titulo, tipo, kind in (("Salidas", "sinks", "altavoz"), ("Entradas", "sources", "microfono")):
            defecto = pactl("get-default-" + ("sink" if tipo == "sinks" else "source")).strip()
            filas = [(kind, d["description"] + ("  ★" if d["name"] == defecto else ""),
                      d["sample_specification"].upper().replace("HZ", " Hz"),
                      "Activo" if d["state"] == "RUNNING" else "En espera",
                      "Silenc." if d["mute"] else f"{volumen(d)} %") for d in lista(tipo)]
            grupos.append((titulo, filas))
        for titulo, tipo, kind in (("Apps reproduciendo", "sink-inputs", "altavoz"), ("Apps grabando", "source-outputs", "microfono")):
            filas = []
            for x in flujos(tipo):
                pr = x.get("properties", {})
                filas.append((kind, pr.get("application.name") or pr.get("media.name") or "?",
                              x.get("sample_specification", "").upper().replace("HZ", " Hz"), "", f"{volumen(x)} %"))
            grupos.append((titulo, filas))
        firma = (r, qn, tuple((t, tuple(f)) for t, f in grupos))
        if firma == self.firma: return
        self.firma = firma
        while self.cl.count():
            it = self.cl.takeAt(0)
            if it.widget(): it.widget().deleteLater()
        top = card(); tl = QVBoxLayout(top); tl.setContentsMargins(22, 16, 22, 16)
        t = QLabel(f"PipeWire · reloj {khz(r) if r else '—'} · búfer {qn or '—'} muestras" + (f" ({qn / r * 1000:.1f} ms)" if qn and r else ""))
        t.setObjectName("h2"); tl.addWidget(t); self.cl.addWidget(top)
        for titulo, filas in grupos:
            c = card(); l = QVBoxLayout(c); l.setContentsMargins(22, 16, 22, 14); l.setSpacing(0)
            tt = QLabel(titulo.upper()); tt.setObjectName("muted"); tt.setStyleSheet("letter-spacing: 1px; font-weight: 700;")
            l.addWidget(tt)
            if not filas: l.addWidget(etiqueta("   Ninguna ahora mismo"))
            for f in filas: l.addWidget(Fila(*f))
            self.cl.addWidget(c)
        self.cl.addStretch()
