"""Ventana de VRR."""
import shutil, sys
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication, QHBoxLayout, QPushButton, QScrollArea, QVBoxLayout, QWidget
from ..comun import steam
from ..comun.animacion import aparecer
from ..comun.piezas import baldosa, boton
from ..comun.tema import icono
from ..comun.widgets import card, lbl, vaciar
from . import imagenes, juegos, otros, pantalla
from .agregar import Agregar
from .estilo import QSS

MODOS = [(0, "Apagado", "La pantalla va siempre a su velocidad fija."),
         (2, "Automático", "Se activa en juegos a pantalla completa. Lo más recomendable."),
         (1, "Siempre", "También en el escritorio. En algunos monitores puede parpadear.")]


def fila(dibujo, color, titulo, detalle, imagen=None):
    f = card(); h = QHBoxLayout(f); h.setContentsMargins(14, 12, 14, 12); h.setSpacing(14)
    h.addWidget(imagen or baldosa(dibujo, color))
    v = QVBoxLayout(); v.setSpacing(3); cab = QHBoxLayout(); cab.addWidget(lbl(titulo, "h2")); cab.addStretch()
    v.addLayout(cab); v.addWidget(lbl(detalle, wrap=True)); h.addLayout(v, 1)
    return f, h, v, cab


class Ventana(QWidget):
    def __init__(self):
        super().__init__(); self.setObjectName("raiz"); self.setWindowTitle("VRR")
        self.setAttribute(Qt.WA_StyledBackground); self.setWindowIcon(QIcon(icono("cachy-vrr")))
        self.steam = steam.raiz()
        fuera = QVBoxLayout(self); fuera.setContentsMargins(0, 0, 0, 0)
        zona = QScrollArea(); zona.setWidgetResizable(True); fuera.addWidget(zona)
        caja = QWidget(); lay = QVBoxLayout(caja); lay.setContentsMargins(22, 20, 22, 20); lay.setSpacing(10)
        zona.setWidget(caja)
        cab = QHBoxLayout(); cab.setSpacing(14); cab.addWidget(baldosa("pantalla", "acc", 52))
        t = QVBoxLayout(); t.setSpacing(0); t.addWidget(lbl("VRR", "h1"))
        t.addWidget(lbl("La pantalla sigue el ritmo del juego: menos tirones.", wrap=True)); cab.addLayout(t, 1); lay.addLayout(cab)
        self.lista = QVBoxLayout(); self.lista.setSpacing(10); lay.addLayout(self.lista)
        self.estado = lbl("", wrap=True); lay.addWidget(self.estado); lay.addStretch()
        self.resize(820, 700); self.setMinimumSize(640, 520); self.pintar()
        for n in range(min(self.lista.count(), 8)):
            w = self.lista.itemAt(n).widget()
            if w: aparecer(w, n * 45)

    def pintar(self):
        vaciar(self.lista); self.pantallas = pantalla.monitores(); activo = pantalla.al_jugar()
        if not self.pantallas: self.lista.addWidget(lbl("No pude leer tus pantallas (hace falta KDE Plasma).", wrap=True))
        for nombre, modo in self.pantallas:
            f, _, v, _ = fila("pantalla", "acc2", f"En el escritorio · {nombre}", next(d for m, _, d in MODOS if m == modo))
            opciones = QHBoxLayout()
            for m, texto, _ in MODOS:
                b = QPushButton(texto); b.setCheckable(True); b.setChecked(m == modo); b.setCursor(Qt.PointingHandCursor)
                b.clicked.connect(lambda _=False, n=nombre, m=m: self.elegir(n, m)); opciones.addWidget(b)
            v.addLayout(opciones); self.lista.addWidget(f)
        hay = bool(shutil.which("gamemoderun"))
        f, h, _, _ = fila("mando", "mor", "Siempre activo mientras juegas",
                          "Al abrir un juego se pone en «Siempre» y al cerrarlo vuelve como estaba." if hay
                          else "Hace falta GameMode. Instálalo desde Novapp.")
        b = boton("Activado" if activo else "Activar", "bien" if activo else "mando",
                  lambda: self.alternar(not activo), principal=not activo)
        b.setEnabled(hay and bool(self.pantallas)); h.addWidget(b); self.lista.addWidget(f)
        self.pintar_juegos(activo)

    def pintar_juegos(self, activo):
        if not self.steam: self.lista.addWidget(lbl("No encuentro Steam.", wrap=True))
        else:
            self.lista.addWidget(lbl("Tus juegos de Steam", "h2"))
            for appid, nombre, opciones, usa in juegos.lista(self.steam):
                detalle = ("Activa el VRR al abrirlo." if activo else "Usa GameMode; activa la opción de arriba.") if usa \
                    else "Copia la línea y pégala en Steam: Propiedades → Opciones de lanzamiento."
                f, h, _, cab = fila("mando", "acc" if usa and activo else "muted", nombre, detalle,
                                    imagenes.cuadro(imagenes.portada(self.steam, appid)))
                if usa: cab.insertWidget(1, lbl("Listo" if activo else "Con GameMode", "pill"))
                else: h.addWidget(boton("Copiar línea", "copiar", lambda o=opciones, n=nombre: self.copiar(n, o)))
                self.lista.addWidget(f)
        self.pintar_otros(activo)

    def pintar_otros(self, activo):
        barra = QWidget(); h = QHBoxLayout(barra); h.setContentsMargins(0, 8, 0, 0)
        h.addWidget(lbl("Otros juegos", "h2")); h.addStretch()
        b = boton("Agregar juego", "mando", self.agregar, principal=True); b.setEnabled(bool(shutil.which("gamemoderun")))
        h.addWidget(b); self.lista.addWidget(barra)
        mios = otros.agregados()
        if not mios: self.lista.addWidget(lbl("Para emuladores o juegos que no son de Steam.", wrap=True))
        for ident, d in mios:
            f, h, _, cab = fila("mando", "acc", d["nombre"], "Ábrelo desde el menú Inicio o el dock.",
                                imagenes.de_programa(d["icono"]))
            cab.insertWidget(1, lbl("Listo" if activo else "Con GameMode", "pill"))
            h.addWidget(boton("Quitar", "equis", lambda i=ident: self.quitar(i))); self.lista.addWidget(f)

    def agregar(self):
        d = Agregar(self)
        if d.exec(): self.pintar(); self.estado.setText(f"Agregado: {d.nombre}. Ciérralo y ábrelo desde el menú o el dock.")

    def quitar(self, ident):
        otros.quitar(ident); self.pintar(); self.estado.setText("Quitado: quedó como estaba.")

    def elegir(self, nombre, modo):
        activo = pantalla.al_jugar()
        if not pantalla.poner(nombre, modo): self.pintar(); return self.estado.setText("Esa pantalla no admitió el cambio.")
        self.pintar()
        if activo: pantalla.guardar_al_jugar(True, self.pantallas)      # para que al cerrar el juego vuelva a esto
        self.estado.setText("Cambiado.")

    def alternar(self, activo):
        try: pantalla.guardar_al_jugar(activo, self.pantallas)
        except OSError as x: return self.estado.setText(f"No pude guardar: {x}")
        self.pintar()
        self.estado.setText("Activado para los juegos que abran con GameMode." if activo else "Desactivado.")

    def copiar(self, nombre, opciones):
        linea = juegos.con_gamemode(opciones); QApplication.clipboard().setText(linea)
        self.estado.setText(f"Copiado para {nombre}: {linea}")


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion"); app.setStyleSheet(QSS); app.setDesktopFileName("cachy-vrr")
    w = Ventana(); w.show()
    return app.exec()
