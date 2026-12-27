"""Conexión con OpenRGB y memoria de colores."""
import os, time
from PySide6.QtCore import QProcess, QTimer
from ..comun.archivos import escribir_json, leer_json
from .fichas import DATOS, PASOS, PERFILES, REGISTRO, SERVIDOR, TEMPORAL, agrupar, leer_aparatos
from . import nucleo
from .openrgb import servidor_abierto
from .reglas import arranque_actual


class Conexion:
    """Conexión con OpenRGB y memoria de colores."""

    # ---------- conexión con OpenRGB
    def orgb(self, args, hecho):
        """Ejecuta las órdenes de una en una."""
        self.cola.append((args, hecho)); self.siguiente()

    def siguiente(self):
        if self.ocupado or not self.cola: return
        self.ocupado = True; args, hecho = self.cola.pop(0)
        p = QProcess(self); p.setProcessChannelMode(QProcess.MergedChannels)
        guardian = QTimer(p); guardian.setSingleShot(True); guardian.timeout.connect(p.kill)

        def fin(codigo, _estado):
            salida = bytes(p.readAll()).decode(errors="ignore"); p.deleteLater()
            self.ocupado = False; hecho(codigo == 0, salida); self.siguiente()

        def fallo(error):
            if error == QProcess.FailedToStart:
                self.ocupado = False; self.estado.setText("No encontré el programa openrgb.")

        p.finished.connect(fin); p.errorOccurred.connect(fallo); p.start("openrgb", args); guardian.start(40000)

    def conectar(self):
        self.listo = False; self.pag.setEnabled(False); self.cargador.empezar(); self.estado.setText("Conectando…")
        if not servidor_abierto():
            os.makedirs(os.path.dirname(REGISTRO), exist_ok=True); open(REGISTRO, "w").close()
            p = QProcess(); p.setProgram("openrgb"); p.setArguments(SERVIDOR)
            p.setStandardOutputFile(REGISTRO); p.setStandardErrorFile(QProcess.nullDevice())
            ok = p.startDetached()
            if not (ok[0] if isinstance(ok, tuple) else ok): return self.fallo("No pude abrir OpenRGB.")
            self.propio = True
        self.intentos = 0; self.esperar()

    def fallo(self, texto):
        self.cargador.terminar(); self.estado.setText(texto)

    def esperar(self):
        self.intentos += 1
        try:
            with open(REGISTRO, errors="ignore") as f: log = f.read()
            reciente = time.time() - os.path.getmtime(REGISTRO) < 30
        except OSError:
            log, reciente = "", False
        abierto = servidor_abierto()
        completo = "Detection completed" in log or not (self.propio or reciente)
        for marca, avance, texto in PASOS:
            if marca in log and (self.propio or reciente): self.cargador.poner(avance, texto)
        if abierto and completo: return self.leer_estado()
        if self.intentos > 200: return self.fallo("OpenRGB no respondió. Pulsa «Volver a buscar».")
        QTimer.singleShot(200, self.esperar)

    def buscar_de_nuevo(self):
        """Reinicia OpenRGB para ver aparatos recién conectados (por ejemplo, el mando)."""
        if self.ocupado: return
        QProcess.execute("pkill", ["-f", "openrgb --server --server-host 127.0.0.1"])
        QTimer.singleShot(1200, self.conectar)

    def leer_estado(self):
        """OpenRGB guarda un perfil temporal con lo que hay ahora; se lee y se borra."""
        ruta = f"{PERFILES}/{TEMPORAL}.json"
        if os.path.exists(ruta): os.remove(ruta)
        vueltas = [0]

        def buscar():
            vueltas[0] += 1
            try: aparatos = leer_aparatos(ruta)
            except (OSError, ValueError, KeyError):
                if vueltas[0] > 40: return self.estado.setText("No pude leer el estado de las luces.")
                return QTimer.singleShot(150, buscar)
            os.remove(ruta); self.aparatos = self.filtrar(aparatos); self.grupos = agrupar(self.aparatos)
            if self.primera and self.propio: self.recordar()      # recién abierto no sabe los colores
            else: self.anotar()
            self.primera = False
            escribir_json(f"{DATOS}/aparatos.json", aparatos); self.cargador.terminar()
            self.listo = True; self.pag.setEnabled(True); self.estado.setText(f"{len(aparatos)} dispositivos listos")
            self.sel = {g["clave"] for g in self.grupos} & self.sel or {g["clave"] for g in self.grupos}
            self.partes = set(); self.pintar_tarjetas(); self.pintar_editor()
            if self.captura:
                QTimer.singleShot(300, lambda: (self.grab().save(self.captura), self.close()))
        self.orgb(nucleo.args_guardar(TEMPORAL), lambda ok, s: buscar())

    # ---------- memoria de lo aplicado (OpenRGB recién abierto no sabe qué color hay puesto)
    def anotar(self, forzar=False):
        if not forzar and leer_json(nucleo.ACTIVO, {}).get("regla"): return     # ahora manda una regla
        escribir_json(f"{DATOS}/estado.json", dict(arranque=arranque_actual(),
                      aparatos={str(a["i"]): [a["clave"], a["modo"], a["color"]] for a in self.completos}))

    def recordar(self):
        d = leer_json(f"{DATOS}/estado.json", {})
        if d.get("arranque") != arranque_actual(): return
        for a in self.aparatos:
            x = d.get("aparatos", {}).get(str(a["i"]))
            if x and x[0] == a["clave"]: a["modo"], a["color"] = x[1], "#000000" if x[1] == "Off" else x[2]
