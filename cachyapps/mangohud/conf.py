"""Lee y escribe MangoHud.conf (sin interfaz)."""
import glob, os, shutil, time


H = os.path.expanduser("~")


CONF = os.environ.get("MANGOHUD_CONFIGFILE") or f"{H}/.config/MangoHud/MangoHud.conf"


# (clave, nombre, activado por defecto en MangoHud)
GRUPOS = [
    ("Gráfica (GPU)", [("gpu_stats", "Uso", True), ("gpu_temp", "Temperatura", False),
                       ("gpu_core_clock", "Reloj del núcleo", False), ("gpu_mem_clock", "Reloj de memoria", False),
                       ("gpu_power", "Consumo (W)", False), ("gpu_fan", "Ventilador", False),
                       ("vram", "VRAM", False), ("throttling_status", "Aviso de throttling", False),
                       ("gpu_name", "Nombre de la GPU", False)]),
    ("Procesador y memoria", [("cpu_stats", "Uso de CPU", True), ("cpu_temp", "Temperatura de CPU", False),
                              ("cpu_mhz", "Reloj de CPU", False), ("cpu_power", "Consumo de CPU", False),
                              ("ram", "RAM", False), ("swap", "Swap", False)]),
    ("Fotogramas", [("fps", "FPS", True), ("frame_timing", "Gráfica de frametime", True),
                    ("frametime", "Frametime en ms", True), ("fps_1low", "1% low", False),
                    ("show_fps_limit", "Límite de FPS", False)]),
    ("Extras", [("resolution", "Resolución", False), ("refresh_rate", "Frecuencia (Hz)", False),
                ("time", "Hora", False), ("gamemode", "GameMode activo", False),
                ("wine", "Versión de Proton", False), ("vulkan_driver", "Driver Vulkan", False)]),
]


CASILLAS = [e for _, lista in GRUPOS for e in lista]


POSICIONES = [("top-left", "↖"), ("top-center", "↑"), ("top-right", "↗"), ("middle-left", "←"), None,
              ("middle-right", "→"), ("bottom-left", "↙"), ("bottom-center", "↓"), ("bottom-right", "↘")]


# claves que la app reescribe; todo lo demás (atajos, colores, carpeta de registros…) se conserva tal cual
PROPIAS = {k for k, _, _ in CASILLAS if k != "fps_1low"} | {
    "fps_metrics", "position", "font_size", "font_size_text", "background_alpha", "hud_compact",
    "horizontal", "horizontal_stretch", "round_corners", "text_outline", "legacy_layout"}


AFTERBURNER = dict(on={"gpu_stats", "gpu_temp", "gpu_core_clock", "gpu_power", "vram", "cpu_stats", "cpu_temp",
                       "cpu_mhz", "ram", "fps", "frame_timing", "fps_1low"},
                   position="top-left", font_size=32, alpha=35, horizontal=False, compact=True,
                   redondeo=True, borde=True)


def leer_conf():
    lineas = []
    if os.path.exists(CONF):
        with open(CONF, encoding="utf-8") as f:
            lineas = f.read().splitlines()
    d = {}
    for l in lineas:
        s = l.strip()
        if s and not s.startswith("#"):
            k, _, v = s.partition("=")
            d[k.strip()] = v.strip()
    return d, lineas


def estado_desde_conf():
    d, _ = leer_conf()
    on = {k for k, _, defecto in CASILLAS if (d[k] != "0" if k in d else defecto)}
    if "0.01" in d.get("fps_metrics", ""): on.add("fps_1low")

    def num(k, defecto):
        try: return float(d[k])
        except (KeyError, ValueError): return defecto

    return dict(on=on, position=d.get("position") or "top-left", font_size=int(num("font_size", 24)),
                alpha=round(num("background_alpha", 0.5) * 100),
                horizontal="horizontal" in d and d["horizontal"] != "0",
                compact="hud_compact" in d and d["hud_compact"] != "0",
                redondeo=num("round_corners", 0) > 0,
                borde="text_outline" in d and d["text_outline"] != "0")


def texto_conf(e):
    _, lineas = leer_conf()
    resto = [l for l in lineas if l.strip() and not l.strip().startswith("#")
             and l.split("=", 1)[0].strip() not in PROPIAS]
    out = ["# MangoHud — generado por el configurador", "legacy_layout=false", "",
           f"position={e['position']}", f"font_size={e['font_size']}", f"background_alpha={e['alpha'] / 100:.2f}"]
    if e["horizontal"]: out += ["horizontal", "horizontal_stretch=0"]
    if e["compact"]: out.append("hud_compact")
    if e["redondeo"]: out.append("round_corners=8")
    if e["borde"]: out.append("text_outline")
    for titulo, lista in GRUPOS:
        out += ["", f"# {titulo}"]
        for k, _, defecto in lista:
            if k == "fps_1low":
                if k in e["on"]: out.append("fps_metrics=0.01")
            elif k in e["on"]:
                out.append("frame_timing=1" if k == "frame_timing" else k)
            elif defecto:
                out.append(f"{k}=0")
    if resto: out += ["", "# Otros ajustes"] + resto
    return "\n".join(out) + "\n"


def respaldos():
    return sorted(glob.glob(glob.escape(CONF) + ".bak-app-*"))


def guardar(e):
    os.makedirs(os.path.dirname(CONF), exist_ok=True)
    nuevo = texto_conf(e)
    if os.path.exists(CONF):
        shutil.copy2(CONF, f"{CONF}.bak-app-{time.time_ns()}")
    with open(CONF, "w", encoding="utf-8") as f:      # en el mismo archivo: MangoHud lo recarga en vivo
        f.write(nuevo)
