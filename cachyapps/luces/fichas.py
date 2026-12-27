"""Textos y datos de cada tipo de aparato."""
import json, os, re


H = os.path.expanduser("~")


PERFILES = f"{H}/.config/OpenRGB/profiles"


DATOS = f"{H}/.local/share/luces"


ARRANQUE = "al-encender"                     # perfil que ya aplican el inicio de sesión y el despertar


TEMPORAL = "zz_luces_estado"


PUERTO = 6742


REGISTRO = f"{H}/.cache/luces-openrgb.log"


SERVIDOR = ["--server", "--server-host", "127.0.0.1", "-v"]


# avisos de OpenRGB mientras busca aparatos -> avance de la barra
PASOS = [("Start device detection", 10, "Iniciando búsqueda"), ("Detecting I2C devices", 20, "Buscando placa y memorias"),
         ("Detecting I2C DRAM modules", 30, "Revisando la memoria RAM"), ("occupied slot 1", 42, "Revisando la memoria RAM"),
         ("occupied slot 2", 55, "Revisando la memoria RAM"), ("occupied slot 3", 68, "Revisando la memoria RAM"),
         ("occupied slot 4", 80, "Revisando la memoria RAM"), ("Detecting I2C PCI devices", 85, "Buscando la gráfica"),
         ("Detecting HID devices", 90, "Buscando teclado, ratón y monitor"), ("Detection completed", 97, "Leyendo colores")]


EFECTOS = {"Direct": "Color directo", "Static": "Color fijo", "Off": "Apagado", "Breathing": "Respiración",
           "Flashing": "Parpadeo", "Spectrum Cycle": "Ciclo de colores", "Rainbow": "Arcoíris",
           "Rainbow Wave": "Ola arcoíris", "Wave": "Ola", "Chase": "Persecución", "Chase Fade": "Persecución suave",
           "Reactive": "Reacciona al teclear", "Starlight": "Estrellas", "Random Flicker": "Destellos",
           "Mic Off (Direct)": "Micro apagado", "Mic Pulse (Direct)": "Micro pulsando"}


COLORES = ["#ff0000", "#ff6a00", "#ffd000", "#00ff3c", "#00ffd5", "#0090ff", "#2b00ff", "#9d00ff", "#ff0080", "#ffffff"]


# (nombre, modos a probar en cada aparato, en orden)
PARA_TODO = [("Color fijo", ["Static", "Direct"]), ("Respiración", ["Breathing", "Static", "Direct"]),
             ("Ciclo de colores", ["Spectrum Cycle"]), ("Apagado", ["Off", "Static", "Direct"])]


def hex_de(n):          # OpenRGB guarda el color como 0x00BBGGRR
    return f"#{n & 255:02x}{(n >> 8) & 255:02x}{(n >> 16) & 255:02x}"


def porcentaje(valor, a, b):
    return 100 if a == b else round(max(0, min(1, (valor - a) / (b - a))) * 100)


# nombre en OpenRGB -> (nombre corto, modelo, foto, ajuste, fondo)
FICHAS = {
    "ENE DRAM": ("Memoria RAM", "Memoria RGB (ENE)", "ram", False, "#ffffff"),
    "ASUS TUF GeForce RTX 4070 Ti Gaming": ("Gráfica", "ASUS TUF Gaming RTX 4070 Ti", "grafica", False, "#2a2a32"),
    "ASUS TUF GAMING B550M-PLUS WIFI II": ("Placa base", "ASUS TUF Gaming B550M-Plus WiFi II", "placa", False, "#2a2a32"),
    "Razer Basilisk V3": ("Ratón", "Razer Basilisk V3", "raton", True, "#000000"),
    "LG 27GN950-B Monitor": ("Monitor", "LG UltraGear 27GN950-B · 27″ 4K", "monitor", False, "#ffffff"),
    "Razer Huntsman Tournament Edition": ("Teclado", "Razer Huntsman Tournament Edition", "teclado", True, "#000000"),
    "Sony DualSense (BT)": ("Mando", "Sony DualSense", "mando", False, "#2a2a32"),
}


ZONAS = {"Logo": "Logo", "Scroll Wheel": "Rueda", "LED Strip": "Tira inferior", "Aura Mainboard": "Placa",
         "Lightbar": "Barra de luz", "Player LEDs": "Luces de jugador"}


def ficha(n):
    return FICHAS.get(n, (n, n, re.sub(r"\W+", "-", n).lower(), False, "#2a2a32"))


def ruta_foto(clave):
    for ext in ("propia", "png"):          # la que elijas tú tiene prioridad
        r = f"{DATOS}/fotos/{clave}.{ext}"
        if os.path.exists(r): return r
    return ""


def leer_aparatos(ruta):
    with open(ruta, encoding="utf-8") as f:
        datos = json.load(f)
    lista = []
    for i, c in enumerate(datos["controllers"]):
        modos = c["modes"]
        activo = modos[c["active_mode"]] if 0 <= c["active_mode"] < len(modos) else modos[0]
        cols = activo.get("colors") if activo.get("color_mode") == 2 else c.get("colors")
        corto, modelo, foto, cubrir, fondo = ficha(c["name"])
        lista.append(dict(i=i, clave=c["name"], nombre=corto, modelo=modelo, foto=foto, cubrir=cubrir, fondo=fondo,
                          modos=modos, modo=activo["name"], color=hex_de(cols[0]) if cols and activo["name"] != "Off" else "#000000",
                          zonas=[z["name"] for z in c.get("zones", [])]))
    return lista


def agrupar(aparatos):
    grupos = {}
    for a in aparatos: grupos.setdefault(a["nombre"], []).append(a)
    return [dict(clave=v[0]["clave"], nombre=n + (f" ×{len(v)}" if len(v) > 1 else ""), miembros=v)
            for n, v in grupos.items()]
