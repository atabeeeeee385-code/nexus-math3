"""audit_i18n.py - find strings that leak the other language into the UI.

Builds the real window offscreen, types real input, solves every module, then
walks every widget plus the matplotlib figures and reports:
  * in Arabic mode: text containing Latin letters (English leak)
  * in English mode: text containing Arabic letters (Arabic leak)
"""
from __future__ import annotations

import os
import re
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_LOGGING_RULES", "*.debug=false")

from PyQt6.QtCore import QEvent
from PyQt6.QtWidgets import (QApplication, QLabel, QPushButton, QTabWidget,
                             QTableWidget, QPlainTextEdit, QLineEdit, QWidget)

import app as appmod

LATIN = re.compile(r"[A-Za-z]")
ARABIC = re.compile(r"[\u0600-\u06FF]")

# strings that are legitimately Latin in the Arabic UI (symbols, tech, keys)
ALLOW = [
    "NEXUS MATH-3", "Python · PyQt6 · SymPy · NumPy · Matplotlib", "CSV",
    "Ctrl+", "f(x)", "f'(x)", "Ea %", "x0", "x1", "x2", "xl", "xu", "Lᵢ",
    "xᵢ", "yᵢ", "R²", "SSE", "RMSE", "NaN", "nan", "inf",
]


def allowed(text: str) -> bool:
    t = text.strip()
    if not t:
        return True
    if t in ALLOW:
        return True
    # pure math / numeric tokens: digits, operators, single latin letters, units
    stripped = re.sub(r"[\d\s\.\,\;\:\+\-\*/\(\)\[\]\|\^=%≈×·−—→←▶⬇■]", "", t)
    stripped = stripped.replace("nan", "").replace("inf", "")
    if not stripped:
        return True
    # a token like "x" or "x0" or "R" alone is fine; words are not
    if len(stripped) <= 2:
        return True
    return False


def texts(widget) -> list[tuple[str, str]]:
    out = []
    if isinstance(widget, QLabel):
        out.append(("label", widget.text()))
    elif isinstance(widget, QPushButton):
        out.append(("button", widget.text()))
    elif isinstance(widget, QTabWidget):
        for i in range(widget.count()):
            out.append(("tab", widget.tabText(i)))
    elif isinstance(widget, QTableWidget):
        for c in range(widget.columnCount()):
            it = widget.horizontalHeaderItem(c)
            if it:
                out.append(("header", it.text()))
    elif isinstance(widget, QPlainTextEdit):
        out.append(("text", widget.toPlainText()))
    elif isinstance(widget, QLineEdit):
        out.append(("field", widget.placeholderText()))
    for child in widget.findChildren(QWidget):
        pass
    return out


def collect(root: QWidget) -> list[tuple[str, str]]:
    out = []
    for w in [root] + root.findChildren(QWidget):
        if not w.isVisible():
            continue
        out.extend(texts(w))
    return out


def figure_texts(mod) -> list[str]:
    out = []
    try:
        for ax in mod.plot.fig.axes:
            out.append(ax.get_title())
            out.append(ax.get_xlabel())
            out.append(ax.get_ylabel())
            leg = ax.get_legend()
            if leg is not None:
                for t in leg.get_texts():
                    out.append(t.get_text())
    except Exception:
        pass
    return [t for t in out if t]


def main():
    qapp = QApplication(sys.argv)
    appmod.apply_theme(qapp)
    win = appmod.NexusWindow()
    win.resize(1480, 920)
    win.show()
    QApplication.processEvents()

    m1 = win.modules[0]
    m1.points.set_values([1, 2, 4, 5], [1, 4, 16, 25]); m1.xq.setText("3")
    m2 = win.modules[1]
    m2.fx.setText("x^3 - 2*x - 5"); m2.xl.setText("2"); m2.xu.setText("3")
    m3 = win.modules[2]
    m3.fx.setText("x^2 - 2"); m3.x0.setText("1"); m3.x1.setText("2")
    m4 = win.modules[3]
    m4.fx.setText("sin(x)"); m4.a.setText("0"); m4.b.setText("3.14159265"); m4.n.setText("10")
    m5 = win.modules[4]
    m5.A.setPlainText("4 -1 0\n-1 4 -1\n0 -1 3"); m5.b.setText("15, 10, 10")
    m6 = win.modules[5]
    m6.A.setPlainText("4 -1 0\n-1 4 -1\n0 -1 3"); m6.b.setText("15, 10, 10")
    m7 = win.modules[6]
    m7.points.set_values([1, 2, 3, 4, 5, 6], [2.1, 4.3, 7.9, 16.2, 31.5, 62.0])

    def sweep(lang: str):
        pattern = ARABIC if lang == "en" else LATIN
        bad = []
        win.show_home()
        QApplication.processEvents()
        bad += [("home", k, t) for k, t in collect(win)]
        for n, mod in enumerate(win.modules, start=1):
            win.show_module(n)
            QApplication.processEvents()
            mod.on_solve()
            QApplication.processEvents()
            QApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete.value)
            QApplication.processEvents()
            for ti in range(mod.tabs.count()):
                mod.tabs.setCurrentIndex(ti)
                QApplication.processEvents()
                bad += [(f"m{n}t{ti}", k, t) for k, t in collect(mod)]
            bad += [(f"m{n}plot", "plot", t) for t in figure_texts(mod)]
        win.show_about()
        QApplication.processEvents()
        bad += [("about", k, t) for k, t in collect(win)]
        seen, hits = set(), []
        for where, kind, t in bad:
            for chunk in str(t).split("\n"):
                c = chunk.strip()
                if not c or c in seen:
                    continue
                if pattern.search(c) and not allowed(c):
                    seen.add(c)
                    hits.append((where, kind, c))
        print(f"\n===== {lang.upper()} mode: {len(hits)} suspicious strings")
        for where, kind, c in hits:
            print(f"  [{where}/{kind}] {c!r}")

    sweep("ar")
    win.toggle_language()
    QApplication.processEvents()
    sweep("en")


if __name__ == "__main__":
    main()
