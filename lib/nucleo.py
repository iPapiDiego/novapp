"""Parte común de Luces (sin interfaz): acciones, reglas automáticas y el servicio en segundo plano."""
import glob, json, os, re, socket, subprocess, time

H = os.path.expanduser("~")
DATOS = f"{H}/.local/share/luces"
PERFILES = f"{H}/.config/OpenRGB/profiles"
REGISTRO = f"{H}/.cache/luces-openrgb.log"
AUTO = f"{DATOS}/auto.json"
ACTIVO = f"{DATOS}/activo.json"          # regla que manda ahora mismo (vacío = tus colores)
PUERTO = 6742
ARRANQUE = "al-encender"

# nombre -> (modo, colores que se reparten entre los aparatos)
AMBIENTES = {
    "Atardecer": ("fijo", ["#ff4a00", "#ff1e50", "#9d00ff"]),
    "Océano": ("fijo", ["#00ffd5", "#0090ff", "#2b00ff"]),
    "Ciberpunk": ("alterno", ["#ff00aa", "#00e5ff"]),
    "Bosque": ("fijo", ["#00ff3c", "#8cff00", "#00804a"]),
    "Fuego": ("respira", ["#ff1500", "#ff6a00"]),
    "Hielo": ("fijo", ["#ffffff", "#80d4ff", "#0090ff"]),
    "Noche": ("fijo", ["#3c1400"]),
    "Arcoíris": ("ciclo", ["#ff0000"]),
    "Solo teclado": ("teclado", ["#ffffff"]),
}


def leer_json(ruta, defecto):
    try:
        with open(ruta, encoding="utf-8") as f: return json.load(f)
    except (OSError, ValueError):
        return defecto


def escribir_json(ruta, datos):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta + ".tmp", "w", encoding="utf-8") as f: json.dump(datos, f, indent=1, ensure_ascii=False)
    os.replace(ruta + ".tmp", ruta)


def reglas():
    d = dict(juegos={}, horarios=[], temperatura=dict(activa=False, fuente="cpu", frio=45, caliente=80, aparatos=[]))
    d.update(leer_json(AUTO, {}))
    return d


def arranque_actual():
    try:
        with open("/proc/sys/kernel/random/boot_id") as f: return f.read().strip()
    except OSError:
        return ""


def mezcla(a, b, t):
    pa, pb = bytes.fromhex(a[1:]), bytes.fromhex(b[1:])
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(pa, pb))


# ---------------------------------------------------------------- órdenes para OpenRGB
def args_de(a, modo, color, brillo=None, vel=None):
    m = next(x for x in a["modos"] if x["name"] == modo)
    args = ["-d", str(a["i"]), "-m", modo]
    if m["flags"] & (32 | 64): args += ["-c", color.lstrip("#").upper()]
    if brillo is not None and m["flags"] & 16: args += ["-b", str(brillo)]
    if vel is not None and m["flags"] & 1: args += ["-s", str(vel)]
    return args


def primero(a, *nombres):
    disponibles = [m["name"] for m in a["modos"]]
    return next((n for n in nombres if n in disponibles), None)


def ordenes_ambiente(nombre, aparatos):
    tipo, colores = AMBIENTES[nombre]
    args, cambios = [], []
    for k, a in enumerate(aparatos):
        color = colores[0]
        if tipo == "fijo" and len(colores) > 1 and len(aparatos) > 1:
            pos = k / (len(aparatos) - 1) * (len(colores) - 1)
            i = min(int(pos), len(colores) - 2)
            color = mezcla(colores[i], colores[i + 1], pos - i)
        elif tipo in ("alterno", "respira"):
            color = colores[k % len(colores)]
        if tipo == "respira": modo = primero(a, "Breathing", "Static", "Direct")
        elif tipo == "ciclo": modo = primero(a, "Spectrum Cycle", "Static", "Direct")
        elif tipo == "teclado" and a.get("foto") != "teclado" and "Keyboard" not in a.get("zonas", []):
            modo, color = primero(a, "Off", "Static", "Direct"), "#000000"
        else: modo = primero(a, "Static", "Direct")
        if not modo: continue
        args += args_de(a, modo, color)
        cambios.append((a, modo, "#000000" if modo == "Off" else color))
    return args, cambios


def ordenes_apagar(aparatos):
    args, cambios = [], []
    for a in aparatos:
        modo = primero(a, "Off", "Static", "Direct")
        if modo: args += args_de(a, modo, "#000000"); cambios.append((a, modo, "#000000"))
    return args, cambios


def ordenes_accion(accion, aparatos):
    """accion: 'ambiente:Océano', 'perfil:Juego' o 'apagar'."""
    tipo, _, nombre = accion.partition(":")
    if tipo == "perfil":
        return ["--profile", nombre] if os.path.exists(f"{PERFILES}/{nombre}.json") else []
    if tipo == "ambiente" and nombre in AMBIENTES:
        return ordenes_ambiente(nombre, aparatos)[0]
    return ordenes_apagar(aparatos)[0] if tipo == "apagar" else []


def texto_accion(accion):
    tipo, _, nombre = accion.partition(":")
    return "Apagar luces" if tipo == "apagar" else f"{'Ambiente' if tipo == 'ambiente' else 'Perfil'}: {nombre}"


def acciones_posibles():
    perfiles = sorted(os.path.basename(f)[:-5] for f in glob.glob(f"{PERFILES}/*.json"))
    lista = [f"ambiente:{n}" for n in AMBIENTES] + ["apagar"]
    return lista + [f"perfil:{n}" for n in perfiles if not n.startswith("zz_") and n != ARRANQUE]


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


def leer_aparatos():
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


def servicio(intervalo=4):
    aplicada, color, antes = "", "", time.time()
    previo = leer_json(ACTIVO, {})
    if previo.get("arranque") == arranque_actual(): aplicada = previo.get("regla", "")
    while True:
        time.sleep(intervalo)
        if time.time() - antes > intervalo + 20:            # el PC estuvo suspendido: se vuelve a aplicar
            time.sleep(15); aplicada, color = "", ""
        antes = time.time()
        r = reglas()
        regla = regla_vigente(r, juegos_abiertos() if r["juegos"] else set(), time.strftime("%H:%M"))
        temp = r["temperatura"]
        if not regla and temp["activa"] and temp["aparatos"]:
            regla = "temperatura"
        if not regla and not aplicada:
            continue
        if regla == aplicada and regla != "temperatura":
            continue
        if not asegurar_servidor(): continue
        aparatos = leer_aparatos()
        if not aparatos: continue
        if regla == "temperatura":
            t = temperatura(temp["fuente"])
            if t is None: continue
            nuevo = color_temperatura(t, temp["frio"], temp["caliente"])
            if nuevo == color and aplicada == regla: continue
            if aplicada and aplicada != regla: volver_a_lo_mio(aparatos)
            args = []
            for a in aparatos:                              # modo directo: no graba en la memoria del aparato
                if a["clave"] in temp["aparatos"] and primero(a, "Direct"): args += args_de(a, "Direct", nuevo)
            if args and orgb(args): color = nuevo
        elif regla:
            args = ordenes_accion(regla, aparatos)
            if args: orgb(args)
        else:
            volver_a_lo_mio(aparatos)
        aplicada = regla
        escribir_json(ACTIVO, dict(regla=regla, arranque=arranque_actual()))
