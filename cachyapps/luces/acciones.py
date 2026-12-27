"""Ambientes y órdenes para OpenRGB."""
import glob, os
from .fichas import ARRANQUE, PERFILES


# nombre -> (modo, colores que se reparten entre los aparatos)
AMBIENTES = {
    "Atardecer": ("fijo", ["#ff4a00", "#ff1e50", "#9d00ff"]),
    "Océano": ("fijo", ["#00ffd5", "#0090ff", "#2b00ff"]),
    "Ciberpunk": ("alterno", ["#ff00aa", "#00e5ff"]),
    "Bosque": ("fijo", ["#00ff3c", "#8cff00", "#00804a"]),
    "Fuego": ("respira", ["#ff1500", "#ff6a00"]),
    "Hielo": ("fijo", ["#ffffff", "#80d4ff", "#0090ff"]),
    "Noche": ("fijo", ["#3c1400"]),
    "Arcoíris": ("ciclo", ["#ff0000"]),
    "Solo teclado": ("teclado", ["#ffffff"]),
}


def mezcla(a, b, t):
    pa, pb = bytes.fromhex(a[1:]), bytes.fromhex(b[1:])
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(pa, pb))


# ---------------------------------------------------------------- órdenes para OpenRGB
def args_de(a, modo, color, brillo=None, vel=None):
    m = next(x for x in a["modos"] if x["name"] == modo)
    args = ["-d", str(a["i"]), "-m", modo]
    if m["flags"] & (32 | 64): args += ["-c", color.lstrip("#").upper()]
    if brillo is not None and m["flags"] & 16: args += ["-b", str(brillo)]
    if vel is not None and m["flags"] & 1: args += ["-s", str(vel)]
    return args


def primero(a, *nombres):
    disponibles = [m["name"] for m in a["modos"]]
    return next((n for n in nombres if n in disponibles), None)


def ordenes_ambiente(nombre, aparatos):
    tipo, colores = AMBIENTES[nombre]
    args, cambios = [], []
    for k, a in enumerate(aparatos):
        color = colores[0]
        if tipo == "fijo" and len(colores) > 1 and len(aparatos) > 1:
            pos = k / (len(aparatos) - 1) * (len(colores) - 1)
            i = min(int(pos), len(colores) - 2)
            color = mezcla(colores[i], colores[i + 1], pos - i)
        elif tipo in ("alterno", "respira"):
            color = colores[k % len(colores)]
        if tipo == "respira": modo = primero(a, "Breathing", "Static", "Direct")
        elif tipo == "ciclo": modo = primero(a, "Spectrum Cycle", "Static", "Direct")
        elif tipo == "teclado" and a.get("foto") != "teclado" and "Keyboard" not in a.get("zonas", []):
            modo, color = primero(a, "Off", "Static", "Direct"), "#000000"
        else: modo = primero(a, "Static", "Direct")
        if not modo: continue
        args += args_de(a, modo, color)
        cambios.append((a, modo, "#000000" if modo == "Off" else color))
    return args, cambios


def ordenes_apagar(aparatos):
    args, cambios = [], []
    for a in aparatos:
        modo = primero(a, "Off", "Static", "Direct")
        if modo: args += args_de(a, modo, "#000000"); cambios.append((a, modo, "#000000"))
    return args, cambios


def ordenes_accion(accion, aparatos):
    """accion: 'ambiente:Océano', 'perfil:Juego' o 'apagar'."""
    tipo, _, nombre = accion.partition(":")
    if tipo == "perfil":
        return ["--profile", nombre] if os.path.exists(f"{PERFILES}/{nombre}.json") else []
    if tipo == "ambiente" and nombre in AMBIENTES:
        return ordenes_ambiente(nombre, aparatos)[0]
    return ordenes_apagar(aparatos)[0] if tipo == "apagar" else []


def texto_accion(accion):
    tipo, _, nombre = accion.partition(":")
    return "Apagar luces" if tipo == "apagar" else f"{'Ambiente' if tipo == 'ambiente' else 'Perfil'}: {nombre}"


def acciones_posibles():
    perfiles = sorted(os.path.basename(f)[:-5] for f in glob.glob(f"{PERFILES}/*.json"))
    lista = [f"ambiente:{n}" for n in AMBIENTES] + ["apagar"]
    return lista + [f"perfil:{n}" for n in perfiles if not n.startswith("zz_") and n != ARRANQUE]
