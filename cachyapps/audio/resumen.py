"""Página Resumen."""
from PySide6.QtCore import QTimer, Qt
from PySide6.QtWidgets import QComboBox, QFrame, QHBoxLayout, QLabel, QSlider, QVBoxLayout, QWidget
from ..comun.tema import C
from .captura import Captador
from .graficos import BotonSilencio, Espectro, Icono, Medidor, etiqueta, pill
from .sistema import (REMUESTREO, ajuste_pw, calidad_remuestreo_actual, etiqueta_calidad, khz, lista, pactl,
    parse_spec, volumen)


# ---------------------------------------------------------------- tarjeta de dispositivo (página Resumen)
class TarjetaDispositivo(QFrame):
    def __init__(self, tipo):
        super().__init__()
        self.setObjectName("card")
        self.tipo = tipo                                  # "sinks" | "sources"
        self.s = "sink" if tipo == "sinks" else "source"
        self.cap = Captador()
        lay = QVBoxLayout(self); lay.setContentsMargins(22, 20, 22, 20); lay.setSpacing(14)
        cab = QHBoxLayout(); cab.setSpacing(14)
        self.icono = Icono("auriculares" if tipo == "sinks" else "microfono")
        tit = QVBoxLayout(); tit.setSpacing(2)
        self.titulo = QLabel("—"); self.titulo.setObjectName("h2")
        self.sub = etiqueta("Salida · por defecto" if tipo == "sinks" else "Entrada · por defecto")
        tit.addWidget(self.titulo); tit.addWidget(self.sub)
        self.estado = QLabel("●"); self.estado.setObjectName("muted")
        cab.addWidget(self.icono); cab.addLayout(tit, 1); cab.addWidget(self.estado, 0, Qt.AlignTop)
        lay.addLayout(cab)
        ins = QHBoxLayout(); ins.setSpacing(8)
        self.p_bits, self.p_rate, self.p_ch = pill("—"), pill("—"), pill("—")
        self.p_tag = pill("", True); self.p_tag.hide()
        for w in (self.p_bits, self.p_rate, self.p_ch, self.p_tag): ins.addWidget(w)
        ins.addStretch()
        lay.addLayout(ins)
        self.espectro = Espectro(); lay.addWidget(self.espectro, 1)
        self.medidor = Medidor(); lay.addWidget(self.medidor)
        self.cap.datos.connect(self._datos)
        vol = QHBoxLayout(); vol.setSpacing(12)
        self.mute = BotonSilencio()
        self.sl = QSlider(Qt.Horizontal); self.sl.setRange(0, 150)
        self.lbl_v = QLabel("0 %"); self.lbl_v.setMinimumWidth(50); self.lbl_v.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        vol.addWidget(self.mute); vol.addWidget(self.sl, 1); vol.addWidget(self.lbl_v)
        lay.addLayout(vol)
        self.cb = QComboBox(); lay.addWidget(self.cb)
        self.cb.activated.connect(self.elegir)
        self.sl.valueChanged.connect(self.mover)
        self.mute.toggled.connect(self.silenciar)
        self.pend = QTimer(self); self.pend.setSingleShot(True); self.pend.setInterval(60)
        self.pend.timeout.connect(self.aplicar_volumen)
        self.defecto = ""

    def _datos(self, l, r, bandas):
        self.medidor.poner(l, r); self.espectro.poner(bandas)

    def por_defecto(self): return pactl(f"get-default-{self.s}").strip()

    def refrescar(self, capturar=True):
        devs = lista(self.tipo); defecto = self.por_defecto(); self.defecto = defecto
        d = next((x for x in devs if x["name"] == defecto), None)
        if not self.sl.isSliderDown():
            for w in (self.cb, self.sl, self.mute): w.blockSignals(True)
            self.cb.clear()
            for x in devs: self.cb.addItem(x["description"], x["name"])
            i = self.cb.findData(defecto)
            if i >= 0: self.cb.setCurrentIndex(i)
            if d:
                self.sl.setValue(volumen(d)); self.lbl_v.setText(f"{volumen(d)} %"); self.mute.setChecked(bool(d["mute"]))
            for w in (self.cb, self.sl, self.mute): w.blockSignals(False)
            self.mute.update()
        if not d:
            self.titulo.setText("Sin dispositivo"); self.cap.detener(); self.espectro.reposo(); self.medidor.reposo()
            return
        bits, ch, rate = parse_spec(d["sample_specification"])
        self.titulo.setText(d["description"])
        self.p_bits.setText(f"{bits}-bit"); self.p_rate.setText(khz(rate)); self.p_ch.setText("Estéreo" if ch == 2 else "Mono" if ch == 1 else f"{ch} canales")
        tag = etiqueta_calidad(bits, rate); self.p_tag.setText(tag); self.p_tag.setVisible(bool(tag))
        activo = d["state"] == "RUNNING"
        self.estado.setText("● Activo" if activo else "● En espera")
        self.estado.setStyleSheet(f"color: {C['grn'] if activo else C['muted']}; font-size: 9pt; font-weight: 600;")
        self.medidor.poner_canales(1 if ch == 1 else 2)
        if capturar:
            self.cap.vigilar()
            self.cap.iniciar(defecto + ".monitor" if self.tipo == "sinks" else defecto, 1 if ch == 1 else 2)

    def parar(self):
        self.cap.detener(); self.espectro.reposo(); self.medidor.reposo()

    def elegir(self, _):
        n = self.cb.currentData()
        if n: pactl(f"set-default-{self.s}", n); self.refrescar()

    def mover(self, v):
        self.lbl_v.setText(f"{v} %"); self.pend.start()

    def aplicar_volumen(self): pactl(f"set-{self.s}-volume", self.por_defecto(), f"{self.sl.value()}%")

    def silenciar(self, on): pactl(f"set-{self.s}-mute", self.por_defecto(), "1" if on else "0")


