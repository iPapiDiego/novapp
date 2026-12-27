"""Lectura y escritura de archivos JSON."""
import json, os


def leer_json(ruta, defecto):
    try:
        with open(ruta, encoding="utf-8") as f: return json.load(f)
    except (OSError, ValueError):
        return defecto


def escribir_json(ruta, datos):
    """Escribe aparte y sustituye: un corte a medias no deja el archivo roto."""
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta + ".tmp", "w", encoding="utf-8") as f: json.dump(datos, f, indent=1, ensure_ascii=False)
    os.replace(ruta + ".tmp", ruta)
