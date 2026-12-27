"""Ventana del Novapp."""
import os, sys
from PySide6.QtCore import QObject, QProcess, QRunnable, QThreadPool, Qt, QTimer, Signal
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (QApplication, QHBoxLayout, QLabel, QMessageBox, QProgressBar, QPushButton,
                               QScrollArea, QVBoxLayout, QWidget)
from ..comun.archivos import leer_json
from ..comun.widgets import lbl, vaciar
from . import catalogo, instalador, versiones
from .estilo import QSS
from .tarjeta import TarjetaApp

# carpeta desde la que se instaló; si se ejecuta sin instalar, es la del propio código
AQUI = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class Aviso(QObject):
    listo = Signal(object)


class Tarea(QRunnable):
    """Trabajo lento fuera de la interfaz."""
    def __init__(self, trabajo, al_terminar):
        super().__init__(); self.trabajo = trabajo; self.aviso = Aviso(); self.aviso.listo.connect(al_terminar)

    def run(self):
        try: r = self.trabajo()
        except Exception as x:          # se muestra en la ventana en vez de perderse en el hilo
            r = x
        self.aviso.listo.emit(r)


class Ventana(QWidget):
    def __init__(self):
        super().__init__(); self.setObjectName("raiz"); self.setWindowTitle("Novapp")
        self.setAttribute(Qt.WA_StyledBackground)
        self.repo = leer_json(f"{catalogo.H}/{instalador.REGISTRO}", {}).get("origen") or AQUI
        distro, logo = catalogo.datos_distro()
        propio = f"{self.repo}/iconos/cachy-launcher.svg"
        icono = QIcon.fromTheme(logo, QIcon(propio)); self.setWindowIcon(icono)
        lay = QVBoxLayout(self); lay.setContentsMargins(24, 20, 24, 18); lay.setSpacing(12)
        cab = QHBoxLayout(); cab.setSpacing(14)
        dibujo = QLabel(); dibujo.setPixmap(icono.pixmap(48, 48)); cab.addWidget(dibujo)
        textos = QVBoxLayout(); textos.setSpacing(0); textos.addWidget(lbl("Novapp", "h1"))
        self.version = lbl(""); textos.addWidget(self.version); cab.addLayout(textos, 1)
        self.b_buscar = QPushButton("Buscar actualizaciones"); self.b_buscar.clicked.connect(self.buscar)
        self.b_actualizar = QPushButton("Actualizar todo"); self.b_actualizar.setObjectName("primario")
        self.b_actualizar.clicked.connect(self.actualizar); self.b_actualizar.setEnabled(False)
        cab.addWidget(self.b_buscar); cab.addWidget(self.b_actualizar); lay.addLayout(cab)
        self.distro = distro
        caja = QWidget(); self.lista = QVBoxLayout(caja); self.lista.setContentsMargins(0, 0, 0, 0)
        self.lista.setSpacing(10); self.lista.setAlignment(Qt.AlignTop)
        self.zona = QScrollArea(); self.zona.setWidgetResizable(True); self.zona.setWidget(caja); lay.addWidget(self.zona, 1)
        self.barra = QProgressBar(); self.barra.setRange(0, 0); self.barra.setTextVisible(False); self.barra.hide()
        lay.addWidget(self.barra)
        self.estado = lbl("", wrap=True); lay.addWidget(self.estado)
        self.resize(880, 640); self.setMinimumSize(720, 480)
        self.pintar()

    def pintar(self):
        instalados = catalogo.paquetes_instalados()
        self.version.setText(f"{self.distro} · versión {versiones.version(self.repo)}")
        if instalados is None: self.estado.setText("Esta distro no usa pacman: instala los paquetes a mano.")
        vaciar(self.lista)
        for app, datos in catalogo.APPS.items():
            falta = catalogo.faltan(app, instalados) if instalados is not None else []
            t = TarjetaApp(app, datos, f"{self.repo}/iconos/cachy-{app}.svg", catalogo.esta_instalada(app), falta)
            t.accion.connect(self.hacer); self.lista.addWidget(t)

    def ocupado(self, texto=""):
        """Con texto: bloquea los botones y muestra la barra; sin texto: libera."""
        si = bool(texto)
        self.barra.setVisible(si); self.zona.setEnabled(not si); self.b_buscar.setEnabled(not si)
        if si: self.b_actualizar.setEnabled(False); self.estado.setText(texto)

    def en_segundo_plano(self, texto, trabajo, despues):
        def fin(r):
            self.ocupado()
            if isinstance(r, Exception): self.estado.setText(f"No se pudo: {r}")
            else: despues(r)
        self.ocupado(texto); self.tarea = Tarea(trabajo, fin); QThreadPool.globalInstance().start(self.tarea)

    # ---------- acciones de cada app
    def hacer(self, que, app):
        nombre = catalogo.APPS[app]["nombre"]
        if que == "abrir":
            ok = QProcess.startDetached(f"{catalogo.H}/.local/bin/cachy-{app}", [])
            ok = ok[0] if isinstance(ok, tuple) else ok
            self.estado.setText(f"Abriendo {nombre}…" if ok else f"No pude abrir {nombre}.")
        elif que == "quitar":
            if QMessageBox.question(self, "Novapp", f"¿Quitar {nombre}? Tus ajustes se conservan.") != QMessageBox.Yes:
                return
            self.en_segundo_plano(f"Quitando {nombre}…", lambda: instalador.quitar([app]), lambda _: self.terminado(f"Quité {nombre}."))
        else:
            self.instalar(app)

    def instalar(self, app):
        nombre = catalogo.APPS[app]["nombre"]
        falta = catalogo.faltan(app, catalogo.paquetes_instalados() or set())
        if not falta: return self.copiar(app)
        texto = (f"{nombre} necesita estos paquetes:\n\n{chr(10).join(falta)}\n\n"
                 "Se instalarán con pacman y el sistema te pedirá tu contraseña. ¿Seguir?")
        if QMessageBox.question(self, "Novapp", texto) != QMessageBox.Yes: return
        self.ocupado(f"Instalando paquetes para {nombre}…")
        self.proceso = QProcess(self)

        def fin(codigo, _):
            self.ocupado()
            if codigo == 0: self.copiar(app)
            else: self.terminado("No se instalaron los paquetes. Si el sistema está desactualizado, actualízalo primero.")
        self.proceso.finished.connect(fin)
        self.proceso.start("pkexec", ["pacman", "-S", "--needed", "--noconfirm", *falta])

    def copiar(self, app):
        nombre = catalogo.APPS[app]["nombre"]
        self.en_segundo_plano(f"Instalando {nombre}…", lambda: instalador.instalar(self.repo, [app]),
                              lambda _: self.terminado(f"{nombre} está lista."))

    def terminado(self, texto):
        self.pintar(); self.estado.setText(texto)

    # ---------- actualizaciones
    def buscar(self):
        def fin(cambios):
            if cambios is None:
                self.estado.setText("No pude consultar GitHub (sin conexión, o el repositorio es privado y git no tiene tu cuenta).")
            elif not cambios:
                self.estado.setText("Estás al día.")
            else:
                self.estado.setText("Hay novedades:\n• " + "\n• ".join(cambios[:5]))
                self.b_actualizar.setEnabled(True)
        self.en_segundo_plano("Buscando actualizaciones…", lambda: versiones.novedades(self.repo), fin)

    def actualizar(self):
        def trabajo():
            ok, error = versiones.descargar(self.repo)
            if ok: instalador.instalar(self.repo, [a for a in catalogo.APPS if catalogo.esta_instalada(a)])
            return ok, error

        def fin(r):
            ok, error = r
            if not ok: return self.terminado("No pude actualizar. Revisa tu conexión e inténtalo otra vez.")
            self.reabrir()
        self.en_segundo_plano("Descargando e instalando…", trabajo, fin)

    def reabrir(self):
        """Arranca de nuevo el Novapp para que use la versión recién descargada."""
        propio = f"{catalogo.H}/.local/bin/cachy-launcher"
        if os.path.exists(propio):
            QProcess.startDetached(propio, ["--actualizado"]); QApplication.quit()
        else:
            self.terminado("Actualizado.")


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion"); app.setStyleSheet(QSS); app.setDesktopFileName("cachy-launcher")
    w = Ventana(); w.show()
    if len(sys.argv) == 3 and sys.argv[1] == "--captura":      # para revisar el diseño
        QTimer.singleShot(800, lambda: (w.grab().save(sys.argv[2]), app.quit()))
    else:
        if "--actualizado" in sys.argv: w.estado.setText("Actualizado. Cierra y abre tus apps para ver los cambios.")
        else: QTimer.singleShot(300, w.buscar)               # busca solo al abrir
    return app.exec()
