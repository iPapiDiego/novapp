"""Página Resumen."""
import os
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QGridLayout, QHBoxLayout, QLabel, QVBoxLayout
from ..comun.widgets import card, lbl
from .bloques import Pagina, TarjetaResumen, Velocidades
from .datos import fb, fv
from .graficos import Anillo, Grafica


class PaginaResumen(Pagina):
    def __init__(self, m):
        super().__init__("Resumen")
        self.m = m
        self.a_cpu, self.a_ram, self.a_gpu = Anillo("acc", "CPU"), Anillo("acc2", "RAM"), Anillo("mor", "GPU")
        self.v_red = Velocidades("Descarga", "acc2", "Subida", "rosa")
        self.v_dk = Velocidades("Lectura", "acc", "Escritura", "yel")
        self.t_cpu = TarjetaResumen("Procesador", self.a_cpu, Grafica([m.cpu], ["acc"]))
        self.t_ram = TarjetaResumen("Memoria", self.a_ram, Grafica([m.ram, m.swap], ["acc2", "yel"]))
        self.t_gpu = TarjetaResumen("Tarjeta gráfica", self.a_gpu, Grafica([m.gpu, m.vram], ["mor", "rosa"]))
        self.t_red = TarjetaResumen("Red", self.v_red, Grafica([m.down, m.up], ["acc2", "rosa"], auto=True, fmt=fv, minimo=100e3))
        self.t_dk = TarjetaResumen("Discos", self.v_dk, Grafica([m.dr, m.dw], ["acc", "yel"], auto=True, fmt=fv, minimo=1e6))
        # sensores
        self.t_sen = card(); sl = QVBoxLayout(self.t_sen); sl.setContentsMargins(20, 16, 20, 14); sl.setSpacing(6)
        t = QLabel("Sensores"); t.setObjectName("h2"); sl.addWidget(t)
        self.filas = {}
        for k, n in (("cpu", "Temperatura CPU"), ("gpu", "Temperatura GPU"), ("nvme", "Temperatura NVMe"),
                     ("fan", "Ventiladores"), ("carga", "Carga media"), ("proc", "Procesos")):
            r = QHBoxLayout(); a = lbl(n); b = QLabel("—"); b.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            r.addWidget(a); r.addStretch(); r.addWidget(b); sl.addLayout(r); self.filas[k] = b
        sl.addStretch()
        g = QGridLayout(); g.setSpacing(16)
        for i, w in enumerate((self.t_cpu, self.t_ram, self.t_gpu, self.t_red, self.t_dk, self.t_sen)):
            g.addWidget(w, i // 2, i % 2)
        g.setRowStretch(0, 1); g.setRowStretch(1, 1); g.setRowStretch(2, 1)
        self.lay.addLayout(g, 1)

    def actualizar(self, m):
        f = m.cpu_freq_txt()
        self.a_cpu.poner(m.cpu_total); self.t_cpu.der.setText(f)
        self.t_cpu.pie.setText(m.cpu_modelo.replace("(R)", "").replace("(TM)", "").replace(" 8-Core Processor", "").strip())
        vm = m.vm; self.a_ram.poner(vm.percent)
        self.t_ram.der.setText(f"{fb(vm.used)} de {fb(vm.total)}")
        self.t_ram.pie.setText(f"Disponible {fb(vm.available)}  ·  Intercambio {fb(m.sw.used)} de {fb(m.sw.total)}")
        g = m.g
        if g:
            self.a_gpu.poner(g["util"]); self.t_gpu.der.setText(f"{g['vram'] / 1024:.1f} de {g['vram_tot'] / 1024:.0f} GB VRAM")
            self.t_gpu.pie.setText(m.gpu_nombre.replace("NVIDIA GeForce ", "") + (f"  ·  {g['pot']:.0f} W" if g["pot"] else ""))
        else:
            self.t_gpu.pie.setText("Sin datos de la GPU")
        self.v_red.poner("↓ " + fv(m.v_down), "↑ " + fv(m.v_up))
        self.t_red.der.setText(f"Recibido {fb(m.net_tot[0])}"); self.t_red.pie.setText(f"Enviado {fb(m.net_tot[1])} desde el arranque")
        self.v_dk.poner(fv(m.v_dr), fv(m.v_dw))
        self.t_dk.pie.setText("  ·  ".join(f"{n} {u}%" for n, u in m.usos_discos()))
        t = m.temps
        tf = lambda x: f"{x:.0f} °C" if x is not None else "—"
        self.filas["cpu"].setText(tf(t.get("cpu"))); self.filas["gpu"].setText(tf(g.get("temp")) if g else "—")
        self.filas["nvme"].setText(tf(t.get("nvme")))
        self.filas["fan"].setText("  ".join(f"{int(v)} rpm" for _, v in m.fans[:3]) or "—")
        la = os.getloadavg(); self.filas["carga"].setText(f"{la[0]:.2f}  {la[1]:.2f}  {la[2]:.2f}")
        self.filas["proc"].setText(str(m._npids))
