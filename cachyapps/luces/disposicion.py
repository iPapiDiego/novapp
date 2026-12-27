"""Construcción de las páginas."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QGridLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QScrollArea, QSlider,
    QVBoxLayout, QWidget)
from ..comun.widgets import card, lbl
from .controles import Cargador, Paleta
from .fichas import COLORES


class Disposicion:
    """Construcción de las páginas."""

    # ---------- páginas
    def pagina_aparatos(self):
        w = QWidget(); w.setObjectName("pagina"); h = QHBoxLayout(w); h.setContentsMargins(22, 22, 22, 22); h.setSpacing(18)
        izq = QVBoxLayout(); izq.setSpacing(10)
        cab = QHBoxLayout(); cab.addWidget(lbl("Dispositivos", "h1")); cab.addStretch()
        for t, fn in (("Todos", self.elegir_todos), ("Ninguno", self.elegir_ninguno), ("Apagar todo", self.apagar_todo),
                      ("⟳", self.buscar_de_nuevo)):
            b = QPushButton(t); b.clicked.connect(fn); cab.addWidget(b)
            if t == "⟳": b.setToolTip("Volver a buscar aparatos")
        izq.addLayout(cab)
        izq.addWidget(lbl("Marca los que quieras cambiar. Clic derecho en uno para poner tu propia foto."))
        self.cargador = Cargador(); izq.addWidget(self.cargador)
        caja = QWidget(); caja.setObjectName("pagina"); self.rejilla = QGridLayout(caja)
        self.rejilla.setContentsMargins(0, 0, 6, 0); self.rejilla.setSpacing(10); self.rejilla.setAlignment(Qt.AlignTop)
        self.scroll = QScrollArea(); self.scroll.setWidgetResizable(True); self.scroll.setWidget(caja)
        izq.addWidget(self.scroll, 1); h.addLayout(izq, 1)

        der = card(); v = QVBoxLayout(der); v.setContentsMargins(18, 16, 18, 16); v.setSpacing(9)
        self.titulo = lbl("", "h2", wrap=True); v.addWidget(self.titulo)
        self.et_partes = lbl("Partes (ninguna marcada = todas)"); v.addWidget(self.et_partes)
        self.rej_partes = QGridLayout(); self.rej_partes.setSpacing(6); v.addLayout(self.rej_partes)
        v.addWidget(lbl("Color"))
        g = QGridLayout(); g.setSpacing(8)
        for k, c in enumerate(COLORES):
            g.addWidget(self.boton_color(c), k // 5, k % 5)
        v.addLayout(g)
        cab = QHBoxLayout(); cab.addWidget(lbl("Mis favoritos")); cab.addStretch()
        b = QPushButton("+ guardar color"); b.clicked.connect(self.guardar_favorito); cab.addWidget(b); v.addLayout(cab)
        self.rej_fav = QGridLayout(); self.rej_fav.setSpacing(8); self.rej_fav.setAlignment(Qt.AlignLeft); v.addLayout(self.rej_fav)
        self.paleta = Paleta(); self.paleta.elegido.connect(self.elegir_color); v.addWidget(self.paleta)
        fila = QHBoxLayout(); self.muestra = QLabel(); self.muestra.setFixedSize(34, 34)
        self.hexa = QLineEdit(); self.hexa.setPlaceholderText("#0090ff"); self.hexa.setMaxLength(7)
        self.hexa.returnPressed.connect(self.hex_escrito)
        fila.addWidget(self.muestra); fila.addWidget(self.hexa, 1); v.addLayout(fila)
        v.addWidget(lbl("Efecto"))
        self.efectos = QGridLayout(); self.efectos.setSpacing(6); v.addLayout(self.efectos)
        self.barras = {}
        for k, n in (("brillo", "Brillo"), ("vel", "Velocidad")):
            et = lbl(n); sl = QSlider(Qt.Horizontal); sl.setRange(0, 100); sl.setValue(100 if k == "brillo" else 50)
            sl.sliderReleased.connect(self.aplicar); v.addWidget(et); v.addWidget(sl); self.barras[k] = (et, sl)
        v.addWidget(lbl("Degradado entre los elegidos"))
        fila = QHBoxLayout()
        self.b_fin = QPushButton("Color final = actual"); self.b_fin.clicked.connect(self.fijar_fin)
        b = QPushButton("Aplicar degradado"); b.setObjectName("primario"); b.clicked.connect(self.degradado)
        fila.addWidget(self.b_fin); fila.addWidget(b); v.addLayout(fila)
        v.addStretch()
        panel = QScrollArea(); panel.setWidgetResizable(True); panel.setWidget(der); panel.setFixedWidth(390); h.addWidget(panel)
        self.pintar_favoritos(); self.pintar_fin()
        return w

    def boton_color(self, c):
        b = QPushButton(); b.setFixedSize(56, 30); b.setCursor(Qt.PointingHandCursor)
        b.setStyleSheet(f"QPushButton {{ background: {c}; border-radius: 10px; }} QPushButton:hover {{ background: {c}; border: 2px solid white; }}")
        b.clicked.connect(lambda _=False: self.elegir_color(c))
        return b

    def pagina_perfiles(self):
        w = QWidget(); w.setObjectName("pagina"); v = QVBoxLayout(w); v.setContentsMargins(22, 22, 22, 22); v.setSpacing(12)
        v.addWidget(lbl("Perfiles", "h1"))
        f = card(); h = QHBoxLayout(f); h.setContentsMargins(18, 14, 18, 14)
        self.nombre = QLineEdit(); self.nombre.setPlaceholderText("Nombre del perfil: Juego, Noche…"); self.nombre.setMaxLength(30)
        b = QPushButton("Guardar las luces actuales"); b.setObjectName("primario"); b.clicked.connect(self.guardar_perfil)
        self.nombre.returnPressed.connect(self.guardar_perfil)
        h.addWidget(self.nombre, 1); h.addWidget(b); v.addWidget(f)
        self.lista = QVBoxLayout(); self.lista.setSpacing(8); v.addLayout(self.lista)
        v.addStretch()
        v.addWidget(lbl("«Al encender» es el perfil que se aplica al iniciar sesión y al despertar el PC.", wrap=True))
        return w
