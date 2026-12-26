"""Páginas de Luces: Ambientes, Juegos, Horarios, Temperatura y Ajustes."""
import os, subprocess
from PySide6.QtCore import Qt, QTimer, QTime, QProcess
from PySide6.QtWidgets import (QWidget, QFrame, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QGridLayout,
                               QScrollArea, QComboBox, QTimeEdit, QSpinBox, QCheckBox)
import nucleo


def lbl(texto="", nombre="muted"):
    l = QLabel(texto); l.setObjectName(nombre); l.setWordWrap(True); return l


def tarjeta(titulo=""):
    f = QFrame(); f.setObjectName("card"); v = QVBoxLayout(f); v.setContentsMargins(18, 14, 18, 14); v.setSpacing(8)
    if titulo: v.addWidget(lbl(titulo, "h2"))
    return f, v


def pagina(titulo, ayuda):
    """Devuelve (widget con desplazamiento, layout donde poner el contenido)."""
    cuerpo = QWidget(); cuerpo.setObjectName("pagina"); v = QVBoxLayout(cuerpo)
    v.setContentsMargins(22, 22, 22, 22); v.setSpacing(12); v.setAlignment(Qt.AlignTop)
    v.addWidget(lbl(titulo, "h1")); v.addWidget(lbl(ayuda))
    s = QScrollArea(); s.setWidgetResizable(True); s.setWidget(cuerpo)
    return s, v


def vaciar(lay):
    while lay.count():
        x = lay.takeAt(0)
        if x.widget(): x.widget().hide(); x.widget().deleteLater()
        elif x.layout(): vaciar(x.layout())


def combo_acciones(elegida=""):
    c = QComboBox()
    for a in nucleo.acciones_posibles(): c.addItem(nucleo.texto_accion(a), a)
    if elegida and c.findData(elegida) < 0: c.addItem(nucleo.texto_accion(elegida), elegida)
    if elegida: c.setCurrentIndex(c.findData(elegida))
    return c


def guardar_reglas(app, r):
    nucleo.escribir_json(nucleo.AUTO, r)
    activo = subprocess.run(["systemctl", "--user", "enable", "--now", "luces.service"], capture_output=True).returncode == 0
    app.estado.setText("Guardado" if activo else "Guardado, pero el servicio automático no arrancó.")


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


