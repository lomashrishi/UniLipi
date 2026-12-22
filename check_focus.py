"""Interactive smoke test. Only delivers text to the focused test editor."""

from PySide6.QtTest import QTest
from PySide6.QtWidgets import QPushButton

from ime_engine import focus, user
from main import STYLE, Dashboard, QApplication, Qt

app = QApplication([])
app.setStyleSheet(STYLE)
w = Dashboard()
w.show()
w.raise_()
w.activateWindow()
w.live.setFocus()

if not QTest.qWaitForWindowActive(w, 5000):
    raise RuntimeError("Test editor never received focus. No keys sent.")
hwnd = int(w.winId())
for attempt in range(100):
    QTest.qWait(50)
    if user.GetForegroundWindow() == hwnd and w.live.hasFocus():
        break
else:
    raise RuntimeError("No foreground focus in test editor. No keys sent.")
target = focus()
w.show_bar()
QTest.qWait(150)
assert target == focus()
QTest.mouseClick(w.bar.language, Qt.LeftButton)
QTest.qWait(80)
assert target == focus()
hindi = next(b for b in w.bar.menu.findChildren(QPushButton) if "Hindi" in b.text())
QTest.mouseClick(hindi, Qt.LeftButton)
w.bar.keys()
QTest.qWait(100)
for letter in ["n", "a", "m", "a", "s", "t", "e", "Space"]:
    assert target == focus() and user.GetForegroundWindow() == hwnd
    b = next(b for b in w.bar.keyboard.findChildren(QPushButton) if b.text() == letter)
    QTest.mouseClick(b, Qt.LeftButton)
    QTest.qWait(50)
assert target == focus()
assert w.live.toPlainText() == "नमस्ते ", repr(w.live.toPlainText())
print("Focus and virtual typing passed")
w.tray.hide()
