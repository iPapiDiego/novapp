"""Estilo propio de la app."""
from ..comun.estilo import BASE
from ..comun.tema import C

QSS = BASE + f"""
QWidget#raiz, QStackedWidget, QScrollArea, QScrollArea > QWidget > QWidget {{ background: {C['bg']}; }}
QLabel#grande {{ font-size: 21pt; font-weight: 700; }}
QLabel#muted, QLabel#nota {{ color: {C['muted']}; font-size: 9pt; }}
QLabel#pill {{ background: {C['chip']}; border-radius: 10px; padding: 3px 11px; font-size: 9pt; font-weight: 600; }}
QLabel#pillacc {{ background: {C['acc']}; color: #06201c; border-radius: 10px; padding: 3px 11px;
                  font-size: 9pt; font-weight: 700; }}
QPushButton[chip="true"] {{ padding: 9px 6px; min-width: 66px; }}
QPushButton[chip="true"]:checked {{ background: {C['acc']}; color: #06201c; font-weight: 700; }}
QPushButton#primario {{ background: {C['acc']}; color: #06201c; font-weight: 700; padding: 10px 26px; }}
QPushButton#primario:hover {{ background: #52e6cf; }}
QSlider::groove:horizontal {{ height: 6px; background: {C['off']}; border-radius: 3px; }}
QSlider::handle:horizontal {{ background: #ffffff; width: 16px; height: 16px; margin: -5px 0; border-radius: 8px; }}
QComboBox {{ background: {C['chip']}; border: none; border-radius: 10px; padding: 7px 12px; }}
QComboBox:hover {{ background: {C['chiph']}; }}
QComboBox::drop-down {{ border: none; width: 24px; }}
QComboBox QAbstractItemView {{ background: {C['chip']}; border: 1px solid {C['line']}; border-radius: 8px;
                              selection-background-color: {C['acc']}; selection-color: #06201c; outline: 0; padding: 4px; }}
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
"""
