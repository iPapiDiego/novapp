"""Estilo propio de la app."""
from ..comun.estilo import BASE
from ..comun.tema import C

QSS = BASE + f"""
QWidget#raiz, QStackedWidget, QWidget#pagina {{ background: {C['bg']}; }}
QLabel#muted {{ color: {C['muted']}; font-size: 9pt; }}
QPushButton:disabled {{ color: {C['muted']}; }}
QPushButton[opcion="true"]:checked {{ background: {C['acc']}; color: #06201c; font-weight: 700; }}
QPushButton#primario {{ background: {C['acc']}; color: #06201c; font-weight: 700; }}
QPushButton#primario:disabled {{ background: {C['chip']}; color: {C['muted']}; }}
QCheckBox {{ spacing: 10px; background: transparent; padding: 3px 0; }}
QCheckBox::indicator {{ width: 18px; height: 18px; border-radius: 6px; background: {C['chip']}; }}
QCheckBox::indicator:checked {{ background: {C['acc']}; }}
QSlider {{ background: transparent; }}
QSlider::groove:horizontal {{ height: 6px; background: {C['chip']}; border-radius: 3px; }}
QSlider::handle:horizontal {{ width: 18px; margin: -6px 0; border-radius: 9px; background: {C['text']}; }}
"""
