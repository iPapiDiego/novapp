"""Qué apps hay y qué necesita cada una (sin interfaz). Para añadir una app basta con ponerla aquí."""
import glob, os, subprocess

H = os.path.expanduser("~")
BASE = ["python", "pyside6"]          # lo que necesitan todas

APPS = {
    "audio": dict(nombre="Audio", texto="Calidad, volumen y latencia de tu salida y micrófono",
                  paquetes=["python-numpy", "libpulse", "pavucontrol", "libmysofa"],
                  extra=["servicios/cachy-audio-envolvente.service", "bin/cachy-audio-juego"],
                  servicios=["cachy-audio-envolvente.service"], gamemode="cachy-audio-juego"),
    "recursos": dict(nombre="Recursos", texto="CPU, memoria, gráfica, discos, red y procesos en vivo",
                     paquetes=["python-psutil"]),
    "mangohud": dict(nombre="MangoHud", texto="Elige qué ves en pantalla mientras juegas",
                     paquetes=["mangohud", "vulkan-tools"]),
    "proton": dict(nombre="Proton", texto="Instala y actualiza GE-Proton, Proton-CachyOS y DW-Proton",
                   paquetes=[]),
    "vrr": dict(nombre="VRR", texto="Pantalla fluida: VRR en el escritorio y en tus juegos",
                paquetes=["gamemode", "kscreen"], extra=["bin/cachy-vrr-lanzar"]),
    "luces": dict(nombre="Luces", texto="Colores, efectos y automatizaciones RGB",
                  paquetes=["openrgb", "pacman-contrib"],
                  extra=["bin/cachy-luces-servicio", "bin/cachy-luces-reanudar", "servicios/cachy-luces.service",
                         "servicios/cachy-luces-reanudar.service", "servicios/cachy-luces-arranque.service"],
                  servicios=["cachy-luces.service", "cachy-luces-reanudar.service", "cachy-luces-arranque.service"]),
}


def paquetes_instalados():
    """Nombres de los paquetes del sistema; None si no es una distro con pacman."""
    try:
        r = subprocess.run(["pacman", "-Qq"], capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return set(r.stdout.split())


def faltan(app, instalados):
    return [p for p in BASE + APPS[app]["paquetes"] if p not in (instalados or set())]


def esta_instalada(app, casa=H):
    return os.path.exists(f"{casa}/.local/bin/cachy-{app}")


def datos_distro(ruta="/etc/os-release"):
    """(nombre, icono) de la distro en la que se ejecuta."""
    datos = {}
    try:
        with open(ruta, encoding="utf-8") as f:
            for linea in f:
                k, sep, v = linea.strip().partition("=")
                if sep: datos[k] = v.strip('"')
    except OSError:
        pass
    return datos.get("NAME", "Linux"), datos.get("LOGO") or f"distributor-logo-{datos.get('ID', 'linux')}"


def icono_menu(casa=H, carpetas=("/usr/share/icons", "/usr/share/pixmaps")):
    """Ruta del logo de la distro, o del icono propio. Con ruta, el menú no depende de su caché de iconos."""
    logo = glob.escape(datos_distro()[1])
    for tipo in ("svg", "png"):
        for c in carpetas:
            hay = sorted(glob.glob(f"{c}/**/{logo}.{tipo}", recursive=True))
            if hay: return hay[0]
    return f"{casa}/.local/share/icons/hicolor/scalable/apps/cachy-launcher.svg"
