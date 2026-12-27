"""Estilo propio de la app."""
from ..comun.estilo import BASE
from ..comun.tema import C

QSS = BASE + f"""
QWidget#raiz, QStackedWidget, QWidget#pagina, QScrollArea, QScrollArea > QWidget > QWidget {{ background: {C['bg']}; }}
QScrollArea {{ border: none; }}
QFrame#card QWidget {{ background: transparent; }}
QLabel#muted {{ color: {C['muted']}; font-size: 9pt; }}
QPushButton, QFrame#card QPushButton {{ background: {C['chip']}; border: none; border-radius: 11px; padding: 8px 14px; font-weight: 500; }}
QPushButton:hover, QFrame#card QPushButton:hover {{ background: {C['chiph']}; }}
QPushButton:disabled, QFrame#card QPushButton:disabled {{ color: {C['muted']}; }}
QFrame#card QPushButton[opcion="true"]:checked, QFrame#card QPushButton#primario {{ background: {C['acc']}; color: #06201c; font-weight: 700; }}
QFrame#card QLineEdit {{ background: {C['chip']}; border: none; border-radius: 10px; padding: 8px 12px; }}
QSlider::groove:horizontal {{ height: 6px; background: {C['chip']}; border-radius: 3px; }}
QSlider::handle:horizontal {{ width: 18px; margin: -6px 0; border-radius: 9px; background: {C['text']}; }}
QFrame#card QComboBox, QFrame#card QTimeEdit, QFrame#card QSpinBox {{ background: {C['chip']}; border: none; border-radius: 10px;
                          padding: 7px 10px; }}
QComboBox QAbstractItemView {{ background: {C['chip']}; selection-background-color: {C['acc']}; selection-color: #06201c; }}
QCheckBox {{ spacing: 8px; padding: 3px 0; }}
QFrame#card QCheckBox::indicator {{ width: 18px; height: 18px; border-radius: 6px; background: {C['chip']}; }}
QFrame#card QCheckBox::indicator:checked {{ background: {C['acc']}; }}
QScrollBar:vertical {{ background: transparent; width: 10px; }}
"""
