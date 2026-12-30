"""Copia y quita las apps en la carpeta del usuario (sin root y sin interfaz)."""
import glob, os, shutil, subprocess, sys, time
from ..comun import gamemode
from ..comun.archivos import escribir_json, leer_json
from .catalogo import APPS, H, icono_menu

# carpeta del repositorio -> destino dentro de la carpeta personal
DESTINOS = {"bin": ".local/bin", "iconos": ".local/share/icons/hicolor/scalable/apps",
            "servicios": ".config/systemd/user", "desktop": ".local/share/applications",
            "cachyapps": ".local/share/cachyos-apps/cachyapps"}
REGISTRO = ".local/share/cachyos-apps/instalado.json"


def archivos(repo, app):
    """Rutas del repositorio que forman una app (o 'launcher', que incluye lo común)."""
    partes = ["comun", app] if app == "launcher" else [app]
    lista = [f"bin/cachy-{app}", f"iconos/cachy-{app}.svg", f"desktop/cachy-{app}.desktop"]
    lista += APPS.get(app, {}).get("extra", [])
    if app == "launcher": lista.append("cachyapps/__init__.py")
    for parte in partes:
        lista += [os.path.relpath(f, repo) for f in glob.glob(f"{repo}/cachyapps/{parte}/*.py")]
    # el acceso del menú va al final: si aparece antes que su icono, Plasma guarda un «?»
    return sorted(lista, key=lambda r: (r.startswith("desktop/"), r))


def destino(rel, casa=H):
    carpeta, resto = rel.split("/", 1)
    return f"{casa}/{DESTINOS[carpeta]}/{resto}"


def copiar(repo, rel, casa, nuestros):
    origen, fin = f"{repo}/{rel}", destino(rel, casa)
    with open(origen, "rb") as f: datos = f.read()
    if rel.startswith("desktop/"):
        datos = datos.replace(b"@HOME@", casa.encode())
        if b"@ICONO@" in datos: datos = datos.replace(b"@ICONO@", icono_menu(casa).encode())
    if os.path.exists(fin):
        with open(fin, "rb") as f:
            if f.read() == datos: return
        if fin not in nuestros:                      # no lo pusimos nosotros: se guarda una copia
            shutil.copy2(fin, f"{fin}.bak-{time.strftime('%Y%m%d-%H%M%S')}")
    os.makedirs(os.path.dirname(fin), exist_ok=True)
    with open(fin + ".tmp", "wb") as f: f.write(datos)
    os.chmod(fin + ".tmp", 0o755 if rel.startswith("bin/") else 0o644)
    os.replace(fin + ".tmp", fin)


def instalar(repo, apps, casa=H):
    """Instala o actualiza; el launcher y lo común van siempre."""
    registro = leer_json(f"{casa}/{REGISTRO}", {})
    nuestros = {r for lista in registro.get("apps", {}).values() for r in lista}
    for app in dict.fromkeys(["launcher", *apps]):
        lista = archivos(repo, app)
        for rel in lista: copiar(repo, rel, casa, nuestros)
        registro.setdefault("apps", {})[app] = [destino(r, casa) for r in lista]
    registro["origen"] = repo
    escribir_json(f"{casa}/{REGISTRO}", registro)
    refrescar_sistema()


def quitar(apps, casa=H):
    """Manda a la papelera lo instalado. Ajustes, perfiles y fotos se conservan."""
    registro = leer_json(f"{casa}/{REGISTRO}", {})
    for app in apps:
        servicios = APPS.get(app, {}).get("servicios")
        if servicios: subprocess.run(["systemctl", "--user", "disable", "--now", *servicios], capture_output=True)
        marca = APPS.get(app, {}).get("gamemode")
        if marca: gamemode.poner(marca, ruta=f"{casa}/.config/gamemode.ini")
        for ruta in registro.get("apps", {}).pop(app, []):
            if os.path.exists(ruta): subprocess.run(["gio", "trash", ruta], capture_output=True)
    escribir_json(f"{casa}/{REGISTRO}", registro)
    refrescar_sistema()


def refrescar_sistema():
    for orden in (["systemctl", "--user", "daemon-reload"], ["kbuildsycoca6"]):
        try: subprocess.run(orden, capture_output=True, timeout=60)
        except (OSError, subprocess.TimeoutExpired): pass


def main(repo, args):
    """instalar.py [quitar] [app...]; sin nombres, todas."""
    quitando = args[:1] == ["quitar"]
    nombres = args[1:] if quitando else args
    desconocidas = [a for a in nombres if a not in APPS and a != "launcher"]
    if desconocidas:
        print(f"No existe: {', '.join(desconocidas)}. Hay: launcher, {', '.join(APPS)}", file=sys.stderr)
        return 1
    if quitando:
        quitar(nombres or [*APPS, "launcher"])
        print("Desinstalado.")
    else:
        instalar(repo, nombres or list(APPS))
        print("Listo. Abre «Novapp» desde el menú.")
    return 0
