"""Conversación con el servidor de OpenRGB."""
import os, re, socket, subprocess, time
from ..comun.archivos import leer_json
from .acciones import args_de, primero
from .fichas import ARRANQUE, DATOS, PERFILES, PUERTO, REGISTRO
from .reglas import arranque_actual


# ---------------------------------------------------------------- servicio
def servidor_abierto():
    with socket.socket() as s:
        s.settimeout(0.3)
        return s.connect_ex(("127.0.0.1", PUERTO)) == 0


def orgb(args):
    try:
        return subprocess.run(["openrgb"] + args, capture_output=True, timeout=60).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def asegurar_servidor():
    if servidor_abierto(): return True
    os.makedirs(os.path.dirname(REGISTRO), exist_ok=True)
    with open(REGISTRO, "w") as salida:
        subprocess.Popen(["openrgb", "--server", "--server-host", "127.0.0.1", "-v"], stdout=salida,
                         stderr=subprocess.DEVNULL, start_new_session=True)
    for _ in range(120):
        time.sleep(0.5)
        with open(REGISTRO, errors="ignore") as f:
            if "Detection completed" in f.read() and servidor_abierto(): return True
    return False


def args_guardar(nombre):
    """OpenRGB (línea de comandos) falla al guardar si no se le nombra un aparato cuando hay «Color fijo»:
    se le repite a uno su propio modo (la memoria RAM o uno en modo directo), que no cambia nada."""
    try:
        t = subprocess.run(["openrgb", "--list-detailed"], capture_output=True, text=True, timeout=60).stdout
    except (OSError, subprocess.TimeoutExpired):
        t = ""
    vistos = []
    for bloque in re.split(r"(?m)^(?=\d+: )", t):
        i = re.match(r"(\d+): (.+)", bloque); m = re.search(r"Modes:.*?\[([^\]]+)\]", bloque)
        if i and m: vistos.append((i.group(1), i.group(2), m.group(1)))
    elegido = next((v for v in vistos if v[1].startswith("ENE")), None) or next((v for v in vistos if v[2] == "Direct"), None)
    base = ["-d", elegido[0], "-m", elegido[2]] if elegido else []
    return base + ["--save-profile", nombre]


def leer_aparatos_servidor():
    """Lista actual según el servidor, con los índices que entiende OpenRGB."""
    nombre = "zz_luces_servicio"; ruta = f"{PERFILES}/{nombre}.json"
    if os.path.exists(ruta): os.remove(ruta)
    orgb(args_guardar(nombre))
    for _ in range(30):
        d = leer_json(ruta, None)
        if d:
            os.remove(ruta)
            return [dict(i=i, clave=c["name"], modos=c["modes"], zonas=[z["name"] for z in c.get("zones", [])])
                    for i, c in enumerate(d["controllers"])]
        time.sleep(0.2)
    return []


def volver_a_lo_mio(aparatos):
    """Repone lo último que elegiste en la app; si no hay nada de este encendido, el perfil de arranque."""
    d = leer_json(f"{DATOS}/estado.json", {})
    args = []
    if d.get("arranque") == arranque_actual():
        for a in aparatos:
            x = d.get("aparatos", {}).get(str(a["i"]))
            if x and x[0] == a["clave"] and primero(a, x[1]): args += args_de(a, x[1], x[2])
    orgb(args or ["--profile", ARRANQUE])
