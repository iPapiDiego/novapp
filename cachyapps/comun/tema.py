"""Colores y rutas comunes."""
import os
from PySide6.QtGui import QColor

H = os.path.expanduser("~")

C = dict(bg="#121215", side="#17171b", card="#1e1e24", chip="#2a2a32", chiph="#34343e", text="#f3f3f6",
         muted="#8b8b97", acc="#2fd9bd", acc2="#4c9dff", grn="#34d399", yel="#fbbf24", red="#f87171",
         off="#2a2a32", line="#2c2c35", mor="#a78bfa", rosa="#f472b6")


def q(c):
    """QColor a partir de un nombre de la paleta o de un código."""
    return QColor(C.get(c, c))


def icono(nombre):
    """Ruta del icono instalado de una app."""
    return f"{H}/.local/share/icons/hicolor/scalable/apps/{nombre}.svg"
