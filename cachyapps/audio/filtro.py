"""Arma la configuración de PipeWire del envolvente a partir de tus ajustes (sin interfaz)."""
SOFA = "/usr/share/libmysofa/default.sofa"
# canal, ángulo (0 = delante, 90 = izquierda), nombre
CANALES = [("FL", 30, "Delante izquierda"), ("FR", 330, "Delante derecha"), ("FC", 0, "Delante"), ("LFE", 0, "Graves"),
           ("RL", 150, "Detrás izquierda"), ("RR", 210, "Detrás derecha"), ("SL", 90, "Izquierda"), ("SR", 270, "Derecha")]
MODOS = {"nitido": "Nítido", "inmersivo": "Inmersivo"}
# lo que suena directo al oído, sin colorear
DIRECTO = {"FL": dict(L=0.7), "FR": dict(R=0.7), "FC": dict(L=0.5, R=0.5), "LFE": dict(L=0.35, R=0.35),
           "RL": dict(L=0.45), "SL": dict(L=0.45), "RR": dict(R=0.45), "SR": dict(R=0.45)}
DELANTE = ("FL", "FR", "FC", "LFE")
PREDETERMINADOS = dict(modo="nitido", intensidad=100, voces=100, graves=100, pasos=False, cabeza=SOFA)
# modo «Pasos»: menos retumbe y más presencia donde suenan pisadas y recargas (Hz, Q, dB)
ECUALIZADOR = [("bq_lowshelf", 150, 0.7, -5.0), ("bq_peaking", 2500, 1.0, 5.0), ("bq_peaking", 4500, 1.4, 3.0)]


def reparto(a):
    """{canal: (volumen directo por oído, volumen 3D)} según los ajustes."""
    nitido, i = a["modo"] == "nitido", a["intensidad"] / 100
    extra = dict(FC=a["voces"] / 100, LFE=a["graves"] / 100)
    res = {}
    for c, _, _ in CANALES:
        v = extra.get(c, 1.0)
        if c in DELANTE:
            directo, tresd = (DIRECTO[c], 0) if nitido else ({}, 0.15)
        else:                                               # lados y detrás: la intensidad mezcla 3D y directo
            directo, tresd = {l: g * (1 - i) for l, g in DIRECTO[c].items()}, (0.2 if nitido else 0.15) * i
        res[c] = ({l: round(g * v, 4) for l, g in directo.items() if g > 0}, round(tresd * v, 4))
    return res


def mezclador(nombre, partes, nodos, enlaces):
    """Suma varias señales (máximo 8). Devuelve su salida, o None si no hay nada que sumar."""
    if not partes: return None
    gan = " ".join(f'"Gain {i}" = {g}' for i, (_, g) in enumerate(partes, 1))
    nodos.append(f"{{ type = builtin label = mixer name = {nombre} control = {{ {gan} }} }}")
    enlaces += [f'{{ output = "{o}" input = "{nombre}:In {i}" }}' for i, (o, _) in enumerate(partes, 1)]
    return f"{nombre}:Out"


def grafo(a):
    """(nodos, enlaces, entradas, salidas)"""
    nodos, enlaces = [], []
    directos, envolventes = dict(L=[], R=[]), dict(L=[], R=[])
    partes = reparto(a)
    for c, angulo, _ in CANALES:
        nodos.append(f"{{ type = builtin label = copy name = in{c} }}")
        directo, tresd = partes[c]
        for l, g in directo.items(): directos[l].append((f"in{c}:Out", g))
        if tresd:
            nodos.append(f'{{ type = sofa label = spatializer name = hr{c} config = {{ filename = "{a["cabeza"]}" }} '
                         f'control = {{ "Azimuth" = {angulo}.0 "Elevation" = 0.0 "Radius" = 1.5 }} }}')
            enlaces.append(f'{{ output = "in{c}:Out" input = "hr{c}:In" }}')
            for l in "LR": envolventes[l].append((f"hr{c}:Out {l}", tresd))
    salidas = []
    for l in "LR":
        sumas = [mezclador(f"dir{l}", directos[l], nodos, enlaces), mezclador(f"env{l}", envolventes[l], nodos, enlaces)]
        volumen = 0.65 if a["pasos"] else 1.0               # deja margen para lo que sube el ecualizador
        fin = mezclador(f"mix{l}", [(s, volumen) for s in sumas if s], nodos, enlaces)
        if a["pasos"]:
            for n, (tipo, hz, q, db) in enumerate(ECUALIZADOR):
                nombre = f"eq{n}{l}"
                nodos.append(f'{{ type = builtin label = {tipo} name = {nombre} '
                             f'control = {{ "Freq" = {hz} "Q" = {q} "Gain" = {db} }} }}')
                enlaces.append(f'{{ output = "{fin}" input = "{nombre}:In" }}'); fin = f"{nombre}:Out"
        salidas.append(fin)
    return nodos, enlaces, [f"in{c}:In" for c, _, _ in CANALES], salidas


def configuracion(destino, nombre, ajustes=None):
    nodos, enlaces, entradas, salidas = grafo(dict(PREDETERMINADOS, **(ajustes or {})))
    salto = "\n          "
    comillas = lambda lista: " ".join(f'"{x}"' for x in lista)
    return f"""# Envolvente 7.1 para audífonos (creado por Novapp)
context.spa-libs = {{
  audio.convert.* = audioconvert/libspa-audioconvert
  support.*       = support/libspa-support
}}
context.modules = [
  {{ name = libpipewire-module-rt flags = [ ifexists nofail ] }}
  {{ name = libpipewire-module-protocol-native }}
  {{ name = libpipewire-module-client-node }}
  {{ name = libpipewire-module-adapter }}
  {{ name = libpipewire-module-filter-chain
    args = {{
      node.description = "Envolvente 7.1 (audífonos)"
      media.name = "Envolvente 7.1"
      filter.graph = {{
        nodes = [
          {salto.join(nodos)}
        ]
        links = [
          {salto.join(enlaces)}
        ]
        inputs = [ {comillas(entradas)} ]
        outputs = [ {comillas(salidas)} ]
      }}
      capture.props = {{ node.name = "{nombre}" media.class = Audio/Sink audio.channels = 8
                        audio.position = [ {" ".join(c for c, _, _ in CANALES)} ] }}
      playback.props = {{ node.name = "{nombre}.salida" node.passive = true audio.channels = 2
                         audio.position = [ FL FR ] target.object = "{destino}" }}
    }}
  }}
]
"""
