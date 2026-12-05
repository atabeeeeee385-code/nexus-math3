"""modules/m5_linear_systems.py - Jacobi vs Gauss-Seidel."""

from __future__ import annotations

import numpy as np
from PyQt6.QtWidgets import QLabel

import core
import theme
from base import BaseModule
from widgets import StatsRow, fill_table, fmt


class LinearSystemsModule(BaseModule):
    number = 5
    title_key = "m5_title"
    sub_key = "m5_sub"
    desc_key = "m5_desc"

    def plot_cols(self) -> int:
        return 2

    def build_inputs(self):
        self.A = self.add_text_field("in.matrix", "4 -1 0\n-1 4 -1\n0 -1 3", height=96)
        self.b = self.add_field("in.vector", "15, 10, 10")
        self.tol = self.add_field("lbl.tol", "1e-10", "1e-10")
        self.maxit = self.add_field("lbl.maxiter", "200", "200")

    def build_pages(self):
        self.add_section_label(self.iter_layout, "name.jacobi")
        self.tbl_jac = self.add_table(self.iter_layout, self.s(["i", "err"]),
                                      height=170)
        self.add_section_label(self.iter_layout, "name.gs")
        self.tbl_gs = self.add_table(self.iter_layout, self.s(["i", "err"]),
                                     height=170)

        self.stats = StatsRow(self.tr)
        self.cmp_layout.addWidget(self.stats)
        self.tbl_sol = self.add_table(
            self.cmp_layout,
            self.s(["Unknown", "Jacobi x", "Gauss-Seidel x", "Exact"]), height=170)
        self.tbl_cmp = self.add_table(
            self.cmp_layout,
            self.s(["Method", "Iterations", "Time (ms)", "Residual"]), height=100)
        self.note = QLabel()
        self.note.setObjectName("Hint")
        self.note.setWordWrap(True)
        self.cmp_layout.addWidget(self.note)
        self.cmp_layout.addStretch(1)

    # ------------------------------------------------------------------
    def compute(self):
        A = core.parse_matrix(self.A.toPlainText(), "A")
        b = core.parse_number_list(self.b.text(), "b")
        tol = core.parse_number(self.tol.text(), "tolerance")
        maxit = int(core.parse_number(self.maxit.text(), "max iterations"))
        if maxit < 1:
            raise core.InputError("max iterations must be at least 1")
        return core.solve_linear(A, b, tol, maxit)

    def frame_count(self) -> int:
        if not self.result:
            return 0
        return max(self.result["jacobi"]["iterations"],
                   self.result["gauss_seidel"]["iterations"])

    # ------------------------------------------------------------------
    def draw(self, step):
        r = self.result
        if r is None:
            return
        ax_err, ax_val = self.plot.reset(), self.plot.axes[1]
        n_max = self.frame_count()
        k = n_max if step is None else max(1, min(step, n_max))

        for res, color, name, marker in (
            (r["jacobi"], theme.ACCENT, "Jacobi", "o"),
            (r["gauss_seidel"], theme.ACCENT_2, "Gauss-Seidel", "s"),
        ):
            rows = res["rows"][:k]
            xs = [row["i"] for row in rows]
            ys = [max(row["err"], 1e-18) for row in rows]
            ax_err.semilogy(xs, ys, marker + "-", color=color, lw=2, ms=4,
                            label=f"{self.p(name)} ({res['iterations']} "
                                  f"{self.p('it.')})")
            palette = [theme.ACCENT, theme.ACCENT_2, theme.GREEN, theme.AMBER,
                       theme.RED]
            for j in range(r["n"]):
                vals = [row["x"][j] for row in rows]
                ax_val.plot(xs, vals, lw=1.6, color=palette[j % len(palette)],
                            ls="-" if name == "Jacobi" else "--",
                            alpha=0.95,
                            label=f"{self.p(name)} x{j + 1}" if j < 3 else None)
        ax_err.set_xlabel(self.p("iteration"))
        ax_err.set_ylabel(self.p("max |x(k+1) - x(k)|  (log)"))
        ax_err.set_title(self.p("Convergence — log scale"), fontsize=11)
        ax_err.legend(loc="best", fontsize=8)
        ax_val.set_xlabel(self.p("iteration"))
        ax_val.set_ylabel(self.p("value of each unknown"))
        ax_val.set_title(self.p("Each unknown converging") +
                         ("" if step is None else f" — iteration {k}"), fontsize=11)
        ax_val.legend(loc="best", fontsize=7, ncol=2)
        self.plot.render_all()

    # ------------------------------------------------------------------
    def refresh_tables(self):
        r = self.result
        if r is None:
            return
        names = [f"x{j + 1}" for j in range(r["n"])]
        for table, res in ((self.tbl_jac, r["jacobi"]), (self.tbl_gs, r["gauss_seidel"])):
            rows = [[row["i"]] + [fmt(v, 8) for v in row["x"]] + [fmt(row["err"], 4)]
                    for row in res["rows"]]
            fill_table(table, ["i"] + names + [self.s("err")], rows)

        exact = r["exact"]
        rows = []
        for j in range(r["n"]):
            rows.append([names[j], fmt(r["jacobi"]["x"][j], 8),
                         fmt(r["gauss_seidel"]["x"][j], 8),
                         fmt(exact[j], 8) if exact is not None else "—"])
        fill_table(self.tbl_sol,
                   self.s(["Unknown", "Jacobi x", "Gauss-Seidel x", "Exact"]), rows)

        fill_table(self.tbl_cmp,
                   self.s(["Method", "Iterations", "Time (ms)", "Residual"]), [
            ["Jacobi", r["jacobi"]["iterations"], f"{r['jacobi']['ms']:.3f}",
             fmt(r["jacobi"]["residual"], 4)],
            ["Gauss-Seidel", r["gauss_seidel"]["iterations"],
             f"{r['gauss_seidel']['ms']:.3f}", fmt(r["gauss_seidel"]["residual"], 4)],
        ])

        self.stats.set_items([
            ("name.jacobi", f"{r['jacobi']['iterations']} {self.s('it.')}"),
            ("name.gs", f"{r['gauss_seidel']['iterations']} {self.s('it.')}"),
            ("m5.final_err", fmt(r["gauss_seidel"]["final_error"], 4)),
            ("m5.residual", fmt(max(r["jacobi"]["residual"],
                                    r["gauss_seidel"]["residual"]), 4)),
        ])
        faster = "Gauss-Seidel" if r["gauss_seidel"]["iterations"] <= r["jacobi"]["iterations"] else "Jacobi"
        dom = self.tr.t("m5.dominant") if r["dominant"] else self.tr.t("m5.not_dominant")
        self.note.setText(self.tr.t("m5.note", faster=self.s(faster), dom=dom))
        self.note.setStyleSheet(f"color: {theme.GREEN if r['dominant'] else theme.AMBER};")

    # ------------------------------------------------------------------
    def clear_inputs(self):
        self.A.clear()
        self.b.clear()

    def export_name(self) -> str:
        return "linear_systems"

    def export_blocks(self):
        r = self.result
        names = [f"x{j + 1}" for j in range(r["n"])]
        blocks = []
        for res, name in ((r["jacobi"], "Jacobi"), (r["gauss_seidel"], "Gauss-Seidel")):
            rows = [[row["i"]] + list(row["x"]) + [row["err"]] for row in res["rows"]]
            blocks.append((name + " iterations", ["i"] + names + ["err"], rows))
        blocks.append(("Solution", ["Unknown", "Jacobi", "Gauss-Seidel", "Exact"], [
            [names[j], r["jacobi"]["x"][j], r["gauss_seidel"]["x"][j],
             r["exact"][j] if r["exact"] is not None else ""]
            for j in range(r["n"])]))
        return blocks
