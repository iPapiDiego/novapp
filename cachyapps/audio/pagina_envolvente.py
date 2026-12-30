"""Página Envolvente 7.1."""
import shutil, time
from PySide6.QtCore import Qt, QTimer, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (QApplication, QFileDialog, QGridLayout, QHBoxLayout, QPushButton, QScrollArea, QSlider,
                               QVBoxLayout, QWidget)
from ..comun.piezas import baldosa, boton
from ..comun.widgets import card, lbl
from . import envolvente

# dónde va cada botón alrededor de ti (fila, columna)
SITIOS = {"FL": (0, 0), "FC": (0, 1), "FR": (0, 2), "SL": (1, 0), "SR": (1, 2), "RL": (2, 0), "RR": (2, 2)}
DESLIZADORES = [("intensidad", "Intensidad 3D (lados y detrás)", 0, 100), ("voces", "Voces (canal central)", 50, 160),
                ("graves", "Golpes graves (canal de efectos)", 0, 200)]
BASE_DE_CABEZAS = "https://www.sofaconventions.org/mediawiki/index.php/Files"


def esperar(segundos):
    fin = time.monotonic() + segundos
    while time.monotonic() < fin: QApplication.processEvents(); time.sleep(0.02)


def bloque(lay, titulo, texto=""):
    c = card(); v = QVBoxLayout(c); v.setContentsMargins(20, 14, 20, 16); v.setSpacing(8)
    v.addWidget(lbl(titulo, "h2"))
    if texto: v.addWidget(lbl(texto, wrap=True))
    lay.addWidget(c)
    return v


def chip(texto, al_pulsar):
    b = QPushButton(texto); b.setCheckable(True); b.setProperty("chip", True); b.setCursor(Qt.PointingHandCursor)
    b.clicked.connect(lambda _=False: al_pulsar())
    return b


