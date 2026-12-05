"""modules/m3_open_methods.py - Newton-Raphson vs Secant (topic 3)."""

from __future__ import annotations

import numpy as np
from PyQt6.QtWidgets import QLabel, QPlainTextEdit

import core
import theme
from base import BaseModule
from widgets import StatsRow, fill_table, fmt


class OpenMethodsModule(BaseModule):
    number = 3
    title_key = "m3_title"
    sub_key = "m3_sub"
    desc_key = "m3_desc"

    def plot_cols(self) -> int:
        return 2

    def build_inputs(self):
        self.fx = self.add_field("lbl.fx", "x^2 - 2")
        self.x0, self.x1 = self.add_pair("in.x0", "1", "in.x1", "2")
        self.tol = self.add_field("lbl.tol", "1e-10", "1e-10")
        self.maxit = self.add_field("lbl.maxiter", "50", "50")

    def build_pages(self):
        self.add_section_label(self.iter_layout, "plot.newton")
        self.tbl_newton = self.add_table(
            self.iter_layout,
            self.s(["i", "x", "f(x)", "f'(x)", "new x", "Ea %"]), height=170)
        self.add_section_label(self.iter_layout, "plot.secant")
        self.tbl_secant = self.add_table(
            self.iter_layout,
            self.s(["i", "x0", "x1", "f(x1)", "new x", "Ea %"]), height=170)

        # extra tab: step-by-step substitution
        self.steps_page = QPlainTextEdit()
        self.steps_page.setReadOnly(True)
        self.steps_page.setObjectName("Steps")
        self.tabs.addTab(self.steps_page, "")
        self.tr.bind_tab(self.tabs, 3, "tab.steps")

        self.stats = StatsRow(self.tr)
        self.cmp_layout.addWidget(self.stats)
        self.tbl_cmp = self.add_table(
            self.cmp_layout,
            self.s(["Method", "Iterations", "Time (ms)", "Final error", "Order p",
                    "True error"]), height=140)
        self.note = QLabel()
        self.note.setObjectName("Hint")
        self.note.setWordWrap(True)
        self.cmp_layout.addWidget(self.note)
        self.cmp_layout.addStretch(1)

    # ------------------------------------------------------------------
    def compute(self):
        expr = core.parse_function(self.fx.text())
        x0 = core.parse_number(self.x0.text(), "x0")
        x1 = core.parse_number(self.x1.text(), "x1")
        tol = core.parse_number(self.tol.text(), "tolerance")
        maxit = int(core.parse_number(self.maxit.text(), "max iterations"))
        if tol <= 0:
            raise core.InputError("tolerance must be positive")
        if maxit < 1:
            raise core.InputError("max iterations must be at least 1")
        return core.open_methods(expr, x0, x1, tol, maxit)

    def frame_count(self) -> int:
        if not self.result:
            return 0
        return max(self.result["newton"]["iterations"],
                   self.result["secant"]["iterations"])

    # ------------------------------------------------------------------
    def draw(self, step):
        r = self.result
        if r is None:
            return
        ax_err, ax_fun = self.plot.reset(), self.plot.axes[1]
        n_max = self.frame_count()
        k = n_max if step is None else max(1, min(step, n_max))

        # --- left: error decay on a log scale
        for res, color, name, marker in (
            (r["newton"], theme.ACCENT, "Newton-Raphson", "o"),
            (r["secant"], theme.ACCENT_2, "Secant", "s"),
        ):
            rows = res["rows"][:k]
            xs = [row["i"] for row in rows]
            ys = [max(row["ea"], 1e-16) for row in rows]
            ax_err.semilogy(xs, ys, marker + "-", color=color, lw=2, ms=4,
                            label=f"{self.p(name)} ({res['iterations']} "
                                  f"{self.p('it.')})")
        ax_err.set_xlabel(self.p("iteration"))
        ax_err.set_ylabel(self.p("relative error Ea %  (log)"))
        ax_err.set_title(self.p("Error decay — log scale"), fontsize=11)
        ax_err.legend(loc="best", fontsize=8)

        # --- right: the function with the tangent / secant of the current step
        lo = min(r["x0"], r["x1"], r["newton"]["root"], r["secant"]["root"])
        hi = max(r["x0"], r["x1"], r["newton"]["root"], r["secant"]["root"])
        span = (hi - lo) or 1.0
        grid = np.linspace(lo - 0.35 * span, hi + 0.35 * span, 400)
        ys = np.array([r["f"](float(g)) for g in grid])
        ax_fun.plot(grid, ys, color=theme.ACCENT, lw=2.0, label="f(x)")
        ax_fun.axhline(0, color=theme.MUTED, lw=0.9, ls="--", alpha=0.7)

        nrows = r["newton"]["rows"]
        if nrows:
            row = nrows[min(k, len(nrows)) - 1]
            x_cur, f_cur, df_cur = row["x"], row["fx"], row["dfx"]
            ax_fun.plot([x_cur], [f_cur], "o", color=theme.AMBER, ms=7,
                        mec=theme.PLOT_BG, label=f"{self.p('Newton')} x")
            if abs(df_cur) > 1e-14:
                tx = np.linspace(x_cur - 0.45 * span, x_cur + 0.45 * span, 2)
                ty = f_cur + df_cur * (tx - x_cur)
                ax_fun.plot(tx, ty, color=theme.AMBER, lw=1.2, ls="--",
                            label=self.p("tangent"))
        srows = r["secant"]["rows"]
        if srows:
            row = srows[min(k, len(srows)) - 1]
            ax_fun.plot([row["x0"], row["x1"]], [row["fx0"], row["fx1"]], "s",
                        color=theme.ACCENT_2, ms=5, mec=theme.PLOT_BG)
            ax_fun.plot([row["x0"], row["x1"]], [row["fx0"], row["fx1"]],
                        color=theme.ACCENT_2, lw=1.2, ls=":",
                        label=self.p("secant"))
        if step is None:
            ax_fun.axvline(r["newton"]["root"], color=theme.GREEN, lw=1.1, ls=":")
            ax_fun.annotate(f"{self.p('Root ≈ ')}{fmt(r['newton']['root'], 10)}",
                            xy=(r["newton"]["root"], 0), xytext=(6, -26),
                            textcoords="offset points", color=theme.GREEN, fontsize=9)
        ax_fun.set_xlabel("x")
        ax_fun.set_ylabel("f(x)")
        ax_fun.set_title(self.p("f(x) with tangent and secant") +
                         ("" if step is None else f" — {self.p('step')} {k}"),
                         fontsize=11)
        ax_fun.legend(loc="best", fontsize=7)
        self.plot.render_all()

    # ------------------------------------------------------------------
    def _step_text(self) -> str:
        r = self.result
        if r is None:
            return ""
        import sympy as sp

        def pretty(e):
            return sp.sstr(e).replace("**", "^")

        lines = [
            f"f(x)  = {pretty(r['expr'])}",
            f"f'(x) = {pretty(r['dexpr'])}    {self.s('(automatic, SymPy)')}",
            "",
            "NEWTON-RAPHSON:   x(k+1) = x(k) - f(x(k)) / f'(x(k))",
            "",
        ]
        for row in r["newton"]["rows"]:
            lines += [
                f"{row['i']:>2})  x{row['i']} = {fmt(row['x'], 10)} - "
                f"({fmt(row['fx'], 8)}) / ({fmt(row['dfx'], 8)})",
                f"       = {fmt(row['x_new'], 12)}",
                f"       |dx| = {fmt(abs(row['step']), 4)}    Ea = "
                f"{fmt(row['ea'], 4)} %",
                "",
            ]
        lines += ["", "SECANT:   x(k+1) = x1 - f(x1) * (x1 - x0) / (f(x1) - f(x0))", ""]
        for row in r["secant"]["rows"]:
            denom = row["fx1"] - row["fx0"]
            lines += [
                f"{row['i']:>2})  x{row['i']} = {fmt(row['x1'], 10)} - "
                f"({fmt(row['fx1'], 8)}) * ({fmt(row['x1'], 8)} - "
                f"{fmt(row['x0'], 8)}) / ({fmt(denom, 8)})",
                f"       = {fmt(row['x_new'], 12)}",
                f"       Ea = {fmt(row['ea'], 4)} %",
                "",
            ]
        lines += [
            f"{self.s('Newton root  = ')}{fmt(r['newton']['root'], 14)}  "
            f"({r['newton']['iterations']} {self.s('iterations')}, "
            f"{self.s('order p ≈ ')}{fmt(r['newton']['order'], 3)})",
            f"{self.s('Secant root  = ')}{fmt(r['secant']['root'], 14)}  "
            f"({r['secant']['iterations']} {self.s('iterations')}, "
            f"{self.s('order p ≈ ')}{fmt(r['secant']['order'], 3)})",
        ]
        return "\n".join(lines)

    def refresh_tables(self):
        r = self.result
        if r is None:
            return
        new_rows = [[x["i"], fmt(x["x"], 9), fmt(x["fx"], 6), fmt(x["dfx"], 6),
                     fmt(x["x_new"], 11), fmt(x["ea"], 4)]
                    for x in r["newton"]["rows"]]
        fill_table(self.tbl_newton,
                   self.s(["i", "x", "f(x)", "f'(x)", "new x", "Ea %"]), new_rows)

        sec_rows = [[x["i"], fmt(x["x0"], 9), fmt(x["x1"], 9), fmt(x["fx1"], 6),
                     fmt(x["x_new"], 11), fmt(x["ea"], 4)]
                    for x in r["secant"]["rows"]]
        fill_table(self.tbl_secant,
                   self.s(["i", "x0", "x1", "f(x1)", "new x", "Ea %"]), sec_rows)

        self.steps_page.setPlainText(self._step_text())

        n, s = r["newton"], r["secant"]
        self.stats.set_items([
            ("lbl.root", fmt(n["root"], 10)),
            ("plot.newton", f"{n['iterations']} {self.s('it.')}"),
            ("plot.secant", f"{s['iterations']} {self.s('it.')}"),
            ("m3.order", f"{fmt(n['order'], 3)} / {fmt(s['order'], 3)}"),
        ])
        fill_table(self.tbl_cmp,
                   self.s(["Method", "Iterations", "Time (ms)", "Final error",
                           "Order p", "True error"]),
                   [
                       ["Newton-Raphson", n["iterations"], f"{n['ms']:.3f}",
                        fmt(n["rows"][-1]["ea"] if n["rows"] else None, 4),
                        fmt(n["order"], 3), fmt(n["true_error"], 3)],
                       ["Secant", s["iterations"], f"{s['ms']:.3f}",
                        fmt(s["rows"][-1]["ea"] if s["rows"] else None, 4),
                        fmt(s["order"], 3), fmt(s["true_error"], 3)],
                   ])
        faster = "Newton-Raphson" if n["iterations"] <= s["iterations"] else "Secant"
        self.note.setText(self.tr.t(
            "m3.note", faster=self.s(faster),
            dexpr=__import__('sympy').sstr(r['dexpr']).replace('**', '^')))
        self.note.setStyleSheet(f"color: {theme.GREEN};")

    # ------------------------------------------------------------------
    def clear_inputs(self):
        self.fx.clear()
        self.x0.clear()
        self.x1.clear()

    def export_name(self) -> str:
        return "open_methods"

    def export_blocks(self):
        r = self.result
        newton = [[x["i"], x["x"], x["fx"], x["dfx"], x["x_new"], x["ea"]]
                  for x in r["newton"]["rows"]]
        secant = [[x["i"], x["x0"], x["x1"], x["fx0"], x["fx1"], x["x_new"], x["ea"]]
                  for x in r["secant"]["rows"]]
        return [
            ("Newton-Raphson", ["i", "x", "f(x)", "f'(x)", "new x", "Ea %"], newton),
            ("Secant", ["i", "x0", "x1", "f(x0)", "f(x1)", "new x", "Ea %"], secant),
            ("Comparison",
             ["Method", "Iterations", "Time (ms)", "Final error", "Order p", "True error"],
             [["Newton-Raphson", r["newton"]["iterations"], r["newton"]["ms"],
               r["newton"]["rows"][-1]["ea"], r["newton"]["order"],
               r["newton"]["true_error"]],
              ["Secant", r["secant"]["iterations"], r["secant"]["ms"],
               r["secant"]["rows"][-1]["ea"], r["secant"]["order"],
               r["secant"]["true_error"]]]),
        ]
