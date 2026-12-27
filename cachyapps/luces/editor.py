"""Selección de aparatos y editor de color."""
import os, re, shutil
from PySide6.QtCore import QTimer
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QFileDialog, QPushButton
from ..comun.archivos import escribir_json
from ..comun.widgets import vaciar
from .controles import CON_VELOCIDAD, Tarjeta
from .fichas import DATOS, EFECTOS, H, PARA_TODO, ZONAS, agrupar, porcentaje
from .controles import COLOR_LED, COLOR_MODO, CON_BRILLO, CON_VELOCIDAD


class Editor:
    """Selección de aparatos y editor de color."""

    # ---------- dispositivos
    def grupos_elegidos(self):
        return [g for g in self.grupos if g["clave"] in self.sel]

    def partes_de(self):
        """Con un solo aparato elegido: sus módulos o sus zonas de luz."""
        gs = self.grupos_elegidos()
        if len(gs) != 1: return []
        m = gs[0]["miembros"]
        if len(m) > 1: return [f"Módulo {k + 1}" for k in range(len(m))]
        z = m[0]["zonas"]
        return [ZONAS.get(x, "Tira ARGB" if "Address" in x else x) for x in z] if len(z) > 1 else []

    def elegidos(self):
        lista = [a for g in self.grupos_elegidos() for a in g["miembros"]]
        if self.partes and len(self.sel) == 1 and len(lista) > 1:
            lista = [a for k, a in enumerate(lista) if k in self.partes]
        return lista

    def solo(self):
        gs = self.grupos_elegidos()
        return gs[0]["miembros"][0] if len(gs) == 1 else None

    def filtrar(self, aparatos):
        self.completos = aparatos
        return [a for a in aparatos if a["clave"] not in self.ajustes.get("ocultos", [])]

    def todos_los_aparatos(self):
        return [(g["clave"], g["nombre"]) for g in agrupar(getattr(self, "completos", []))]

    def mostrar_aparato(self, clave, ver):
        ocultos = set(self.ajustes.get("ocultos", [])) - {clave}
        if not ver: ocultos.add(clave)
        self.ajustes["ocultos"] = sorted(ocultos); escribir_json(f"{DATOS}/ajustes.json", self.ajustes)
        self.aparatos = self.filtrar(self.completos); self.grupos = agrupar(self.aparatos)
        self.seleccionar(g["clave"] for g in self.grupos)

    def pintar_tarjetas(self):
        pos = self.scroll.verticalScrollBar().value(); vaciar(self.rejilla)
        for i, g in enumerate(self.grupos):
            t = Tarjeta(g, g["clave"] in self.sel)
            t.pulsada.connect(lambda c=g["clave"]: self.elegir(c))
            t.foto_pedida.connect(lambda g=g: self.cambiar_foto(g))
            self.rejilla.addWidget(t, i // 2, i % 2)
        QTimer.singleShot(0, lambda: self.scroll.verticalScrollBar().setValue(pos))

    def seleccionar(self, claves):
        self.sel = set(claves); self.partes = set(); self.pintar_tarjetas(); self.pintar_editor()

    def elegir(self, clave): self.seleccionar(self.sel ^ {clave})

    def elegir_todos(self): self.seleccionar(g["clave"] for g in self.grupos)

    def elegir_ninguno(self): self.seleccionar([])

    def apagar_todo(self):
        self.elegir_todos(); self.elegir_modo("Apagado")

    def cambiar_foto(self, g):
        clave = g["miembros"][0]["foto"]
        if not clave: return
        ruta, _ = QFileDialog.getOpenFileName(self, "Foto para " + g["nombre"], H, "Imágenes (*.png *.jpg *.jpeg *.webp)")
        if not ruta or QPixmap(ruta).isNull(): return
        os.makedirs(f"{DATOS}/fotos", exist_ok=True); shutil.copyfile(ruta, f"{DATOS}/fotos/{clave}.propia")
        self.pintar_tarjetas()

    def pintar_editor(self):
        vaciar(self.efectos); vaciar(self.rej_partes)
        partes = self.partes_de(); self.et_partes.setVisible(bool(partes))
        for k, n in enumerate(partes):
            b = QPushButton(n); b.setCheckable(True); b.setChecked(k in self.partes); b.setProperty("opcion", True)
            b.clicked.connect(lambda _=False, k=k: self.elegir_parte(k)); self.rej_partes.addWidget(b, k // 2, k % 2)
        a, gs = self.solo(), self.grupos_elegidos()
        if a is None:
            self.titulo.setText(f"{len(gs)} aparatos elegidos" if gs else "No hay nada elegido")
            opciones = [n for n, _ in PARA_TODO]; textos = opciones
            if self.modo not in opciones: self.modo = opciones[0]
        else:
            self.titulo.setText(a["modelo"])
            opciones = [m["name"] for m in a["modos"] if m["name"] in EFECTOS or len(a["modos"]) < 12]
            self.modo = a["modo"]; textos = [EFECTOS.get(o, o) for o in opciones]
            if a["color"] != "#000000": self.color = a["color"]
        for k, (o, t) in enumerate(zip(opciones, textos)):
            b = QPushButton(t); b.setCheckable(True); b.setChecked(o == self.modo); b.setProperty("opcion", True)
            b.clicked.connect(lambda _=False, o=o: self.elegir_modo(o)); self.efectos.addWidget(b, k // 2, k % 2)
        self.pintar_color(); self.pintar_barras(leer=True)

    def elegir_parte(self, k):
        self.partes ^= {k}; self.pintar_editor()

    def modo_para(self, a):
        """Traduce el efecto elegido al nombre que entiende cada aparato."""
        nombres = [m["name"] for m in a["modos"]]
        for general, candidatos in PARA_TODO:
            if self.modo == general:
                return next((m for m in candidatos if m in nombres), None)
        return self.modo if self.modo in nombres else None

    def pintar_color(self):
        self.muestra.setStyleSheet(f"background: {self.color}; border-radius: 10px;"); self.hexa.setText(self.color)

    def pintar_barras(self, leer=False):
        modos = []
        for a in self.elegidos():
            n = self.modo_para(a)
            modos += [m for m in a["modos"] if m["name"] == n]
        for k, bit, val, x, y in (("brillo", CON_BRILLO, "brightness", "brightness_min", "brightness_max"),
                                  ("vel", CON_VELOCIDAD, "speed", "speed_min", "speed_max")):
            et, sl = self.barras[k]; m = next((m for m in modos if m["flags"] & bit), None)
            et.setVisible(m is not None); sl.setVisible(m is not None)
            if m and leer: sl.setValue(porcentaje(m[val], m[x], m[y]))

    # ---------- color
    def pintar_favoritos(self):
        vaciar(self.rej_fav)
        for k, c in enumerate(self.ajustes["favoritos"]):
            self.rej_fav.addWidget(self.boton_color(c), k // 5, k % 5)

    def guardar_favorito(self):
        f = [c for c in self.ajustes["favoritos"] if c != self.color]
        self.ajustes["favoritos"] = ([self.color] + f)[:10]
        escribir_json(f"{DATOS}/ajustes.json", self.ajustes); self.pintar_favoritos()

    def pintar_fin(self):
        c = self.ajustes["degradado"]
        self.b_fin.setStyleSheet(f"QPushButton {{ border: 2px solid {c}; }}")

    def fijar_fin(self):
        self.ajustes["degradado"] = self.color; escribir_json(f"{DATOS}/ajustes.json", self.ajustes); self.pintar_fin()
        self.estado.setText("Color final guardado. Elige ahora el inicial y pulsa «Aplicar degradado».")

    def elegir_color(self, c):
        self.color = c
        if self.modo in ("Apagado", "Ciclo de colores"): self.modo = "Color fijo" if self.solo() is None else self.modo
        a = self.solo()
        if a is not None:
            actual = next((x for x in a["modos"] if x["name"] == self.modo), None)
            if not actual or not actual["flags"] & (COLOR_LED | COLOR_MODO):   # el efecto actual no usa color
                nombres = [x["name"] for x in a["modos"]]
                self.modo = "Static" if "Static" in nombres else "Direct"
        self.pintar_color(); self.marcar_efecto(); self.aplicar()

    def marcar_efecto(self):
        texto = EFECTOS.get(self.modo, self.modo)
        for k in range(self.efectos.count()):
            b = self.efectos.itemAt(k).widget(); b.setChecked(b.text() == texto)

    def hex_escrito(self):
        t = self.hexa.text().strip().lstrip("#")
        if re.fullmatch(r"[0-9a-fA-F]{6}", t): self.elegir_color("#" + t.lower())
        else: self.estado.setText("Ese color no vale. Ejemplo: #ff8800")

    def elegir_modo(self, o):
        self.modo = o; self.marcar_efecto(); self.pintar_barras(leer=True); self.aplicar()