class Estadistica(QFrame):
    def __init__(self, titulo):
        super().__init__()
        self.setObjectName("card")
        lay = QVBoxLayout(self); lay.setContentsMargins(20, 14, 20, 14); lay.setSpacing(0)
        self.v = QLabel("—"); self.v.setObjectName("grande")
        lay.addWidget(self.v); lay.addWidget(etiqueta(titulo))

    def poner(self, texto): self.v.setText(texto)


class PaginaResumen(QWidget):
    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self); lay.setContentsMargins(26, 22, 26, 22); lay.setSpacing(16)
        cab = QLabel("Resumen"); cab.setObjectName("h1"); lay.addWidget(cab)
        fila = QHBoxLayout(); fila.setSpacing(16)
        self.sal = TarjetaDispositivo("sinks"); self.ent = TarjetaDispositivo("sources")
        fila.addWidget(self.sal, 1); fila.addWidget(self.ent, 1)
        lay.addLayout(fila, 1)
        est = QHBoxLayout(); est.setSpacing(16)
        self.e_reloj, self.e_bufer, self.e_rem = Estadistica("Reloj del sistema"), Estadistica("Búfer · latencia"), Estadistica("Remuestreo")
        for e in (self.e_reloj, self.e_bufer, self.e_rem): est.addWidget(e, 1)
        lay.addLayout(est)

    def refrescar(self, capturar=True):
        self.sal.refrescar(capturar); self.ent.refrescar(capturar)
        r, qn = ajuste_pw("clock.rate"), ajuste_pw("clock.quantum")
        self.e_reloj.poner(khz(r) if r else "—")
        self.e_bufer.poner(f"{qn} · {qn / r * 1000:.1f} ms" if qn and r else "—")
        self.e_rem.poner(dict(REMUESTREO).get(calidad_remuestreo_actual(), "—"))

    def parar(self): self.sal.parar(); self.ent.parar()
