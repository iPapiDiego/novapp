"""Recogida de datos del sistema."""
import os, platform, psutil, pwd, re, socket, time
from PySide6.QtCore import QObject, QProcess
from collections import deque


H = os.path.expanduser("~")


SEG_HIST = 60                                 # segundos de historial en las gráficas


MUESTRAS_S = 4                                # muestras por segundo (una cada 250 ms)


N_HIST = SEG_HIST * MUESTRAS_S


RELOJ = [0.0, 1.0 / MUESTRAS_S]               # [instante de la última muestra, intervalo real medido]


# ---------------------------------------------------------------- formatos
def fb(n):
    for u in ("B", "KB", "MB", "GB", "TB"):
        if abs(n) < 1024 or u == "TB":
            return f"{n:.0f} {u}" if u == "B" else (f"{n:.1f} {u}" if n < 100 else f"{n:.0f} {u}")
        n /= 1024


def fv(n): return fb(n) + "/s"


def pct(v): return f"{v:.0f}%"


def dur(seg):
    d, r = divmod(int(seg), 86400); h, r = divmod(r, 3600); m = r // 60
    return (f"{d} d " if d else "") + f"{h} h {m} min"


# ---------------------------------------------------------------- recogida de datos
class Muestreo(QObject):
    """Lee CPU, memoria, red, discos, sensores y GPU una vez por segundo y guarda el historial."""
    def __init__(self):
        super().__init__()
        mk = lambda: deque(maxlen=N_HIST)
        self.cpu, self.ram, self.swap, self.gpu, self.vram = mk(), mk(), mk(), mk(), mk()
        self.down, self.up, self.dr, self.dw = mk(), mk(), mk(), mk()
        self.cores = [0.0] * psutil.cpu_count()
        self.cpu_total = 0.0
        self.vm = psutil.virtual_memory(); self.sw = psutil.swap_memory()
        self.temps, self.fans = {}, []
        self.g = {}                                   # última lectura de la GPU
        self.v_down = self.v_up = self.v_dr = self.v_dw = 0.0
        self.net_tot = (0, 0)
        psutil.cpu_percent(percpu=True)
        self.t = time.monotonic(); self.n_t = 0
        self.net0 = self._net(); self.dk0 = self._disk()
        self._freq, self._discos_c, self._nic, self._npids = "", [], None, 0
        self._gu = 0.0
        self.proc = QProcess(self); self.proc.readyReadStandardOutput.connect(self._gpu_listo)
        self._gpu_iniciar()
        self.cpu_modelo = self._modelo()
        self.gpu_nombre = ""

    @staticmethod
    def _modelo():
        try:
            for l in open("/proc/cpuinfo"):
                if l.startswith("model name"): return l.split(":", 1)[1].strip()
        except OSError:
            pass
        return platform.processor() or "CPU"

    @staticmethod
    def _net():
        t = psutil.net_io_counters(pernic=True); r = s = 0
        for k, v in t.items():
            if k == "lo" or k.startswith(("veth", "docker", "br-", "virbr")): continue
            r += v.bytes_recv; s += v.bytes_sent
        return r, s

    @staticmethod
    def _disk():
        r = w = 0
        for k, v in (psutil.disk_io_counters(perdisk=True) or {}).items():
            if re.fullmatch(r"nvme\d+n\d+|sd[a-z]+", k):                 # discos físicos, sin particiones
                r += v.read_bytes; w += v.write_bytes
        return r, w

    def paso(self):
        ahora = time.monotonic(); dt = max(ahora - self.t, 0.05); self.t = ahora
        if RELOJ[0]: RELOJ[1] = min(0.6, max(0.15, RELOJ[1] + ((ahora - RELOJ[0]) - RELOJ[1]) * 0.2))
        RELOJ[0] = ahora
        self.cores = psutil.cpu_percent(percpu=True)
        self.cpu_total = sum(self.cores) / max(len(self.cores), 1)
        self.vm = psutil.virtual_memory(); self.sw = psutil.swap_memory()
        n = self._net(); self.v_down = max(0, (n[0] - self.net0[0]) / dt); self.v_up = max(0, (n[1] - self.net0[1]) / dt)
        self.net0 = n; self.net_tot = n
        d = self._disk(); self.v_dr = max(0, (d[0] - self.dk0[0]) / dt); self.v_dw = max(0, (d[1] - self.dk0[1]) / dt)
        self.dk0 = d
        self.cpu.append(self.cpu_total); self.ram.append(self.vm.percent); self.swap.append(self.sw.percent)
        self.down.append(self.v_down); self.up.append(self.v_up); self.dr.append(self.v_dr); self.dw.append(self.v_dw)
        self.n_t += 1
        if self.n_t % MUESTRAS_S == 1: self._lento()                 # lo que cambia poco: 1 vez por segundo
        if self.proc.state() == QProcess.NotRunning and self.n_t % (MUESTRAS_S * 5) == 0: self._gpu_iniciar()
        g = self.g
        self._gu += (g.get("util", 0) - self._gu) * 0.4                 # suaviza las mesetas de la GPU
        self.gpu.append(self._gu); self.vram.append(g.get("vram_pct", 0))

    def _lento(self):
        self._sensores()
        self._freq = self._leer_freq(); self._discos_c = self._leer_discos(); self._nic = self._leer_nic()
        self._npids = len(psutil.pids())

    def _gpu_iniciar(self):
        # nvidia-smi se queda abierto y escribe una línea cada 500 ms (más rápido que lanzarlo cada vez)
        self.proc.start("nvidia-smi", ["--query-gpu=name,utilization.gpu,memory.used,memory.total,temperature.gpu,"
                                       "power.draw,power.limit,clocks.gr,clocks.mem,fan.speed,pstate",
                                       "--format=csv,noheader,nounits", "-lms", "500"])

    def _sensores(self):
        try:
            t = psutil.sensors_temperatures()
        except Exception:
            t = {}
        def buscar(chip, etiquetas):
            for x in t.get(chip, []):
                if x.label in etiquetas: return x.current
            l = t.get(chip, [])
            return l[0].current if l else None
        nv = [x.current for x in t.get("nvme", []) if x.label == "Composite"]
        self.temps = dict(cpu=buscar("k10temp", ("Tctl", "Tdie")) or buscar("coretemp", ("Package id 0",)), nvme=max(nv) if nv else None,
                          placa=buscar("nct6798", ("SYSTIN", "AUXTIN0")) if "nct6798" in t else None)
        try:
            self.fans = [(f"Ventilador {x.label.replace('fan', '')}", x.current)
                         for lst in psutil.sensors_fans().values() for x in lst if x.current > 0]
        except Exception:
            self.fans = []

    def _gpu_listo(self, *_):
        s = bytes(self.proc.readAllStandardOutput()).decode(errors="ignore").strip().splitlines()
        if not s: return
        c = [x.strip() for x in s[-1].split(",")]               # la lectura más reciente
        if len(c) < 11: return
        num = lambda x: float(x) if x.replace(".", "", 1).isdigit() else None
        used, tot = num(c[2]), num(c[3])
        self.gpu_nombre = c[0]
        self.g = dict(util=num(c[1]) or 0, vram=used or 0, vram_tot=tot or 1, vram_pct=(used or 0) / (tot or 1) * 100,
                      temp=num(c[4]), pot=num(c[5]), pot_lim=num(c[6]), r_gpu=num(c[7]), r_mem=num(c[8]),
                      fan=num(c[9]), pstate=c[10])


