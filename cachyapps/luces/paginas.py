"""Páginas Ambientes, Juegos y Horarios."""
from PySide6.QtCore import QTime, Qt
from PySide6.QtWidgets import QComboBox, QGridLayout, QHBoxLayout, QPushButton, QTimeEdit, QVBoxLayout
from ..comun.widgets import vaciar
from .piezas import guardar_reglas, lbl, pagina, tarjeta
from . import nucleo


class Ambientes:
    def __init__(self, app):
        self.app = app; self.widget, v = pagina("Ambientes", "Un clic y se aplica a todos tus aparatos.")
        g = QGridLayout(); g.setSpacing(12)
        for k, (nombre, (_, colores)) in enumerate(nucleo.AMBIENTES.items()):
            paradas = colores * 2 if len(colores) == 1 else colores
            tramos = ", ".join(f"stop:{i / (len(paradas) - 1):.2f} {c}" for i, c in enumerate(paradas))
            if nombre == "Arcoíris":
                tramos = "stop:0 #ff0000, stop:0.25 #ffd000, stop:0.5 #00ff3c, stop:0.75 #0090ff, stop:1 #9d00ff"
            b = QPushButton(nombre); b.setFixedHeight(92); b.setCursor(Qt.PointingHandCursor)
            b.setStyleSheet(f"QPushButton {{ background: qlineargradient(x1:0, y1:0, x2:1, y2:1, {tramos}); border-radius: 18px;"
                            f" color: {'#111111' if nombre in ('Hielo', 'Solo teclado') else 'white'}; font-size: 14pt;"
                            " font-weight: 700; border: 2px solid transparent; }"
                            " QPushButton:hover { border: 2px solid white; }")
            b.clicked.connect(lambda _=False, n=nombre: self.aplicar(n)); g.addWidget(b, k // 3, k % 3)
        v.addLayout(g)

    def aplicar(self, nombre):
        if not self.app.listo: return
        args, cambios = nucleo.ordenes_ambiente(nombre, self.app.aparatos)
        self.app.mandar(args, cambios)

    def mostrar(self): pass


class Juegos:
    def __init__(self, app):
        self.app = app
        self.widget, v = pagina("Automático por juego",
                                "Al abrir el juego desde Steam se aplica tu elección; al cerrarlo vuelven tus colores.")
        f, fv = tarjeta("Añadir"); fila = QHBoxLayout()
        self.juego = QComboBox(); self.accion = QComboBox()
        b = QPushButton("Añadir"); b.setObjectName("primario"); b.clicked.connect(self.anadir)
        fila.addWidget(self.juego, 1); fila.addWidget(self.accion, 1); fila.addWidget(b); fv.addLayout(fila); v.addWidget(f)
        self.lista = QVBoxLayout(); v.addLayout(self.lista)

    def mostrar(self):
        self.nombres = {"*": "Cualquier juego", **nucleo.juegos_instalados()}
        self.juego.clear()
        for k, n in self.nombres.items(): self.juego.addItem(n, k)
        self.accion.clear()
        for a in nucleo.acciones_posibles(): self.accion.addItem(nucleo.texto_accion(a), a)
        vaciar(self.lista)
        for appid, accion in nucleo.reglas()["juegos"].items():
            f, fv = tarjeta(); fila = QHBoxLayout()
            fila.addWidget(lbl(self.nombres.get(appid, f"Juego {appid}"), "h2"), 1); fila.addWidget(lbl(nucleo.texto_accion(accion)))
            b = QPushButton("Quitar"); b.clicked.connect(lambda _=False, k=appid: self.quitar(k)); fila.addWidget(b)
            fv.addLayout(fila); self.lista.addWidget(f)

    def anadir(self):
        r = nucleo.reglas(); r["juegos"][self.juego.currentData()] = self.accion.currentData()
        guardar_reglas(self.app, r); self.mostrar()

    def quitar(self, appid):
        r = nucleo.reglas(); r["juegos"].pop(appid, None); guardar_reglas(self.app, r); self.mostrar()


class Horarios:
    def __init__(self, app):
        self.app = app
        self.widget, v = pagina("Horarios", "Entre esas horas se aplica tu elección. Un juego abierto tiene prioridad.")
        f, fv = tarjeta("Nuevo horario"); fila = QHBoxLayout()
        self.desde, self.hasta = QTimeEdit(QTime(23, 0)), QTimeEdit(QTime(7, 0))
        for w in (self.desde, self.hasta): w.setDisplayFormat("HH:mm")
        self.accion = QComboBox()
        b = QPushButton("Añadir"); b.setObjectName("primario"); b.clicked.connect(self.anadir)
        for w in (lbl("De"), self.desde, lbl("a"), self.hasta): fila.addWidget(w)
        fila.addWidget(self.accion, 1); fila.addWidget(b); fv.addLayout(fila); v.addWidget(f)
        self.lista = QVBoxLayout(); v.addLayout(self.lista)

    def mostrar(self):
        self.accion.clear()
        for a in nucleo.acciones_posibles(): self.accion.addItem(nucleo.texto_accion(a), a)
        self.accion.setCurrentIndex(self.accion.findData("apagar"))
        vaciar(self.lista)
        for i, h in enumerate(nucleo.reglas()["horarios"]):
            f, fv = tarjeta(); fila = QHBoxLayout()
            fila.addWidget(lbl(f"{h['desde']} – {h['hasta']}", "h2"), 1); fila.addWidget(lbl(nucleo.texto_accion(h["accion"])))
            b = QPushButton("Quitar"); b.clicked.connect(lambda _=False, i=i: self.quitar(i)); fila.addWidget(b)
            fv.addLayout(fila); self.lista.addWidget(f)

    def anadir(self):
        d, h = self.desde.time().toString("HH:mm"), self.hasta.time().toString("HH:mm")
        if d == h: return self.app.estado.setText("Las dos horas son iguales.")
        r = nucleo.reglas(); r["horarios"].append(dict(desde=d, hasta=h, accion=self.accion.currentData()))
        guardar_reglas(self.app, r); self.mostrar()

    def quitar(self, i):
        r = nucleo.reglas(); r["horarios"].pop(i); guardar_reglas(self.app, r); self.mostrar()
