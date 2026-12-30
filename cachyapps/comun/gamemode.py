"""Órdenes que GameMode ejecuta al abrir y cerrar un juego (sin interfaz).
Cada app escribe solo las líneas que llevan su marca y respeta las demás."""
import os, shutil, time

RUTA = os.path.expanduser("~/.config/gamemode.ini")


def lineas(ruta=RUTA):
    try:
        with open(ruta) as f: return f.read().splitlines()
    except FileNotFoundError:
        return []


def tiene(marca, ruta=RUTA):
    return any(l.startswith("start=") and marca in l for l in lineas(ruta))


def poner(marca, al_abrir=(), al_cerrar=(), ruta=RUTA):
    """Sin órdenes, quita las de esa marca."""
    antes = lineas(ruta)
    ahora = [l for l in antes if not (l.startswith(("start=", "end=")) and marca in l)]
    nuevas = [f"start={o}" for o in al_abrir] + [f"end={o}" for o in al_cerrar]
    if nuevas:
        if "[custom]" not in ahora: ahora.append("[custom]")
        i = ahora.index("[custom]") + 1
        ahora[i:i] = nuevas
    if ahora == antes: return
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    if antes: shutil.copy2(ruta, f"{ruta}.bak-{time.strftime('%Y%m%d-%H%M%S')}")
    with open(ruta + ".tmp", "w") as f: f.write("\n".join(ahora) + "\n")
    os.replace(ruta + ".tmp", ruta)
