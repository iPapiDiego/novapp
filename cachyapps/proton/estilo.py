"""Estilo propio de Proton."""
from ..comun.estilo import BASE
from ..comun.tema import C

QSS = BASE + f"""
QWidget#raiz, QStackedWidget, QScrollArea, QScrollArea > QWidget > QWidget {{ background: {C['bg']}; border: none; }}
QFrame#card:hover {{ background: #24242b; }}
QLabel#grande {{ font-size: 18pt; font-weight: 700; }}
QPushButton[nav="true"] {{ padding-left: 12px; }}
QLabel#muted {{ color: {C['muted']}; font-size: 9pt; }}
QLabel#aviso {{ color: {C['yel']}; font-size: 9pt; }}
QLabel#pill {{ background: {C['chip']}; border-radius: 9px; padding: 2px 9px; font-size: 8.5pt; }}
QPushButton#primario {{ background: {C['acc']}; color: #06201c; font-weight: 700; }}
QPushButton:disabled, QPushButton#primario:disabled {{ background: {C['chip']}; color: {C['muted']}; }}
QDialog#raiz {{ background: {C['bg']}; }}
QTextBrowser {{ background: {C['card']}; border: none; border-radius: 14px; padding: 10px 14px; }}
QProgressBar {{ background: {C['chip']}; border: none; border-radius: 3px; max-height: 6px; }}
QProgressBar::chunk {{ background: {C['acc']}; border-radius: 3px; }}
"""
