"""Páginas Procesador, Memoria y Gráfica."""
import psutil, time
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout
from ..comun.widgets import card, lbl
from .bloques import Dato, Pagina, TopProcesos, fila_datos
from .datos import dur, fb
from .graficos import Anillo, Grafica, Nucleos


# ---------------------------------------------------------------- CPU
class PaginaCPU(Pagina):
    def __init__(self, m):
        super().__init__("Procesador")
        c = card(); cl = QVBoxLayout(c); cl.setContentsMargins(22, 18, 22, 16); cl.setSpacing(10)
        cab = QHBoxLayout(); self.grande = QLabel("—"); self.grande.setObjectName("grande")
        self.modelo = lbl(""); self.modelo.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        cab.addWidget(self.grande); cab.addStretch(); cab.addWidget(self.modelo); cl.addLayout(cab)
        self.graf = Grafica([m.cpu], ["acc"], alto=130); cl.addWidget(self.graf, 1)
        self.lay.addWidget(c, 2)
        c2 = card(); c2l = QVBoxLayout(c2); c2l.setContentsMargins(22, 16, 22, 14); c2l.setSpacing(8)
        c2l.addWidget(lbl("USO POR NÚCLEO / HILO"))
        self.nuc = Nucleos(len(m.cores)); c2l.addWidget(self.nuc)
        self.lay.addWidget(c2, 2)
        self.d_f, self.d_t, self.d_n, self.d_l = Dato("Frecuencia"), Dato("Temperatura"), Dato("Núcleos / hilos"), Dato("Encendido")
        fila_datos(self.d_f, self.d_t, self.d_n, self.d_l, lay=self.lay)
        self.top = TopProcesos("Procesos que más CPU usan"); self.lay.addWidget(self.top)

    def actualizar(self, m):
        self.grande.setText(f"{m.cpu_total:.0f} %")
        self.modelo.setText(m.cpu_modelo.replace("(R)", "").replace("(TM)", ""))
        self.nuc.poner(m.cores)
        self.d_f.poner(m.cpu_freq_txt() or "—")
        t = m.temps.get("cpu"); self.d_t.poner(f"{t:.0f} °C" if t is not None else "—")
        self.d_n.poner(f"{psutil.cpu_count(logical=False)} / {psutil.cpu_count()}")
        self.d_l.poner(dur(time.time() - psutil.boot_time()))
        top = sorted(m.lista_procesos, key=lambda x: -x["cpu"])[:5]
        self.top.poner([(x["nombre"] + (f"  ×{len(x['pids'])}" if len(x["pids"]) > 1 else ""), min(100, x["cpu"] * 4),
                         f"{x['cpu']:.1f} %") for x in top])


# ---------------------------------------------------------------- Memoria
class PaginaMemoria(Pagina):
    def __init__(self, m):
        super().__init__("Memoria")
        c = card(); cl = QHBoxLayout(c); cl.setContentsMargins(22, 18, 22, 16); cl.setSpacing(20)
        iz = QVBoxLayout(); self.anillo = Anillo("acc2", "en uso", 150)
        self.anillo_sw = Anillo("yel", "intercambio", 110)
        iz.addWidget(self.anillo, 0, Qt.AlignHCenter); iz.addWidget(self.anillo_sw, 0, Qt.AlignHCenter); iz.addStretch()
        cl.addLayout(iz)
        der = QVBoxLayout(); self.grande = QLabel("—"); self.grande.setObjectName("grande")
        der.addWidget(self.grande); self.graf = Grafica([m.ram, m.swap], ["acc2", "yel"], alto=190); der.addWidget(self.graf, 1)
        der.addWidget(lbl("Azul: memoria RAM   ·   Amarillo: intercambio (swap / zram)"))
        cl.addLayout(der, 1); self.lay.addWidget(c, 2)
        self.d = [Dato(t) for t in ("Usada", "En caché", "Libre", "Disponible")]
        fila_datos(*self.d, lay=self.lay)
        self.top = TopProcesos("Aplicaciones que más memoria usan", base="acc2"); self.lay.addWidget(self.top)

    def actualizar(self, m):
        vm = m.vm
        self.anillo.poner(vm.percent); self.anillo_sw.poner(m.sw.percent)
        self.grande.setText(f"{fb(vm.used)} de {fb(vm.total)}")
        cache = getattr(vm, "cached", 0) + getattr(vm, "buffers", 0)
        for d, v in zip(self.d, (vm.used, cache, vm.free, vm.available)): d.poner(fb(v))
        top = sorted(m.lista_procesos, key=lambda x: -x["rss"])[:5]
        self.top.poner([(x["nombre"] + (f"  ×{len(x['pids'])}" if len(x["pids"]) > 1 else ""), x["rss"] / vm.total * 100 * 3,
                         fb(x["rss"])) for x in top])


# ---------------------------------------------------------------- GPU
class PaginaGPU(Pagina):
    def __init__(self, m):
        super().__init__("Tarjeta gráfica")
        c = card(); cl = QHBoxLayout(c); cl.setContentsMargins(22, 18, 22, 16); cl.setSpacing(20)
        iz = QVBoxLayout(); self.a_u = Anillo("mor", "uso", 150); self.a_v = Anillo("rosa", "VRAM", 110)
        iz.addWidget(self.a_u, 0, Qt.AlignHCenter); iz.addWidget(self.a_v, 0, Qt.AlignHCenter); iz.addStretch(); cl.addLayout(iz)
        der = QVBoxLayout(); self.nombre = QLabel("—"); self.nombre.setObjectName("grande")
        der.addWidget(self.nombre); self.graf = Grafica([m.gpu, m.vram], ["mor", "rosa"], alto=190); der.addWidget(self.graf, 1)
        der.addWidget(lbl("Morado: uso de la GPU   ·   Rosa: memoria de vídeo (VRAM)"))
        cl.addLayout(der, 1); self.lay.addWidget(c, 2)
        self.d = {k: Dato(t) for k, t in (("temp", "Temperatura"), ("pot", "Consumo"), ("r_gpu", "Reloj del núcleo"),
                                          ("r_mem", "Reloj de memoria"), ("fan", "Ventilador"), ("ps", "Estado de energía"))}
        ks = list(self.d.values())
        fila_datos(*ks[:3], lay=self.lay); fila_datos(*ks[3:], lay=self.lay)
        self.lay.addStretch()

    def actualizar(self, m):
        g = m.g
        if not g:
            self.nombre.setText("Sin datos (nvidia-smi)"); return
        self.nombre.setText(m.gpu_nombre.replace("NVIDIA GeForce ", ""))
        self.a_u.poner(g["util"]); self.a_v.poner(g["vram_pct"], f"{g['vram'] / 1024:.1f} GB")
        f = lambda x, u: f"{x:.0f} {u}" if x is not None else "—"
        self.d["temp"].poner(f(g["temp"], "°C"))
        self.d["pot"].poner(f"{g['pot']:.0f} / {g['pot_lim']:.0f} W" if g["pot"] is not None and g["pot_lim"] else "—")
        self.d["r_gpu"].poner(f(g["r_gpu"], "MHz")); self.d["r_mem"].poner(f(g["r_mem"], "MHz"))
        self.d["fan"].poner(f(g["fan"], "%")); self.d["ps"].poner(g["pstate"])
