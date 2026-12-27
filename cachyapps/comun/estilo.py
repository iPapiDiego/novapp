"""Hoja de estilo compartida; cada app añade solo lo suyo."""
from .tema import C

BASE = f"""
QWidget {{ color: {C['text']}; }}
QWidget#lateral {{ background: {C['side']}; }}
QFrame#card {{ background: {C['card']}; border-radius: 18px; }}
QLabel {{ background: transparent; }}
QLabel#h1 {{ font-size: 20pt; font-weight: 700; }}
QLabel#h2 {{ font-size: 12pt; font-weight: 600; }}
QPushButton {{ background: {C['chip']}; border: none; border-radius: 11px; padding: 8px 16px; font-weight: 500; }}
QPushButton:hover {{ background: {C['chiph']}; }}
QPushButton[nav="true"] {{ background: transparent; text-align: left; padding: 11px 16px; border-radius: 12px;
                          font-size: 10.5pt; color: {C['muted']}; }}
QPushButton[nav="true"]:hover {{ background: {C['card']}; color: {C['text']}; }}
QPushButton[nav="true"]:checked {{ background: {C['card']}; color: {C['text']}; font-weight: 700; }}
QSlider::sub-page:horizontal {{ background: {C['acc']}; border-radius: 3px; }}
QScrollBar::handle:vertical {{ background: {C['chip']}; border-radius: 4px; min-height: 30px; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
"""
