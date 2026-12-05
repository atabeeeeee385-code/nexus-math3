"""
shoot.py - take the project screenshots without a real display.

    python shoot.py [output_dir]

It builds the real widgets, types real input into them, presses SOLVE through
the same code path a user does, and saves PNGs of the result.
"""

from __future__ import annotations

import os
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_LOGGING_RULES", "*.debug=false")

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QApplication, QWidget

import app as appmod

OUT = sys.argv[1] if len(sys.argv) > 1 else "shots"


def grab(widget: QWidget, name: str):
    os.makedirs(OUT, exist_ok=True)
    widget.repaint()
    QApplication.processEvents()
    pix = widget.grab()
    path = os.path.join(OUT, name)
    pix.save(path)
    print("saved", path, "widget", widget.size().width(), "x", widget.size().height(),
          "-> pix", pix.width(), "x", pix.height())


def set_points(module, xs, ys):
    module.points.set_values(xs, ys)


def main():
    qapp = QApplication(sys.argv)
    appmod.apply_theme(qapp)
    win = appmod.NexusWindow()
    win.resize(1480, 920)
    win.show()
    QApplication.processEvents()

    # 1 - splash
    splash = appmod.SplashScreen(win.tr)
    splash.show()
    splash.bar.setValue(72)
    QApplication.processEvents()
    grab(splash, "01_splash_ar.png")
    splash.close()

    # 2 - module menu
    win.show_home()
    QApplication.processEvents()
    grab(win, "02_module_menu_ar.png")

    # 3 - each module, solved, plot tab + iterations tab
    recipes = {}

    m1 = win.modules[0]
    set_points(m1, [1, 2, 4, 5], [1, 4, 16, 25])
    m1.xq.setText("3")
    recipes[1] = m1

    m2 = win.modules[1]
    m2.fx.setText("x^3 - 2*x - 5")
    m2.xl.setText("2")
    m2.xu.setText("3")
    recipes[2] = m2

    m3 = win.modules[2]
    m3.fx.setText("x^2 - 2")
    m3.x0.setText("1")
    m3.x1.setText("2")
    recipes[3] = m3

    m4 = win.modules[3]
    m4.fx.setText("sin(x)")
    m4.a.setText("0")
    m4.b.setText("3.14159265")
    m4.n.setText("10")
    recipes[4] = m4

    m5 = win.modules[4]
    m5.A.setPlainText("4 -1 0\n-1 4 -1\n0 -1 3")
    m5.b.setText("15, 10, 10")
    recipes[5] = m5

    m6 = win.modules[5]
    m6.A.setPlainText("4 -1 0\n-1 4 -1\n0 -1 3")
    m6.b.setText("15, 10, 10")
    recipes[6] = m6

    m7 = win.modules[6]
    set_points(m7, [1, 2, 3, 4, 5, 6], [2.1, 4.3, 7.9, 16.2, 31.5, 62.0])
    recipes[7] = m7

    shots = [(1, "03_m1_interpolation"), (2, "04_m2_bisection"),
             (3, "05_m3_open_methods"), (4, "06_m4_integration"),
             (5, "07_m5_linear_systems"), (6, "08_m6_lu"),
             (7, "09_m7_curve_fitting")]
    for number, name in shots:
        mod = recipes[number]
        win.show_module(number)
        QApplication.processEvents()
        mod.on_solve()
        QApplication.processEvents()
        mod.tabs.setCurrentIndex(0)
        QApplication.processEvents()
        grab(win, f"{name}_plot.png")
        mod.tabs.setCurrentIndex(1)
        QApplication.processEvents()
        grab(win, f"{name}_iterations.png")
        if mod.solved:
            print("   ", name, "frames:", mod.frames, "status:", mod.status.text())

    # 4 - module 3 comparison + steps tabs
    win.show_module(3)
    m3.tabs.setCurrentIndex(2)
    QApplication.processEvents()
    grab(win, "10_m3_comparison.png")
    m3.tabs.setCurrentIndex(3)
    QApplication.processEvents()
    grab(win, "11_m3_steps.png")

    # 5 - about in Arabic
    win.show_about()
    QApplication.processEvents()
    grab(win, "12_about_ar.png")

    # 6 - animation mid-way on module 4
    win.show_module(4)
    m4.tabs.setCurrentIndex(0)
    m4.draw(4)
    QApplication.processEvents()
    grab(win, "13_m4_animation_midway.png")

    # 7 - English UI
    win.toggle_language()
    win.show_home()
    QApplication.processEvents()
    grab(win, "14_module_menu_en.png")
    win.show_module(3)
    m3.tabs.setCurrentIndex(0)
    QApplication.processEvents()
    grab(win, "15_m3_en.png")
    m3.tabs.setCurrentIndex(2)
    QApplication.processEvents()
    grab(win, "17_m3_en_comparison.png")
    win.show_about()
    QApplication.processEvents()
    grab(win, "16_about_en.png")

    print("done")


if __name__ == "__main__":
    main()
