"""Lectura y cambios de PipeWire (sin interfaz)."""
import json, os, re, subprocess
from ..comun.tema import icono
from . import envolvente


H = os.path.expanduser("~")


WP = f"{H}/.config/wireplumber/wireplumber.conf.d"


PW = f"{H}/.config/pipewire/pipewire.conf.d"


PWP = f"{H}/.config/pipewire/pipewire-pulse.conf.d"


DEVS = {}                      # se rellena al abrir con tus dispositivos predeterminados


FMT = {16: "S16LE", 24: "S24LE", 32: "S32LE"}


NOTAS = {44100: "calidad CD, Spotify", 48000: "juegos, video, Discord", 96000: "alta resolución",
         192000: "alta resolución+", 384000: "muy alta"}


REMUESTREO = [(4, "Rápida"), (8, "Equilibrada"), (10, "Alta"), (14, "Máxima")]


BUFERES = [0, 256, 512, 1024, 2048]


def khz(r): return f"{r/1000:g} kHz"


# ---------------------------------------------------------------- acceso a PipeWire / PulseAudio
def pactl(*args):
    try:
        return subprocess.run(["pactl", *args], capture_output=True, text=True, timeout=5).stdout
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return ""


def _json(*args):
    try:
        return json.loads(pactl("--format=json", *args) or "[]")
    except ValueError:
        return []


def lista(tipo):
    """Dispositivos de 'sinks' o 'sources' (sin los 'monitor')."""
    return [d for d in _json("list", tipo) if not d["name"].endswith(".monitor")]


def flujos(tipo): return _json("list", tipo)


def capacidades(tarjeta, seccion):
    """Frecuencias y bits que admite un aparato USB, según ALSA."""
    try:
        t = open(f"/proc/asound/card{tarjeta}/stream0").read()
    except OSError:
        return [], []
    parte = re.search(rf"(?ms)^{seccion}:$(.*?)(?=^(?:Playback|Capture):$|\Z)", t)
    if not parte: return [], []
    rates = {int(x) for l in re.findall(r"Rates: (.+)", parte[1]) for x in re.findall(r"\d+", l)}
    bits = {int(x) for x in re.findall(r"Bits: (\d+)", parte[1])}
    return sorted(r for r in rates if r >= 44100), sorted(b for b in bits if b in (16, 24, 32))


def detectar():
    """La salida y el micrófono predeterminados del sistema."""
    encontrados = {}
    for clave, tipo, cual, corto, icono, seccion, tope in (
            ("salida", "sinks", "get-default-sink", "Salida", "auriculares", "Playback", 192000),
            ("mic", "sources", "get-default-source", "Micrófono", "microfono", "Capture", 96000)):
        nombre = pactl(cual).strip()
        if nombre == envolvente.SALIDA: nombre = envolvente.salida_real()      # mostrar tu aparato, no el virtual
        x = next((d for d in lista(tipo) if d["name"] == nombre), None)
        if not x: continue
        rates, bits = capacidades(x.get("properties", {}).get("alsa.card", ""), seccion)
        rates = rates or [44100, 48000, 96000]; bits = bits or [16, 24]
        rec = (24 if 24 in bits else bits[-1], max([r for r in rates if r <= tope] or rates))
        encontrados[clave] = dict(nombre=f"{corto} — {x.get('description', nombre)}", corto=corto, tipo=tipo,
                                  archivo=f"51-audio-{clave}.conf", nodo=nombre, icono=icono,
                                  bits=bits, rates=rates, rec=rec)
    return encontrados


def volumen(d):
    v = list(d.get("volume", {}).values())
    return int(v[0]["value_percent"].rstrip("%")) if v else 0


def parse_spec(spec):
    """'s24le 2ch 192000Hz' -> (24, 2, 192000)"""
    try:
        f, c, r = spec.split()
        bits = int("".join(ch for ch in f if ch.isdigit()) or 0)
        return (bits if bits else 0), int(c.rstrip("ch")), int(r.rstrip("Hz"))
    except ValueError:
        return 0, 2, 48000


def actual(d):
    """(bits, rate) que PipeWire usa de verdad para un dispositivo de DEVS, o None."""
    for x in lista(d["tipo"]):
        if x["name"] == d["nodo"]:
            b, _, r = parse_spec(x["sample_specification"])
            return b, r
    return None


def ajuste_pw(clave):
    try:
        out = subprocess.run(["pw-metadata", "-n", "settings", "0", clave], capture_output=True, text=True,
                             timeout=5).stdout
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return None
    m = re.search(r"value:'(\d+)'", out)
    return int(m.group(1)) if m else None


def calidad_remuestreo_actual():
    try:
        m = re.search(r"resample\.quality\s*=\s*(\d+)", open(f"{PW}/10-sample-rates.conf").read())
        return int(m.group(1)) if m else 14
    except OSError:
        return 14


def bufer_actual():
    try:
        m = re.search(r"default\.clock\.quantum\s*=\s*(\d+)", open(f"{PW}/20-latencia.conf").read())
        return int(m.group(1)) if m else 0
    except OSError:
        return 0


def escribir(d, bits, rate):
    os.makedirs(WP, exist_ok=True)
    with open(f"{WP}/{d['archivo']}", "w") as fh:
        fh.write(f"""# {d['nombre'].split('—')[1].strip()}: {bits} bits / {rate} Hz (creado por cachy-audio)
monitor.alsa.rules = [
  {{
    matches = [ {{ node.name = "{d['nodo']}" }} ]
    actions = {{ update-props = {{ audio.format = "{FMT[bits]}"  audio.rate = {rate} }} }}
  }}
]
""")


def reloj(rate, calidad=14):
    os.makedirs(PW, exist_ok=True)
    os.makedirs(PWP, exist_ok=True)
    with open(f"{PW}/10-sample-rates.conf", "w") as fh:
        fh.write(f"""# Audio fijo a {rate} Hz (creado por cachy-audio). Remuestreo de máxima calidad para lo demás.
context.properties = {{
    default.clock.rate          = {rate}
    default.clock.allowed-rates = [ {rate} ]
}}
stream.properties = {{
    resample.quality = {calidad}
}}
""")
    with open(f"{PWP}/10-resample.conf", "w") as fh:
        fh.write(f"""stream.properties = {{
    resample.quality = {calidad}
}}
""")


def latencia(n):
    """n = muestras por búfer; 0 = automático (se borra la regla)."""
    ruta = f"{PW}/20-latencia.conf"
    if n == 0:
        if os.path.exists(ruta):
            os.remove(ruta)
        return
    os.makedirs(PW, exist_ok=True)
    with open(ruta, "w") as fh:
        fh.write(f"""# Tamaño de búfer fijo: {n} muestras (creado por cachy-audio)
context.properties = {{
    default.clock.quantum     = {n}
    default.clock.min-quantum = {n}
    default.clock.max-quantum = {n}
}}
""")


def etiqueta_calidad(bits, rate):
    if bits >= 24 and rate >= 88200: return "Hi-Res"
    if bits >= 24: return "Estudio"
    if rate >= 44100: return "CD"
    return ""
