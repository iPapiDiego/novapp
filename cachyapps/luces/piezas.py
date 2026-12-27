"""Piezas de las páginas extra."""
import subprocess
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QComboBox, QFrame, QLabel, QScrollArea, QVBoxLayout, QWidget
from . import nucleo


def lbl(texto="", nombre="muted"):
    l = QLabel(texto); l.setObjectName(nombre); l.setWordWrap(True); return l


def tarjeta(titulo=""):
    f = QFrame(); f.setObjectName("card"); v = QVBoxLayout(f); v.setContentsMargins(18, 14, 18, 14); v.setSpacing(8)
    if titulo: v.addWidget(lbl(titulo, "h2"))
    return f, v


def pagina(titulo, ayuda):
    """Devuelve (widget con desplazamiento, layout donde poner el contenido)."""
    cuerpo = QWidget(); cuerpo.setObjectName("pagina"); v = QVBoxLayout(cuerpo)
    v.setContentsMargins(22, 22, 22, 22); v.setSpacing(12); v.setAlignment(Qt.AlignTop)
    v.addWidget(lbl(titulo, "h1")); v.addWidget(lbl(ayuda))
    s = QScrollArea(); s.setWidgetResizable(True); s.setWidget(cuerpo)
    return s, v


def combo_acciones(elegida=""):
    c = QComboBox()
    for a in nucleo.acciones_posibles(): c.addItem(nucleo.texto_accion(a), a)
    if elegida and c.findData(elegida) < 0: c.addItem(nucleo.texto_accion(elegida), elegida)
    if elegida: c.setCurrentIndex(c.findData(elegida))
    return c


def guardar_reglas(app, r):
    nucleo.escribir_json(nucleo.AUTO, r)
    activo = subprocess.run(["systemctl", "--user", "enable", "--now", "cachy-luces.service"], capture_output=True).returncode == 0
    app.estado.setText("Guardado" if activo else "Guardado, pero el servicio automático no arrancó.")
