"""theme.py - the dark theme of NEXUS MATH-3 (one stylesheet, one palette)."""

BG = "#080d19"
PANEL = "#0f1729"
PANEL_2 = "#131d33"
BORDER = "#22304f"
TEXT = "#e8eefb"
MUTED = "#8fa1c0"
ACCENT = "#22d3ee"
ACCENT_2 = "#a78bfa"
GREEN = "#34d399"
AMBER = "#fbbf24"
RED = "#f87171"
PLOT_BG = "#0b1222"
GRID = "#1d2942"

FONT_STACK = '"Segoe UI", "Noto Sans Arabic", "Tahoma", "DejaVu Sans", sans-serif'
MONO_STACK = '"Cascadia Mono", "Consolas", "DejaVu Sans Mono", monospace'

QSS = f"""
* {{
    font-family: {FONT_STACK};
    font-size: 13px;
    color: {TEXT};
}}
QMainWindow, QWidget#Root, QWidget#Page {{
    background: {BG};
}}
QWidget#HomeHolder {{
    background: transparent;
}}
QScrollArea {{
    background: transparent;
    border: none;
}}
QWidget#Sidebar {{
    background: #0a1120;
    border-right: 1px solid {BORDER};
}}
QWidget#TopBar {{
    background: #0a1120;
    border-bottom: 1px solid {BORDER};
}}
QLabel#Brand {{
    font-size: 20px;
    font-weight: 700;
    letter-spacing: 2px;
    color: {TEXT};
}}
QLabel#BrandSub {{
    font-size: 11px;
    color: {MUTED};
}}
QLabel#PageTitle {{
    font-size: 22px;
    font-weight: 700;
}}
QLabel#PageSub {{
    font-size: 12px;
    color: {MUTED};
}}
QLabel#Badge {{
    background: {PANEL_2};
    border: 1px solid {BORDER};
    border-radius: 15px;
    color: {ACCENT};
    font-size: 13px;
    font-weight: 700;
    padding: 6px 14px;
    qproperty-alignment: AlignCenter;
}}
QLabel#Hint {{
    color: {MUTED};
    font-size: 11px;
}}
QLabel#Status {{
    color: {MUTED};
    font-size: 12px;
}}
QLabel#Status[state="error"] {{
    color: {RED};
}}
QLabel#Status[state="ok"] {{
    color: {GREEN};
}}
QLabel#Formula {{
    font-family: {MONO_STACK};
    font-size: 12px;
    color: {ACCENT};
}}
QLabel#FormulaBig {{
    font-family: {MONO_STACK};
    font-size: 13px;
    color: {TEXT};
    background: {PANEL_2};
    border: 1px solid {BORDER};
    border-radius: 8px;
    padding: 8px;
}}
QFrame#Card {{
    background: {PANEL};
    border: 1px solid {BORDER};
    border-radius: 14px;
}}
QFrame#Card:hover {{
    border: 1px solid {ACCENT};
}}
QFrame#Stat {{
    background: {PANEL_2};
    border: 1px solid {BORDER};
    border-radius: 10px;
}}
QLabel#StatLabel {{
    color: {MUTED};
    font-size: 11px;
}}
QLabel#StatValue {{
    font-family: {MONO_STACK};
    font-size: 15px;
    font-weight: 700;
    color: {ACCENT};
}}
QLabel#CardNum {{
    color: {ACCENT_2};
    font-size: 26px;
    font-weight: 800;
}}
QLabel#CardTitle {{
    font-size: 16px;
    font-weight: 700;
}}
QLabel#CardDesc {{
    color: {MUTED};
    font-size: 12px;
}}
QPushButton {{
    background: {PANEL_2};
    border: 1px solid {BORDER};
    border-radius: 9px;
    padding: 8px 14px;
    font-weight: 600;
}}
QPushButton:hover {{
    border-color: {ACCENT};
    background: #17233d;
}}
QPushButton:pressed {{
    background: #0c1424;
}}
QPushButton:disabled {{
    color: #52617c;
    border-color: #1a2439;
    background: #0d1526;
}}
QPushButton#Primary {{
    background: {ACCENT};
    color: #04222b;
    border: none;
    font-weight: 700;
    padding: 10px 18px;
}}
QPushButton#Primary:hover {{
    background: #5ee7fb;
}}
QPushButton#Animate {{
    background: {ACCENT_2};
    color: #170d2e;
    border: none;
    font-weight: 700;
    padding: 10px 18px;
}}
QPushButton#Animate:hover {{
    background: #c4b1ff;
}}
QPushButton#Export {{
    background: transparent;
    border: 1px solid {GREEN};
    color: {GREEN};
}}
QPushButton#Export:hover {{
    background: #10281f;
}}
QPushButton#Nav {{
    text-align: left;
    background: transparent;
    border: none;
    border-radius: 9px;
    padding: 9px 12px;
    color: {MUTED};
    font-weight: 500;
}}
QPushButton#Nav:hover {{
    background: {PANEL_2};
    color: {TEXT};
}}
QPushButton#Nav[active="true"] {{
    background: #14203a;
    color: {ACCENT};
    font-weight: 700;
}}
QPushButton#Lang {{
    background: {PANEL_2};
    border: 1px solid {ACCENT};
    color: {ACCENT};
    font-weight: 700;
    padding: 6px 16px;
}}
QLineEdit, QPlainTextEdit, QSpinBox {{
    background: #0b1424;
    border: 1px solid {BORDER};
    border-radius: 8px;
    padding: 7px 9px;
    selection-background-color: {ACCENT};
    selection-color: #04222b;
}}
QLineEdit:focus, QPlainTextEdit:focus {{
    border: 1px solid {ACCENT};
}}
QLineEdit[bad="true"] {{
    border: 1px solid {RED};
}}
QPlainTextEdit {{
    font-family: {MONO_STACK};
}}
QTabWidget::pane {{
    border: 1px solid {BORDER};
    border-radius: 12px;
    background: {PANEL};
    top: -1px;
}}
QTabBar::tab {{
    background: transparent;
    color: {MUTED};
    padding: 9px 18px;
    margin-right: 2px;
    border: 1px solid transparent;
    border-top-left-radius: 9px;
    border-top-right-radius: 9px;
    font-weight: 600;
}}
QTabBar::tab:selected {{
    background: {PANEL};
    color: {ACCENT};
    border: 1px solid {BORDER};
    border-bottom-color: {PANEL};
}}
QTabBar::tab:hover {{
    color: {TEXT};
}}
QTableWidget {{
    background: {PANEL};
    alternate-background-color: #0c1425;
    gridline-color: {GRID};
    border: 1px solid {BORDER};
    border-radius: 10px;
    font-family: {MONO_STACK};
    font-size: 12px;
}}
QTableWidget::item {{
    padding: 4px 6px;
}}
QTableWidget::item:selected {{
    background: #1b2a47;
    color: {TEXT};
}}
QHeaderView::section {{
    background: #16203a;
    color: {MUTED};
    border: none;
    border-right: 1px solid {GRID};
    border-bottom: 1px solid {GRID};
    padding: 6px 8px;
    font-weight: 700;
    font-size: 11px;
}}
QScrollBar:vertical {{
    background: transparent;
    width: 10px;
    margin: 2px;
}}
QScrollBar::handle:vertical {{
    background: #22304f;
    border-radius: 5px;
    min-height: 24px;
}}
QScrollBar::handle:vertical:hover {{
    background: #2e4168;
}}
QScrollBar::add-line, QScrollBar::sub-line {{
    height: 0px;
}}
QScrollBar:horizontal {{
    background: transparent;
    height: 10px;
}}
QScrollBar::handle:horizontal {{
    background: #22304f;
    border-radius: 5px;
    min-width: 24px;
}}
QSplitter::handle {{
    background: transparent;
}}
QToolTip {{
    background: {PANEL_2};
    color: {TEXT};
    border: 1px solid {ACCENT};
    padding: 4px;
}}
"""
