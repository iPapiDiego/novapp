"""De dónde sale cada Proton y qué versiones hay (sin interfaz). Otra variante = otra entrada en FUENTES."""
import json, os, re, time, urllib.request
from ..comun.archivos import escribir_json, leer_json

CACHE = os.path.expanduser("~/.cache/novapp")
GH = "https://api.github.com/repos/{}/releases?per_page=30"
FUENTES = {
    "ge": dict(nombre="GE-Proton", prefijo="ge-proton", texto="El más usado: arregla vídeos y juegos que fallan con el de Steam.",
               url=GH.format("GloriousEggroll/proton-ge-custom"), patron=r"\.tar\.gz$", etiqueta=""),
    "cachyos": dict(nombre="Proton-CachyOS", prefijo="proton-cachyos", texto="Optimizado para rendimiento, hecho por CachyOS.",
                    url=GH.format("CachyOS/proton-cachyos"), patron=r"-x86_64{v3}\.tar\.xz$", etiqueta="-slr"),
    "dw": dict(nombre="DW-Proton", prefijo="dwproton", texto="Arreglos para juegos gacha y lanzadores asiáticos.",
               url="https://dawn.wine/api/v1/repos/dawn-winery/dwproton/releases?limit=30",
               patron=r"-x86_64\.tar\.xz$", etiqueta=""),
}


def pedir(url):
    if not url.startswith("https://"): raise ValueError("Dirección no segura")
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Novapp"}), timeout=30)


def tiene_v3(ruta="/proc/cpuinfo"):
    try:
        with open(ruta) as f: texto = f.read()
    except OSError:
        return False
    return all(re.search(rf"\b{x}\b", texto) for x in ("avx2", "bmi2", "fma"))


def filtrar(fuente, publicadas, v3):
    """Deja de cada publicación el paquete para PC y su suma de comprobación."""
    f = FUENTES[fuente]; patron = f["patron"].replace("{v3}", "_v3" if v3 else "")
    lista = []
    for p in publicadas:
        if p.get("draft") or f["etiqueta"] not in p["tag_name"]: continue
        por_nombre = {a["name"]: a for a in p["assets"]}
        for nombre, a in por_nombre.items():
            if not re.search(patron, nombre) or "aarch64" in nombre or "arm64" in nombre: continue
            base = re.sub(r"\.tar\.(gz|xz)$", "", nombre)
            suma = por_nombre.get(base + ".sha512sum")
            if suma:
                lista.append(dict(fuente=fuente, version=p["tag_name"], fecha=p["published_at"][:10], carpeta=base,
                                  url=a["browser_download_url"], suma=suma["browser_download_url"], peso=a["size"],
                                  notas=p.get("html_url", ""), texto=(p.get("body") or "")[:20000]))
            break
    return lista


def versiones(fuente, forzar=False):
    """Lista de versiones; se guarda una hora para no abusar del servidor."""
    ruta = f"{CACHE}/proton3-{fuente}.json"
    guardado = leer_json(ruta, {})
    if not forzar and time.time() - guardado.get("cuando", 0) < 3600: return guardado["lista"]
    try:
        with pedir(FUENTES[fuente]["url"]) as r: lista = filtrar(fuente, json.load(r), tiene_v3())
    except (OSError, ValueError, KeyError):
        if "lista" in guardado: return guardado["lista"]
        raise
    escribir_json(ruta, dict(cuando=time.time(), lista=lista))
    return lista
