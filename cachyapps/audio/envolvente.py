"""Enciende, apaga y ajusta el envolvente 7.1 virtual (sin interfaz).
Una salida de 8 canales: cada uno se coloca alrededor de tu cabeza con las medidas libres del MIT (KEMAR)."""
import ctypes, math, os, random, re, shutil, struct, subprocess, time, wave
from ..comun import gamemode
from ..comun.archivos import escribir_json, leer_json
from .filtro import CANALES, MODOS, PREDETERMINADOS, SOFA, configuracion

H = os.path.expanduser("~")
SALIDA = "effect_input.novapp-envolvente"
CONF = f"{H}/.config/pipewire/novapp-envolvente.conf"
ESTADO = f"{H}/.config/novapp/envolvente.json"
CABEZAS = f"{H}/.local/share/novapp/cabezas"
SERVICIO = "cachy-audio-envolvente.service"
JUEGO = f"{H}/.local/bin/cachy-audio-juego"
MARCA = "cachy-audio-juego"


def ajustes():
    guardado = leer_json(ESTADO, {})
    a = {k: guardado.get(k, v) for k, v in PREDETERMINADOS.items()}
    if not os.path.exists(a["cabeza"]): a["cabeza"] = SOFA
    return a


def guardar(**cambios):
    escribir_json(ESTADO, dict(leer_json(ESTADO, {}), **cambios))


def orden(*args):
    try:
        r = subprocess.run(list(args), capture_output=True, text=True, timeout=15)
        return r.returncode == 0, r.stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return False, ""


def disponible():
    return os.path.exists(SOFA)


def salida_real():
    """La salida de verdad que había antes de activarlo."""
    return leer_json(ESTADO, {}).get("salida", "")


def estado():
    """'apagado', 'encendido' o 'sin_usar' (funciona, pero el sistema suena por otra salida)."""
    if not orden("systemctl", "--user", "is-active", "--quiet", SERVICIO)[0]: return "apagado"
    return "encendido" if orden("pactl", "get-default-sink")[1] == SALIDA else "sin_usar"


def existe():
    return SALIDA in orden("pactl", "list", "short", "sinks")[1]


def activar(esperar):
    """`esperar(segundos)` da tiempo a que aparezca la salida."""
    actual = orden("pactl", "get-default-sink")[1]
    destino = salida_real() if actual == SALIDA else actual
    if not destino: raise ValueError("No encuentro tu salida de sonido")
    os.makedirs(os.path.dirname(CONF), exist_ok=True)
    with open(CONF, "w") as f: f.write(configuracion(destino, SALIDA, ajustes()))
    guardar(salida=destino)
    orden("systemctl", "--user", "enable", SERVICIO)
    if not orden("systemctl", "--user", "restart", SERVICIO)[0]: raise ValueError("No arrancó el servicio de sonido")
    for _ in range(25):
        if existe(): break
        esperar(0.2)
    else:
        desactivar(); raise ValueError("No apareció la salida envolvente")
    orden("pactl", "set-default-sink", SALIDA)


def cambiar(esperar, **cambios):
    """Guarda los ajustes y, si está encendido, los aplica. Si fallan, vuelve a los anteriores."""
    antes = ajustes(); encendido = estado() != "apagado"
    guardar(**cambios)
    if not encendido: return
    try: activar(esperar)
    except ValueError:
        guardar(**antes); activar(esperar); raise


def cabeza_valida(archivo):
    """PipeWire no avisa si el archivo está mal (se queda mudo), así que se abre antes con libmysofa."""
    try: lib = ctypes.CDLL("libmysofa.so.1")
    except OSError: return False
    lib.mysofa_open.restype = ctypes.c_void_p
    lib.mysofa_open.argtypes = [ctypes.c_char_p, ctypes.c_float, ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int)]
    lib.mysofa_close.argtypes = [ctypes.c_void_p]
    largo, error = ctypes.c_int(), ctypes.c_int()
    abierto = lib.mysofa_open(os.fsencode(archivo), 48000, ctypes.byref(largo), ctypes.byref(error))
    if abierto: lib.mysofa_close(abierto)
    return bool(abierto)


def poner_cabeza(archivo, esperar):
    """Copia un archivo .sofa (medidas de otra cabeza) y lo usa."""
    if not archivo.lower().endswith(".sofa") or not cabeza_valida(archivo):
        raise ValueError("Ese archivo no tiene medidas de oído que se puedan usar")
    limpio = re.sub(r"[^A-Za-z0-9_.-]+", "_", os.path.basename(archivo))
    os.makedirs(CABEZAS, exist_ok=True)
    destino = f"{CABEZAS}/{limpio}"
    if os.path.abspath(archivo) != destino: shutil.copy2(archivo, destino)
    cambiar(esperar, cabeza=destino)


# ---------- encender solo al jugar (lo llama GameMode)
def al_jugar():
    return gamemode.tiene(MARCA)


def poner_al_jugar(activo):
    gamemode.poner(MARCA, [f"{JUEGO} abrir"] if activo else [], [f"{JUEGO} cerrar"] if activo else [])


def juego(que, esperar=time.sleep):
    """Al cerrar solo apaga lo que encendió al abrir: si ya lo tenías puesto, se queda."""
    if que == "abrir" and estado() == "apagado":
        activar(esperar); guardar(por_juego=True)
    elif que == "cerrar" and leer_json(ESTADO, {}).get("por_juego"):
        guardar(por_juego=False); desactivar()


def desactivar():
    if salida_real() and orden("pactl", "get-default-sink")[1] == SALIDA:
        orden("pactl", "set-default-sink", salida_real())
    orden("systemctl", "--user", "disable", "--now", SERVICIO)


def cambiar_modo(modo, esperar):
    """Si está apagado solo se recuerda."""
    if estado() == "apagado": escribir_json(ESTADO, dict(leer_json(ESTADO, {}), modo=modo))
    else: activar(esperar, modo)


def usar():
    orden("pactl", "set-default-sink", SALIDA)


def archivo_prueba(canal, carpeta=f"{H}/.cache/novapp", frecuencia=48000):
    """Tres golpecitos de ruido suave que suenan solo en ese canal."""
    ruta = f"{carpeta}/prueba-{canal}.wav"
    n = [c for c, _, _ in CANALES].index(canal)
    azar, datos, suave = random.Random(1), bytearray(), 0.0
    for i in range(int(frecuencia * 1.2)):
        t = i / frecuencia; fase = t % 0.4
        fuerza = math.exp(-fase * 14) * min(1.0, fase * 200)
        suave += 0.45 * (azar.uniform(-1, 1) - suave)
        muestras = [0] * len(CANALES); muestras[n] = int(suave * fuerza * 22000)
        datos += struct.pack(f"<{len(CANALES)}h", *muestras)
    os.makedirs(carpeta, exist_ok=True)
    with wave.open(ruta, "wb") as w:
        w.setnchannels(len(CANALES)); w.setsampwidth(2); w.setframerate(frecuencia); w.writeframes(bytes(datos))
    return ruta


def probar(canal):
    mapa = ",".join(c for c, _, _ in CANALES)
    subprocess.Popen(["pw-play", f"--target={SALIDA}", f"--channel-map={mapa}", archivo_prueba(canal)],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
