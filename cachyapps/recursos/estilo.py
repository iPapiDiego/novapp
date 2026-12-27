"""Estilo propio de la app."""
from ..comun.estilo import BASE
from ..comun.tema import C

QSS = BASE + f"""
QWidget#raiz, QStackedWidget, QScrollArea, QScrollArea > QWidget > QWidget {{ background: {C['bg']}; }}
QLabel#grande {{ font-size: 21pt; font-weight: 700; }}
QLabel#medio {{ font-size: 14pt; font-weight: 700; }}
QLabel#muted, QLabel#nota {{ color: {C['muted']}; font-size: 9pt; }}
QLabel#pill {{ background: {C['chip']}; border-radius: 10px; padding: 3px 11px; font-size: 9pt; font-weight: 600; }}
QPushButton:disabled {{ color: {C['muted']}; }}
QPushButton#peligro {{ background: {C['red']}; color: #2a0a0a; font-weight: 700; }}
QPushButton#primario {{ background: {C['acc']}; color: #06201c; font-weight: 700; }}
QLineEdit {{ background: {C['chip']}; border: none; border-radius: 10px; padding: 8px 12px; }}
QCheckBox {{ spacing: 8px; }}
QCheckBox::indicator {{ width: 18px; height: 18px; border-radius: 6px; background: {C['chip']}; }}
QCheckBox::indicator:checked {{ background: {C['acc']}; }}
QTableWidget {{ background: transparent; border: none; gridline-color: transparent; outline: 0;
               selection-background-color: {C['chiph']}; alternate-background-color: transparent; }}
QTableWidget::item {{ padding: 5px 8px; border: none; }}
QTableWidget::item:selected {{ background: {C['chiph']}; color: {C['text']}; }}
QHeaderView {{ background: transparent; }}
QHeaderView::section {{ background: transparent; color: {C['muted']}; border: none; padding: 8px; font-weight: 700;
                        font-size: 9pt; }}
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QMessageBox, QDialog {{ background: {C['card']}; }}
"""
