"""Monitores, modo VRR y lo que pasa al abrir un juego (sin interfaz)."""
import json, subprocess
from ..comun import gamemode

GAMEMODE = gamemode.RUTA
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
    return gamemode.tiene("vrrpolicy", ruta)


def guardar_al_jugar(activo, escritorio, ruta=GAMEMODE):
    """`escritorio` es [(nombre, modo)] al que volver al cerrar el juego."""
    orden = "/usr/bin/kscreen-doctor output.{}.vrrpolicy.{}"
    gamemode.poner("vrrpolicy", [orden.format(n, "always") for n, _ in escritorio] if activo else [],
                   [orden.format(n, MODOS[m]) for n, m in escritorio] if activo else [], ruta)
