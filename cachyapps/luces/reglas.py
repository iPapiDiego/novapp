"""Juegos, horarios y temperatura (sin interfaz)."""
import glob, re, subprocess
from ..comun.archivos import leer_json
from .acciones import mezcla
from .fichas import DATOS, H


AUTO = f"{DATOS}/auto.json"


ACTIVO = f"{DATOS}/activo.json"          # regla que manda ahora mismo (vacío = tus colores)


def reglas():
    d = dict(juegos={}, horarios=[], temperatura=dict(activa=False, fuente="cpu", frio=45, caliente=80, aparatos=[]))
    d.update(leer_json(AUTO, {}))
    return d


def arranque_actual():
    try:
        with open("/proc/sys/kernel/random/boot_id") as f: return f.read().strip()
    except OSError:
        return ""


# ---------------------------------------------------------------- juegos y horarios
def juegos_instalados():
    juegos = {}
    bibliotecas = [f"{H}/.local/share/Steam/steamapps"] + glob.glob("/mnt/*/SteamLibrary/steamapps")
    for carpeta in bibliotecas:
        for f in glob.glob(f"{carpeta}/appmanifest_*.acf"):
            try:
                t = open(f, encoding="utf-8", errors="ignore").read()
                appid = re.search(r'"appid"\s+"(\d+)"', t).group(1); nombre = re.search(r'"name"\s+"([^"]+)"', t).group(1)
            except (OSError, AttributeError):
                continue
            if not re.search(r"Proton|Steam Linux Runtime|Steamworks|SteamVR", nombre): juegos[appid] = nombre
    return dict(sorted(juegos.items(), key=lambda x: x[1].lower()))


def juegos_abiertos():
    abiertos = set()
    for ruta in glob.glob("/proc/[0-9]*/cmdline"):
        try:
            with open(ruta, "rb") as f: partes = f.read().split(b"\0")
        except OSError:
            continue
        if b"SteamLaunch" in partes:
            abiertos.update(p[6:].decode() for p in partes if p.startswith(b"AppId="))
    return abiertos


def en_horario(desde, hasta, ahora):
    """Horas 'HH:MM'; un tramo puede cruzar la medianoche."""
    return desde <= ahora < hasta if desde <= hasta else ahora >= desde or ahora < hasta


def regla_vigente(r, abiertos, ahora):
    for appid, accion in r["juegos"].items():
        if appid != "*" and appid in abiertos: return accion
    if abiertos and "*" in r["juegos"]: return r["juegos"]["*"]
    for h in r["horarios"]:
        if en_horario(h["desde"], h["hasta"], ahora): return h["accion"]
    return ""


def temperatura(fuente):
    try:
        if fuente == "gpu":
            s = subprocess.run(["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader,nounits"],
                               capture_output=True, text=True, timeout=5).stdout
            return float(s.strip().splitlines()[0])
        for h in glob.glob("/sys/class/hwmon/hwmon*"):
            if open(f"{h}/name").read().strip() == "k10temp":
                return int(open(f"{h}/temp1_input").read()) / 1000
    except (OSError, ValueError, IndexError, subprocess.TimeoutExpired):
        pass
    return None


def color_temperatura(t, frio, caliente):
    """Azul -> verde -> amarillo -> rojo, en 10 escalones para no escribir sin parar."""
    x = round(max(0.0, min(1.0, (t - frio) / max(1, caliente - frio))) * 9) / 9
    puntos = ["#0060ff", "#00ff60", "#ffd000", "#ff0000"]
    i = min(int(x * 3), 2)
    return mezcla(puntos[i], puntos[i + 1], x * 3 - i)
