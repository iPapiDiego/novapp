"""Ventana para elegir un juego que Steam no conoce."""
from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QDialog, QFileDialog, QHBoxLayout, QLineEdit, QListWidget, QListWidgetItem, QVBoxLayout
from ..comun.piezas import boton
from ..comun.widgets import lbl
from . import otros


class Agregar(QDialog):
    def __init__(self, padre):
        super().__init__(padre); self.setObjectName("raiz"); self.setWindowTitle("Agregar juego"); self.resize(520, 600)
        lay = QVBoxLayout(self); lay.setContentsMargins(20, 18, 20, 16); lay.setSpacing(10)
        lay.addWidget(lbl("Agregar juego", "h1"))
        lay.addWidget(lbl("Elige un programa instalado. Los juegos salen primero.", wrap=True))
        self.buscar = QLineEdit(); self.buscar.setPlaceholderText("Buscar…"); lay.addWidget(self.buscar)
        self.lista = QListWidget(); self.lista.setIconSize(QSize(28, 28)); lay.addWidget(self.lista, 1)
        for p in otros.programas():
            icono = QIcon(p["icono"]) if p["icono"].startswith("/") else QIcon.fromTheme(p["icono"])
            x = QListWidgetItem(icono, p["nombre"]); x.setData(Qt.UserRole, p); self.lista.addItem(x)
        self.buscar.textChanged.connect(self.filtrar); self.lista.itemDoubleClicked.connect(lambda _: self.elegir())
        self.aviso = lbl("", "aviso", wrap=True); lay.addWidget(self.aviso)
        pie = QHBoxLayout(); pie.addWidget(boton("Elegir un archivo…", "copiar", self.archivo)); pie.addStretch()
        pie.addWidget(boton("Cancelar", "equis", self.reject))
        pie.addWidget(boton("Agregar", "bien", self.elegir, principal=True)); lay.addLayout(pie)
        self.nombre = ""

    def filtrar(self, texto):
        for i in range(self.lista.count()):
            x = self.lista.item(i); x.setHidden(texto.lower() not in x.text().lower())

    def elegir(self):
        x = self.lista.currentItem()
        if not x or x.isHidden(): return self.aviso.setText("Marca un programa de la lista.")
        p = x.data(Qt.UserRole)
        self.hacer(p["nombre"], lambda: otros.agregar(p))

    def archivo(self):
        ruta, _ = QFileDialog.getOpenFileName(self, "Elige el juego", otros.H)
        if ruta: self.hacer(ruta.rsplit("/", 1)[-1], lambda: otros.agregar_archivo(ruta))

    def hacer(self, nombre, trabajo):
        try: trabajo()
        except (OSError, ValueError, KeyError) as x: return self.aviso.setText(f"No se pudo agregar: {x}")
        self.nombre = nombre; self.accept()
