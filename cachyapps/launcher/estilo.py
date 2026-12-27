"""Estilo propio del launcher."""
from ..comun.estilo import BASE
from ..comun.tema import C

QSS = BASE + f"""
QWidget#raiz, QScrollArea, QScrollArea > QWidget > QWidget {{ background: {C['bg']}; border: none; }}
QLabel#aviso {{ color: {C['yel']}; font-size: 9pt; }}
QLabel#pill {{ background: {C['chip']}; border-radius: 9px; padding: 2px 9px; font-size: 8.5pt; }}
QPushButton {{ background: {C['chip']}; border: none; border-radius: 11px; padding: 8px 16px; }}
QPushButton:hover {{ background: {C['chiph']}; }}
QPushButton#primario {{ background: {C['acc']}; color: #06201c; font-weight: 700; }}
QPushButton:disabled, QPushButton#primario:disabled {{ background: {C['chip']}; color: {C['muted']}; }}
QProgressBar {{ background: {C['chip']}; border: none; border-radius: 3px; max-height: 6px; }}
QProgressBar::chunk {{ background: {C['acc']}; border-radius: 3px; }}
"""
