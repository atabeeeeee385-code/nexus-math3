"""
app.py - NEXUS MATH-3.

Run with:  python app.py

Shell: splash screen -> main window with a sidebar, a module menu of seven
independent topics, and an About page.  Arabic / English switch at the top right.
"""

from __future__ import annotations

import sys

from PyQt6.QtCore import QSize, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QColor, QFont, QKeySequence, QPalette, QShortcut
from PyQt6.QtWidgets import (
    QApplication,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

import config
import theme
from i18n import Translator
from modules import MODULE_CLASSES


# ---------------------------------------------------------------------------
# splash
# ---------------------------------------------------------------------------
class SplashScreen(QWidget):
    finished = pyqtSignal()

    def __init__(self, tr: Translator):
        super().__init__()
        self.tr = tr
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint |
                            Qt.WindowType.WindowStaysOnTopHint |
                            Qt.WindowType.SplashScreen)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, False)
        self.setFixedSize(760, 440)
        self.setStyleSheet(f"""
            QWidget#SplashBody {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #0a1224, stop:0.55 #0d1830, stop:1 #131033);
                border: 1px solid {theme.BORDER};
                border-radius: 18px;
            }}
        """)

        body = QWidget(self)
        body.setObjectName("SplashBody")
        body.setGeometry(0, 0, 760, 440)
        lay = QVBoxLayout(body)
        lay.setContentsMargins(44, 38, 44, 30)
        lay.setSpacing(6)

        word_holder = QWidget()
        word_holder.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        word = QHBoxLayout(word_holder)
        word.setContentsMargins(0, 0, 0, 0)
        word.setSpacing(12)
        nexus = QLabel("NEXUS")
        nexus.setStyleSheet(f"color: {theme.ACCENT}; font-size: 46px; font-weight: 800;"
                            " letter-spacing: 10px;")
        math = QLabel("MATH-3")
        math.setStyleSheet(f"color: {theme.ACCENT_2}; font-size: 46px; font-weight: 800;"
                           " letter-spacing: 4px;")
        word.addWidget(nexus)
        word.addWidget(math)
        word.addStretch(1)
        lay.addWidget(word_holder)

        self.tagline = QLabel()
        self.tagline.setStyleSheet(f"color: {theme.TEXT}; font-size: 15px;")
        self.tr.bind(self.tagline, "app.tagline")
        lay.addWidget(self.tagline)

        line = QFrame()
        line.setFixedHeight(1)
        line.setStyleSheet(f"background: {theme.BORDER};")
        lay.addSpacing(14)
        lay.addWidget(line)
        lay.addSpacing(14)

        lang = self.tr.lang
        uni = QLabel(f"{config.UNIVERSITY[lang]} — {config.FACULTY[lang]}")
        uni.setStyleSheet(f"color: {theme.TEXT}; font-size: 15px; font-weight: 600;")
        lay.addWidget(uni)
        course = QLabel(f"{config.COURSE[lang]}   ·   {config.VERSION}")
        course.setStyleSheet(f"color: {theme.MUTED}; font-size: 12px;")
        lay.addWidget(course)
        sup = QLabel(f"{self.tr.t('splash.super')} " +
                     "  &  ".join(s[lang] for s in config.SUPERVISORS))
        sup.setStyleSheet(f"color: {theme.MUTED}; font-size: 12px;")
        lay.addWidget(sup)

        lay.addStretch(1)
        self.bar = QProgressBar()
        self.bar.setRange(0, 100)
        self.bar.setValue(0)
        self.bar.setTextVisible(False)
        self.bar.setFixedHeight(6)
        self.bar.setStyleSheet(f"""
            QProgressBar {{ background: #0a1120; border: 1px solid {theme.BORDER};
                            border-radius: 3px; }}
            QProgressBar::chunk {{ background: {theme.ACCENT}; border-radius: 3px; }}
        """)
        lay.addWidget(self.bar)
        self.loading = QLabel()
        self.loading.setStyleSheet(f"color: {theme.MUTED}; font-size: 11px;")
        self.tr.bind(self.loading, "splash.loading")
        lay.addWidget(self.loading)

        self._value = 0
        self.timer = QTimer(self)
        self.timer.setInterval(28)
        self.timer.timeout.connect(self._tick)

    def start(self):
        self.timer.start()

    def _tick(self):
        self._value += 3
        self.bar.setValue(min(self._value, 100))
        if self._value >= 118:
            self.timer.stop()
            self.finished.emit()

    def mousePressEvent(self, event):  # click to skip
        self.timer.stop()
        self.finished.emit()

    def center_on_screen(self):
        screen = QApplication.primaryScreen()
        if screen:
            geo = screen.availableGeometry()
            self.move(geo.center().x() - self.width() // 2,
                      geo.center().y() - self.height() // 2)


# ---------------------------------------------------------------------------
# home / module menu
# ---------------------------------------------------------------------------
class HomePage(QWidget):
    def __init__(self, window: "NexusWindow"):
        super().__init__()
        self.window_ref = window
        self.tr = window.tr
        root = QVBoxLayout(self)
        root.setContentsMargins(28, 22, 28, 22)
        root.setSpacing(6)

        title = QLabel()
        title.setObjectName("PageTitle")
        self.tr.bind(title, "home.title")
        sub = QLabel()
        sub.setObjectName("PageSub")
        sub.setWordWrap(True)
        self.tr.bind(sub, "home.sub")
        root.addWidget(title)
        root.addWidget(sub)
        root.addSpacing(14)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        holder = QWidget()
        holder.setObjectName("HomeHolder")
        grid = QGridLayout(holder)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(14)
        self.cards = []
        for i, cls in enumerate(MODULE_CLASSES):
            card = self._make_card(i + 1, cls)
            grid.addWidget(card, i // 3, i % 3)
            self.cards.append(card)
        for c in range(3):
            grid.setColumnStretch(c, 1)
        grid.setRowStretch(3, 1)
        scroll.setWidget(holder)
        root.addWidget(scroll, 1)

    def _make_card(self, number: int, cls) -> QFrame:
        card = QFrame()
        card.setObjectName("Card")
        card.setFixedHeight(182)
        card.setCursor(Qt.CursorShape.PointingHandCursor)
        lay = QVBoxLayout(card)
        lay.setContentsMargins(16, 12, 16, 12)
        lay.setSpacing(4)

        head = QHBoxLayout()
        num = QLabel(f"{number:02d}")
        num.setObjectName("CardNum")
        head.addWidget(num)
        head.addStretch(1)
        title = QLabel()
        title.setObjectName("CardTitle")
        title.setWordWrap(True)
        self.tr.bind(title, cls.title_key)
        lay.addLayout(head)
        lay.addWidget(title)

        sub = QLabel()
        sub.setObjectName("PageSub")
        sub.setWordWrap(True)
        self.tr.bind(sub, cls.sub_key)
        lay.addWidget(sub)

        lay.addStretch(1)

        btn = QPushButton()
        btn.setObjectName("Primary")
        self.tr.bind(btn, "btn.open")
        btn.clicked.connect(lambda _=False, n=number: self.window_ref.show_module(n))
        lay.addWidget(btn)

        card.mousePressEvent = lambda ev, n=number: self.window_ref.show_module(n)
        return card


# ---------------------------------------------------------------------------
# about
# ---------------------------------------------------------------------------
class AboutPage(QWidget):
    def __init__(self, window: "NexusWindow"):
        super().__init__()
        self.tr = window.tr
        root = QVBoxLayout(self)
        root.setContentsMargins(28, 22, 28, 22)
        root.setSpacing(12)

        title = QLabel()
        title.setObjectName("PageTitle")
        self.tr.bind(title, "about.title")
        root.addWidget(title)

        body = QHBoxLayout()
        body.setSpacing(16)

        left = QFrame()
        left.setObjectName("Card")
        lv = QVBoxLayout(left)
        lv.setContentsMargins(20, 18, 20, 18)
        lv.setSpacing(8)

        idea = QLabel()
        idea.setWordWrap(True)
        idea.setStyleSheet(f"color: {theme.TEXT}; font-size: 13px;")
        self.tr.bind(idea, "about.idea")
        lv.addWidget(idea)
        offline = QLabel()
        offline.setWordWrap(True)
        offline.setStyleSheet(f"color: {theme.GREEN}; font-size: 12px;")
        self.tr.bind(offline, "about.offline")
        lv.addWidget(offline)
        lv.addSpacing(10)

        def fact(key: str, value_fn):
            row = QHBoxLayout()
            k = QLabel()
            k.setObjectName("StatLabel")
            self.tr.bind(k, key)
            k.setFixedWidth(90)
            v = QLabel(value_fn(self.tr.lang))
            v.setWordWrap(True)
            row.addWidget(k)
            row.addWidget(v, 1)
            lv.addLayout(row)
            self._facts.append((v, value_fn))

        self._facts: list = []
        fact("about.uni", lambda lg: f"{config.UNIVERSITY[lg]} — {config.FACULTY[lg]}")
        fact("about.course", lambda lg: config.COURSE[lg])
        fact("about.super", lambda lg: "  &  ".join(s[lg] for s in config.SUPERVISORS))
        fact("about.tech", lambda lg: "Python · PyQt6 · SymPy · NumPy · Matplotlib")
        fact("about.version", lambda lg: config.VERSION)
        lv.addSpacing(8)
        shortcuts = QLabel()
        shortcuts.setObjectName("Hint")
        shortcuts.setWordWrap(True)
        self.tr.bind(shortcuts, "about.shortcuts_body")
        lv.addWidget(shortcuts)
        lv.addStretch(1)
        body.addWidget(left, 1)

        right = QFrame()
        right.setObjectName("Card")
        rv = QVBoxLayout(right)
        rv.setContentsMargins(20, 18, 20, 18)
        rv.setSpacing(10)
        team_head = QLabel()
        team_head.setObjectName("PageSub")
        self.tr.bind(team_head, "about.team")
        rv.addWidget(team_head)
        self._team_labels: list = []
        for member in config.TEAM:
            row = QFrame()
            row.setObjectName("Stat")
            rl = QHBoxLayout(row)
            rl.setContentsMargins(12, 8, 12, 8)
            name = QLabel(member[self.tr.lang])
            name.setStyleSheet("font-size: 13px; font-weight: 600;")
            role = QLabel(member["role_" + self.tr.lang])
            role.setStyleSheet(f"color: {theme.ACCENT if member['role_en'] == 'Team leader' else theme.MUTED};"
                               " font-size: 11px;")
            rl.addWidget(name, 1)
            rl.addWidget(role)
            rv.addWidget(row)
            self._team_labels.append((name, role, member))
        rv.addStretch(1)
        body.addWidget(right, 1)

        root.addLayout(body, 1)

    # ------------------------------------------------------------------
    def retranslate(self):
        lang = self.tr.lang
        for lab, fn in self._facts:
            lab.setText(fn(lang))
        for name, role, member in self._team_labels:
            name.setText(member[lang])
            role.setText(member["role_" + lang])


# ---------------------------------------------------------------------------
# main window
# ---------------------------------------------------------------------------
class NexusWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.tr = Translator("ar")
        self.setWindowTitle(f"{config.APP_NAME} — {config.UNIVERSITY['en']}")
        self.resize(1480, 920)
        self.setMinimumSize(1180, 760)

        root = QWidget()
        root.setObjectName("Root")
        self.setCentralWidget(root)
        outer = QHBoxLayout(root)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # ---------------- sidebar
        sidebar = QWidget()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(238)
        sv = QVBoxLayout(sidebar)
        sv.setContentsMargins(14, 18, 14, 14)
        sv.setSpacing(4)

        brand = QLabel("NEXUS MATH-3")
        brand.setObjectName("Brand")
        brand.setStyleSheet(f"color: {theme.ACCENT}; font-size: 17px; font-weight: 800;"
                            " letter-spacing: 1px;")
        sv.addWidget(brand)
        brand_sub = QLabel()
        brand_sub.setObjectName("BrandSub")
        brand_sub.setWordWrap(True)
        self.tr.bind(brand_sub, "app.tagline")
        sv.addWidget(brand_sub)
        sv.addSpacing(16)

        self.nav_buttons: dict[int, QPushButton] = {}
        self.nav_home = self._nav_button(sv, 0)
        self.nav_home.clicked.connect(self.show_home)
        self.nav_home.setProperty("active", "true")
        for i in range(1, 8):
            btn = self._nav_button(sv, i)
            btn.clicked.connect(lambda _=False, n=i: self.show_module(n))
            self.nav_buttons[i] = btn
        sv.addSpacing(10)
        self.nav_about = self._nav_button(sv, 8)
        self.nav_about.clicked.connect(self.show_about)
        sv.addStretch(1)

        self.footer = QLabel(self.tr.t("app.footer", v=config.VERSION))
        self.footer.setStyleSheet(f"color: {theme.MUTED}; font-size: 10px;")
        sv.addWidget(self.footer)
        outer.addWidget(sidebar)

        # ---------------- right column
        right = QWidget()
        right.setObjectName("Page")
        rv = QVBoxLayout(right)
        rv.setContentsMargins(0, 0, 0, 0)
        rv.setSpacing(0)

        topbar = QWidget()
        topbar.setObjectName("TopBar")
        topbar.setFixedHeight(52)
        th = QHBoxLayout(topbar)
        th.setContentsMargins(22, 0, 22, 0)
        self.crumb = QLabel()
        self.crumb.setStyleSheet(f"color: {theme.MUTED}; font-size: 12px;")
        th.addWidget(self.crumb)
        th.addStretch(1)
        self.btn_lang = QPushButton()
        self.btn_lang.setObjectName("Lang")
        self.tr.bind(self.btn_lang, "lang.switch")
        self.btn_lang.clicked.connect(self.toggle_language)
        th.addWidget(self.btn_lang)
        rv.addWidget(topbar)

        self.stack = QStackedWidget()
        rv.addWidget(self.stack, 1)
        outer.addWidget(right, 1)

        self.home = HomePage(self)
        self.stack.addWidget(self.home)
        self.modules = []
        for cls in MODULE_CLASSES:
            mod = cls(self)
            self.modules.append(mod)
            self.stack.addWidget(mod)
        self.about = AboutPage(self)
        self.stack.addWidget(self.about)

        self._update_nav_texts()
        self.show_home()
        self._install_shortcuts()

    # ------------------------------------------------------------------
    def _nav_button(self, layout, index: int) -> QPushButton:
        btn = QPushButton()
        btn.setObjectName("Nav")
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        layout.addWidget(btn)
        return btn

    def _update_nav_texts(self):
        self.nav_home.setText(self.tr.t("nav.home"))
        for i, cls in enumerate(MODULE_CLASSES, start=1):
            self.nav_buttons[i].setText(f"{i:02d}   {self.tr.t(cls.title_key)}")
        self.nav_about.setText(self.tr.t("nav.about"))
        self.footer.setText(self.tr.t("app.footer", v=config.VERSION))
        self.setWindowTitle(f"{config.APP_NAME} — {config.UNIVERSITY[self.tr.lang]}")

    def _set_active(self, index: int):
        for i, btn in self.nav_buttons.items():
            btn.setProperty("active", "true" if i == index else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)
        for btn, idx in ((self.nav_home, 0), (self.nav_about, 8)):
            btn.setProperty("active", "true" if idx == index else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    # ------------------------------------------------------------------
    def show_home(self):
        self.stack.setCurrentIndex(0)
        self.crumb.setText(self.tr.t("nav.modules"))
        self._set_active(0)

    def show_module(self, number: int):
        self.stack.setCurrentIndex(number)
        self.crumb.setText(
            f"{self.tr.t('nav.modules')}  ›  {number:02d}  "
            f"{self.tr.t(MODULE_CLASSES[number - 1].title_key)}")
        self._set_active(number)

    def show_about(self):
        self.stack.setCurrentIndex(8)
        self.crumb.setText(self.tr.t("nav.about"))
        self._set_active(8)

    def current_module(self):
        idx = self.stack.currentIndex()
        return self.modules[idx - 1] if 1 <= idx <= 7 else None

    # ------------------------------------------------------------------
    def toggle_language(self):
        lang = "en" if self.tr.is_ar() else "ar"
        self.tr.set_language(lang)
        direction = (Qt.LayoutDirection.LeftToRight if lang == "en"
                     else Qt.LayoutDirection.RightToLeft)
        QApplication.instance().setLayoutDirection(direction)
        self._update_nav_texts()
        self.about.retranslate()
        for mod in self.modules:
            mod.retranslate()
        idx = self.stack.currentIndex()
        if idx == 0:
            self.crumb.setText(self.tr.t("nav.modules"))
        elif idx == 8:
            self.crumb.setText(self.tr.t("nav.about"))
        else:
            self.show_module(idx)

    def _install_shortcuts(self):
        for seq, slot in (
            ("Ctrl+Return", self._solve_current),
            ("Ctrl+L", self.toggle_language),
            ("Ctrl+H", self.show_home),
        ):
            sc = QShortcut(QKeySequence(seq), self)
            sc.activated.connect(slot)
        for i in range(1, 8):
            sc = QShortcut(QKeySequence(f"Ctrl+{i}"), self)
            sc.activated.connect(lambda n=i: self.show_module(n))

    def _solve_current(self):
        mod = self.current_module()
        if mod is not None:
            mod.on_solve()


# ---------------------------------------------------------------------------
# entry point
# ---------------------------------------------------------------------------
def apply_theme(app: QApplication):
    app.setStyle("Fusion")
    pal = QPalette()
    pal.setColor(QPalette.ColorRole.Window, QColor(theme.BG))
    pal.setColor(QPalette.ColorRole.WindowText, QColor(theme.TEXT))
    pal.setColor(QPalette.ColorRole.Base, QColor(theme.PANEL))
    pal.setColor(QPalette.ColorRole.AlternateBase, QColor("#0c1425"))
    pal.setColor(QPalette.ColorRole.Text, QColor(theme.TEXT))
    pal.setColor(QPalette.ColorRole.Button, QColor(theme.PANEL_2))
    pal.setColor(QPalette.ColorRole.ButtonText, QColor(theme.TEXT))
    pal.setColor(QPalette.ColorRole.Highlight, QColor(theme.ACCENT))
    pal.setColor(QPalette.ColorRole.HighlightedText, QColor("#04222b"))
    pal.setColor(QPalette.ColorRole.ToolTipBase, QColor(theme.PANEL_2))
    pal.setColor(QPalette.ColorRole.ToolTipText, QColor(theme.TEXT))
    app.setPalette(pal)
    app.setStyleSheet(theme.QSS)
    font = QFont("Segoe UI")
    font.setPointSize(10)
    app.setFont(font)
    app.setLayoutDirection(Qt.LayoutDirection.RightToLeft)


def run():
    app = QApplication(sys.argv)
    apply_theme(app)
    window = NexusWindow()
    splash = SplashScreen(window.tr)
    splash.center_on_screen()
    splash.show()

    def enter():
        splash.finished.disconnect(enter)
        splash.close()
        window.show()

    splash.finished.connect(enter)
    splash.start()
    return app.exec()


if __name__ == "__main__":
    sys.exit(run())
