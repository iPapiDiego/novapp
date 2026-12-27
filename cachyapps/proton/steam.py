"""Qué hay instalado en Steam y qué juegos usa cada versión (sin interfaz)."""
import glob, os, re, subprocess

from ..comun.steam import leer, nombres_instalados, raiz

SISTEMA = "/usr/share/steam/compatibilitytools.d"


def nombre_interno(carpeta):
    """El nombre con el que Steam guarda esa versión."""
    m = re.search(r'"compat_tools"\s*\{\s*(?://[^\n]*\s*)*"([^"]+)"', leer(f"{carpeta}/compatibilitytool.vdf"))
    return m[1] if m else os.path.basename(carpeta)


def instaladas(steam, sistema=SISTEMA):
    lista = []
    for base, propia in ((f"{steam}/compatibilitytools.d", True), (sistema, False)):
        for c in sorted(glob.glob(f"{base}/*"), reverse=True):
            if os.path.isdir(c):
                lista.append(dict(carpeta=os.path.basename(c), ruta=c, interno=nombre_interno(c), propia=propia))
    return lista


def nombres_de_juegos(steam):
    return {"0": "todos los demás juegos (opción general)", **nombres_instalados(steam)}


def usos(steam):
    """{nombre interno: [juegos que la usan]}"""
    texto = leer(f"{steam}/config/config.vdf")
    inicio = texto.find('"CompatToolMapping"')
    if inicio < 0: return {}
    nombres, mapa = nombres_de_juegos(steam), {}
    nivel, fin = 0, len(texto)
    for m in re.finditer(r'"(?:\\.|[^"\\])*"|[{}]', texto[inicio:]):
        if m[0] == "{": nivel += 1
        elif m[0] == "}":
            nivel -= 1
            if nivel == 0: fin = inicio + m.end(); break
    for appid, cuerpo in re.findall(r'"(\d+)"\s*\{([^{}]*)\}', texto[inicio:fin]):
        n = re.search(r'"name"\s+"([^"]+)"', cuerpo)
        if n: mapa.setdefault(n[1], []).append(nombres.get(appid, f"juego {appid}"))
    return mapa


def peso(ruta):
    total = 0
    for carpeta, _, archivos in os.walk(ruta):
        for a in archivos:
            try: total += os.lstat(f"{carpeta}/{a}").st_size
            except OSError: pass
    return total


def quitar(ruta):
    """A la papelera, para poder recuperarla."""
    return subprocess.run(["gio", "trash", ruta], capture_output=True).returncode == 0
