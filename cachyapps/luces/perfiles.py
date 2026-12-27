"""Página Perfiles."""
import json, os, re, shutil, subprocess, time
from PySide6.QtCore import QProcess, QTimer
from PySide6.QtWidgets import QHBoxLayout, QMessageBox, QPushButton
from ..comun.widgets import card, lbl, vaciar
from .fichas import ARRANQUE, PERFILES, TEMPORAL
from . import nucleo


class Perfiles:
    """Página Perfiles."""

    # ---------- perfiles
    def pintar_perfiles(self):
        vaciar(self.lista)
        nombres = sorted((f[:-5] for f in os.listdir(PERFILES) if f.endswith(".json") and not f.startswith("zz_")),
                         key=lambda n: (n != ARRANQUE, n.lower())) if os.path.isdir(PERFILES) else []
        for n in nombres:
            f = card(); h = QHBoxLayout(f); h.setContentsMargins(18, 10, 14, 10); h.setSpacing(8)
            h.addWidget(lbl("Al encender" if n == ARRANQUE else n, "h2")); h.addStretch()
            botones = [("Aplicar", self.cargar_perfil)]
            if n != ARRANQUE: botones += [("Usar al encender", self.usar_al_encender), ("Borrar", self.borrar_perfil)]
            for t, fn in botones:
                b = QPushButton(t); b.clicked.connect(lambda _=False, n=n, fn=fn: fn(n)); h.addWidget(b)
            self.lista.addWidget(f)

    def guardar_perfil(self):
        n = self.nombre.text().strip()
        if not re.fullmatch(r"[\w][\w \-]*", n) or n.lower() in (ARRANQUE, TEMPORAL):
            return self.estado.setText("Pon un nombre con letras o números (distinto de «prueba»).")
        if os.path.exists(f"{PERFILES}/{n}.json") and QMessageBox.question(self, "Luces", f"¿Reemplazar «{n}»?") != QMessageBox.Yes:
            return

        def hecho(ok, salida):
            self.estado.setText(f"Guardé «{n}»" if ok else "No se pudo guardar.")
            self.nombre.clear(); QTimer.singleShot(500, self.pintar_perfiles)
        self.orgb(nucleo.args_guardar(n), hecho)

    def cargar_perfil(self, n):
        def hecho(ok, salida):
            if not ok: return self.estado.setText("No se pudo aplicar el perfil.")
            QTimer.singleShot(500, self.leer_estado)
        self.orgb(["--profile", n], hecho)

    def usar_al_encender(self, n):
        destino = f"{PERFILES}/{ARRANQUE}.json"
        try:
            with open(f"{PERFILES}/{n}.json", encoding="utf-8") as f: datos = json.load(f)
            datos["profile_name"] = ARRANQUE
            if os.path.exists(destino): shutil.copy2(destino, f"{destino}.bak-app-{time.time_ns()}")
            with open(destino, "w", encoding="utf-8") as f: json.dump(datos, f, indent=4)
        except (OSError, ValueError) as x:
            return self.estado.setText(f"No pude cambiarlo: {x}")
        subprocess.run(["systemctl", "--user", "enable", "cachy-luces-arranque.service"], capture_output=True)
        subprocess.run(["systemctl", "--user", "enable", "--now", "cachy-luces-reanudar.service"], capture_output=True)
        self.estado.setText(f"Al encender se usará «{n}»")

    def borrar_perfil(self, n):
        if QMessageBox.question(self, "Luces", f"¿Mandar el perfil «{n}» a la papelera?") != QMessageBox.Yes: return
        QProcess.execute("gio", ["trash", f"{PERFILES}/{n}.json"]); self.pintar_perfiles()
