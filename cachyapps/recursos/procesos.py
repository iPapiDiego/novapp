"""Página Procesos."""
import os, signal, time
from PySide6.QtCore import QTimer, Qt
from PySide6.QtWidgets import (QAbstractItemView, QCheckBox, QHBoxLayout, QHeaderView, QLineEdit, QMessageBox,
    QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout)
from ..comun.widgets import card, lbl
from .bloques import Pagina
from .datos import fb


# ---------------------------------------------------------------- Procesos
class Item(QTableWidgetItem):
    def __init__(self, texto, clave):
        super().__init__(texto); self.clave = clave

    def __lt__(self, o): return self.clave < o.clave


class PaginaProcesos(Pagina):
    def __init__(self, m):
        super().__init__("Procesos")
        self.m = m
        barra = QHBoxLayout(); barra.setSpacing(10)
        self.busca = QLineEdit(); self.busca.setPlaceholderText("Buscar por nombre…"); self.busca.textChanged.connect(lambda _: self.actualizar(self.m, forzar=True))
        self.agrupar = QCheckBox("Agrupar por aplicación"); self.agrupar.setChecked(True)
        self.agrupar.toggled.connect(lambda _: self.actualizar(self.m, forzar=True))
        self.b_fin = QPushButton("Finalizar"); self.b_forzar = QPushButton("Forzar cierre"); self.b_forzar.setObjectName("peligro")
        self.b_fin.clicked.connect(lambda: self.matar(signal.SIGTERM)); self.b_forzar.clicked.connect(lambda: self.matar(signal.SIGKILL))
        barra.addWidget(self.busca, 1); barra.addWidget(self.agrupar); barra.addWidget(self.b_fin); barra.addWidget(self.b_forzar)
        self.lay.addLayout(barra)
        self.t = QTableWidget(0, 5); self.t.setHorizontalHeaderLabels(["Nombre", "CPU", "Memoria", "Procesos / PID", "Usuario"])
        self.t.setSelectionBehavior(QAbstractItemView.SelectRows); self.t.setSelectionMode(QAbstractItemView.SingleSelection)
        self.t.setEditTriggers(QAbstractItemView.NoEditTriggers); self.t.verticalHeader().setVisible(False)
        self.t.setShowGrid(False); self.t.setSortingEnabled(True); self.t.setMinimumHeight(420)
        h = self.t.horizontalHeader(); h.setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter); h.setSectionResizeMode(0, QHeaderView.Stretch)
        for i in (1, 2, 3, 4): h.setSectionResizeMode(i, QHeaderView.ResizeToContents)
        self.t.sortByColumn(1, Qt.DescendingOrder)
        c = card(); cl = QVBoxLayout(c); cl.setContentsMargins(12, 8, 12, 8); cl.addWidget(self.t)
        self.lay.addWidget(c, 1)
        self.nota = lbl("Memoria = RSS (la que cada proceso tiene en RAM; las partes compartidas se cuentan en cada uno). "
                        "«Finalizar» pide al programa que se cierre; «Forzar cierre» lo mata al instante.", wrap=True)
        self.lay.addWidget(self.nota)
        self.sel_pids = []; self.ultima = 0
        self.t.itemSelectionChanged.connect(self.selec)

    def selec(self):
        r = self.t.currentRow()
        it = self.t.item(r, 0) if r >= 0 else None
        self.sel_pids = list(it.pids) if it is not None and hasattr(it, "pids") else []
        self.b_fin.setEnabled(bool(self.sel_pids)); self.b_forzar.setEnabled(bool(self.sel_pids))

    def actualizar(self, m, forzar=False):
        if time.monotonic() - self.ultima < 1.8 and not forzar: return
        self.ultima = time.monotonic()
        datos = m.leer_procesos(self.agrupar.isChecked())
        filtro = self.busca.text().strip().lower()
        if filtro: datos = [d for d in datos if filtro in d["nombre"].lower()]
        marca = self.sel_pids[0] if self.sel_pids else None
        orden = (self.t.horizontalHeader().sortIndicatorSection(), self.t.horizontalHeader().sortIndicatorOrder())
        barra = self.t.verticalScrollBar().value()
        self.t.setSortingEnabled(False); self.t.setUpdatesEnabled(False)
        self.t.setRowCount(len(datos)); fila_sel = -1
        for i, d in enumerate(datos):
            n = len(d["pids"])
            it0 = Item(d["nombre"], d["nombre"].lower()); it0.pids = d["pids"]
            self.t.setItem(i, 0, it0)
            self.t.setItem(i, 1, Item(f"{d['cpu']:.1f} %", d["cpu"]))
            self.t.setItem(i, 2, Item(fb(d["rss"]), d["rss"]))
            self.t.setItem(i, 3, Item(f"×{n}" if n > 1 else str(d["pids"][0]), n if n > 1 else d["pids"][0]))
            self.t.setItem(i, 4, Item(d["usuario"], d["usuario"]))
            for c in (1, 2, 3): self.t.item(i, c).setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.t.setSortingEnabled(True); self.t.sortByColumn(*orden)
        if marca is not None:
            for r in range(self.t.rowCount()):
                if marca in self.t.item(r, 0).pids: self.t.selectRow(r); break
        self.t.verticalScrollBar().setValue(barra); self.t.setUpdatesEnabled(True)
        self.selec()

    def matar(self, sig):
        pids = list(self.sel_pids)
        if not pids: return
        nombre = self.t.item(self.t.currentRow(), 0).text()
        accion = "Finalizar" if sig == signal.SIGTERM else "Forzar el cierre de"
        r = QMessageBox.question(self, "Recursos", f"{accion} «{nombre}»" + (f" ({len(pids)} procesos)" if len(pids) > 1 else "") + "?")
        if r != QMessageBox.Yes: return
        fallos = 0
        for pid in pids:
            try: os.kill(pid, sig)
            except ProcessLookupError: pass
            except PermissionError: fallos += 1
        if fallos: QMessageBox.warning(self, "Recursos", f"No tengo permiso para cerrar {fallos} proceso(s) (son de otro usuario).")
        QTimer.singleShot(600, lambda: self.actualizar(self.m, forzar=True))
