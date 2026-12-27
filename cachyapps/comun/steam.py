"""Lo básico de Steam que usan varias apps (sin interfaz)."""
import glob, os, re

H = os.path.expanduser("~")
RAICES = [f"{H}/.local/share/Steam", f"{H}/.steam/root", f"{H}/.var/app/com.valvesoftware.Steam/data/Steam"]


def raiz(candidatas=RAICES):
    """Carpeta de Steam; None si no está instalado o no se ha abierto nunca."""
    return next((r for r in candidatas if os.path.isdir(f"{r}/config")), None)


def leer(ruta):
    try:
        with open(ruta, encoding="utf-8", errors="ignore") as f: return f.read()
    except OSError:
        return ""


def nombres_instalados(steam):
    """{appid: nombre} de lo instalado en todas las bibliotecas."""
    nombres = {}
    bibliotecas = {steam, *re.findall(r'"path"\s+"([^"]+)"', leer(f"{steam}/steamapps/libraryfolders.vdf"))}
    for b in bibliotecas:
        for a in glob.glob(f"{glob.escape(b)}/steamapps/appmanifest_*.acf"):
            t = leer(a); i = re.search(r'"appid"\s+"(\d+)"', t); n = re.search(r'"name"\s+"([^"]*)"', t)
            if i and n: nombres[i[1]] = n[1]
    return nombres
