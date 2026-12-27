"""Ventana principal de Luces."""
from ..comun.tema import icono
from PySide6.QtWidgets import QApplication
import sys
import os
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QStackedWidget, QVBoxLayout, QWidget
from ..comun.archivos import leer_json
from ..comun.widgets import Logo, lbl
from .aplicar import Aplicar
from .conexion import Conexion
from .disposicion import Disposicion
from .editor import Editor
from .fichas import DATOS, H, agrupar
from . import paginas
from .perfiles import Perfiles
from .estilo import QSS
from . import paginas_extra


LOGO = icono("cachy-luces")


ICONO = LOGO


class Ventana(Conexion, Disposicion, Editor, Aplicar, Perfiles, QWidget):
    def __init__(self, captura=None):
        super().__init__(); self.captura = captura
        self.setObjectName("raiz"); self.setWindowTitle("Luces")
        if os.path.exists(ICONO): self.setWindowIcon(QIcon(ICONO))
        self.aparatos, self.grupos, self.color, self.modo = [], [], "#0090ff", None
        self.sel, self.partes, self.primera = set(), set(), True
        self.ajustes = leer_json(f"{DATOS}/ajustes.json", {"favoritos": [], "degradado": "#ff0080"})
        self.cola, self.ocupado, self.listo = [], False, False
        raiz = QHBoxLayout(self); raiz.setContentsMargins(0, 0, 0, 0); raiz.setSpacing(0)
        lat = QWidget(); lat.setObjectName("lateral"); lat.setFixedWidth(200)
        ll = QVBoxLayout(lat); ll.setContentsMargins(14, 18, 14, 18); ll.setSpacing(4)
        cab = QHBoxLayout(); cab.setContentsMargins(6, 0, 0, 14); cab.setSpacing(10)
        t = QLabel("Luces"); t.setObjectName("h2"); t.setStyleSheet("font-size: 15pt;")
        cab.addWidget(Logo(LOGO)); cab.addWidget(t); cab.addStretch(); ll.addLayout(cab)
        self.pag = QStackedWidget(); self.navs = []
        self.extras = {}
        aparatos_w, perfiles_w = self.pagina_aparatos(), self.pagina_perfiles()
        for nom, clase in (("Ambientes", paginas.Ambientes), ("Juegos", paginas.Juegos), ("Horarios", paginas.Horarios),
                           ("Temperatura", paginas_extra.Temperatura), ("Ajustes", paginas_extra.Ajustes)):
            self.extras[nom] = clase(self)
        orden = [("Dispositivos", aparatos_w), ("Ambientes", None), ("Perfiles", perfiles_w), ("Juegos", None),
                 ("Horarios", None), ("Temperatura", None), ("Ajustes", None)]
        self.nombres_pag = [n for n, _ in orden]
        for i, (nom, w) in enumerate(orden):
            self.pag.addWidget(w or self.extras[nom].widget)
            b = QPushButton(nom); b.setCheckable(True); b.setProperty("nav", True); b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _=False, i=i: self.ir(i)); ll.addWidget(b); self.navs.append(b)
        ll.addStretch(); self.estado = lbl("Buscando dispositivos…", wrap=True); ll.addWidget(self.estado)
        raiz.addWidget(lat); raiz.addWidget(self.pag, 1)
        self.resize(1240, 860); self.setMinimumSize(1080, 720); self.ir(0); self.pag.setEnabled(False)

        self.propio = False
        previos = leer_json(f"{DATOS}/aparatos.json", [])
        if previos:
            self.aparatos = self.filtrar(previos); self.grupos = agrupar(self.aparatos)
            self.sel = {g["clave"] for g in self.grupos}; self.recordar(); self.pintar_tarjetas(); self.pintar_editor()
        self.conectar()

    def ir(self, i):
        self.pag.setCurrentIndex(i)
        for k, b in enumerate(self.navs): b.setChecked(k == i)
        nombre = self.nombres_pag[i]
        if nombre == "Perfiles": self.pintar_perfiles()
        elif nombre in self.extras: self.extras[nombre].mostrar()


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion"); app.setStyleSheet(QSS); app.setDesktopFileName("cachy-luces")
    w = Ventana(sys.argv[2] if len(sys.argv) == 3 and sys.argv[1] == "--captura" else None); w.show()
    return app.exec()
