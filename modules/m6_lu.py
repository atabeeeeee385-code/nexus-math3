"""modules/m6_lu.py - LU decomposition with row pivoting, animated on a heatmap."""

from __future__ import annotations

import numpy as np
from PyQt6.QtWidgets import QGridLayout, QLabel, QVBoxLayout, QWidget

import core
import theme
from base import BaseModule
from widgets import StatsRow, fill_table, fmt


class LUModule(BaseModule):
    number = 6
    title_key = "m6_title"
    sub_key = "m6_sub"
    desc_key = "m6_desc"

    def plot_cols(self) -> int:
        return 2

    def build_inputs(self):
        self.A = self.add_text_field("in.matrix", "4 -1 0\n-1 4 -1\n0 -1 3", height=96)
        self.b = self.add_field("in.vector", "15, 10, 10")

    def build_pages(self):
        self.tbl_steps = self.add_table(
            self.iter_layout, self.s(["step", "operation", "value"]), height=380)

        self.stats = StatsRow(self.tr)
        self.cmp_layout.addWidget(self.stats)

        holder = QWidget()
        grid = QGridLayout(holder)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setHorizontalSpacing(14)
        grid.setVerticalSpacing(4)
        self.matrix_labels = {}
        for col, (key, name) in enumerate((("m6.L", "L"), ("m6.U", "U"), ("m6.P", "P"))):
            head = QLabel()
            head.setObjectName("StatLabel")
            self.tr.bind(head, key)
            body = QLabel("—")
            body.setObjectName("FormulaBig")
            body.setMinimumWidth(150)
            grid.addWidget(head, 0, col)
            grid.addWidget(body, 1, col)
            self.matrix_labels[name] = body
        self.cmp_layout.addWidget(holder)

        self.solution = QLabel("—")
        self.solution.setObjectName("FormulaBig")
        self.solution.setWordWrap(True)
        self.cmp_layout.addWidget(self.solution)
        self.cmp_layout.addStretch(1)

    # ------------------------------------------------------------------
    def compute(self):
        A = core.parse_matrix(self.A.toPlainText(), "A")
        b = core.parse_number_list(self.b.text(), "b")
        return core.lu_decompose(A, b)

    def frame_count(self) -> int:
        return len(self.result["steps"]) if self.result else 0

    # ------------------------------------------------------------------
    def draw(self, step):
        r = self.result
        if r is None:
            return
        ax_u, ax_l = self.plot.reset(), self.plot.axes[1]
        n = r["n"]
        steps = r["steps"]
        idx = len(steps) if step is None else max(0, min(step, len(steps)))

        # rebuild the intermediate L and U exactly as they were after `idx` steps
        U = r["A"].copy()
        L = np.eye(n)
        P = np.eye(n)
        done = 0
        k = 0
        while done < idx and k < n - 1:
            piv = int(np.argmax(np.abs(U[k:, k]))) + k
            if abs(U[piv, k]) < 1e-14:
                break
            if piv != k:
                U[[k, piv], :] = U[[piv, k], :]
                P[[k, piv], :] = P[[piv, k], :]
                if k > 0:
                    L[[k, piv], :k] = L[[piv, k], :k]
                done += 1
                if done >= idx:
                    break
            for i in range(k + 1, n):
                m = U[i, k] / U[k, k]
                L[i, k] = m
                U[i, k:] = U[i, k:] - m * U[k, k:]
                done += 1
                if done >= idx:
                    break
            k += 1
        if step is None:
            U, L, P = r["U"], r["L"], r["P"]

        for ax, M, title, cmap in ((ax_u, U, "U — after elimination", "cividis"),
                                   (ax_l, L, "L — multipliers", "cividis")):
            ax.clear()
            im = ax.imshow(M, cmap=cmap, aspect="auto")
            ax.set_xticks(range(n))
            ax.set_yticks(range(n))
            ax.set_xticklabels([str(i + 1) for i in range(n)], color=theme.MUTED)
            ax.set_yticklabels([str(i + 1) for i in range(n)], color=theme.MUTED)
            for i in range(n):
                for j in range(n):
                    val = M[i, j]
                    r, g, b, _ = im.cmap(im.norm(val))
                    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
                    color = "#0a1020" if lum > 0.55 else "#f2f6ff"
                    ax.text(j, i, f"{val:.2f}", ha="center", va="center",
                            fontsize=9, color=color, fontweight="bold")
            ax.set_title(self.p(title) +
                         ("" if step is None else
                          f" — {self.p('step')} {idx}/{len(steps)}"),
                         fontsize=10)
            ax.grid(False)
        self.plot.render_all()

    # ------------------------------------------------------------------
    def refresh_tables(self):
        r = self.result
        if r is None:
            return
        rows = []
        for i, st in enumerate(r["steps"], start=1):
            if st["kind"] == "swap":
                rows.append([i, self.tr.t("m6.swap", k=st["k"], p=st["pivot"]), "—"])
            else:
                rows.append([i, f"R{st['row']} ← R{st['row']} − m·R{st['k']}",
                             fmt(st["multiplier"], 6)])
        fill_table(self.tbl_steps, self.s(["step", "operation", "value"]), rows)

        self.matrix_labels["L"].setText(_matrix_text(r["L"]))
        self.matrix_labels["U"].setText(_matrix_text(r["U"]))
        self.matrix_labels["P"].setText(_matrix_text(r["P"]))
        self.solution.setText(
            "y  = [" + ", ".join(fmt(v, 8) for v in r["y"]) + "]\n"
            "x  = [" + ", ".join(fmt(v, 8) for v in r["x"]) + "]")

        self.stats.set_items([
            ("m6.det", fmt(r["det"], 8)),
            ("m6.swaps", r["swaps"]),
            ("m6.check", fmt(r["residual"], 3)),
            ("lbl.iterations", len(r["steps"])),
        ])

    # ------------------------------------------------------------------
    def clear_inputs(self):
        self.A.clear()
        self.b.clear()

    def export_name(self) -> str:
        return "lu_decomposition"

    def export_blocks(self):
        r = self.result
        blocks = [
            ("L", [f"col {j + 1}" for j in range(r["n"])], r["L"].tolist()),
            ("U", [f"col {j + 1}" for j in range(r["n"])], r["U"].tolist()),
            ("P", [f"col {j + 1}" for j in range(r["n"])], r["P"].tolist()),
            ("Steps", ["step", "operation", "value"],
             [[i, st["kind"], st.get("multiplier", st.get("pivot"))]
              for i, st in enumerate(r["steps"], start=1)]),
            ("Solution", ["item", "value"],
             [["y"] + list(r["y"]), ["x"] + list(r["x"]),
              ["det", r["det"]], ["residual", r["residual"]]]),
        ]
        return blocks


def _matrix_text(M) -> str:
    return "\n".join("  ".join(f"{v:8.3f}" for v in row) for row in M)
