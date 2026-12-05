"""widgets.py - shared building blocks: plot canvas, tables, cards, point editor."""

from __future__ import annotations

import numpy as np
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QSizePolicy,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure

import core
import theme


def _style_axes(ax):
    ax.set_facecolor(theme.PLOT_BG)
    for spine in ax.spines.values():
        spine.set_color(theme.BORDER)
    ax.tick_params(colors=theme.MUTED, labelsize=9)
    ax.grid(True, color=theme.GRID, linewidth=0.6, alpha=0.9)
    ax.xaxis.label.set_color(theme.MUTED)
    ax.yaxis.label.set_color(theme.MUTED)
    if ax.get_title():
        ax.title.set_color(theme.TEXT)
    leg = ax.get_legend()
    if leg is not None:
        leg.get_frame().set_facecolor(theme.PANEL)
        leg.get_frame().set_edgecolor(theme.BORDER)
        for text in leg.get_texts():
            text.set_color(theme.TEXT)


class PlotCanvas(QWidget):
    """A matplotlib canvas with the app's dark styling and a single axes."""

    def __init__(self, height: int = 430, parent=None, nrows: int = 1, ncols: int = 1):
        super().__init__(parent)
        self._nrows, self._ncols = nrows, ncols
        self.fig = Figure(figsize=(7.2, 4.4 * nrows / max(ncols, 1)), dpi=110,
                          facecolor=theme.PLOT_BG)
        self.canvas = FigureCanvasQTAgg(self.fig)
        self.canvas.setSizePolicy(QSizePolicy.Policy.Expanding,
                                  QSizePolicy.Policy.Expanding)
        self.canvas.setMinimumHeight(height)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(6, 6, 6, 6)
        lay.addWidget(self.canvas)
        self.axes = self.fig.subplots(self._nrows, self._ncols, squeeze=False).ravel().tolist()
        self.ax = self.axes[0]
        for ax in self.axes:
            _style_axes(ax)

    def reset(self):
        self.fig.clear()
        self.axes = self.fig.subplots(self._nrows, self._ncols, squeeze=False).ravel().tolist()
        self.ax = self.axes[0]
        for ax in self.axes:
            _style_axes(ax)
        return self.ax

    def render_all(self):
        for ax in self.axes:
            _style_axes(ax)
        self.fig.tight_layout(pad=1.1)
        self.canvas.draw_idle()

    def render(self):
        _style_axes(self.ax)
        self.fig.tight_layout(pad=1.1)
        self.canvas.draw_idle()

    def save(self, path: str):
        self.fig.savefig(path, dpi=150, facecolor=self.fig.get_facecolor())


class StatsRow(QWidget):
    """A row of small stat cards: (label key, value)."""

    def __init__(self, tr, parent=None):
        super().__init__(parent)
        self.tr = tr
        self._lay = QHBoxLayout(self)
        self._lay.setContentsMargins(0, 0, 0, 0)
        self._lay.setSpacing(8)
        self._labels: list[tuple[QLabel, str]] = []

    def set_items(self, items):
        while self._lay.count():
            item = self._lay.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self._labels.clear()
        for key, value in items:
            card = QFrame()
            card.setObjectName("Stat")
            v = QVBoxLayout(card)
            v.setContentsMargins(10, 7, 10, 7)
            v.setSpacing(2)
            lab = QLabel()
            self.tr.bind(lab, key)
            lab.setObjectName("StatLabel")
            val = QLabel(str(value))
            val.setObjectName("StatValue")
            v.addWidget(lab)
            v.addWidget(val)
            self._lay.addWidget(card, 1)
            self._labels.append((lab, key))
        self._lay.addStretch(0)

    def retranslate(self):
        for lab, key in self._labels:
            lab.setText(self.tr.t(key))


def make_table(headers: list[str]) -> QTableWidget:
    t = QTableWidget(0, len(headers))
    t.setHorizontalHeaderLabels(headers)
    t.verticalHeader().setVisible(False)
    t.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    t.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    t.setAlternatingRowColors(True)
    t.setShowGrid(True)
    t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
    t.horizontalHeader().setHighlightSections(False)
    t.setWordWrap(False)
    return t


