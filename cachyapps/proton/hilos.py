"""Trabajo lento fuera de la interfaz."""
from PySide6.QtCore import QThread, Signal


class Hilo(QThread):
    avance = Signal(str, object)       # (qué está pasando, parte de 0 a 1 o None)
    listo = Signal(object)             # resultado, o la excepción

    def __init__(self, padre, trabajo):
        super().__init__(padre); self.trabajo = trabajo; self._ultimo = None

    def avisar(self, texto, parte):
        paso = (texto, None if parte is None else int(parte * 100))
        if paso != self._ultimo:                       # solo cuando cambia, para no saturar la ventana
            self._ultimo = paso; self.avance.emit(texto, parte)

    def run(self):
        try: r = self.trabajo(self)
        except Exception as x:         # se muestra en la ventana
            r = x
        self.listo.emit(r)
