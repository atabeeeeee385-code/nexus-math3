"""modules/m1_interpolation.py - Newton divided differences vs Lagrange."""

from __future__ import annotations

import numpy as np
from PyQt6.QtWidgets import QLabel

import core
import theme
from base import BaseModule
from widgets import StatsRow, fill_table, fmt


class InterpolationModule(BaseModule):
    number = 1
    title_key = "m1_title"
    sub_key = "m1_sub"
    desc_key = "m1_desc"

    def build_inputs(self):
        self.points = self.add_points_editor("lbl.points", rows=4)
        self.xq = self.add_field("in.xq", "3")

    def build_pages(self):
        self.lbl_dd = self.add_section_label(self.iter_layout, "m1.table_hint")
        self.tbl_dd = self.add_table(self.iter_layout, ["xᵢ", "yᵢ"], height=190)
        self.lbl_lag = self.add_section_label(self.iter_layout, "m1.lagrange_terms")
        self.tbl_lag = self.add_table(
            self.iter_layout, ["i", "xᵢ", "yᵢ", "Lᵢ(x)", "yᵢ·Lᵢ(x)"], height=170)

        self.stats = StatsRow(self.tr)
        self.cmp_layout.addWidget(self.stats)
        self.tbl_cmp = self.add_table(
            self.cmp_layout, self.s(["Method", "Value", "Time (µs)"]), height=120)
        self.note = QLabel()
        self.note.setObjectName("Hint")
        self.note.setWordWrap(True)
        self.cmp_layout.addWidget(self.note)
        self.cmp_layout.addStretch(1)

    # ------------------------------------------------------------------
    def compute(self):
        xs, ys = self.points.values()
        xq = core.parse_number(self.xq.text(), "x")
        return core.interpolate(xs, ys, xq)

    def frame_count(self) -> int:
        return len(self.result["xs"]) if self.result else 0

    # ------------------------------------------------------------------
    def draw(self, step):
        r = self.result
        if r is None:
            return
        ax = self.plot.reset()
        xs, ys = r["xs"], r["ys"]
        n = len(xs)
        k = n if step is None else max(2, min(step, n))
        lo, hi = min(xs + [r["xq"]]), max(xs + [r["xq"]])
        pad = (hi - lo) * 0.15 or 1.0
        grid = np.linspace(lo - pad, hi + pad, 400)

        if k < n:
            # polynomial through only the first k points - this is what the
            # animation reveals, so the curve visibly settles as points arrive
            coeffs, _, ev = core.newton_divided_difference(xs[:k], ys[:k])
            curve = np.array([ev(float(g)) for g in grid])
            ax.plot(grid, curve, color=theme.ACCENT, lw=2.2,
                    label=f"{self.p('Newton')} ({k} {self.p('points')})")
        else:
            ax.plot(grid, r["newton_curve"], color=theme.ACCENT, lw=2.4,
                    label=self.p("Newton divided difference"))
            ax.plot(grid, r["lagrange_curve"], color=theme.ACCENT_2, lw=1.8,
                    ls=(0, (6, 4)), label=self.p("Lagrange"))

        ax.plot(xs[:k], ys[:k], "o", color=theme.GREEN, ms=7,
                mec=theme.PLOT_BG, mew=1.2, label=self.p("Data points"), zorder=5)
        if k < n:
            ax.plot(xs[k:], ys[k:], "o", color=theme.MUTED, ms=5, alpha=0.35,
                    mec="none", zorder=4)
        else:
            ax.axvline(r["xq"], color=theme.AMBER, lw=1.3, ls=":")
            ax.plot([r["xq"]], [r["newton_value"]], "D", color=theme.AMBER, ms=8,
                    zorder=6, label=self.p("Estimated value"))
            ax.annotate(f"P({fmt(r['xq'], 6)}) = {fmt(r['newton_value'], 8)}",
                        xy=(r["xq"], r["newton_value"]),
                        xytext=(8, 18), textcoords="offset points",
                        color=theme.AMBER, fontsize=9,
                        bbox=dict(boxstyle="round,pad=0.3", fc=theme.PANEL,
                                  ec=theme.AMBER, alpha=0.9))
        ax.set_xlabel("x")
        ax.set_ylabel("y")
        title = self.p("Interpolation through the data points")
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
        n = len(r["xs"])
        headers = ["xᵢ", "yᵢ"] + [f"{j}" for j in range(1, n)]
        rows = []
        for i in range(n):
            row = [fmt(r["xs"][i], 8), fmt(r["ys"][i], 8)]
            for j in range(1, n):
                row.append(fmt(r["table"][i][j], 8) if i + j < n else "")
            rows.append(row)
        fill_table(self.tbl_dd, headers, rows)

        lag_rows = []
        for i, (xi, yi, basis, term) in enumerate(r["lagrange_terms"]):
            lag_rows.append([i + 1, fmt(xi, 8), fmt(yi, 8), fmt(basis, 8), fmt(term, 8)])
        fill_table(self.tbl_lag, ["i", "xᵢ", "yᵢ", "Lᵢ(x)", "yᵢ·Lᵢ(x)"], lag_rows)

        faster = "Newton" if r["newton_us"] <= r["lagrange_us"] else "Lagrange"
        self.stats.set_items([
            ("m1.result", fmt(r["newton_value"], 10)),
            ("m1.diff", fmt(r["difference"], 4)),
            ("m1.degree", r["degree"]),
            ("lbl.time_us", f"{r['newton_us']:.2f} / {r['lagrange_us']:.2f}"),
        ])
        self.tbl_cmp_headers = self.s(["Method", "Value", "Time (µs)"])
        fill_table(self.tbl_cmp, self.tbl_cmp_headers, [
            ["Newton", fmt(r["newton_value"], 12), f"{r['newton_us']:.3f}"],
            ["Lagrange", fmt(r["lagrange_value"], 12), f"{r['lagrange_us']:.3f}"],
        ])
        ratio = (r["lagrange_us"] / r["newton_us"]) if r["newton_us"] else 0
        self.note.setText(
            f"{self.tr.t('m1.faster')}: {self.s(faster)}  ({ratio:.1f}×)   |   "
            f"{self.s('max difference along the curve = ')}"
            f"{fmt(r['max_curve_diff'], 4)}")
        self.note.setStyleSheet(f"color: {theme.GREEN};")

    # ------------------------------------------------------------------
    def clear_inputs(self):
        self.points.clear()
        self.xq.clear()

    def export_name(self) -> str:
        return "interpolation"

    def export_blocks(self):
        r = self.result
        n = len(r["xs"])
        headers = ["x", "y"] + [f"D{j}" for j in range(1, n)]
        rows = []
        for i in range(n):
            row = [r["xs"][i], r["ys"][i]]
            for j in range(1, n):
                row.append(r["table"][i][j] if i + j < n else "")
            rows.append(row)
        lag = [[i + 1, xi, yi, basis, term]
               for i, (xi, yi, basis, term) in enumerate(r["lagrange_terms"])]
        return [
            ("Newton divided-difference table", headers, rows),
            ("Lagrange terms at x", ["i", "x", "y", "L_i(x)", "y_i*L_i(x)"], lag),
            ("Comparison", ["Method", "Value", "Time (us)"], [
                ["Newton", r["newton_value"], r["newton_us"]],
                ["Lagrange", r["lagrange_value"], r["lagrange_us"]],
            ]),
        ]
