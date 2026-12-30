"""Ventana principal de Audio."""
from .sistema import DEVS, detectar
from ..comun.tema import icono
from PySide6.QtWidgets import QApplication
import sys
from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QStackedWidget, QVBoxLayout, QWidget
from ..comun.widgets import Logo
from .calidad import PaginaCalidad
from .pagina_envolvente import PaginaEnvolvente
from .paginas import PaginaEstado, PaginaLatencia
from .resumen import PaginaResumen
from .sistema import H
from .estilo import QSS


LOGO = icono("cachy-audio")


class Ventana(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("raiz")
        self.setWindowTitle("Audio")
        self.setWindowIcon(QIcon.fromTheme("audio-card"))
        raiz = QHBoxLayout(self); raiz.setContentsMargins(0, 0, 0, 0); raiz.setSpacing(0)
        lat = QWidget(); lat.setObjectName("lateral"); lat.setFixedWidth(210)
        ll = QVBoxLayout(lat); ll.setContentsMargins(14, 18, 14, 18); ll.setSpacing(4)
        cab = QHBoxLayout(); cab.setContentsMargins(6, 0, 0, 14); cab.setSpacing(10)
        t = QLabel("Audio"); t.setObjectName("h2"); t.setStyleSheet("font-size: 15pt;")
        cab.addWidget(Logo(LOGO)); cab.addWidget(t); cab.addStretch(); ll.addLayout(cab)
        self.pag = QStackedWidget()
        self.p_res, self.p_cal = PaginaResumen(), PaginaCalidad(self)
        self.p_lat, self.p_est = PaginaLatencia(self), PaginaEstado()
        self.p_env = PaginaEnvolvente(self)
        self.navs = []
        for i, (w, txt) in enumerate(((self.p_res, "Resumen"), (self.p_cal, "Calidad"), (self.p_env, "Envolvente 7.1"), (self.p_lat, "Latencia"), (self.p_est, "Estado"))):
            self.pag.addWidget(w)
            b = QPushButton(txt); b.setCheckable(True); b.setProperty("nav", True); b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _=False, i=i: self.ir(i)); ll.addWidget(b); self.navs.append(b)
        ll.addStretch()
        raiz.addWidget(lat); raiz.addWidget(self.pag, 1)
        self.t = QTimer(self); self.t.setInterval(1000); self.t.timeout.connect(self.tic)
        self.resize(1080, 720); self.setMinimumSize(900, 640)
        self.ir(0); self.t.start()

    def ir(self, i):
        self.pag.setCurrentIndex(i)
        for k, b in enumerate(self.navs): b.setChecked(k == i)
        if i != 0: self.p_res.parar()
        self.tic()

    def tic(self):
        w = self.pag.currentWidget()
        if not self.isVisible() or self.isMinimized():
            self.p_res.parar(); return
        if w is self.p_res: self.p_res.refrescar()
        elif w is self.p_cal: self.p_cal.refrescar()
        elif w is self.p_lat: self.p_lat.refrescar()
        elif w is self.p_est: self.p_est.refrescar()
        elif w is self.p_env: self.p_env.refrescar()

    def refrescar_todo(self):
        self.p_cal.refrescar(); self.p_lat.refrescar(); self.p_est.firma = None; self.tic()

    def closeEvent(self, e):
        self.p_res.parar(); super().closeEvent(e)


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion"); app.setStyleSheet(QSS); app.setDesktopFileName("cachy-audio")
    DEVS.update(detectar())
    w = Ventana(); w.show()
    return app.exec()
