"""Ventana con las notas de cada versión."""
from PySide6.QtCore import QUrl, Qt
from PySide6.QtGui import QDesktopServices, QTextCursor, QTextDocument
from PySide6.QtWidgets import QDialog, QHBoxLayout, QTextBrowser, QVBoxLayout
from ..comun.widgets import lbl
from .tarjeta import ASPECTO, baldosa, boton


class Texto(QTextBrowser):
    """El texto viene de internet: no carga imágenes ni archivos y solo abre enlaces https."""
    def __init__(self):
        super().__init__(); self.setOpenLinks(False); self.anchorClicked.connect(self.abrir)

    def loadResource(self, tipo, url):
        return None

    def abrir(self, url):
        if url.scheme() == "https": QDesktopServices.openUrl(url)

    def poner(self, markdown):
        d = self.document()
        d.setMarkdown(markdown, QTextDocument.MarkdownNoHTML | QTextDocument.MarkdownDialectGitHub)
        self.moveCursor(QTextCursor.Start); self.verticalScrollBar().setValue(0)     # empezar por arriba


class Notas(QDialog):
    def __init__(self, padre, versiones, i, fecha):
        super().__init__(padre); self.setObjectName("raiz"); self.versiones, self.i, self.fecha = versiones, i, fecha
        self.setWindowTitle("Notas de la versión"); self.resize(720, 600)
        lay = QVBoxLayout(self); lay.setContentsMargins(20, 18, 20, 16); lay.setSpacing(12)
        cab = QHBoxLayout(); cab.setSpacing(14); color, dibujo = ASPECTO[versiones[i]["fuente"]]
        cab.addWidget(baldosa(dibujo, color, 48))
        textos = QVBoxLayout(); textos.setSpacing(0); self.titulo = lbl("", "h1"); self.sub = lbl("")
        textos.addWidget(self.titulo); textos.addWidget(self.sub); cab.addLayout(textos, 1); lay.addLayout(cab)
        self.texto = Texto(); lay.addWidget(self.texto, 1)
        pie = QHBoxLayout()
        self.b_antes = boton("Anterior", "izquierda", lambda: self.mover(1))
        self.b_despues = boton("Siguiente", "derecha", lambda: self.mover(-1)); self.b_despues.setLayoutDirection(Qt.RightToLeft)
        pie.addWidget(self.b_antes); pie.addWidget(self.b_despues); pie.addStretch()
        pie.addWidget(boton("Ver en la web", "enlace", self.web)); pie.addWidget(boton("Cerrar", "equis", self.accept))
        lay.addLayout(pie); self.pintar()

    def mover(self, paso):
        self.i = max(0, min(len(self.versiones) - 1, self.i + paso)); self.pintar()

    def pintar(self):
        v = self.versiones[self.i]
        self.titulo.setText(v["version"])
        self.sub.setText(f"{self.fecha(v['fecha'])} · {self.i + 1} de {len(self.versiones)}, de la más nueva a la más antigua")
        self.texto.poner(v.get("texto") or "Esta versión no trae notas. Puedes mirar en la web.")
        self.b_antes.setEnabled(self.i < len(self.versiones) - 1); self.b_despues.setEnabled(self.i > 0)

    def web(self):
        url = QUrl(self.versiones[self.i].get("notas", ""))
        if url.scheme() == "https": QDesktopServices.openUrl(url)
