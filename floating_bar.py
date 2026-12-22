import ctypes as c

from PySide6.QtCore import QPoint, QSize, Qt, QTimer
from PySide6.QtWidgets import (
    QApplication,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from ime_engine import CODES, LANG, LAYOUTS, REV, ROWS, VK, mapped, phonetic, send, user


def button(text, fn):
    b = QPushButton(text)
    b.setFocusPolicy(Qt.NoFocus)
    b.clicked.connect(lambda checked=False: fn())
    return b


class Grip(QLabel):
    def mousePressEvent(self, e):
        self.offset = e.globalPosition().toPoint() - self.window().pos()

    def mouseMoveEvent(self, e):
        if e.buttons() & Qt.LeftButton:
            self.window().move(e.globalPosition().toPoint() - self.offset)


class Panel(QWidget):
    def __init__(self):
        super().__init__(
            None,
            Qt.Tool
            | Qt.FramelessWindowHint
            | Qt.WindowStaysOnTopHint
            | Qt.WindowDoesNotAcceptFocus,
        )
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setObjectName("panel")
        self.setAttribute(Qt.WA_StyledBackground)
        self.box = QVBoxLayout(self)
        self.box.setContentsMargins(3, 3, 3, 3)
        self.box.setSpacing(1)
        hwnd = c.c_void_p(int(self.winId()))
        user.SetWindowLongW(hwnd, -20, user.GetWindowLongW(hwnd, -20) | 0x08000000 | 0x80)

    def nativeEvent(self, kind, message):
        from ctypes.wintypes import MSG

        if MSG.from_address(int(message)).message == 0x21:
            return True, 3
        return super().nativeEvent(kind, message)

    def place(self, point):
        self.adjustSize()
        rect = (QApplication.screenAt(point) or QApplication.primaryScreen()).availableGeometry()
        self.move(
            max(rect.left(), min(point.x(), rect.right() - self.width())),
            max(rect.top(), min(point.y(), rect.bottom() - self.height())),
        )
        self.show()


class Bar(Panel):
    def __init__(self, ime, dashboard):
        super().__init__()
        self.ime, self.dashboard = ime, dashboard
        self.menu = self.card = self.keyboard = None
        self.shift = False
        row = QHBoxLayout()
        self.box.addLayout(row)
        self.box.setContentsMargins(2, 2, 2, 2)
        self.box.setSpacing(0)
        row.setSpacing(1)
        self.dismiss = QTimer(self)
        self.dismiss.setSingleShot(True)
        self.dismiss.timeout.connect(lambda: self.menu.hide() if self.menu else None)
        grip = Grip("⠿")
        grip.setObjectName("grip")
        grip.setAlignment(Qt.AlignCenter)
        grip.setFixedWidth(13)
        grip.setToolTip("Drag to move")
        grip.setCursor(Qt.SizeAllCursor)
        self.language = button("", lambda: self.popup("language"))
        self.toggle = button("UniLipi", lambda: ime.select(active=not ime.active))
        self.toggle.setIcon(QApplication.windowIcon())
        self.toggle.setIconSize(QSize(14, 14))
        self.toggle.setToolTip("Toggle typing  •  Ctrl+Shift+T")
        self.language.setToolTip("Switch and show languages  •  Alt+Win+Space")
        row.addWidget(grip)
        for i, w in enumerate(
            (self.language, self.toggle, button("Settings ▾", lambda: self.popup("settings")))
        ):
            if i:
                separator = QLabel()
                separator.setObjectName("divider")
                separator.setFixedSize(1, 14)
                row.addWidget(separator, 0, Qt.AlignVCenter)
            w.setFixedHeight(max(23, w.fontMetrics().height() + 6))
            row.addWidget(w)
        self.preview = QLabel()
        self.preview.setObjectName("preview")
        self.preview.setTextFormat(Qt.PlainText)
        self.box.addWidget(self.preview)
        self.last = None
        self.update_state()

    def update_state(self):
        m = self.ime
        self.language.setText((CODES[m.lang] + "  " + m.lang if m.active else "EN  English") + " ▾")
        if self.toggle.property("chosen") != m.active:
            self.toggle.setProperty("chosen", m.active)
            self.toggle.style().unpolish(self.toggle)
            self.toggle.style().polish(self.toggle)
        self.preview.setText(m.preview()[-35:])
        self.preview.setVisible(bool(m.keys))
        self.adjustSize()
        if self.last != (m.lang, m.layout):
            self.last = m.lang, m.layout
            if self.keyboard and self.keyboard.isVisible():
                self.keys()
            if self.card and self.card.isVisible():
                self.help()

    def switch_list(self):
        if self.menu:
            self.menu.hide()
        self.popup("language")
        self.dismiss.start(2400)

    def popup(self, kind):
        self.dismiss.stop()
        if self.menu:
            opened = self.menu.isVisible() and self.menu.kind == kind
            self.menu.close()
            self.menu.deleteLater()
            if opened:
                return
        p = self.menu = Panel()
        p.kind = kind
        m = self.ime

        def item(title, fn, selected=False):
            b = button(title, lambda: (p.hide(), fn()))
            b.setProperty("chosen", selected)
            b.setStyleSheet("text-align:left;padding:3px 8px")
            b.setMinimumWidth(152)
            p.box.addWidget(b)

        if kind == "language":
            item("EN    English", lambda: m.select(active=False), not m.active)
            for language, code in CODES.items():
                item(
                    code + "    " + language,
                    lambda l=language: m.select(l),
                    m.active and m.lang == language,
                )
        elif kind == "layouts":
            for layout in LAYOUTS if LANG[m.lang] == "dev" else LAYOUTS[:2]:
                item(
                    ("✓  " if layout == m.layout else "     ") + layout,
                    lambda l=layout: m.select(layout=l),
                    layout == m.layout,
                )
        else:
            item("Keyboard   •   " + m.layout + "    ▸", lambda: self.popup("layouts"))
            info = QLabel("  Windows keyboards    Win+Space")
            info.setStyleSheet("color:#435c73;padding:3px")
            p.box.addWidget(info)
            item("Languages    Alt+Win+Space", lambda: self.popup("language"))
            item("On-the-Fly Help", self.help)
            item("Show Virtual Keyboard", self.keys)
            item(
                "Switch to " + ("English" if m.active else m.lang) + "    Ctrl+Shift+T",
                lambda: m.select(active=not m.active),
            )
            item("Open Main Dashboard", lambda: self.dashboard.open_page(0))
            item("User Guide", self.dashboard.open_guide)
            item("Help / About", lambda: self.dashboard.open_page(4))
        item("Close menu", p.hide)
        p.adjustSize()
        pos = self.pos() + QPoint(0, self.height() + 1)
        if pos.y() + p.height() > self.screen().availableGeometry().bottom():
            pos.setY(self.y() - p.height() - 1)
        p.place(pos)

    def panel(self, attr, title):
        old = getattr(self, attr)
        pos = self.pos() + QPoint(0, self.height() + 2)
        if old:
            pos = old.pos()
            old.hide()
            old.deleteLater()
        p = Panel()
        setattr(self, attr, p)
        row = QHBoxLayout()
        row.addWidget(Grip(" ⋮⋮    " + title + "    /    " + self.ime.layout), 1)
        row.addWidget(button("×", p.hide))
        p.box.addLayout(row)
        return p, pos

    def help(self):
        p, pos = self.panel("card", "Quick guide")
        info = guide(self.ime)
        p.box.addWidget(QLabel(info))
        p.place(pos)

    def keys(self):
        m = self.ime
        p, pos = self.panel("keyboard", m.lang)
        grid = QGridLayout()
        grid.setSpacing(2)
        p.box.addLayout(grid)
        for i, row in enumerate(ROWS):
            for j, k in enumerate(row):
                label = mapped(m.lang, m.layout, k, self.shift)
                b = button(label.replace("&", "&&"), lambda key=k: self.press(VK[key]))
                b.setObjectName("key")
                b.setFixedSize(36, 32)
                b.setToolTip(k)
                grid.addWidget(b, i, j)
        grid.addWidget(button("Shift ↑" if self.shift else "Shift", self.flip), 4, 0, 1, 3)
        grid.addWidget(button("Space", lambda: self.press(32)), 4, 3, 1, 5)
        grid.addWidget(button("⌫", lambda: self.press(8)), 4, 8, 1, 2)
        grid.addWidget(button("Enter", lambda: self.press(13)), 4, 10, 1, 3)
        p.place(pos)

    def flip(self):
        self.shift = not self.shift
        self.keys()

    def press(self, vk):
        try:
            if not self.ime.active:
                self.ime.select()
            if not self.ime.process(vk, self.shift):
                send(
                    mapped(self.ime.lang, self.ime.layout, REV[vk], self.shift)
                    if vk in VK.values()
                    else chr(vk)
                )
        except Exception as exc:
            self.ime.error.emit(str(exc))


def guide(m):
    if m.layout == LAYOUTS[0]:
        return "Type a word, then press Space or Enter.   •   Esc cancels\n\n" + "\n".join(
            w + "     →     " + phonetic(w, m.lang)
            for w in ("namaste", "bharat", "hindi", "ka", "kaa", "ki", "kI", "kha", "sha")
        )
    return "Key    normal / Shift\n\n" + "\n\n".join(
        "    ".join(
            k
            + "  "
            + mapped(m.lang, m.layout, k, False)
            + " / "
            + mapped(m.lang, m.layout, k, True)
            for k in row
        )
        for row in ROWS
    )