class Temperatura:
    def __init__(self, app):
        self.app = app; self.cargando = False
        self.widget, v = pagina("Color según temperatura",
                                "Azul en frío y rojo en caliente. Los juegos y horarios tienen prioridad.")
        f, fv = tarjeta()
        self.activa = QCheckBox("Activar"); fv.addWidget(self.activa)
        fila = QHBoxLayout(); self.fuente = QComboBox()
        self.fuente.addItem("Procesador", "cpu"); self.fuente.addItem("Gráfica", "gpu")
        self.frio, self.caliente = QSpinBox(), QSpinBox()
        for s in (self.frio, self.caliente): s.setRange(20, 100); s.setSuffix(" °C")
        for w in (lbl("Medir"), self.fuente, lbl("Azul hasta"), self.frio, lbl("Rojo desde"), self.caliente): fila.addWidget(w)
        fila.addStretch(); fv.addLayout(fila); v.addWidget(f)
        f, fv = tarjeta("Aparatos que cambian de color"); self.cajas = QGridLayout(); fv.addLayout(self.cajas); v.addWidget(f)
        self.ahora = lbl("", "h2"); v.addWidget(self.ahora)
        self.activa.toggled.connect(self.guardar); self.fuente.currentIndexChanged.connect(self.guardar)
        self.frio.valueChanged.connect(self.guardar); self.caliente.valueChanged.connect(self.guardar)
        self.reloj = QTimer(self.widget); self.reloj.timeout.connect(self.medir); self.reloj.start(2000)

    def mostrar(self):
        self.cargando = True; t = nucleo.reglas()["temperatura"]
        self.activa.setChecked(t["activa"]); self.fuente.setCurrentIndex(self.fuente.findData(t["fuente"]))
        self.frio.setValue(t["frio"]); self.caliente.setValue(t["caliente"])
        vaciar(self.cajas); self.marcas = []
        for k, g in enumerate(self.app.grupos):
            c = QCheckBox(g["nombre"]); c.setChecked(g["clave"] in t["aparatos"]); c.toggled.connect(self.guardar)
            self.cajas.addWidget(c, k // 3, k % 3); self.marcas.append((g["clave"], c))
        self.cargando = False; self.medir()

    def medir(self):
        if not self.widget.isVisible(): return
        t = nucleo.temperatura(self.fuente.currentData())
        if t is None: return self.ahora.setText("No pude leer la temperatura.")
        c = nucleo.color_temperatura(t, self.frio.value(), self.caliente.value())
        self.ahora.setText(f"Ahora: {t:.0f} °C  <span style='color:{c}'>●</span>")

    def guardar(self, *_):
        if self.cargando: return
        r = nucleo.reglas()
        r["temperatura"] = dict(activa=self.activa.isChecked(), fuente=self.fuente.currentData(), frio=self.frio.value(),
                                caliente=self.caliente.value(), aparatos=[k for k, c in self.marcas if c.isChecked()])
        guardar_reglas(self.app, r)
        if self.activa.isChecked() and not r["temperatura"]["aparatos"]: self.app.estado.setText("Marca al menos un aparato.")


class Ajustes:
    def __init__(self, app):
        self.app = app; self.widget, v = pagina("Ajustes", "Opciones de la app.")
        f, fv = tarjeta("Aparatos visibles"); fv.addWidget(lbl("Desmarca los que no quieras ver ni cambiar."))
        self.cajas = QGridLayout(); fv.addLayout(self.cajas); v.addWidget(f)
        f, fv = tarjeta("Automatizaciones")
        self.servicio = QCheckBox("Aplicar juegos, horarios y temperatura (servicio en segundo plano)")
        self.servicio.clicked.connect(self.cambiar_servicio); fv.addWidget(self.servicio); v.addWidget(f)
        f, fv = tarjeta("OpenRGB")
        fv.addWidget(lbl("Se actualiza junto con el sistema. Aquí ves si hay una versión nueva."))
        self.version = lbl("", "h2"); fv.addWidget(self.version)
        fila = QHBoxLayout()
        self.b_buscar = QPushButton("Buscar actualización"); self.b_buscar.clicked.connect(self.buscar)
        b = QPushButton("Volver a detectar aparatos"); b.clicked.connect(app.buscar_de_nuevo)
        fila.addWidget(self.b_buscar); fila.addWidget(b); fila.addStretch(); fv.addLayout(fila); v.addWidget(f)

    def mostrar(self):
        vaciar(self.cajas)
        ocultos = set(self.app.ajustes.get("ocultos", []))
        for k, (clave, nombre) in enumerate(self.app.todos_los_aparatos()):
            c = QCheckBox(nombre); c.setChecked(clave not in ocultos)
            c.toggled.connect(lambda ver, clave=clave: self.app.mostrar_aparato(clave, ver)); self.cajas.addWidget(c, k // 2, k % 2)
        activo = subprocess.run(["systemctl", "--user", "is-active", "--quiet", "luces.service"]).returncode == 0
        self.servicio.setChecked(activo)
        s = subprocess.run(["pacman", "-Q", "openrgb"], capture_output=True, text=True).stdout.split()
        self.version.setText(f"Instalada: {s[1]}" if len(s) > 1 else "No pude leer la versión.")

    def cambiar_servicio(self, encender):
        subprocess.run(["systemctl", "--user", "enable" if encender else "disable", "--now", "luces.service"], capture_output=True)
        self.app.estado.setText("Automatizaciones encendidas" if encender else "Automatizaciones apagadas")

    def buscar(self):
        self.b_buscar.setEnabled(False); self.version.setText("Buscando…")
        p = QProcess(self.widget)

        def fin(codigo, _):
            s = bytes(p.readAllStandardOutput()).decode(errors="ignore")
            nueva = next((l for l in s.splitlines() if l.startswith("openrgb ")), "")
            if nueva: self.version.setText(f"Hay una nueva: {nueva[8:]} — actualiza el sistema (arch-update).")
            elif codigo in (0, 2): self.version.setText("Estás al día.")
            else: self.version.setText("No pude comprobarlo.")
            self.b_buscar.setEnabled(True)
        p.finished.connect(fin); p.start("checkupdates", [])
