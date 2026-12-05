"""modules/m4_integration.py - trapezoidal vs Simpson 1/3 with shaded area."""

from __future__ import annotations

import numpy as np
from PyQt6.QtWidgets import QLabel

import core
import theme
from base import BaseModule
from widgets import StatsRow, fill_table, fmt


class IntegrationModule(BaseModule):
    number = 4
    title_key = "m4_title"
    sub_key = "m4_sub"
    desc_key = "m4_desc"

    def plot_cols(self) -> int:
        return 2

    def build_inputs(self):
        self.fx = self.add_field("lbl.fx", "x^2")
        self.a, self.b = self.add_pair("in.a", "0", "in.b", "1")
        self.n = self.add_field("in.n", "10", "10")

    def build_pages(self):
        self.add_section_label(self.iter_layout, "plot.trapezoid")
        self.tbl_trap = self.add_table(
            self.iter_layout,
            self.s(["panel", "x0", "x1", "f(x0)", "f(x1)", "area", "total"]),
            height=170)
        self.add_section_label(self.iter_layout, "plot.simpson")
        self.tbl_simp = self.add_table(
            self.iter_layout,
            self.s(["panel", "x0", "x1", "x2", "area", "total"]), height=170)

        self.stats = StatsRow(self.tr)
        self.cmp_layout.addWidget(self.stats)
        self.tbl_cmp = self.add_table(
            self.cmp_layout,
            self.s(["Rule", "Approximation", "Exact", "Absolute error"]), height=120)
        self.note = QLabel()
        self.note.setObjectName("Hint")
        self.note.setWordWrap(True)
        self.cmp_layout.addWidget(self.note)
        self.cmp_layout.addStretch(1)

    # ------------------------------------------------------------------
    def compute(self):
        expr = core.parse_function(self.fx.text())
        a = core.parse_number(self.a.text(), "a")
        b = core.parse_number(self.b.text(), "b")
        n = int(core.parse_number(self.n.text(), "n"))
        if n % 2 != 0:
            raise core.InputError(self.tr.t("m4.need_even"))
        return core.integrate_numerically(expr, a, b, n)

    def frame_count(self) -> int:
        return self.result["n"] if self.result else 0

    # ------------------------------------------------------------------
    def draw(self, step):
        r = self.result
        if r is None:
            return
        ax_t, ax_s = self.plot.reset(), self.plot.axes[1]
        a, b, n, h = r["a"], r["b"], r["n"], r["h"]
        k = n if step is None else max(1, min(step, n))

        grid = r["grid"]
        ys = r["ys"]

        # ---- trapezoidal panels
        ax_t.plot(grid, ys, color=theme.ACCENT, lw=2.0, label="f(x)")
        ax_t.axhline(0, color=theme.MUTED, lw=0.8, ls="--", alpha=0.6)
        total = 0.0
        for i in range(k):
            x0, x1 = a + i * h, a + (i + 1) * h
            f0, f1 = r["f"](x0), r["f"](x1)
            ax_t.fill([x0, x0, x1, x1], [0, f0, f1, 0],
                      facecolor=theme.ACCENT, alpha=0.26,
                      edgecolor=theme.ACCENT, lw=0.6)
            total += 0.5 * (f0 + f1) * h
        ax_t.set_title(f"{self.p('Trapezoidal')} — {k}/{n} {self.p('panels')},  "
                       f"{self.p('sum')} = {fmt(total, 8)}", fontsize=10)
        ax_t.set_xlabel("x")
        ax_t.set_ylabel("f(x)")

        # ---- Simpson panels (two trapezoids wide, parabola on top)
        ax_s.plot(grid, ys, color=theme.ACCENT_2, lw=2.0, label="f(x)")
        ax_s.axhline(0, color=theme.MUTED, lw=0.8, ls="--", alpha=0.6)
        total_s = 0.0
        simpson_done = 0 if step is None else k // 2
        if step is None:
            simpson_done = n // 2
        for j in range(simpson_done):
            x0 = a + 2 * j * h
            x1, x2 = x0 + h, x0 + 2 * h
            f0, f1, f2 = r["f"](x0), r["f"](x1), r["f"](x2)
            coeff = np.polyfit([x0, x1, x2], [f0, f1, f2], 2)
            xs = np.linspace(x0, x2, 40)
            ax_s.fill_between(xs, 0, np.polyval(coeff, xs),
                              facecolor=theme.ACCENT_2, alpha=0.26,
                              edgecolor=theme.ACCENT_2, lw=0.6)
            total_s += (h / 3.0) * (f0 + 4 * f1 + f2)
        ax_s.set_title(
            f"{self.p('Simpson 1/3')} — {simpson_done}/{n // 2} "
            f"{self.p('panels')},  {self.p('sum')} = {fmt(total_s, 8)}", fontsize=10)
        ax_s.set_xlabel("x")
        ax_s.set_ylabel("f(x)")
        self.plot.render_all()

    # ------------------------------------------------------------------
    def refresh_tables(self):
        r = self.result
        if r is None:
            return
        trap_rows = [[p["i"], fmt(p["x0"], 7), fmt(p["x1"], 7), fmt(p["f0"], 6),
                      fmt(p["f1"], 6), fmt(p["area"], 8), fmt(p["total"], 9)]
                     for p in r["trapezoid"]["rows"]]
        fill_table(self.tbl_trap,
                   self.s(["panel", "x0", "x1", "f(x0)", "f(x1)", "area", "total"]),
                   trap_rows)
        simp_rows = [[p["i"], fmt(p["x0"], 7), fmt(p["x1"], 7), fmt(p["x2"], 7),
                      fmt(p["area"], 8), fmt(p["total"], 9)]
                     for p in r["simpson"]["rows"]]
        fill_table(self.tbl_simp,
                   self.s(["panel", "x0", "x1", "x2", "area", "total"]), simp_rows)

        exact = r["exact"]
        self.stats.set_items([
            ("plot.trapezoid", fmt(r["trapezoid"]["value"], 9)),
            ("plot.simpson", fmt(r["simpson"]["value"], 9)),
            ("m4.exact", fmt(exact, 9) if exact is not None else "—"),
            ("m4.h", fmt(r["h"], 6)),
        ])
        fill_table(self.tbl_cmp,
                   self.s(["Rule", "Approximation", "Exact", "Absolute error"]),
                   [["Trapezoidal", fmt(r["trapezoid"]["value"], 12),
                     fmt(exact, 12) if exact is not None else "—",
                     fmt(r["trapezoid"]["error"], 4)],
                    ["Simpson 1/3", fmt(r["simpson"]["value"], 12),
                     fmt(exact, 12) if exact is not None else "—",
                     fmt(r["simpson"]["error"], 4)]])
        if exact is None:
            msg = self.s("The exact integral could not be found symbolically; "
                         "only the approximations are shown.")
        else:
            better = "Simpson 1/3" if (r["simpson"]["error"] or 0) < (r["trapezoid"]["error"] or 0) else "Trapezoidal"
            ratio = ((r["trapezoid"]["error"] / r["simpson"]["error"])
                     if r["simpson"]["error"] else float("inf"))
            msg = self.tr.t("m4.note", better=self.s(better),
                            ratio=fmt(ratio, 4))
        self.note.setText(msg)
        self.note.setStyleSheet(f"color: {theme.GREEN};")

    # ------------------------------------------------------------------
    def clear_inputs(self):
        self.fx.clear()
        self.a.clear()
        self.b.clear()

    def export_name(self) -> str:
        return "integration"

    def export_blocks(self):
        r = self.result
        trap = [[p["i"], p["x0"], p["x1"], p["f0"], p["f1"], p["area"], p["total"]]
                for p in r["trapezoid"]["rows"]]
        simp = [[p["i"], p["x0"], p["x1"], p["x2"], p["area"], p["total"]]
                for p in r["simpson"]["rows"]]
        return [
            ("Trapezoidal panels",
             ["panel", "x0", "x1", "f(x0)", "f(x1)", "area", "total"], trap),
            ("Simpson 1/3 panels", ["panel", "x0", "x1", "x2", "area", "total"], simp),
            ("Comparison", ["Rule", "Approximation", "Exact", "Absolute error"], [
                ["Trapezoidal", r["trapezoid"]["value"], r["exact"],
                 r["trapezoid"]["error"]],
                ["Simpson 1/3", r["simpson"]["value"], r["exact"],
                 r["simpson"]["error"]],
            ]),
        ]