class Procesos:
    """Lista de procesos con CPU % (de toda la máquina) y memoria; agrupable por aplicación."""
    def __init__(self):
        self.p = {}; self.n = psutil.cpu_count(); self.usr = {}

    def usuario(self, uid):
        if uid not in self.usr:
            try: self.usr[uid] = pwd.getpwuid(uid).pw_name
            except KeyError: self.usr[uid] = str(uid)
        return self.usr[uid]

    def leer(self, agrupar=True):
        vivos = set(psutil.pids()); out = {}
        for pid in list(self.p):
            if pid not in vivos: del self.p[pid]
        for pid in vivos:
            try:
                pr = self.p.get(pid) or self.p.setdefault(pid, psutil.Process(pid))
                with pr.oneshot():
                    rss = pr.memory_info().rss
                    if rss == 0: continue
                    nombre = pr.name(); cpu = pr.cpu_percent(None) / self.n; uid = pr.uids().real
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
            k = nombre if agrupar else pid
            e = out.get(k)
            if e is None:
                out[k] = dict(nombre=nombre, cpu=cpu, rss=rss, pids=[pid], usuario=self.usuario(uid))
            else:
                e["cpu"] += cpu; e["rss"] += rss; e["pids"].append(pid)
        return list(out.values())


# ---------------------------------------------------------------- ayudas de datos (añadidas a Muestreo)
def _leer_freq(self):
    try:
        f = psutil.cpu_freq()
        return f"{f.current / 1000:.2f} GHz" if f and f.current else ""
    except Exception:
        return ""


def _leer_discos(self):
    vistos, out = set(), []
    for p in psutil.disk_partitions(all=False):
        if p.device in vistos or p.fstype in ("squashfs", "tmpfs"): continue
        if not (p.mountpoint == "/" or p.mountpoint.startswith("/mnt/")): continue
        try: u = psutil.disk_usage(p.mountpoint)
        except OSError: continue
        vistos.add(p.device)
        nombre = "Sistema" if p.mountpoint == "/" else os.path.basename(p.mountpoint)
        out.append((p.mountpoint, nombre, os.path.basename(p.device), u))
    return out


def _usos_discos(self): return [(n, f"{u.percent:.0f}") for _, n, _, u in self._discos_c]


def _discos(self): return self._discos_c


def _cpu_freq_txt(self): return self._freq


def _leer_nic(self):
    st = psutil.net_if_stats(); ad = psutil.net_if_addrs()
    mejor = None
    for k, s in st.items():
        if k == "lo" or not s.isup: continue
        ip = next((a.address for a in ad.get(k, []) if a.family == socket.AF_INET), "")
        if ip and (mejor is None or k.startswith(("en", "eth"))): mejor = (k, ip, s.speed)
    return mejor


Muestreo._leer_freq = _leer_freq
Muestreo._leer_discos = _leer_discos
Muestreo._leer_nic = _leer_nic
Muestreo.cpu_freq_txt = _cpu_freq_txt
Muestreo.discos = _discos
Muestreo.usos_discos = _usos_discos
Muestreo.interfaz_activa = lambda self: self._nic
Muestreo.lista_procesos = []
Muestreo.leer_procesos = lambda self, agrupar=True: self._pr.leer(agrupar)
