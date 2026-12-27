"""Ventana principal de Recursos."""
from ..comun.tema import icono
from PySide6.QtWidgets import QApplication
import sys
import psutil, socket, time
from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QStackedWidget, QVBoxLayout, QWidget
from ..comun.widgets import Logo, lbl
from .datos import H, MUESTRAS_S, Muestreo, Procesos, dur
from .equipo import PaginaCPU, PaginaGPU, PaginaMemoria
from .graficos import Anillo, Barra, Grafica, Nucleos
from .procesos import PaginaProcesos
from .resumen import PaginaResumen
from .sistema import PaginaDiscos, PaginaRed
from .estilo import QSS


LOGO = icono("cachy-recursos")


class Ventana(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("raiz"); self.setWindowTitle("Recursos")
        self.setWindowIcon(QIcon.fromTheme("utilities-system-monitor"))
        self.m = Muestreo(); self.m._pr = Procesos(); self.proc_t = 0
        raiz = QHBoxLayout(self); raiz.setContentsMargins(0, 0, 0, 0); raiz.setSpacing(0)
        lat = QWidget(); lat.setObjectName("lateral"); lat.setFixedWidth(210)
        ll = QVBoxLayout(lat); ll.setContentsMargins(14, 18, 14, 18); ll.setSpacing(4)
        cab = QHBoxLayout(); cab.setContentsMargins(6, 0, 0, 14); cab.setSpacing(10)
        t = QLabel("Recursos"); t.setObjectName("h2"); t.setStyleSheet("font-size: 15pt;")
        cab.addWidget(Logo(LOGO)); cab.addWidget(t); cab.addStretch(); ll.addLayout(cab)
        self.pag = QStackedWidget(); self.navs = []
        self.paginas = [("Resumen", PaginaResumen(self.m)), ("Procesador", PaginaCPU(self.m)), ("Memoria", PaginaMemoria(self.m)),
                        ("Gráfica", PaginaGPU(self.m)), ("Discos", PaginaDiscos(self.m)), ("Red", PaginaRed(self.m)),
                        ("Procesos", PaginaProcesos(self.m))]
        for i, (nom, w) in enumerate(self.paginas):
            self.pag.addWidget(w)
            b = QPushButton(nom); b.setCheckable(True); b.setProperty("nav", True); b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _=False, i=i: self.ir(i)); ll.addWidget(b); self.navs.append(b)
        ll.addStretch()
        self.pie = lbl("", wrap=True); ll.addWidget(self.pie)
        raiz.addWidget(lat); raiz.addWidget(self.pag, 1)
        self.t = QTimer(self); self.t.setInterval(1000 // MUESTRAS_S); self.t.timeout.connect(self.tic)
        fps = 60
        try: fps = int(self.screen().refreshRate() or 60)
        except Exception: pass
        self.anim = QTimer(self); self.anim.setTimerType(Qt.PreciseTimer)
        self.anim.setInterval(round(1000 / 60))        # 60 cuadros/s: fluido sin gastar de más
        self.anim.timeout.connect(self.cuadro)
        self._ult = time.monotonic(); self._cache = {}; self._cache_t = 0.0
        self.resize(1160, 800); self.setMinimumSize(960, 680)
        self.ir(0); self.t.start(); self.anim.start()

    def ir(self, i):
        self.pag.setCurrentIndex(i)
        for k, b in enumerate(self.navs): b.setChecked(k == i)
        self.tic(solo_pagina=True)

    def cuadro(self):
        """Un fotograma de animación: desliza gráficas, anillos y barras de la página visible."""
        ahora = time.monotonic(); dt = min(0.1, ahora - self._ult); self._ult = ahora
        if not self.isVisible() or self.isMinimized(): return
        if not self.isActiveWindow():                                   # segundo plano: ~20 cuadros/s para no gastar CPU
            self._salto = (getattr(self, "_salto", 0) + 1) % 3
            if self._salto: return
        w = self.pag.currentWidget()
        if w not in self._cache or ahora - self._cache_t > 1.0:         # las tarjetas de Discos se crean sobre la marcha
            self._cache[w] = w.findChildren(Grafica) + w.findChildren(Nucleos) + w.findChildren(Anillo) + w.findChildren(Barra)
            self._cache_t = ahora
        for x in self._cache[w]: x.animar(dt)

    def tic(self, solo_pagina=False):
        if not self.isVisible() or self.isMinimized(): return
        m = self.m
        if not solo_pagina: m.paso()
        w = self.pag.currentWidget()
        if not isinstance(w, PaginaProcesos) and time.monotonic() - self.proc_t > 2.0 and isinstance(w, (PaginaCPU, PaginaMemoria)):
            m.lista_procesos = m._pr.leer(True); self.proc_t = time.monotonic()
        w.actualizar(m)
        self.pie.setText(f"{socket.gethostname()}\nEncendido {dur(time.time() - psutil.boot_time())}")


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion"); app.setStyleSheet(QSS); app.setDesktopFileName("cachy-recursos")
    w = Ventana(); w.show()
    return app.exec()
