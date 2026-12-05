"""
base.py - the shell every module shares.

A module gets: a header with its number and name, an input panel on the left,
tabs on the right (Plot / Iterations / Comparison and optionally more), and one
action bar with SOLVE, ▶ ANIMATE and ⬇ EXPORT CSV.

Subclasses implement build_inputs(), compute(), draw(), frame_count() and
refresh_tables(); the base class handles validation, animation and export.
"""

from __future__ import annotations

import csv
import datetime as _dt
from pathlib import Path

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import (
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QSizePolicy,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

import config
import core
import theme
from widgets import PlotCanvas, PointsTable


class BaseModule(QWidget):
    number = 1
    title_key = "m1_title"
    sub_key = "m1_sub"
    cmp_key = "tab.cmp"

    def __init__(self, app, parent=None):
        super().__init__(parent)
        self.app = app
        self.tr = app.tr
        self.solved = False
        self.animating = False
        self.step = 0
        self.frames = 0
        self.result = None
        self._extra_tables: list = []

        self.timer = QTimer(self)
        self.timer.setInterval(300)
        self.timer.timeout.connect(self._tick)

        self._build()

    # ------------------------------------------------------------------ ui
    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 16, 20, 14)
        root.setSpacing(12)

        # header
        header = QHBoxLayout()
        header.setSpacing(12)
        badge = QLabel()
        badge.setObjectName("Badge")
        self.badge = badge
        badge.setText(self.tr.t("module.badge", n=f"{self.number:02d}"))
        header.addWidget(badge)

        titles = QVBoxLayout()
        titles.setSpacing(1)
        self.lbl_title = QLabel()
        self.lbl_title.setObjectName("PageTitle")
        self.tr.bind(self.lbl_title, self.title_key)
        self.lbl_sub = QLabel()
        self.lbl_sub.setObjectName("PageSub")
        self.tr.bind(self.lbl_sub, self.sub_key)
        titles.addWidget(self.lbl_title)
        titles.addWidget(self.lbl_sub)
        header.addLayout(titles)
        header.addStretch(1)

        self.btn_back = QPushButton()
        self.btn_back.setObjectName("Nav")
        self.tr.bind(self.btn_back, "btn.back")
        self.btn_back.clicked.connect(lambda: self.app.show_home())
        header.addWidget(self.btn_back)
        root.addLayout(header)

        # body: inputs | tabs
        body = QHBoxLayout()
        body.setSpacing(14)

        panel = QFrame()
        panel.setObjectName("Card")
        panel.setFixedWidth(330)
        pv = QVBoxLayout(panel)
        pv.setContentsMargins(14, 14, 14, 14)
        pv.setSpacing(8)
        self.inputs_layout = QVBoxLayout()
        self.inputs_layout.setSpacing(6)
        pv.addLayout(self.inputs_layout)
        pv.addStretch(1)
        hint = QLabel()
        hint.setObjectName("Hint")
        hint.setWordWrap(True)
        self.tr.bind(hint, "input.hint")
        pv.addWidget(hint)

        self.btn_solve = QPushButton()
        self.btn_solve.setObjectName("Primary")
        self.tr.bind(self.btn_solve, "btn.solve")
        self.btn_solve.clicked.connect(self.on_solve)

        self.btn_animate = QPushButton()
        self.btn_animate.setObjectName("Animate")
        self.tr.bind(self.btn_animate, "btn.animate")
        self.btn_animate.clicked.connect(self.on_animate)
        self.btn_animate.setEnabled(False)

        self.btn_export = QPushButton()
        self.btn_export.setObjectName("Export")
        self.tr.bind(self.btn_export, "btn.export")
        self.btn_export.clicked.connect(self.on_export)
        self.btn_export.setEnabled(False)

        self.btn_reset = QPushButton()
        self.tr.bind(self.btn_reset, "btn.reset")
        self.btn_reset.clicked.connect(self.on_reset)

        pv.addWidget(self.btn_solve)
        pv.addWidget(self.btn_animate)
        pv.addWidget(self.btn_export)
        pv.addWidget(self.btn_reset)
        body.addWidget(panel)

        self.tabs = QTabWidget()
        self.tabs.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        self.plot = PlotCanvas(height=430, nrows=self.plot_rows(), ncols=self.plot_cols())
        plot_page = QWidget()
        pl = QVBoxLayout(plot_page)
        pl.setContentsMargins(8, 8, 8, 8)
        pl.addWidget(self.plot)
        self.tabs.addTab(plot_page, "")
        self.tr.bind_tab(self.tabs, 0, "tab.plot")

        self.iter_page = QWidget()
        self.iter_layout = QVBoxLayout(self.iter_page)
        self.iter_layout.setContentsMargins(10, 10, 10, 10)
        self.iter_layout.setSpacing(8)
        self.tabs.addTab(self.iter_page, "")
        self.tr.bind_tab(self.tabs, 1, "tab.iter")

        self.cmp_page = QWidget()
        self.cmp_layout = QVBoxLayout(self.cmp_page)
        self.cmp_layout.setContentsMargins(10, 10, 10, 10)
        self.cmp_layout.setSpacing(8)
        self.tabs.addTab(self.cmp_page, "")
        self.tr.bind_tab(self.tabs, 2, self.cmp_key)

        body.addWidget(self.tabs, 1)
        root.addLayout(body, 1)

        self.status = QLabel()
        self.status.setObjectName("Status")
        self.status.setWordWrap(True)
        root.addWidget(self.status)
        self.set_status(self.tr.t("status.ready"))

        self.build_inputs()
        self.build_pages()

    # -------------------------------------------------------------- helpers
    def plot_rows(self) -> int:
        return 1

    def plot_cols(self) -> int:
        return 1

    def add_field(self, key: str, placeholder: str = "", text: str = "") -> QLineEdit:
        lab = QLabel()
        self.tr.bind(lab, key)
        edit = QLineEdit(text)
        edit.setPlaceholderText(placeholder)
        self.inputs_layout.addWidget(lab)
        self.inputs_layout.addWidget(edit)
        return edit

    def add_pair(self, key_a, ph_a, key_b, ph_b) -> tuple[QLineEdit, QLineEdit]:
        row = QHBoxLayout()
        row.setSpacing(8)
        col_a = QVBoxLayout()
        col_a.setSpacing(3)
        lab_a = QLabel()
        self.tr.bind(lab_a, key_a)
        a = QLineEdit()
        a.setPlaceholderText(ph_a)
        col_a.addWidget(lab_a)
        col_a.addWidget(a)
        col_b = QVBoxLayout()
        col_b.setSpacing(3)
        lab_b = QLabel()
        self.tr.bind(lab_b, key_b)
        b = QLineEdit()
        b.setPlaceholderText(ph_b)
        col_b.addWidget(lab_b)
        col_b.addWidget(b)
        row.addLayout(col_a, 1)
        row.addLayout(col_b, 1)
        self.inputs_layout.addLayout(row)
        return a, b

    def add_text_field(self, key: str, placeholder: str = "", height: int = 84) -> QPlainTextEdit:
        lab = QLabel()
        self.tr.bind(lab, key)
        edit = QPlainTextEdit()
        edit.setPlaceholderText(placeholder)
        edit.setFixedHeight(height)
        self.inputs_layout.addWidget(lab)
        self.inputs_layout.addWidget(edit)
        return edit

    def add_points_editor(self, key: str = "lbl.points", rows: int = 4) -> PointsTable:
        lab = QLabel()
        self.tr.bind(lab, key)
        self.inputs_layout.addWidget(lab)
        table = PointsTable(self.tr, rows=rows)
        self.inputs_layout.addWidget(table)
        return table

    def add_table(self, layout, headers: list[str], height: int = 200):
        from widgets import make_table

        table = make_table(headers)
        table.setMinimumHeight(height)
        layout.addWidget(table)
        self._extra_tables.append(table)
        return table

    def add_section_label(self, layout, key: str, size: int = 12) -> QLabel:
        lab = QLabel()
        f = lab.font()
        f.setBold(True)
        f.setPointSize(size)
        lab.setFont(f)
        self.tr.bind(lab, key)
        layout.addWidget(lab)
        return lab

    def p(self, text):
        """Plot text stays in English in both languages.

        matplotlib has no Arabic shaping or bidi, so Arabic inside a figure
        renders as disconnected, reversed letters.  The figures therefore use
        English words and standard math notation, which read fine next to the
        Arabic interface.
        """
        return text

    def s(self, text):
        """Localise one label, or a list of table headers."""
        if isinstance(text, (list, tuple)):
            return [self.tr.label(x) for x in text]
        return self.tr.label(text)

    def set_status(self, text: str, state: str = "info"):
        self.status.setText(text)
        self.status.setProperty("state", state)
        self.status.style().unpolish(self.status)
        self.status.style().polish(self.status)

    def show_error(self, detail: str):
        self.set_status(self.tr.t("err.input", detail=self.tr.label(detail)),
                        "error")
        self.solved = False
        self.btn_animate.setEnabled(False)
        self.btn_export.setEnabled(False)

    # ------------------------------------------------------------ lifecycle
    def on_solve(self):
        self.stop_animation()
        try:
            self.result = self.compute()
        except core.InputError as exc:
            self.show_error(str(exc))
            return
        except Exception as exc:  # unexpected: show it instead of dying
            self.show_error(f"{type(exc).__name__}: {exc}")
            return
        self.solved = True
        self.frames = max(0, int(self.frame_count()))
        self.draw(None)
        self.refresh_tables()
        self.btn_animate.setEnabled(self.frames > 1)
        self.btn_export.setEnabled(True)
        self.set_status(self.tr.t("status.solved", n=self.frames or 1), "ok")

    def on_animate(self):
        if self.animating:
            self.stop_animation()
            self.draw(None)
            self.set_status(self.tr.t("status.done_anim"), "ok")
            return
        if not self.solved:
            self.on_solve()
            if not self.solved:
                return
        if self.frames < 2:
            self.draw(None)
            return
        self.animating = True
        self.step = 0
        self.btn_animate.setText(self.tr.t("btn.stop"))
        self.timer.start()
        self.draw(0)

    def _tick(self):
        self.step += 1
        if self.step > self.frames:
            self.stop_animation()
            self.draw(None)
            self.set_status(self.tr.t("status.done_anim"), "ok")
            return
        self.draw(self.step)
        self.set_status(self.tr.t("status.animating", i=self.step, n=self.frames))

    def stop_animation(self):
        self.animating = False
        self.timer.stop()
        if hasattr(self, "btn_animate"):
            self.btn_animate.setText(self.tr.t("btn.animate"))

    def on_reset(self):
        self.stop_animation()
        self.clear_inputs()
        self.solved = False
        self.result = None
        self.frames = 0
        self.btn_animate.setEnabled(False)
        self.btn_export.setEnabled(False)
        self.plot.reset()
        self.plot.render()
        self.clear_tables()
        self.set_status(self.tr.t("status.ready"))

    # --------------------------------------------------------------- export
    def on_export(self):
        if not self.solved:
            self.set_status(self.tr.t("err.need_solve"), "error")
            return
        default = str(Path.home() / f"NEXUS_MATH3_{self.number:02d}_{self.export_name()}.csv")
        path, _ = QFileDialog.getSaveFileName(self, self.tr.t("export.title"),
                                             default, self.tr.t("export.filter"))
        if not path:
            self.set_status(self.tr.t("status.export_failed"))
            return
        try:
            write_csv(path, config.APP_NAME, self.export_name(), self.export_blocks())
        except OSError as exc:
            self.show_error(str(exc))
            return
        self.set_status(self.tr.t("status.exported", path=path), "ok")

    # ------------------------------------------------------- to be provided
    def build_inputs(self):
        raise NotImplementedError

    def build_pages(self):
        """Extra tabs / tables. Override in modules."""

    def compute(self):
        raise NotImplementedError

    def draw(self, step):
        raise NotImplementedError

    def frame_count(self) -> int:
        return 0

    def refresh_tables(self):
        raise NotImplementedError

    def clear_inputs(self):
        """Override to empty the module's fields."""

    def clear_tables(self):
        for table in self._extra_tables:
            table.clearContents()
            table.setRowCount(0)

    def export_name(self) -> str:
        return self.title_key

    def export_blocks(self):
        """Return [(title, headers, rows), ...] for the CSV file."""
        return []

    # ----------------------------------------------------------- language
    def retranslate(self):
        """Called by the shell after a language switch."""
        self.badge.setText(self.tr.t("module.badge", n=f"{self.number:02d}"))
        if self.animating:
            self.btn_animate.setText(self.tr.t("btn.stop"))
        if self.solved:
            self.refresh_tables()
            self.set_status(self.tr.t("status.solved", n=self.frames or 1), "ok")
        else:
            self.set_status(self.tr.t("status.ready"))


def write_csv(path: str, app_name: str, module_name: str, blocks):
    """Write the export blocks as one CSV file with a small header."""
    with open(path, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow([app_name, "—", module_name])
        w.writerow(["generated", _dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
        w.writerow([])
        for title, headers, rows in blocks:
            w.writerow([title])
            w.writerow(list(headers))
            for row in rows:
                w.writerow(list(row))
            w.writerow([])
