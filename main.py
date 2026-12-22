import sys
from pathlib import Path

from PySide6.QtCore import QDir, QLockFile, QPoint, Qt, QTimer, QUrl
from PySide6.QtGui import QDesktopServices, QIcon, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPlainTextEdit,
    QSystemTrayIcon,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

import font_install as fonts
from floating_bar import Bar, button, guide
from ime_engine import IME, LANG, LAYOUTS, SCRIPTS, Converter, focus
from windows_profiles import Switcher

STYLE = """
QWidget {font: 9pt "Segoe UI"; color:#203550; background:#f5f7fa}
QLabel {background:transparent}
QLabel#title {font: 600 14pt "Segoe UI";color:#14385b}
QLabel#preview {font: 12pt "Nirmala UI";padding:2px 5px;color:#124f75;background:#edf5fc}
QPushButton,QComboBox {border:1px solid #c5d1dc;border-radius:3px;padding:4px 8px;background:white}
QPushButton:hover {background:#e5f1fc;border-color:#87afd3}
QPushButton:pressed {background:#cbe4fa}
QPushButton#accent {background:#165788;color:white;border-color:#165788}
QPushButton#accent:hover {background:#10466e}
QPlainTextEdit {font:13pt "Nirmala UI";background:white;border:1px solid #c9d5de;border-radius:3px;padding:7px}
QPlainTextEdit:focus,QComboBox:focus {border:1px solid #3677b0}
QTabWidget::pane {border:0}
QTabBar::tab {padding:7px 10px;background:#e8eef5;border-bottom:2px solid transparent}
QTabBar::tab:selected {color:#124972;background:white;border-bottom:2px solid #165788}
QTabBar::tab:hover {background:#eef6fc}
QWidget#panel {background:white;border:1px solid #adbdcb}
QWidget#panel QPushButton {background:white;border:none;border-radius:2px;padding:2px 5px;color:#203850}
QWidget#panel QPushButton:hover {background:#e3effa;color:#103b62}
QWidget#panel QPushButton:pressed {background:#c9e1f7}
QWidget#panel QPushButton[chosen="true"] {background:#e0effc;color:#104f81;font-weight:600}
QWidget#panel QPushButton[chosen="true"]:hover {background:#cde5fa}
QWidget#panel QLabel#divider {background:#cedae4}
QWidget#panel QLabel#grip {color:#63788a}
QWidget#panel QPushButton#key {border:1px solid #d7e1ea;font:11pt "Nirmala UI"}
"""
FORMATS = {
    "Unicode (Mangal)": "devanagari",
    "Kruti Dev 010": "krutidev",
    "Chanakya": "chanakya",
    **{("Odia" if s == "oriya" else s.title()): s for s in list(SCRIPTS.values())[1:]},
}


def row(box, *items):
    line = QHBoxLayout()
    for item in items:
        if item is None:
            line.addStretch()
        else:
            line.addWidget(item)
    box.addLayout(line)


def primary(text, fn):
    b = button(text, fn)
    b.setObjectName("accent")
    return b


def combo(items):
    b = QComboBox()
    b.addItems(list(items))
    return b


def icon():
    return QIcon(str(fonts.ROOT / "UniLipi.ico"))


