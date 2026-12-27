"""Estilo propio de VRR."""
from ..comun.estilo import BASE
from ..comun.tema import C

QSS = BASE + f"""
QWidget#raiz, QScrollArea, QScrollArea > QWidget > QWidget {{ background: {C['bg']}; border: none; }}
QFrame#card:hover {{ background: #24242b; }}
QLabel#muted {{ color: {C['muted']}; font-size: 9pt; }}
QLabel#pill {{ background: {C['chip']}; border-radius: 9px; padding: 2px 9px; font-size: 8.5pt; color: {C['acc']}; }}
QDialog#raiz {{ background: {C['bg']}; }}
QLabel#aviso {{ color: {C['yel']}; font-size: 9pt; }}
QLineEdit {{ background: {C['chip']}; border: none; border-radius: 10px; padding: 8px 12px; }}
QListWidget {{ background: {C['card']}; border: none; border-radius: 14px; padding: 6px; }}
QListWidget::item {{ padding: 6px; border-radius: 8px; }}
QListWidget::item:selected {{ background: {C['chiph']}; }}
QPushButton:checked {{ background: {C['acc']}; color: #06201c; font-weight: 700; }}
QPushButton#primario {{ background: {C['acc']}; color: #06201c; font-weight: 700; }}
QPushButton:disabled {{ color: {C['muted']}; }}
"""
