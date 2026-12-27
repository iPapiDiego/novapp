"""Ventana principal de MangoHud."""
from ..comun.tema import icono
from PySide6.QtWidgets import QApplication
import sys
import os, shutil
from PySide6.QtCore import QProcess, Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (QButtonGroup, QCheckBox, QGridLayout, QHBoxLayout, QLabel, QPushButton, QSlider,
    QStackedWidget, QVBoxLayout, QWidget)
from ..comun.widgets import Logo, card, lbl
from .conf import AFTERBURNER, CONF, GRUPOS, H, POSICIONES, estado_desde_conf, guardar, respaldos
from .vista import Vista
from .estilo import QSS


LOGO = icono("cachy-mangohud")


ICONO = LOGO


class Ventana(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("raiz"); self.setWindowTitle("MangoHud")
        if os.path.exists(ICONO): self.setWindowIcon(QIcon(ICONO))
        self.cargando = True; self.e = estado_desde_conf()
        raiz = QHBoxLayout(self); raiz.setContentsMargins(0, 0, 0, 0); raiz.setSpacing(0)

        lat = QWidget(); lat.setObjectName("lateral"); lat.setFixedWidth(210)
        ll = QVBoxLayout(lat); ll.setContentsMargins(14, 18, 14, 18); ll.setSpacing(4)
        cab = QHBoxLayout(); cab.setContentsMargins(6, 0, 0, 14); cab.setSpacing(10)
        t = QLabel("MangoHud"); t.setObjectName("h2"); t.setStyleSheet("font-size: 15pt;")
        cab.addWidget(Logo(LOGO)); cab.addWidget(t); cab.addStretch(); ll.addLayout(cab)
        self.pag = QStackedWidget(); self.navs = []
        for i, (nom, w) in enumerate((("Qué mostrar", self.pagina_datos()), ("Apariencia", self.pagina_apariencia()))):
            self.pag.addWidget(w)
            b = QPushButton(nom); b.setCheckable(True); b.setProperty("nav", True); b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _=False, i=i: self.ir(i)); ll.addWidget(b); self.navs.append(b)
        ll.addStretch()
        ll.addWidget(lbl("En el juego:\nShift derecho + F12\noculta o muestra el HUD", wrap=True))
        raiz.addWidget(lat)

        centro = QVBoxLayout(); centro.setContentsMargins(0, 0, 0, 0); centro.addWidget(self.pag)
        raiz.addLayout(centro, 1)

        der = QVBoxLayout(); der.setContentsMargins(0, 22, 22, 22); der.setSpacing(10)
        der.addWidget(lbl("Vista previa", "h2"))
        self.vista = Vista(); der.addWidget(self.vista, 1)
        der.addWidget(lbl("Datos de ejemplo; en el juego puede variar un poco.", wrap=True))
        self.estado = lbl("", wrap=True); der.addWidget(self.estado)
        fila = QHBoxLayout()
        for texto, fn in (("Estilo Afterburner", self.preset), ("Probar", self.probar)):
            b = QPushButton(texto); b.clicked.connect(fn); fila.addWidget(b)
        der.addLayout(fila)
        fila = QHBoxLayout()
        self.b_deshacer = QPushButton("Deshacer último"); self.b_deshacer.clicked.connect(self.deshacer)
        self.b_guardar = QPushButton("Guardar"); self.b_guardar.setObjectName("primario")
        self.b_guardar.clicked.connect(self.aplicar)
        fila.addWidget(self.b_deshacer); fila.addWidget(self.b_guardar); der.addLayout(fila)
        raiz.addLayout(der, 1)

        self.prueba = QProcess(self)
        self.resize(1160, 760); self.setMinimumSize(1000, 700)
        self.ir(0); self.pintar(); self.cargando = False; self.refrescar(False)

    def pagina(self, titulo):
        w = QWidget(); w.setObjectName("pagina")
        lay = QVBoxLayout(w); lay.setContentsMargins(22, 22, 22, 22); lay.setSpacing(12)
        lay.addWidget(lbl(titulo, "h1"))
        return w, lay

    def pagina_datos(self):
        w, lay = self.pagina("Qué mostrar")
        rejilla = QGridLayout(); rejilla.setSpacing(12); self.casillas = {}
        for i, (titulo, lista) in enumerate(GRUPOS):
            f = card(); v = QVBoxLayout(f); v.setContentsMargins(18, 14, 18, 14); v.setSpacing(2)
            v.addWidget(lbl(titulo, "h2"))
            for k, nombre, _ in lista:
                c = QCheckBox(nombre); c.setCursor(Qt.PointingHandCursor)
                c.toggled.connect(self.cambio); v.addWidget(c); self.casillas[k] = c
            v.addStretch(); rejilla.addWidget(f, i % 2, i // 2)
        lay.addLayout(rejilla); lay.addStretch()
        return w

    def pagina_apariencia(self):
        w, lay = self.pagina("Apariencia")
        f = card(); v = QVBoxLayout(f); v.setContentsMargins(18, 14, 18, 16); v.setSpacing(10)
        v.addWidget(lbl("Forma", "h2"))
        fila = QHBoxLayout(); self.g_forma = QButtonGroup(self)
        for i, n in enumerate(("Vertical", "En una línea")):
            b = self.opcion(n); self.g_forma.addButton(b, i); fila.addWidget(b)
        v.addLayout(fila)
        self.marcas = {}
        for k, n in (("compact", "Compacto"), ("redondeo", "Esquinas redondeadas"), ("borde", "Borde en el texto")):
            c = QCheckBox(n); c.toggled.connect(self.cambio); v.addWidget(c); self.marcas[k] = c
        lay.addWidget(f)

        f = card(); v = QVBoxLayout(f); v.setContentsMargins(18, 14, 18, 16); v.setSpacing(8)
        self.sliders = {}
        for k, n, a, b in (("font_size", "Tamaño de letra", 14, 64), ("alpha", "Opacidad del fondo (%)", 0, 100)):
            cab = QHBoxLayout(); val = lbl(""); cab.addWidget(lbl(n, "h2")); cab.addStretch(); cab.addWidget(val)
            s = QSlider(Qt.Horizontal); s.setRange(a, b)
            s.valueChanged.connect(lambda x, val=val: (val.setText(str(x)), self.cambio()))
            v.addLayout(cab); v.addWidget(s); self.sliders[k] = (s, val)
        lay.addWidget(f)

        f = card(); v = QVBoxLayout(f); v.setContentsMargins(18, 14, 18, 16); v.setSpacing(8)
        v.addWidget(lbl("Posición", "h2"))
        rej = QGridLayout(); self.g_pos = QButtonGroup(self)
        for i, p in enumerate(POSICIONES):
            if p is None: continue
            b = self.opcion(p[1]); self.g_pos.addButton(b, i); rej.addWidget(b, i // 3, i % 3)
        v.addLayout(rej); lay.addWidget(f); lay.addStretch()
        return w

    def opcion(self, texto):
        b = QPushButton(texto); b.setCheckable(True); b.setProperty("opcion", True); b.setCursor(Qt.PointingHandCursor)
        b.clicked.connect(self.cambio)
        return b

    def ir(self, i):
        self.pag.setCurrentIndex(i)
        for k, b in enumerate(self.navs): b.setChecked(k == i)

    def pintar(self):
        """Pasa el estado a los controles."""
        e = self.e; antes = self.cargando; self.cargando = True
        for k, c in self.casillas.items(): c.setChecked(k in e["on"])
        for k, c in self.marcas.items(): c.setChecked(e[k])
        for k, (s, val) in self.sliders.items():
            s.setValue(e[k]); val.setText(str(s.value()))
        self.g_forma.button(int(e["horizontal"])).setChecked(True)
        for i, p in enumerate(POSICIONES):
            if p and p[0] == e["position"]: self.g_pos.button(i).setChecked(True)
        self.cargando = antes

    def cambio(self, *_):
        if self.cargando: return
        e = self.e
        e["on"] = {k for k, c in self.casillas.items() if c.isChecked()}
        for k, c in self.marcas.items(): e[k] = c.isChecked()
        for k, (s, _) in self.sliders.items(): e[k] = s.value()
        e["horizontal"] = self.g_forma.checkedId() == 1
        if self.g_pos.checkedId() >= 0: e["position"] = POSICIONES[self.g_pos.checkedId()][0]
        self.refrescar(True)

    def refrescar(self, pendiente, aviso=""):
        self.vista.poner(self.e)
        self.b_guardar.setEnabled(pendiente)
        self.b_deshacer.setEnabled(bool(respaldos()))
        self.estado.setText(aviso or ("Hay cambios sin guardar." if pendiente else ""))

    def preset(self):
        self.e = dict(AFTERBURNER, on=set(AFTERBURNER["on"])); self.pintar(); self.refrescar(True)

    def aplicar(self):
        try: guardar(self.e)
        except OSError as x: return self.refrescar(True, f"No pude guardar: {x}")
        self.refrescar(False, "Guardado. Si el juego ya está abierto y no cambia, ciérralo y ábrelo.")

    def deshacer(self):
        lista = respaldos()
        if not lista: return
        try: os.replace(lista[-1], CONF)
        except OSError as x: return self.refrescar(False, f"No pude deshacer: {x}")
        self.e = estado_desde_conf(); self.pintar(); self.refrescar(False, "Volví a la configuración anterior.")

    def probar(self):
        if self.prueba.state() != QProcess.NotRunning:
            self.prueba.kill(); return
        if not shutil.which("mangohud") or not shutil.which("vkcube"):
            return self.refrescar(self.b_guardar.isEnabled(), "Para probar hacen falta mangohud y vkcube.")
        self.prueba.start("mangohud", ["vkcube"])
        self.refrescar(self.b_guardar.isEnabled(),
                       "Abrí un cubo de prueba con lo guardado. Pulsa «Probar» otra vez para cerrarlo.")

    def closeEvent(self, ev):
        if self.prueba.state() != QProcess.NotRunning:
            self.prueba.kill(); self.prueba.waitForFinished(1000)
        super().closeEvent(ev)


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion"); app.setStyleSheet(QSS); app.setDesktopFileName("cachy-mangohud")
    w = Ventana(); w.show()
    if len(sys.argv) == 3 and sys.argv[1] == "--captura":      # para revisar el diseño
        app.processEvents(); w.grab().save(sys.argv[2]); return 0
    return app.exec()
