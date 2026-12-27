"""Envío de cambios a las luces."""
from .acciones import args_de, mezcla
from .openrgb import servidor_abierto
from .controles import COLOR_LED, COLOR_MODO, CON_BRILLO, CON_VELOCIDAD


class Aplicar:
    """Envío de cambios a las luces."""

    # ---------- aplicar
    def aplicar(self):
        if not self.listo: return
        lista = self.elegidos()
        if not lista: return self.estado.setText("Primero marca algún aparato.")
        brillo, vel = self.barras["brillo"][1].value(), self.barras["vel"][1].value()
        args, cambios = [], []
        zonas = self.partes if self.solo() is not None and len(lista) == 1 and len(lista[0]["zonas"]) > 1 else set()
        for a in lista:
            modo = self.modo_para(a)
            if not modo: continue
            color = "#000000" if self.modo == "Apagado" else self.color
            if zonas:                                   # pintar solo unas zonas: hace falta el modo directo
                modo = "Direct"
                for z in sorted(zonas):
                    args += ["-d", str(a["i"]), "-z", str(z), "-m", modo, "-c", color.lstrip("#").upper()]
            else:
                args += args_de(a, modo, color, brillo, vel)
            cambios.append((a, modo, color))
        self.mandar(args, cambios, brillo, vel)

    def degradado(self):
        lista = self.elegidos()
        if not self.listo or len(lista) < 2: return self.estado.setText("Marca al menos dos aparatos para un degradado.")
        args, cambios = [], []
        for k, a in enumerate(lista):
            nombres = [m["name"] for m in a["modos"]]
            modo = "Static" if "Static" in nombres else "Direct"
            color = mezcla(self.color, self.ajustes["degradado"], k / (len(lista) - 1))
            args += args_de(a, modo, color); cambios.append((a, modo, color))
        self.mandar(args, cambios)

    def mandar(self, args, cambios, brillo=None, vel=None):
        if not args: return self.estado.setText("Los elegidos no admiten ese efecto.")
        if not servidor_abierto():                       # se cerró (p. ej., tras suspender)
            self.conectar(); return

        def hecho(ok, salida):
            if not ok: return self.estado.setText("OpenRGB no pudo aplicar el cambio.")
            for a, modo, color in cambios:
                m = next(x for x in a["modos"] if x["name"] == modo)
                a["modo"] = modo
                a["color"] = color if m["flags"] & (COLOR_LED | COLOR_MODO) else "#000000" if modo == "Off" else a["color"]
                for bit, val, x, y, n in ((CON_BRILLO, "brightness", "brightness_min", "brightness_max", brillo),
                                          (CON_VELOCIDAD, "speed", "speed_min", "speed_max", vel)):
                    if n is not None and m["flags"] & bit: m[val] = round(m[x] + (m[y] - m[x]) * n / 100)
            self.anotar(forzar=True); self.estado.setText("Aplicado"); self.pintar_tarjetas()
        self.estado.setText("Aplicando…"); self.orgb(args, hecho)
