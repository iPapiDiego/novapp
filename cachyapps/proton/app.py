"""Ventana de Proton."""
import sys
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (QApplication, QHBoxLayout, QLabel, QMessageBox, QPushButton, QScrollArea,
                               QStackedWidget, QVBoxLayout, QWidget)
from ..comun.animacion import Anillo, Esqueleto, aparecer
from ..comun.iconos import qicono
from ..comun.tema import icono
from ..comun.widgets import Logo, lbl, vaciar
from . import descarga, fuentes, steam
from .estilo import QSS
from .hilos import Hilo
from .notas import Notas
from .panel import Panel
from .tarjeta import ASPECTO, baldosa, boton, resumen, tarjeta

TITULO = "Proton"
MESES = "ene feb mar abr may jun jul ago sep oct nov dic".split()


def fecha(iso):
    a, m, d = iso.split("-")
    return f"{int(d)} {MESES[int(m) - 1]} {a}"


class Ventana(QWidget):
    def __init__(self):
        super().__init__(); self.setObjectName("raiz"); self.setWindowTitle(TITULO)
        self.setAttribute(Qt.WA_StyledBackground)
        self.setWindowIcon(QIcon(icono("cachy-proton")))
        self.steam = steam.raiz(); self.listas = {}; self.pesos = {}; self.hilo = None; self.consultas = []
        self.pendientes = 0; self.animar = set()
        raiz = QHBoxLayout(self); raiz.setContentsMargins(0, 0, 0, 0); raiz.setSpacing(0)
        lat = QWidget(); lat.setObjectName("lateral"); lat.setFixedWidth(210)
        lat.setAttribute(Qt.WA_StyledBackground)
        ll = QVBoxLayout(lat); ll.setContentsMargins(14, 18, 14, 18); ll.setSpacing(4)
        cab = QHBoxLayout(); cab.setContentsMargins(6, 0, 0, 14); cab.setSpacing(10)
        t = QLabel(TITULO); t.setObjectName("h2"); t.setStyleSheet("font-size: 15pt;")
        cab.addWidget(Logo(icono("cachy-proton"))); cab.addWidget(t); cab.addStretch(); ll.addLayout(cab)
        self.pag = QStackedWidget(); self.navs = []; self.paginas = {}; self.claves = ["mias", *fuentes.FUENTES]
        for i, clave in enumerate(self.claves):
            f = fuentes.FUENTES.get(clave, dict(nombre="Instaladas", texto="Lo que Steam puede usar en este equipo."))
            self.paginas[clave] = self.pagina(clave, f["nombre"], f["texto"])
            b = QPushButton(f"  {f['nombre']}"); b.setCheckable(True); b.setProperty("nav", True)
            b.setCursor(Qt.PointingHandCursor); b.clicked.connect(lambda _=False, i=i: self.ir(i))
            ll.addWidget(b); self.navs.append(b)
        ll.addStretch()
        buscando = QHBoxLayout(); self.giro = Anillo(20); self.giro.hide(); buscando.addWidget(self.giro)
        self.b_buscar = boton("Buscar de nuevo", "refrescar", lambda: self.consultar(True))
        buscando.addWidget(self.b_buscar, 1); ll.addLayout(buscando)
        derecha = QVBoxLayout(); derecha.setContentsMargins(0, 0, 0, 14); derecha.addWidget(self.pag, 1)
        pie = QVBoxLayout(); pie.setContentsMargins(22, 0, 22, 0)
        self.panel = Panel(self.cancelar); pie.addWidget(self.panel.caja); derecha.addLayout(pie)
        raiz.addWidget(lat); raiz.addLayout(derecha, 1)
        self.resize(1040, 720); self.setMinimumSize(860, 580); self.ir(0); self.pintar()
        if self.steam: self.consultar()
        else: self.panel.terminar("No encuentro Steam", "Instálalo y ábrelo una vez.")

    def pagina(self, clave, titulo, texto):
        caja = QWidget(); lay = QVBoxLayout(caja); lay.setContentsMargins(22, 22, 22, 12); lay.setSpacing(12)
        cab = QHBoxLayout(); cab.setSpacing(14); color, dibujo = ASPECTO[clave]
        cab.addWidget(baldosa(dibujo, color, 52))
        textos = QVBoxLayout(); textos.setSpacing(0); textos.addWidget(lbl(titulo, "h1")); textos.addWidget(lbl(texto, wrap=True))
        cab.addLayout(textos, 1); lay.addLayout(cab)
        lista = QVBoxLayout(); lista.setSpacing(10); lay.addLayout(lista); lay.addStretch()
        zona = QScrollArea(); zona.setWidgetResizable(True); zona.setWidget(caja); self.pag.addWidget(zona)
        return lista

    def ir(self, i):
        self.pag.setCurrentIndex(i)
        for k, (b, clave) in enumerate(zip(self.navs, self.claves)):
            color, dibujo = ASPECTO[clave]
            b.setChecked(k == i); b.setIcon(qicono(dibujo, color if k == i else "muted"))
        self.entrada(self.claves[i])

    def entrada(self, clave):
        """Las tarjetas de la página aparecen una tras otra."""
        lay = self.paginas[clave]
        for n in range(min(lay.count(), 8)):
            w = lay.itemAt(n).widget()
            if w and not isinstance(w, Esqueleto): aparecer(w, n * 45)

    # ---------- versiones publicadas
    def consultar(self, forzar=False):
        if self.pendientes: return
        self.pendientes = len(fuentes.FUENTES); self.giro.show(); self.b_buscar.setEnabled(False)
        if forzar: self.listas = {}; self.pintar()
        self.consultas = []
        for clave in fuentes.FUENTES:
            h = Hilo(self, lambda _, c=clave: fuentes.versiones(c, forzar))
            h.listo.connect(lambda r, c=clave: self.llegaron(c, r)); self.consultas.append(h); h.start()

    def llegaron(self, clave, r):
        self.listas[clave] = r; self.pendientes -= 1
        if not self.pendientes: self.giro.hide(); self.b_buscar.setEnabled(True)
        self.pintar()
        for c in (clave, "mias"):
            if self.claves[self.pag.currentIndex()] == c: self.entrada(c)

    # ---------- pantalla
    def pintar(self):
        if not self.steam: return
        mias, usos = steam.instaladas(self.steam), steam.usos(self.steam)
        carpetas = {m["carpeta"] for m in mias}
        self.pintar_mias(mias, usos)
        for clave in fuentes.FUENTES:
            lay = self.paginas[clave]; vaciar(lay); lista = self.listas.get(clave)
            if lista is None:
                for _ in range(5): lay.addWidget(Esqueleto())
                continue
            if isinstance(lista, Exception) or not lista:
                lay.addWidget(lbl("No pude consultar las versiones. Revisa tu conexión y pulsa «Buscar de nuevo».", wrap=True))
                continue
            for n, v in enumerate(lista[:12]):
                puesta = v["carpeta"] in carpetas
                lay.addWidget(self.fila_version(v, puesta, "Instalada" if puesta else "La más nueva" if n == 0 else ""))

    def fila_version(self, v, puesta, etiqueta, titulo=None):
        botones = []
        botones.append(boton("Notas", "notas", lambda: self.ver_notas(v)))
        if not puesta:
            b = boton("Instalar", "bajar", lambda: self.instalar(v), principal=True)
            b.setEnabled(self.hilo is None); botones.append(b)
        return tarjeta(titulo or v["version"], f"{fecha(v['fecha'])} · descarga de {v['peso'] / 1e6:.0f} MB",
                       ASPECTO[v["fuente"]], etiqueta, botones)

    def pintar_mias(self, mias, usos):
        lay = self.paginas["mias"]; vaciar(lay); carpetas = {m["carpeta"] for m in mias}
        nuevas = []
        for f_clave, f in fuentes.FUENTES.items():
            lista = self.listas.get(f_clave)
            tengo = any(m["propia"] and m["carpeta"].lower().startswith(f["prefijo"]) for m in mias)
            if tengo and isinstance(lista, list) and lista and lista[0]["carpeta"] not in carpetas:
                nuevas.append((f["nombre"], lista[0]))
        for m in mias:
            if m["ruta"] not in self.pesos: self.pesos[m["ruta"]] = steam.peso(m["ruta"])
        casillas = QWidget(); h = QHBoxLayout(casillas); h.setContentsMargins(0, 0, 0, 0); h.setSpacing(10)
        h.addWidget(resumen(str(len(mias)), "instaladas", "caja", "acc2"))
        h.addWidget(resumen(f"{sum(self.pesos[m['ruta']] for m in mias) / 1e9:.1f} GB", "en disco", "disco", "yel"))
        h.addWidget(resumen("…" if self.pendientes else str(len(nuevas)), "por actualizar", "subir", "grn"))
        lay.addWidget(casillas)
        for nombre, v in nuevas:
            lay.addWidget(self.fila_version(v, False, "Actualización", f"Nuevo {nombre}: {v['version']}"))
        for m in mias:
            juegos = usos.get(m["interno"], [])
            detalle = f"{self.pesos[m['ruta']] / 1e9:.1f} GB · " + (
                f"La usan: {', '.join(juegos[:4])}{'…' if len(juegos) > 4 else ''}" if juegos else "Ningún juego la tiene elegida")
            clave = next((c for c, f in fuentes.FUENTES.items() if m["carpeta"].lower().startswith(f["prefijo"])), "mias")
            botones = [boton("Quitar", "papelera", lambda m=m, j=juegos: self.quitar(m, j))] if m["propia"] else []
            v = self.publicada(m["carpeta"])
            if v: botones.insert(0, boton("Notas", "notas", lambda v=v: self.ver_notas(v)))
            lay.addWidget(tarjeta(m["carpeta"], detalle, ASPECTO[clave], "" if m["propia"] else "La actualiza el sistema", botones))
        if not mias: lay.addWidget(lbl("Aún no hay ninguna. Elige una en el menú de la izquierda.", wrap=True))
        lay.addWidget(lbl("Los Proton oficiales de Valve los instala y actualiza Steam.", wrap=True))

    # ---------- notas
    def publicada(self, carpeta):
        for lista in self.listas.values():
            if isinstance(lista, list):
                for v in lista:
                    if v["carpeta"] == carpeta: return v

    def ver_notas(self, v):
        lista = self.listas[v["fuente"]]
        Notas(self, lista, lista.index(v), fecha).exec()

    # ---------- acciones
    def instalar(self, v):
        if self.hilo: return
        self.hilo = Hilo(self, lambda h: descarga.instalar(v, self.steam, h.avisar, h.isInterruptionRequested))
        self.hilo.avance.connect(self.panel.avance); self.hilo.listo.connect(lambda r: self.instalada(v, r))
        self.panel.empezar(v["carpeta"], v["peso"]); self.hilo.start(); self.pintar()

    def instalada(self, v, r):
        self.hilo = None; self.pintar()
        if isinstance(r, descarga.Cancelado): self.panel.terminar("Cancelado", "No se instaló nada.")
        elif isinstance(r, Exception): self.panel.terminar("No se pudo instalar", str(r))
        else: self.panel.terminar(f"✓ {v['carpeta']} instalada",
                                  "Cierra y abre Steam. Luego elígela en el juego: Propiedades → Compatibilidad.")

    def cancelar(self):
        if self.hilo: self.hilo.requestInterruption(); self.panel.estado.setText("Cancelando…")

    def quitar(self, m, juegos):
        aviso = f"\n\nLa tienen elegida: {', '.join(juegos[:8])}. Tendrás que elegirles otra." if juegos else ""
        if QMessageBox.question(self, TITULO, f"¿Mandar {m['carpeta']} a la papelera?{aviso}") != QMessageBox.Yes: return
        ok = steam.quitar(m["ruta"]); self.pintar()
        self.panel.terminar("En la papelera" if ok else "No pude quitarla",
                            "Vacíala para recuperar el espacio." if ok else m["carpeta"])

    def closeEvent(self, e):
        if self.hilo: self.hilo.requestInterruption(); self.hilo.wait()
        for h in self.consultas: h.wait(3000)
        super().closeEvent(e)


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion"); app.setStyleSheet(QSS); app.setDesktopFileName("cachy-proton")
    w = Ventana(); w.show()
    return app.exec()
