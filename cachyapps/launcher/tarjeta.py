"""Tarjeta de una app: estado, lo que le falta y sus botones."""
from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout
from ..comun.widgets import lbl, pill


class TarjetaApp(QFrame):
    accion = Signal(str, str)          # (qué hacer, app)

    def __init__(self, app, datos, ruta_icono, instalada, falta):
        super().__init__(); self.setObjectName("card")
        fila = QHBoxLayout(self); fila.setContentsMargins(18, 14, 18, 14); fila.setSpacing(16)
        imagen = QLabel(); imagen.setFixedSize(52, 52)
        imagen.setPixmap(QIcon(ruta_icono).pixmap(QSize(52, 52), self.devicePixelRatioF())); fila.addWidget(imagen)
        textos = QVBoxLayout(); textos.setSpacing(3)
        titulo = QHBoxLayout(); titulo.addWidget(lbl(datos["nombre"], "h2"))
        titulo.addWidget(pill("Instalada" if instalada else "Sin instalar")); titulo.addStretch()
        textos.addLayout(titulo); textos.addWidget(lbl(datos["texto"]))
        necesita = f"Falta instalar: {', '.join(falta)}" if falta else "Tiene todo lo que necesita"
        aviso = lbl(necesita, wrap=True)
        if falta: aviso.setObjectName("aviso")
        textos.addWidget(aviso); fila.addLayout(textos, 1)
        botones = [("Instalar", "instalar", True)] if not instalada else [("Abrir", "abrir", True), ("Quitar", "quitar", False)]
        if instalada and falta: botones.insert(0, ("Instalar lo que falta", "instalar", True))
        for texto, que, principal in botones:
            b = QPushButton(texto); b.setCursor(Qt.PointingHandCursor)
            if principal: b.setObjectName("primario")
            b.clicked.connect(lambda _=False, que=que: self.accion.emit(que, app)); fila.addWidget(b)
