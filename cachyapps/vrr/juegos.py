"""Qué juegos de Steam abren con GameMode (sin interfaz). Solo lee."""
import glob, re
from ..comun.steam import leer, nombres_instalados

NO_SON_JUEGOS = ("Proton", "Steam Linux Runtime", "Steamworks", "Lossless Scaling")


def arbol(texto):
    """Formato de Steam (VDF) a diccionarios; las claves en minúsculas."""
    pila, clave = [{}], None
    for m in re.finditer(r'"((?:\\.|[^"\\])*)"|([{}])', texto):
        if m[2] == "{":
            nuevo = {}; pila[-1][clave] = nuevo; pila.append(nuevo); clave = None
        elif m[2] == "}":
            if len(pila) > 1: pila.pop()
        elif clave is None:
            clave = m[1].lower()
        else:
            pila[-1][clave] = m[1].replace('\\"', '"').replace("\\\\", "\\"); clave = None
    return pila[0]


def opciones(steam):
    """{appid: opciones de lanzamiento} de todas las cuentas."""
    res = {}
    for ruta in glob.glob(f"{glob.escape(steam)}/userdata/*/config/localconfig.vdf"):
        nodo = arbol(leer(ruta))
        for k in ("userlocalconfigstore", "software", "valve", "steam", "apps"):
            nodo = nodo.get(k, {})
        for appid, datos in nodo.items():
            if isinstance(datos, dict) and datos.get("launchoptions"): res[appid] = datos["launchoptions"]
    return res


def con_gamemode(actuales):
    """Las opciones que habría que poner, sin perder las que ya tiene."""
    if "gamemoderun" in actuales: return actuales
    if "%command%" in actuales: return f"gamemoderun {actuales}".strip()
    return f"gamemoderun %command% {actuales}".strip()


def lista(steam):
    """[(appid, nombre, opciones, usa gamemode)], primero los que ya lo usan."""
    puestas = opciones(steam)
    juegos = [(i, n, puestas.get(i, ""), "gamemoderun" in puestas.get(i, ""))
              for i, n in nombres_instalados(steam).items() if not n.startswith(NO_SON_JUEGOS)]
    return sorted(juegos, key=lambda j: (not j[3], j[1].lower()))
