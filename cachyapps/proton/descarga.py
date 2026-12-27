"""Descarga, comprueba e instala una versión (sin interfaz)."""
import hashlib, os, shutil, tarfile, tempfile
from .fuentes import pedir


class Cancelado(Exception):
    pass


def instalar(v, steam, avisar=lambda texto, parte: None, cancelado=lambda: False):
    """`v` viene de fuentes.versiones(). Si algo falla no queda nada a medias."""
    destino = f"{steam}/compatibilitytools.d"
    os.makedirs(destino, exist_ok=True)
    if os.path.exists(f"{destino}/{v['carpeta']}"): raise ValueError("Esa versión ya está instalada")
    if shutil.disk_usage(destino).free < v["peso"] * 6: raise ValueError("No hay espacio suficiente en el disco")
    with tempfile.TemporaryDirectory(dir=steam, prefix=".novapp-") as temporal:
        with pedir(v["suma"]) as r: esperada = r.read(4096).split()[0].decode()
        archivo, suma, llevo = f"{temporal}/paquete", hashlib.sha512(), 0
        with pedir(v["url"]) as r, open(archivo, "wb") as f:
            while trozo := r.read(1 << 20):
                if cancelado(): raise Cancelado
                f.write(trozo); suma.update(trozo); llevo += len(trozo)
                avisar("Descargando", llevo / v["peso"])
        if suma.hexdigest() != esperada: raise ValueError("La descarga llegó dañada: la suma no coincide")
        avisar("Descomprimiendo", None)
        fuera = f"{temporal}/dentro"
        with tarfile.open(archivo) as t:
            for miembro in t:
                if cancelado(): raise Cancelado
                t.extract(miembro, fuera, filter="data")       # no permite escribir fuera de la carpeta
        carpetas = [c for c in os.listdir(fuera) if os.path.isfile(f"{fuera}/{c}/compatibilitytool.vdf")]
        if len(carpetas) != 1: raise ValueError("El paquete no tiene la forma de un Proton")
        final = f"{destino}/{carpetas[0]}"
        if os.path.exists(final): raise ValueError("Esa versión ya está instalada")
        os.rename(f"{fuera}/{carpetas[0]}", final)
    return final
