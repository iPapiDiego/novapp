"""Vista previa del HUD."""
from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QWidget
from ..comun.tema import C


class Vista(QWidget):
    """Imitación aproximada del HUD sobre una pantalla, con datos de ejemplo."""
    def __init__(self):
        super().__init__(); self.e = None; self.setMinimumSize(360, 430)

    def poner(self, e):
        self.e = e; self.update()

    def filas(self):
        on = self.e["on"]
        def junta(pares): return [t for k, t in pares if k in on]
        filas = []
        g = junta([("gpu_stats", "64%"), ("gpu_temp", "61°C"), ("gpu_core_clock", "2715MHz"),
                   ("gpu_mem_clock", "10501MHz"), ("gpu_power", "186W"), ("gpu_fan", "45%")])
        c = junta([("cpu_stats", "31%"), ("cpu_temp", "58°C"), ("cpu_mhz", "4450MHz"), ("cpu_power", "62W")])
        if g: filas.append(("GPU", C["grn"], g))
        if "vram" in on: filas.append(("VRAM", C["mor"], ["6.2GiB"]))
        if c: filas.append(("CPU", C["acc2"], c))
        if "ram" in on: filas.append(("RAM", C["rosa"], ["12.4GiB"]))
        if "swap" in on: filas.append(("SWAP", C["rosa"], ["0.1GiB"]))
        f = junta([("fps", "144"), ("frametime", "6.9ms"), ("fps_1low", "1% 112")])
        if f: filas.append(("FPS", C["red"], f))
        for k, n, t in (("gpu_name", "GPU", "Tu GPU"), ("throttling_status", "Aviso", "sin límite"),
                        ("show_fps_limit", "Límite", "0"), ("resolution", "Res", "2560x1440"),
                        ("refresh_rate", "Hz", "240"), ("time", "Hora", "21:30"),
                        ("gamemode", "GameMode", "ON"), ("wine", "Proton", "10.0"),
                        ("vulkan_driver", "Driver", "NVIDIA")):
            if k in on: filas.append((n, C["yel"], [t]))
        return filas

    def paintEvent(self, _):
        if not self.e: return
        e = self.e
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        W, Hh = self.width(), self.height()
        p.setPen(Qt.NoPen); p.setBrush(QColor("#263140")); p.drawRoundedRect(QRectF(0, 0, W, Hh), 14, 14)
        filas = self.filas()
        if not filas and "frame_timing" not in e["on"]: return
        tam = max(8.0, e["font_size"] * 0.42)
        for _intento in range(14):                       # se encoge hasta caber en la vista previa
            f = QFont(); f.setPixelSize(int(tam)); f.setBold(True); p.setFont(f); m = p.fontMetrics()
            sep = tam * (0.45 if e["compact"] else 0.9); alto = tam * 1.35; pad = tam * 0.6
            graf = "frame_timing" in e["on"]
            if e["horizontal"]:
                anchos = [m.horizontalAdvance(n) + sum(m.horizontalAdvance(v) + sep for v in vs) for n, _, vs in filas]
                w = sum(anchos) + sep * 2 * max(len(filas) - 1, 0) + (tam * 7 if graf else 0) + pad * 2
                h = alto + pad * 2
            else:
                col = max([m.horizontalAdvance(n) for n, _, _ in filas] or [0]) + sep
                w = col + max([sum(m.horizontalAdvance(v) + sep for v in vs) for _, _, vs in filas] or [tam * 9]) + pad * 2
                h = alto * len(filas) + (alto * 2 if graf else 0) + pad * 2
            if w <= W - 16 and h <= Hh - 16: break
            tam *= 0.9
        pos = e["position"]
        x = 8 if pos.endswith("left") else W - w - 8 if pos.endswith("right") else (W - w) / 2
        y = 8 if pos.startswith("top") else Hh - h - 8 if pos.startswith("bottom") else (Hh - h) / 2
        p.setPen(Qt.NoPen); p.setBrush(QColor(0, 0, 0, int(e["alpha"] * 2.55)))
        r = 8 if e["redondeo"] else 0
        p.drawRoundedRect(QRectF(x, y, w, h), r, r)

        def texto(tx, ty, t, color):
            if e["borde"]:
                p.setPen(QColor("black"))
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)): p.drawText(int(tx + dx), int(ty + dy), t)
            p.setPen(QColor(color)); p.drawText(int(tx), int(ty), t)
            return m.horizontalAdvance(t)

        def onda(gx, gy, gw, gh):
            path = QPainterPath(); path.moveTo(gx, gy + gh * 0.6)
            for i in range(1, 41):
                pico = 0.15 if i == 27 else 0.6 + (0.05 if i % 3 == 0 else -0.03 if i % 5 == 0 else 0)
                path.lineTo(gx + gw * i / 40, gy + gh * pico)
            p.setPen(QPen(QColor(C["grn"]), 1.5)); p.setBrush(Qt.NoBrush); p.drawPath(path)

        cx, cy = x + pad, y + pad + tam
        if e["horizontal"]:
            for n, color, vs in filas:
                cx += texto(cx, cy, n, color) + sep
                for v in vs: cx += texto(cx, cy, v, C["text"]) + sep
                cx += sep
            if graf: onda(cx, y + pad, max(x + w - pad - cx, 10), alto)
        else:
            for n, color, vs in filas:
                texto(cx, cy, n, color); vx = cx + col
                for v in vs: vx += texto(vx, cy, v, C["text"]) + sep
                cy += alto
            if graf: onda(cx, cy - tam, w - pad * 2, alto * 1.7)