def fill_table(table: QTableWidget, headers: list[str], rows: list[list[str]],
               colors: dict[int, str] | None = None):
    table.clearContents()
    table.setColumnCount(len(headers))
    table.setHorizontalHeaderLabels(headers)
    table.setRowCount(len(rows))
    for r, row in enumerate(rows):
        for c, val in enumerate(row):
            text = str(val)
            if text and any(ch.isdigit() for ch in text):
                # keep numbers LTR inside the RTL table (else "-0.5" shows as "0.5-")
                text = "\u202a" + text + "\u202c"
            item = QTableWidgetItem(text)
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if colors and r in colors:
                item.setForeground(Qt.GlobalColor.white)
            table.setItem(r, c, item)


def fmt(v, digits: int = 8) -> str:
    if v is None:
        return "—"
    if isinstance(v, (int, np.integer)):
        return str(int(v))
    try:
        v = float(v)
    except (TypeError, ValueError):
        return str(v)
    if np.isnan(v):
        return "nan"
    if np.isinf(v):
        return "inf" if v > 0 else "-inf"
    if v == 0:
        return "0"
    if abs(v) < 1e-4 or abs(v) >= 1e6:
        return f"{v:.{digits - 2}e}"
    return f"{v:.{digits}g}"


def fmt_matrix(M) -> str:
    M = np.asarray(M, dtype=float)
    rows = []
    for r in M:
        rows.append("  ".join(f"{v:9.4f}" for v in r))
    return "\n".join(rows)


class PointsTable(QWidget):
    """Editable (x, y) points grid with add/remove buttons."""

    changed = pyqtSignal()

    def __init__(self, tr, rows: int = 4, parent=None):
        super().__init__(parent)
        self.tr = tr
        self.table = QTableWidget(rows, 2)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.setMinimumHeight(min(268, 30 * rows + 38))
        self.tr.bind_header(self.table, 0, "lbl.x")
        self.tr.bind_header(self.table, 1, "lbl.y")

        btn_add = QPushButton()
        btn_del = QPushButton()
        self.tr.bind(btn_add, "btn.add_point")
        self.tr.bind(btn_del, "btn.del_point")
        btn_add.clicked.connect(self.add_row)
        btn_del.clicked.connect(self.remove_row)
        row = QHBoxLayout()
        row.addWidget(btn_add)
        row.addWidget(btn_del)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)
        lay.addWidget(self.table)
        lay.addLayout(row)
        self.setMinimumHeight(self.table.minimumHeight() + 60)

    def add_row(self):
        self.table.insertRow(self.table.rowCount())

    def remove_row(self):
        r = self.table.currentRow()
        if r < 0 and self.table.rowCount():
            r = self.table.rowCount() - 1
        if r >= 0 and self.table.rowCount() > 2:
            self.table.removeRow(r)

    def values(self) -> tuple[list[float], list[float]]:
        xs, ys = [], []
        for r in range(self.table.rowCount()):
            cells = []
            for c in range(2):
                item = self.table.item(r, c)
                cells.append(item.text().strip() if item else "")
            if not cells[0] and not cells[1]:
                continue
            if not cells[0] or not cells[1]:
                raise core.InputError("each point needs both x and y")
            xs.append(core.parse_number(cells[0], "x"))
            ys.append(core.parse_number(cells[1], "y"))
        if len(xs) < 2:
            raise core.InputError("at least two points are needed")
        return xs, ys

    def set_values(self, xs, ys):
        self.table.setRowCount(max(len(xs), 2))
        self.table.setMinimumHeight(min(330, 33 * max(len(xs), 2) + 48))
        self.setMinimumHeight(self.table.minimumHeight() + 60)
        for r, (x, y) in enumerate(zip(xs, ys)):
            self.table.setItem(r, 0, QTableWidgetItem(str(x)))
            self.table.setItem(r, 1, QTableWidgetItem(str(y)))

    def clear(self):
        self.table.clearContents()


def mono_label(text: str = "", size: int = 12, color: str | None = None) -> QLabel:
    lab = QLabel(text)
    f = QFont("DejaVu Sans Mono")
    f.setStyleHint(QFont.StyleHint.Monospace)
    f.setPointSize(size)
    lab.setFont(f)
    lab.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
    if color:
        lab.setStyleSheet(f"color: {color};")
    return lab