class Dashboard(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("UniLipi All-in-One   •   4.0 Ultimate")
        self.resize(890, 578)
        header = QWidget()
        header.setObjectName("masthead")
        header.setStyleSheet("#masthead {background:white;border-bottom:2px solid #10345e}")
        strip = QHBoxLayout(header)
        strip.setContentsMargins(14, 4, 14, 4)
        wordmark = QLabel()
        wordmark.setPixmap(
            QPixmap(str(fonts.ROOT / "UniLipi-Logo.png")).scaledToHeight(
                44, Qt.SmoothTransformation
            )
        )
        strip.addWidget(wordmark)
        strip.addStretch()
        credit = QLabel(
            '<b>Developed by Lomash Rishi</b><br><a style="color:#185985" href="mailto:devrx200@gmail.com">devrx200@gmail.com</a>'
        )
        credit.setOpenExternalLinks(True)
        strip.addWidget(credit)
        strip.addSpacing(8)
        strip.addWidget(button("User Guide", self.open_guide))
        self.setMenuWidget(header)
        self.ime = m = IME()
        self.profiles = Switcher(m)
        self.profiles.poll()
        m.win_space.connect(self.profiles.watch)
        self.converter = Converter()
        self.bar = Bar(m, self)
        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)
        box = self.page(
            "Home && Live Typing",
            "Live typing",
            "Win+Space opens Windows keyboards. Alt+Win+Space shows languages. Ctrl+Shift+T toggles typing.",
        )
        if self.profiles.pair:
            self.link = QCheckBox(
                "Win+Space    •    English (India) → UniLipi    /    English (US) → English"
            )
            self.link.setChecked(True)
            self.link.toggled.connect(lambda checked: setattr(self.profiles, "pair", checked))
            box.addWidget(self.link)
        self.lang = combo(LANG)
        self.layout_box = combo(LAYOUTS)
        self.toggle = primary("", self.switch)
        row(
            box,
            self.lang,
            self.layout_box,
            self.toggle,
            None,
            button("Virtual keyboard", self.bar.keys),
        )
        self.live = QPlainTextEdit()
        self.live.setPlaceholderText("Enable typing and try namaste followed by Space…")
        box.addWidget(self.live)
        row(
            box,
            button("Copy text", lambda: self.copy(self.live)),
            button("Clear", self.live.clear),
            None,
            button("Show language bar", self.show_bar),
            button("Exit UniLipi", QApplication.quit),
        )
        self.lang.activated.connect(lambda i: m.select(lang=self.lang.currentText()))
        self.layout_box.activated.connect(lambda i: m.select(layout=self.layout_box.currentText()))

        box = self.page(
            "Converter",
            "Manual font & script converter",
            "Choose the source encoding and destination. Script conversion preserves sounds, not meaning.",
        )
        self.src, self.dst = combo(FORMATS), combo(FORMATS)
        self.src.setCurrentIndex(1)
        row(box, self.src, button("⇄", self.swap), self.dst, None, primary("Convert", self.convert))
        self.input, self.output = QPlainTextEdit(), QPlainTextEdit()
        self.input.setPlaceholderText("Paste text or import a .txt file")
        self.output.setPlaceholderText("Converted text")
        self.output.setReadOnly(True)
        row(box, self.input, self.output)
        row(
            box,
            button("Import .txt", lambda: self.file(False)),
            None,
            button("Copy result", lambda: self.copy(self.output)),
            button("Export .txt", lambda: self.file(True)),
        )
        box = self.page(
            "Install Bundled Fonts",
            "Windows fonts",
            "Place licensed font files in " + str(fonts.EXTERNAL),
        )
        self.report = QLabel()
        self.report.setTextInteractionFlags(Qt.TextSelectableByMouse)
        box.addWidget(self.report)
        row(
            box,
            primary("Install available fonts", self.install),
            button("Refresh", self.refresh),
            None,
        )
        box.addStretch()
        self.refresh()
        box = self.page(
            "Keyboard Guide",
            "Keyboard guide",
            "Choose a layout on Home. Phonetic and Remington compose on the bar until Space or Enter.\n"
            "Backspace edits a pending word. Esc discards it. InScript sends each mapped key immediately.",
        )
        self.guide = QPlainTextEdit()
        self.guide.setReadOnly(True)
        box.addWidget(self.guide)
        box = self.page(
            "About Us",
            "UniLipi All-in-One    /    4.0 Ultimate",
            "Developed by Lomash Rishi  •  devrx200@gmail.com\nOffline Indic typing for Windows • 13 languages\n\n"
            "Use the tray icon to reopen this window or exit. Closing the dashboard keeps UniLipi running.\n"
            "Switch to English before entering sensitive text. Pending text appears on the language bar.\n\n"
            "Built with Qt for Python, indic-transliteration and TypeSetu by Ozair.",
        )
        box.addStretch()
        row(box, primary("Open User Guide", self.open_guide), None)
        box = self.page(
            "Contact Us",
            "Contact & support",
            "Lomash Rishi  •  devrx200@gmail.com\nCopy your report, remove sensitive text and paste it into an email.",
        )
        self.support = QPlainTextEdit()
        self.support.setPlainText(
            "UniLipi 4.0 Ultimate\nLanguage and layout:\nApplication:\nSteps to reproduce:\nExpected result:\nActual result:\n"
        )
        box.addWidget(self.support)
        row(
            box,
            primary("Copy support report", lambda: self.copy(self.support)),
            button("Email Lomash Rishi", self.email_support),
            None,
        )
        self.tray = QSystemTrayIcon(QApplication.windowIcon(), self)
        self.menu = QMenu(self)
        self.menu.addAction("Dashboard", lambda: self.open_page(0))
        self.menu.addAction("Show language bar", self.show_bar)
        self.menu.addAction("Languages    Alt+Win+Space", lambda: self.bar.popup("language"))
        self.menu.addAction("Toggle typing    Ctrl+Shift+T", lambda: m.select(active=not m.active))
        self.menu.addAction("User Guide", self.open_guide)
        self.menu.addAction("Exit", QApplication.quit)
        self.tray.setContextMenu(self.menu)
        self.tray.activated.connect(
            lambda reason: self.open_page(0) if reason == QSystemTrayIcon.Trigger else None
        )
        self.tray.show()
        m.changed.connect(self.sync, Qt.QueuedConnection)
        m.error.connect(self.warn, Qt.QueuedConnection)
        m.switch_list.connect(self.bar.switch_list, Qt.QueuedConnection)
        self.previous = None
        self.sync()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.check_target)
        self.timer.start(120)

    def email_support(self):
        if not QDesktopServices.openUrl(
            QUrl("mailto:devrx200@gmail.com?subject=UniLipi%204.0%20support")
        ):
            self.warn("Email devrx200@gmail.com using your preferred mail service.")

    def open_guide(self):
        for folder in (fonts.EXTERNAL.parent, fonts.ROOT, fonts.ROOT / "dist"):
            path = folder / "UniLipi-User-Guide.pdf"
            if path.is_file() and QDesktopServices.openUrl(QUrl.fromLocalFile(str(path))):
                return
        self.warn("The local PDF could not be opened.")

    def check_target(self):
        m = self.ime
        self.profiles.poll()
        if m.keys and focus() != m.target:
            m.keys = ""
            m.changed.emit()

    def show_bar(self):
        self.bar.adjustSize()
        self.bar.place(
            self.screen().availableGeometry().topRight() - QPoint(self.bar.width() + 12, -12)
        )

    def page(self, name, title, description):
        w = QWidget()
        self.tabs.addTab(w, name)
        box = QVBoxLayout(w)
        box.setContentsMargins(14, 10, 14, 12)
        box.setSpacing(8)
        heading = QLabel(title)
        heading.setObjectName("title")
        box.addWidget(heading)
        label = QLabel(description)
        label.setWordWrap(True)
        box.addWidget(label)
        return box

    def sync(self):
        m = self.ime
        self.bar.update_state()
        if self.previous == (m.lang, m.layout, m.active):
            return
        self.previous = m.lang, m.layout, m.active
        self.lang.setCurrentText(m.lang)
        self.layout_box.clear()
        self.layout_box.addItems(LAYOUTS if LANG[m.lang] == "dev" else LAYOUTS[:2])
        self.layout_box.setCurrentText(m.layout)
        self.toggle.setText("Switch to English" if m.active else "Enable " + m.lang)
        self.guide.setPlainText(m.lang + "   /   " + m.layout + "\n\n" + guide(m))
        self.tray.setToolTip("UniLipi • " + (m.lang if m.active else "English"))

    def switch(self):
        self.ime.select(active=not self.ime.active)
        self.live.setFocus()

    def swap(self):
        a, b = self.src.currentIndex(), self.dst.currentIndex()
        self.src.setCurrentIndex(b)
        self.dst.setCurrentIndex(a)
        if self.output.toPlainText():
            self.input.setPlainText(self.output.toPlainText())
            self.output.clear()

    def copy(self, field):
        QApplication.clipboard().setText(field.toPlainText())
        self.statusBar().showMessage("Copied", 2000)

    def warn(self, text):
        QMessageBox.warning(self, "UniLipi", text)

    def convert(self):
        try:
            self.output.setPlainText(
                self.converter.convert(
                    FORMATS[self.src.currentText()],
                    FORMATS[self.dst.currentText()],
                    self.input.toPlainText(),
                )
            )
        except Exception as exc:
            self.warn(str(exc))

    def file(self, save):
        dialog = QFileDialog.getSaveFileName if save else QFileDialog.getOpenFileName
        path, _ = dialog(self, "Export" if save else "Import", "", "Text files (*.txt)")
        if path:
            try:
                if save:
                    Path(path).write_text(self.output.toPlainText(), encoding="utf-8-sig")
                else:
                    data = Path(path).read_bytes()
                    try:
                        text = data.decode(
                            "utf-16" if data.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
                        )
                    except UnicodeError:
                        text = data.decode("cp1252")
                    self.input.setPlainText(text)
            except Exception as exc:
                self.warn(str(exc))

    def refresh(self):
        self.report.setText(
            "\n".join(name + "     •     " + fonts.status(name) for name in fonts.NAMES)
        )

    def install(self):
        QMessageBox.information(self, "Font installation", fonts.install())
        self.refresh()

    def open_page(self, index):
        self.tabs.setCurrentIndex(index)
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def closeEvent(self, event):
        if QSystemTrayIcon.isSystemTrayAvailable():
            event.ignore()
            self.hide()
        else:
            QApplication.quit()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    lock = QLockFile(QDir.tempPath() + "/UniLipi-4.lock")
    if not lock.tryLock(0):
        QMessageBox.information(None, "UniLipi", "UniLipi is already running. Use its tray icon.")
        sys.exit()
    app.setQuitOnLastWindowClosed(False)
    app.setStyleSheet(STYLE)
    app.setWindowIcon(icon())
    window = Dashboard()
    if "--self-test" in sys.argv:
        assert window.converter.convert("krutidev", "devanagari", "ueLrs") == "नमस्ते"
        sys.exit(0)
    try:
        window.ime.start()
    except OSError as exc:
        window.warn("System typing unavailable. " + str(exc))
    app.aboutToQuit.connect(window.ime.stop)
    window.show()
    window.show_bar()
    sys.exit(app.exec())
