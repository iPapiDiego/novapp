"""Juegos que no son de Steam: se abren con GameMode cambiando solo su acceso del menú (sin interfaz)."""
import glob, os, re
from ..comun.archivos import escribir_json, leer_json

H = os.path.expanduser("~")


def rutas(casa=H):
    return dict(mias=f"{casa}/.local/share/applications", registro=f"{casa}/.config/novapp/vrr-juegos.json",
                lanzar=f"{casa}/.local/bin/cachy-vrr-lanzar",
                sistema=[f"{casa}/.local/share/flatpak/exports/share/applications",
                         "/var/lib/flatpak/exports/share/applications", "/usr/share/applications"])


def entrada(texto):
    """Claves del bloque principal de un archivo .desktop."""
    datos, dentro = {}, False
    for l in texto.splitlines():
        if l.startswith("["): dentro = l == "[Desktop Entry]"
        elif dentro and "=" in l:
            k, v = l.split("=", 1); datos[k] = v
    return datos


def cambiar(texto, claves):
    """Sustituye o añade claves solo en el bloque principal; None las quita."""
    salida, dentro, puestas = [], False, set()

    def cerrar():
        salida.extend(f"{k}={v}" for k, v in claves.items() if v is not None and k not in puestas)

    for l in texto.splitlines():
        if l.startswith("["):
            if dentro: cerrar()
            dentro = l == "[Desktop Entry]"
        k = l.split("=", 1)[0]
        if dentro and k in claves:
            if claves[k] is not None: salida.append(f"{k}={claves[k]}"); puestas.add(k)
            continue
        salida.append(l)
    if dentro: cerrar()
    return "\n".join(salida) + "\n"


def programas(casa=H):
    """Programas del menú que se pueden agregar, con los juegos primero."""
    r, vistos, lista = rutas(casa), set(), []
    agregados = leer_json(r["registro"], {})
    for carpeta in [r["mias"], *r["sistema"]]:
        for ruta in glob.glob(f"{carpeta}/*.desktop"):
            ident = os.path.basename(ruta)
            if ident in vistos: continue
            vistos.add(ident)
            d = entrada(leer(ruta))
            if (d.get("Type") != "Application" or d.get("NoDisplay") == "true" or not d.get("Exec") or ident in agregados
                    or ident.startswith(("cachy-", "steam")) or "steam://" in d["Exec"]): continue
            lista.append(dict(id=ident, ruta=ruta, nombre=d.get("Name", ident), icono=d.get("Icon", ""),
                              juego="Game" in d.get("Categories", "").split(";")))
    return sorted(lista, key=lambda p: (not p["juego"], p["nombre"].lower()))


def leer(ruta):
    try:
        with open(ruta, encoding="utf-8", errors="ignore") as f: return f.read()
    except OSError:
        return ""


def escribir(ruta, texto):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta + ".tmp", "w", encoding="utf-8") as f: f.write(texto)
    os.chmod(ruta + ".tmp", 0o755); os.replace(ruta + ".tmp", ruta)


def agregar(programa, casa=H):
    """`programa` viene de programas(). Se guarda cómo estaba para poder volver."""
    r = rutas(casa); destino = f"{r['mias']}/{programa['id']}"
    texto = leer(programa["ruta"]); d = entrada(texto)
    orden = d["Exec"] if "gamemoderun" in d["Exec"] else f"gamemoderun {r['lanzar']} {d['Exec']}"
    registro = leer_json(r["registro"], {})
    registro[programa["id"]] = dict(nombre=programa["nombre"], icono=programa["icono"],
                                    original=leer(destino) if os.path.exists(destino) else None)
    escribir_json(r["registro"], registro)
    escribir(destino, cambiar(texto, {"Exec": orden, "DBusActivatable": None, "TryExec": None}))


def agregar_archivo(archivo, casa=H):
    """Un juego suelto (ejecutable de Linux o AppImage): se crea su acceso en el menú."""
    if not os.access(archivo, os.X_OK): raise ValueError("Ese archivo no se puede ejecutar")
    if re.search(r'["`$\\\n]', archivo): raise ValueError("El nombre del archivo tiene caracteres no admitidos")
    r = rutas(casa); nombre = os.path.splitext(os.path.basename(archivo))[0]
    ident = f"novapp-juego-{re.sub(r'[^A-Za-z0-9]+', '-', nombre).strip('-').lower() or 'x'}.desktop"
    registro = leer_json(r["registro"], {})
    if ident in registro: raise ValueError("Ese juego ya está agregado")
    escribir(f"{r['mias']}/{ident}", "[Desktop Entry]\nType=Application\n"
             f"Name={nombre}\nExec=gamemoderun {r['lanzar']} \"{archivo.replace('%', '%%')}\"\n"
             f"Path={os.path.dirname(archivo)}\nIcon=applications-games\nCategories=Game;\n")
    registro[ident] = dict(nombre=nombre, icono="applications-games", original=None, creado=True)
    escribir_json(r["registro"], registro)


def agregados(casa=H):
    return sorted(leer_json(rutas(casa)["registro"], {}).items(), key=lambda x: x[1]["nombre"].lower())


def quitar(ident, casa=H):
    """Deja el acceso del menú como estaba antes."""
    r = rutas(casa); registro = leer_json(r["registro"], {})
    datos = registro.pop(ident, None)
    if datos is None: return
    destino = f"{r['mias']}/{ident}"
    if datos.get("original") is not None: escribir(destino, datos["original"])
    elif os.path.exists(destino): os.remove(destino)          # lo creó Novapp
    escribir_json(r["registro"], registro)
