"""Captura en vivo: nivel y espectro."""
import numpy as np
from PySide6.QtCore import QObject, QProcess, Signal


# ---------------------------------------------------------------- captura en vivo (nivel + espectro)
BANDAS = 44


class Captador(QObject):
    """Lee lo que suena (monitor de la salida o la entrada) con parec y calcula picos y espectro."""
    datos = Signal(float, float, object)

    def __init__(self):
        super().__init__()
        self.p = None; self.objetivo = None; self.buf = bytearray()
        self.N, self.RATE = 2048, 48000
        bordes = np.geomspace(40, 16000, BANDAS + 1)
        freqs = np.fft.rfftfreq(self.N, 1 / self.RATE)
        self.idx = []
        for i in range(BANDAS):
            a = int(np.searchsorted(freqs, bordes[i])); b = int(np.searchsorted(freqs, bordes[i + 1]))
            self.idx.append((a, max(b, a + 1)))
        centros = np.sqrt(bordes[:-1] * bordes[1:])
        self.inclinacion = 3.0 * np.log2(centros / 500.0)          # +3 dB/octava: los agudos también se ven
        self.win = np.hanning(self.N).astype(np.float32)

    def iniciar(self, dispositivo, canales):
        if self.objetivo == (dispositivo, canales) and self.p and self.p.state() != QProcess.NotRunning:
            return
        self.detener()
        self.objetivo = (dispositivo, canales)
        p = QProcess(self)
        p.readyReadStandardOutput.connect(self.leer)
        p.start("parec", [f"--device={dispositivo}", "--format=s16le", f"--rate={self.RATE}", f"--channels={canales}",
                          "--latency-msec=25", "--client-name=Panel de audio", "--stream-name=medidor"])
        self.p = p

    def detener(self):
        if self.p:
            self.p.readyReadStandardOutput.disconnect()
            self.p.kill(); self.p.waitForFinished(300)
            self.p = None
        self.objetivo = None; self.buf.clear()

    def vigilar(self):
        """Si PipeWire se reinició y parec murió, volver a lanzarlo."""
        if self.objetivo and (not self.p or self.p.state() == QProcess.NotRunning):
            o = self.objetivo; self.objetivo = None
            self.iniciar(*o)

    def leer(self):
        if not self.p: return
        canales = self.objetivo[1] if self.objetivo else 2
        self.buf += bytes(self.p.readAllStandardOutput())
        n = self.N * 2 * canales
        if len(self.buf) < n: return
        a = np.frombuffer(bytes(self.buf[-n:]), dtype=np.int16).reshape(-1, canales).astype(np.float32) / 32768.0
        self.buf.clear()
        izq, der = float(np.abs(a[:, 0]).max()), float(np.abs(a[:, -1]).max())
        mag = np.abs(np.fft.rfft(a.mean(axis=1) * self.win)) / (self.N / 4)
        b = np.array([mag[i0:i1].max() for i0, i1 in self.idx])
        db = 20 * np.log10(np.maximum(b, 1e-7)) + self.inclinacion
        self.datos.emit(izq, der, np.clip((db + 78) / 62, 0, 1))
