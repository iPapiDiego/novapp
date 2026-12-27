"""Monitores, modo VRR y lo que pasa al abrir un juego (sin interfaz)."""
import json, os, shutil, subprocess, time

GAMEMODE = os.path.expanduser("~/.config/gamemode.ini")
MODOS = {0: "never", 1: "always", 2: "automatic"}


def monitores(texto=None):
    """[(nombre, modo)] de las pantallas encendidas."""
    if texto is None:
        try: texto = subprocess.run(["kscreen-doctor", "-j"], capture_output=True, text=True, timeout=15).stdout
        except (OSError, subprocess.TimeoutExpired): return []
    try: salidas = json.loads(texto)["outputs"]
    except (ValueError, KeyError): return []
    return [(o["name"], o.get("vrrPolicy", 0)) for o in salidas if o.get("enabled")]


def poner(nombre, modo):
    try:
        return subprocess.run(["kscreen-doctor", f"output.{nombre}.vrrpolicy.{MODOS[modo]}"],
                              capture_output=True, timeout=15).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def al_jugar(ruta=GAMEMODE):
    """¿GameMode pone el VRR en «Siempre» al abrir un juego?"""
    try:
        with open(ruta) as f:
            return any(l.startswith("start=") and "vrrpolicy.always" in l for l in f)
    except OSError:
        return False


def guardar_al_jugar(activo, escritorio, ruta=GAMEMODE):
    """Escribe solo sus líneas; respeta el resto. `escritorio` es [(nombre, modo)] al que volver."""
    try:
        with open(ruta) as f: lineas = f.read().splitlines()
        shutil.copy2(ruta, f"{ruta}.bak-{time.strftime('%Y%m%d-%H%M%S')}")
    except FileNotFoundError:
        lineas = []
    lineas = [l for l in lineas if not (l.startswith(("start=", "end=")) and "vrrpolicy" in l)]
    if activo:
        nuevas = [f"start=/usr/bin/kscreen-doctor output.{n}.vrrpolicy.always" for n, _ in escritorio]
        nuevas += [f"end=/usr/bin/kscreen-doctor output.{n}.vrrpolicy.{MODOS[m]}" for n, m in escritorio]
        if "[custom]" not in lineas: lineas.append("[custom]")
        i = lineas.index("[custom]") + 1
        lineas[i:i] = nuevas
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta + ".tmp", "w") as f: f.write("\n".join(lineas) + "\n")
    os.replace(ruta + ".tmp", ruta)
