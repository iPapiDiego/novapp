"""Servicio en segundo plano."""
import time
from ..comun.archivos import escribir_json, leer_json
from .acciones import args_de, ordenes_accion, primero
from .openrgb import asegurar_servidor, leer_aparatos_servidor, orgb, volver_a_lo_mio
from .reglas import ACTIVO, arranque_actual, color_temperatura, juegos_abiertos, regla_vigente, reglas, temperatura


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
        aparatos = leer_aparatos_servidor()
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
