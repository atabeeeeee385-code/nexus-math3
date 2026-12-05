"""modules/m7_curve_fitting.py - linear vs exponential fit with R² and CSV export."""

from __future__ import annotations

import numpy as np
from PyQt6.QtWidgets import QLabel

import core
import theme
from base import BaseModule
from widgets import StatsRow, fill_table, fmt


class CurveFittingModule(BaseModule):
    number = 7
    title_key = "m7_title"
    sub_key = "m7_sub"
    desc_key = "m7_desc"

    def build_inputs(self):
        self.points = self.add_points_editor("lbl.points", rows=6)

    def build_pages(self):
        self.tbl_res = self.add_table(
            self.iter_layout,
            self.s(["Observation", "x", "y", "Linear", "residual", "Exponential",
                    "residual"]), height=360)
        self.stats = StatsRow(self.tr)
        self.cmp_layout.addWidget(self.stats)
        self.tbl_cmp = self.add_table(
            self.cmp_layout, self.s(["Model", "R²", "SSE", "RMSE"]), height=110)
        self.tbl_params = self.add_table(
            self.cmp_layout, self.s(["Model", "Equation", "Max error"]), height=110)
        self.note = QLabel()
        self.note.setObjectName("Hint")
        self.note.setWordWrap(True)
        self.cmp_layout.addWidget(self.note)
        self.cmp_layout.addStretch(1)

    # ------------------------------------------------------------------
    def compute(self):
        xs, ys = self.points.values()
        return core.fit_curves(xs, ys)

    def frame_count(self) -> int:
        return len(self.result["xs"]) if self.result else 0

    # ------------------------------------------------------------------
    def draw(self, step):
        r = self.result
        if r is None:
            return
        ax = self.plot.reset()
        n = len(r["xs"])
        k = n if step is None else max(2, min(step, n))
        xs, ys = r["xs"][:k], r["ys"][:k]

        ax.plot(r["xs"], r["ys"], "o", color=theme.GREEN, ms=7,
                mec=theme.PLOT_BG, mew=1.2, label=self.p("Data points"), zorder=5)

        if k < n:
            lin = core.fit_linear(xs, ys)
            grid = r["grid"]
            ax.plot(grid, lin["params"]["a0"] + lin["params"]["a1"] * grid,
                    color=theme.ACCENT, lw=2.2,
                    label=f"{self.p('Linear')} ({self.p('first')} {k} "
                          f"{self.p('points')})")
            try:
                expo = core.fit_exponential(xs, ys)
                ax.plot(grid, expo["params"]["a"] * np.exp(expo["params"]["b"] * grid),
                        color=theme.ACCENT_2, lw=2.0, ls="--",
                        label=f"{self.p('Exponential')} ({self.p('first')} {k} "
                              f"{self.p('points')})")
            except core.InputError:
                pass
        else:
            ax.plot(r["grid"], r["linear_curve"], color=theme.ACCENT, lw=2.4,
                    label=f"{self.p('Linear  y = ')}"
                          f"{fmt(r['linear']['params']['a0'], 5)} + "
                          f"{fmt(r['linear']['params']['a1'], 5)}x")
            if r["expo_curve"] is not None:
                ax.plot(r["grid"], r["expo_curve"], color=theme.ACCENT_2, lw=2.2,
                        ls="--",
                        label=f"{self.p('Exponential  y = ')}"
                              f"{fmt(r['exponential']['params']['a'], 5)}"
                              f"·e^({fmt(r['exponential']['params']['b'], 4)}x)")
        ax.set_xlabel("x")
        ax.set_ylabel("y")
        title = self.p("Curve fitting — linear vs exponential")
        if k < n:
            title += f"  —  {k}/{n} {self.p('points')}"
        ax.set_title(title, fontsize=11)
        ax.legend(loc="best", fontsize=8)
        self.plot.render_all()

    # ------------------------------------------------------------------
    def refresh_tables(self):
        r = self.result
        if r is None:
            return
        lin, expo = r["linear"], r["exponential"]
        rows = []
        for i in range(len(r["xs"])):
            rows.append([
                i + 1, fmt(r["xs"][i], 8), fmt(r["ys"][i], 8),
                fmt(lin["pred"][i], 8), fmt(lin["residuals"][i], 4),
                fmt(expo["pred"][i], 8) if expo else "—",
                fmt(expo["residuals"][i], 4) if expo else "—",
            ])
        fill_table(self.tbl_res,
                   self.s(["Observation", "x", "y", "Linear", "residual",
                           "Exponential", "residual"]), rows)

        best = self.tr.t("m7.linear") if r["best"] == "linear" else self.tr.t("m7.exp")
        self.stats.set_items([
            ("tbl.r2", f"{lin['r2']:.5f} / " + (f"{expo['r2']:.5f}" if expo else "—")),
            ("tbl.rmse", f"{lin['rmse']:.4g} / " + (f"{expo['rmse']:.4g}" if expo else "—")),
            ("tbl.sse", f"{lin['sse']:.4g} / " + (f"{expo['sse']:.4g}" if expo else "—")),
            ("m7.best", self.s("Linear" if r["best"] == "linear" else "Exponential")),
        ])
        fill_table(self.tbl_cmp, self.s(["Model", "R²", "SSE", "RMSE"]), [
            ["Linear", f"{lin['r2']:.6f}", fmt(lin["sse"], 6), fmt(lin["rmse"], 6)],
            ["Exponential", f"{expo['r2']:.6f}" if expo else "—",
             fmt(expo["sse"], 6) if expo else "—",
             fmt(expo["rmse"], 6) if expo else "—"],
        ])
        fill_table(self.tbl_params,
                   self.s(["Model", "Equation", "Max error"]), [
            ["Linear", f"y = {fmt(lin['params']['a0'], 6)} + {fmt(lin['params']['a1'], 6)}·x",
             fmt(lin["max_error"], 4)],
            ["Exponential",
             (f"y = {fmt(expo['params']['a'], 6)}·e^({fmt(expo['params']['b'], 6)}·x)"
              if expo else self.tr.t("m7.exp_needs")),
             fmt(expo["max_error"], 4) if expo else "—"],
        ])
        msg = f"{best}"
        if expo is None:
            msg += "   ·   " + self.tr.t("m7.exp_needs")
        self.note.setText(msg)
        self.note.setStyleSheet(f"color: {theme.GREEN};")

    # ------------------------------------------------------------------
    def clear_inputs(self):
        self.points.clear()

    def export_name(self) -> str:
        return "curve_fitting"

    def export_blocks(self):
        r = self.result
        lin, expo = r["linear"], r["exponential"]
        rows = [[i + 1, r["xs"][i], r["ys"][i], lin["pred"][i], lin["residuals"][i],
                 expo["pred"][i] if expo else "", expo["residuals"][i] if expo else ""]
                for i in range(len(r["xs"]))]
        return [
            ("Fitted values", ["point", "x", "y", "linear", "linear residual",
                               "exponential", "exponential residual"], rows),
            ("Model comparison", ["Model", "R2", "SSE", "RMSE", "Max error"], [
                ["Linear", lin["r2"], lin["sse"], lin["rmse"], lin["max_error"]],
                ["Exponential", expo["r2"] if expo else "", expo["sse"] if expo else "",
                 expo["rmse"] if expo else "", expo["max_error"] if expo else ""],
            ]),
        ]