class PaginaEnvolvente(QWidget):
    def __init__(self, ventana):
        super().__init__(); self.v = ventana; self.como = None
        fuera = QVBoxLayout(self); fuera.setContentsMargins(0, 0, 0, 0)
        zona = QScrollArea(); zona.setWidgetResizable(True); zona.setFrameShape(QScrollArea.NoFrame); fuera.addWidget(zona)
        caja = QWidget(); zona.setWidget(caja)
        lay = QVBoxLayout(caja); lay.setContentsMargins(26, 22, 26, 22); lay.setSpacing(14)
        lay.addWidget(lbl("Envolvente 7.1", "h1"))
        c = card(); h = QHBoxLayout(c); h.setContentsMargins(20, 16, 20, 16); h.setSpacing(14)
        h.addWidget(baldosa("audifonos", "acc", 52))
        t = QVBoxLayout(); self.titulo = lbl("", "h2"); self.detalle = lbl("", wrap=True)
        t.addWidget(self.titulo); t.addWidget(self.detalle); h.addLayout(t, 1)
        self.b = boton("Activar", "bien", self.alternar, principal=True); h.addWidget(self.b); lay.addWidget(c)
        self.msg = lbl("", wrap=True); lay.addWidget(self.msg)
        self.pintar_juego(lay); self.pintar_estilo(lay); self.pintar_ajustes(lay); self.pintar_pruebas(lay)
        self.pintar_cabeza(lay)
        lay.addWidget(lbl("En el juego elige altavoces 7.1 o sonido envolvente (no «audífonos») y vuelve a abrirlo. "
                          "Si el juego ya tiene su propio 3D para audífonos, apaga esto para no mezclar los dos.", wrap=True))
        lay.addStretch()
        self.reloj = QTimer(self); self.reloj.setSingleShot(True); self.reloj.setInterval(500)
        self.reloj.timeout.connect(self.aplicar_deslizadores)
        self.refrescar()

    # ---------- bloques
    def pintar_juego(self, lay):
        v = bloque(lay, "Encender solo al jugar", "Se activa al abrir un juego y se apaga al cerrarlo, así tu música "
                   "suena pura. Funciona con los juegos que abren con GameMode (los «Listo» de la app VRR).")
        self.b_juego = chip("", self.alternar_juego); v.addWidget(self.b_juego)

    def pintar_estilo(self, lay):
        v = bloque(lay, "Estilo de sonido", "Nítido: música, voces y lo de delante suenan limpios. Inmersivo: todo pasa "
                   "por el 3D, con más efecto pero menos calidad.")
        fila = QHBoxLayout(); self.modos = {}
        for clave, nombre in envolvente.MODOS.items():
            b = chip(nombre, lambda k=clave: self.cambiar(modo=k)); fila.addWidget(b); self.modos[clave] = b
        v.addLayout(fila)
        self.b_pasos = chip("Resaltar pasos (shooters)", lambda: self.cambiar(pasos=self.b_pasos.isChecked()))
        v.addWidget(self.b_pasos)

    def pintar_ajustes(self, lay):
        v = bloque(lay, "Ajustes finos", "Solo se notan en juegos y vídeos con sonido 7.1 o 5.1.")
        self.barras = {}
        for clave, nombre, minimo, maximo in DESLIZADORES:
            cab = QHBoxLayout(); valor = lbl(""); cab.addWidget(lbl(nombre)); cab.addStretch(); cab.addWidget(valor)
            s = QSlider(Qt.Horizontal); s.setRange(minimo, maximo)
            s.valueChanged.connect(lambda x, valor=valor: (valor.setText(f"{x} %"), self.reloj.start()))
            v.addLayout(cab); v.addWidget(s); self.barras[clave] = (s, valor)

    def pintar_pruebas(self, lay):
        v = bloque(lay, "Prueba de dirección", "Ponte los audífonos y pulsa: deberías oír de dónde viene cada golpe.")
        rejilla = QGridLayout(); rejilla.setSpacing(8); self.pruebas = []
        for canal, _, nombre in envolvente.CANALES:
            if canal not in SITIOS: continue
            b = boton(nombre, "sonido", lambda c=canal: envolvente.probar(c)); b.setMinimumHeight(48)
            rejilla.addWidget(b, *SITIOS[canal]); self.pruebas.append(b)
        yo = lbl("TÚ", "h2"); yo.setAlignment(Qt.AlignCenter); rejilla.addWidget(yo, 1, 1); v.addLayout(rejilla)

    def pintar_cabeza(self, lay):
        v = bloque(lay, "Tu cabeza", "Cada oído es distinto. Si no ubicas bien delante y detrás, prueba las medidas de "
                   "otra persona: descarga un archivo .sofa (tipo HRTF) y elígelo aquí.")
        self.cabeza = lbl(""); v.addWidget(self.cabeza)
        fila = QHBoxLayout(); fila.addWidget(boton("Elegir archivo…", "copiar", self.elegir_cabeza))
        fila.addWidget(boton("Volver a la de fábrica", "refrescar", lambda: self.cambiar(cabeza=envolvente.SOFA)))
        fila.addWidget(boton("Buscar en internet", "enlace", lambda: QDesktopServices.openUrl(QUrl(BASE_DE_CABEZAS))))
        fila.addStretch(); v.addLayout(fila)

    # ---------- estado
    def refrescar(self):
        como = envolvente.estado() if envolvente.disponible() else "falta"
        if como == self.como: return
        self.como = como
        titulo, detalle, texto = {
            "apagado": ("Apagado", "Tu sonido sale normal, en estéreo.", "Activar"),
            "encendido": ("Encendido", "Los juegos y vídeos en 7.1 suenan alrededor de ti.", "Apagar"),
            "sin_usar": ("Listo, pero sin usar", "El sistema está sonando por otra salida.", "Usar"),
            "falta": ("No disponible", "Falta el paquete libmysofa.", "Activar")}[como]
        self.titulo.setText(titulo); self.detalle.setText(detalle); self.b.setText(texto)
        self.b.setEnabled(como != "falta")
        for b in self.pruebas: b.setEnabled(como in ("encendido", "sin_usar"))
        self.pintar_valores()

    def pintar_valores(self):
        a = envolvente.ajustes()
        for k, b in self.modos.items(): b.setChecked(k == a["modo"])
        self.b_pasos.setChecked(a["pasos"])
        for clave, (s, valor) in self.barras.items():
            s.blockSignals(True); s.setValue(a[clave]); s.blockSignals(False); valor.setText(f"{a[clave]} %")
        propia = a["cabeza"] != envolvente.SOFA
        self.cabeza.setText(f"En uso: {a['cabeza'].rsplit('/', 1)[-1] if propia else 'la de fábrica (maniquí del MIT)'}")
        hay, si = bool(shutil.which("gamemoderun")), envolvente.al_jugar()
        self.b_juego.setEnabled(hay); self.b_juego.setChecked(si)
        self.b_juego.setText(("Activado" if si else "Activar") if hay else "Hace falta GameMode")

    # ---------- acciones
    def hacer(self, trabajo):
        self.setEnabled(False); self.msg.setText("Un momento…")
        try: trabajo(); self.msg.setText("")
        except (OSError, ValueError) as x: self.msg.setText(f"No pude: {x}")
        self.setEnabled(True); self.como = None; self.refrescar()

    def alternar(self):
        que = {"encendido": envolvente.desactivar, "sin_usar": envolvente.usar}.get(
            self.como, lambda: envolvente.activar(esperar))
        self.hacer(que)

    def alternar_juego(self):
        self.hacer(lambda: envolvente.poner_al_jugar(self.b_juego.isChecked()))

    def cambiar(self, **cambios):
        self.hacer(lambda: envolvente.cambiar(esperar, **cambios))

    def aplicar_deslizadores(self):
        if any(s.isSliderDown() for s, _ in self.barras.values()): return self.reloj.start()
        self.cambiar(**{k: s.value() for k, (s, _) in self.barras.items()})

    def elegir_cabeza(self):
        ruta, _ = QFileDialog.getOpenFileName(self, "Elige las medidas", envolvente.H, "Medidas HRTF (*.sofa)")
        if ruta: self.hacer(lambda: envolvente.poner_cabeza(ruta, esperar))
