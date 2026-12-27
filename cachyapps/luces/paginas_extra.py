"""Páginas Temperatura y Ajustes."""
import subprocess
from PySide6.QtCore import QProcess, QTimer
from PySide6.QtWidgets import QCheckBox, QComboBox, QGridLayout, QHBoxLayout, QPushButton, QSpinBox
from ..comun.widgets import vaciar
from .piezas import guardar_reglas, lbl, pagina, tarjeta
from . import nucleo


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
        activo = subprocess.run(["systemctl", "--user", "is-active", "--quiet", "cachy-luces.service"]).returncode == 0
        self.servicio.setChecked(activo)
        s = subprocess.run(["pacman", "-Q", "openrgb"], capture_output=True, text=True).stdout.split()
        self.version.setText(f"Instalada: {s[1]}" if len(s) > 1 else "No pude leer la versión.")

    def cambiar_servicio(self, encender):
        subprocess.run(["systemctl", "--user", "enable" if encender else "disable", "--now", "cachy-luces.service"], capture_output=True)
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
