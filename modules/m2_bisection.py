"""modules/m2_bisection.py - interval halving shown on the plot."""

from __future__ import annotations

import numpy as np
from PyQt6.QtWidgets import QLabel

import core
import theme
from base import BaseModule
from widgets import StatsRow, fill_table, fmt


class BisectionModule(BaseModule):
    number = 2
    title_key = "m2_title"
    sub_key = "m2_sub"
    desc_key = "m2_desc"

    def build_inputs(self):
        self.fx = self.add_field("lbl.fx", "x^3 - 2*x - 5")
        self.xl, self.xu = self.add_pair("in.xl", "2", "in.xu", "3")
        self.tol = self.add_field("lbl.tol", "1e-6", "1e-6")
        self.maxit = self.add_field("lbl.maxiter", "50", "50")

    def build_pages(self):
        self.tbl_iter = self.add_table(
            self.iter_layout,
            self.s(["i", "a", "b", "c", "f(c)", "width", "Ea %"]), height=380)
        self.stats = StatsRow(self.tr)
        self.cmp_layout.addWidget(self.stats)
        self.note = QLabel()
        self.note.setObjectName("Hint")
        self.note.setWordWrap(True)
        self.cmp_layout.addWidget(self.note)
        self.cmp_layout.addStretch(1)

    # ------------------------------------------------------------------
    def compute(self):
        expr = core.parse_function(self.fx.text())
        f = core.make_function(expr)
        xl = core.parse_number(self.xl.text(), "xl")
        xu = core.parse_number(self.xu.text(), "xu")
        tol = core.parse_number(self.tol.text(), "tolerance")
        maxit = int(core.parse_number(self.maxit.text(), "max iterations"))
        if maxit < 1:
            raise core.InputError("max iterations must be at least 1")
        res = core.bisection(f, xl, xu, tol, maxit)
        res["expr"] = expr
        res["f"] = f
        res["xl"], res["xu"], res["tol"], res["maxit"] = xl, xu, tol, maxit
        res["fl"], res["fu"] = f(xl), f(xu)
        return res

    def frame_count(self) -> int:
        return len(self.result["rows"]) if self.result else 0

    # ------------------------------------------------------------------
    def draw(self, step):
        r = self.result
        if r is None:
            return
        ax = self.plot.reset()
        xl, xu = r["xl"], r["xu"]
        span = xu - xl
        grid = np.linspace(xl - 0.08 * span, xu + 0.08 * span, 400)
        ys = np.array([r["f"](float(g)) for g in grid])
        ax.plot(grid, ys, color=theme.ACCENT, lw=2.2, label="f(x)")
        ax.axhline(0, color=theme.MUTED, lw=0.9, ls="--", alpha=0.7)

        rows = r["rows"]
        k = len(rows) if step is None else max(1, min(step, len(rows)))
        if rows:
            row = rows[k - 1]
            ax.axvspan(row["a"], row["b"], color=theme.ACCENT_2, alpha=0.16,
                       label=self.p("Current interval"))
            for prev in rows[:k - 1]:
                ax.plot([prev["c"]], [prev["fc"]], "o", color=theme.MUTED,
                        ms=4, alpha=0.5, mec="none")
            ax.plot([row["c"]], [row["fc"]], "o", color=theme.AMBER, ms=8,
                    mec=theme.PLOT_BG, mew=1.2, zorder=6,
                    label=self.p("Midpoint c"))
            ax.annotate(f"c = {fmt(row['c'], 9)}\nf(c) = {fmt(row['fc'], 4)}",
                        xy=(row["c"], row["fc"]), xytext=(10, 24),
                        textcoords="offset points", color=theme.AMBER, fontsize=9,
                        bbox=dict(boxstyle="round,pad=0.3", fc=theme.PANEL,
                                  ec=theme.AMBER, alpha=0.92))
            ax.set_title(
                f"{self.p('Bisection — iteration ')}{k}/{len(rows)}   "
                f"{self.p('interval width')} {fmt(row['b'] - row['a'], 4)}",
                fontsize=11)
        if step is None:
            ax.plot([r["root"]], [r["f_root"]], "*", color=theme.GREEN, ms=17,
                    mec=theme.PLOT_BG, mew=1.0, zorder=7,
                    label=f"{self.p('Root ≈ ')}{fmt(r['root'], 10)}")
            ax.axvline(r["root"], color=theme.GREEN, lw=1.0, ls=":", alpha=0.8)
        ax.set_xlabel("x")
        ax.set_ylabel("f(x)")
        ax.legend(loc="best", fontsize=8)
        self.plot.render_all()

    # ------------------------------------------------------------------
    def refresh_tables(self):
        r = self.result
        if r is None:
            return
        rows = []
        for row in r["rows"]:
            rows.append([
                row["i"], fmt(row["a"], 8), fmt(row["b"], 8), fmt(row["c"], 8),
                fmt(row["fc"], 6), fmt(row["b"] - row["a"], 6),
                fmt(row["ea"], 4) if row["ea"] is not None else "—",
            ])
        fill_table(self.tbl_iter,
                   self.s(["i", "a", "b", "c", "f(c)", "width", "Ea %"]), rows)

        last = r["rows"][-1] if r["rows"] else None
        self.stats.set_items([
            ("lbl.root", fmt(r["root"], 10)),
            ("lbl.iterations", r["iterations"]),
            ("m2.froot", fmt(r["f_root"], 4)),
            ("m2.width", fmt(last["b"] - last["a"], 4) if last else "—"),
        ])
        ok = r["fl"] * r["fu"] < 0
        msg = self.tr.t("m2.sign") if ok else self.tr.t("m2.no_sign")
        msg += f"   f(xl) = {fmt(r['fl'], 5)} ,  f(xu) = {fmt(r['fu'], 5)}"
        if not r["converged"]:
            msg += "   ·  " + self.s("stopped at max iterations")
        self.note.setText(msg)
        self.note.setStyleSheet(f"color: {theme.GREEN if ok else theme.RED};")

    # ------------------------------------------------------------------
    def clear_inputs(self):
        self.fx.clear()
        self.xl.clear()
        self.xu.clear()

    def export_name(self) -> str:
        return "bisection"

    def export_blocks(self):
        r = self.result
        rows = [[x["i"], x["a"], x["b"], x["c"], x["fc"], x["b"] - x["a"],
                 x["ea"] if x["ea"] is not None else ""] for x in r["rows"]]
        return [
            ("Bisection iterations", ["i", "a", "b", "c", "f(c)", "width", "Ea %"], rows),
            ("Summary", ["item", "value"], [
                ["root", r["root"]], ["iterations", r["iterations"]],
                ["f(root)", r["f_root"]], ["tolerance", r["tol"]],
                ["converged", r["converged"]],
            ]),
        ]
