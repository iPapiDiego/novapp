"""Tarjetas que usan varias páginas."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QScrollArea, QVBoxLayout, QWidget
from ..comun.tema import C
from ..comun.widgets import lbl
from .graficos import Barra


class Dato(QFrame):
    """Tarjeta pequeña: valor grande + etiqueta."""
    def __init__(self, titulo):
        super().__init__()
        self.setObjectName("card")
        lay = QVBoxLayout(self); lay.setContentsMargins(20, 14, 20, 14); lay.setSpacing(0)
        self.v = QLabel("—"); self.v.setObjectName("medio")
        lay.addWidget(self.v); lay.addWidget(lbl(titulo))

    def poner(self, t): self.v.setText(t)


class Pagina(QScrollArea):
    def __init__(self, titulo):
        super().__init__()
        self.setWidgetResizable(True); self.setFrameShape(QFrame.NoFrame)
        cont = QWidget(); self.setWidget(cont)
        self.lay = QVBoxLayout(cont); self.lay.setContentsMargins(26, 22, 26, 22); self.lay.setSpacing(16)
        h = QLabel(titulo); h.setObjectName("h1"); self.lay.addWidget(h)

    def actualizar(self, m): pass


def fila_datos(*datos, lay):
    f = QHBoxLayout(); f.setSpacing(16)
    for d in datos: f.addWidget(d, 1)
    lay.addLayout(f)


class TopProcesos(QFrame):
    def __init__(self, titulo, n=5, base="acc"):
        super().__init__()
        self.setObjectName("card")
        lay = QVBoxLayout(self); lay.setContentsMargins(22, 16, 22, 16); lay.setSpacing(8)
        lay.addWidget(lbl(titulo.upper(), "muted"))
        self.f = []
        for _ in range(n):
            r = QHBoxLayout(); r.setSpacing(12)
            nom = QLabel("—"); nom.setMinimumWidth(190)
            b = Barra(base); val = QLabel(""); val.setMinimumWidth(80); val.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            r.addWidget(nom); r.addWidget(b, 1); r.addWidget(val); lay.addLayout(r); self.f.append((nom, b, val))

    def poner(self, items):          # [(nombre, fracción 0-100, texto)]
        for i, (nom, b, val) in enumerate(self.f):
            if i < len(items):
                nom.setText(items[i][0][:26]); b.poner(items[i][1]); val.setText(items[i][2])
            else:
                nom.setText("—"); b.poner(0); val.setText("")


# ---------------------------------------------------------------- Resumen
class TarjetaResumen(QFrame):
    def __init__(self, titulo, izq, grafica):
        super().__init__()
        self.setObjectName("card")
        lay = QVBoxLayout(self); lay.setContentsMargins(20, 16, 20, 14); lay.setSpacing(8)
        cab = QHBoxLayout(); t = QLabel(titulo); t.setObjectName("h2")
        self.der = lbl(""); self.der.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        cab.addWidget(t); cab.addStretch(); cab.addWidget(self.der); lay.addLayout(cab)
        cuerpo = QHBoxLayout(); cuerpo.setSpacing(16)
        cuerpo.addWidget(izq, 0, Qt.AlignVCenter); cuerpo.addWidget(grafica, 1); lay.addLayout(cuerpo, 1)
        self.pie = lbl(""); lay.addWidget(self.pie)


class Velocidades(QWidget):
    """Dos cifras grandes apiladas (↓/↑ o lectura/escritura)."""
    def __init__(self, t1, c1, t2, c2):
        super().__init__()
        lay = QVBoxLayout(self); lay.setContentsMargins(0, 0, 0, 0); lay.setSpacing(6)
        self.a = QLabel("—"); self.a.setObjectName("medio"); self.b = QLabel("—"); self.b.setObjectName("medio")
        self.a.setStyleSheet(f"color: {C[c1]};"); self.b.setStyleSheet(f"color: {C[c2]};")
        lay.addWidget(lbl(t1)); lay.addWidget(self.a); lay.addWidget(lbl(t2)); lay.addWidget(self.b)
        self.setFixedWidth(116)

    def poner(self, a, b): self.a.setText(a); self.b.setText(b)
