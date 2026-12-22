"""Render the vector mark to Windows multi-size icon and setup artwork."""

import struct
from pathlib import Path

from PySide6.QtCore import QBuffer, QByteArray, QIODevice, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QGuiApplication, QImage, QPainter
from PySide6.QtSvg import QSvgRenderer

ROOT = Path(__file__).resolve().parent


def render(size):
    img = QImage(size, size, QImage.Format_ARGB32)
    img.fill(Qt.transparent)
    with QPainter(img) as p:
        QSvgRenderer(str(ROOT / ("UniLipi-small.svg" if size <= 32 else "UniLipi.svg"))).render(p)
    return img


def artwork():
    sizes = [16, 20, 24, 32, 40, 48, 64, 96, 128, 256]
    directory = struct.pack("<HHH", 0, 1, len(sizes))
    data = b""
    for size in sizes:
        b = QByteArray()
        buf = QBuffer(b)
        buf.open(QIODevice.WriteOnly)
        assert render(size).save(buf, "PNG")
        directory += struct.pack(
            "<BBBBHHII",
            size % 256,
            size % 256,
            0,
            0,
            1,
            32,
            len(b),
            6 + 16 * len(sizes) + len(data),
        )
        data += bytes(b)
    (ROOT / "UniLipi.ico").write_bytes(directory + data)
    render(512).save("UniLipi.png")
    for name, w, h in [("wizard", 328, 628), ("badge", 110, 110), ("logo", 814, 264)]:
        img = QImage(w, h, QImage.Format_RGB32)
        img.fill(QColor("#f1f6fb" if name == "wizard" else "#ffffff"))
        with QPainter(img) as p:
            p.setRenderHint(QPainter.Antialiasing)

            def label(x, y, text, sz, bold=False, color="#10345e"):
                f = QFont("Segoe UI")
                f.setPixelSize(sz)
                f.setBold(bold)
                p.setFont(f)
                p.setPen(QColor(color))
                p.drawText(x, y, text)

            def mark(x, y, size):
                QSvgRenderer(str(ROOT / "UniLipi.svg")).render(p, QRectF(x, y, size, size))

            if name == "wizard":
                mark(40, 60, 166)
                label(40, 299, "UniLipi", 60, True)
                label(42, 346, "All-in-One  4.0", 28)
                label(42, 451, "भारतीय भाषाएँ", 34, True)
                label(42, 491, "Offline typing", 27)
                label(42, 582, "Lomash Rishi", 24, True)
                for i, color in enumerate(["#FF9933", "#ffffff", "#138808"]):
                    p.fillRect(0, 604 + i * 8, w, 8, QColor(color))
            elif name == "badge":
                mark(5, 5, 100)
            else:
                mark(22, 22, 220)
                label(286, 139, "UniLipi", 147, True)
                label(292, 224, "INDIC  INPUT   /   ALL-IN-ONE", 32, True, "#116852")
        img.save("UniLipi-Logo.png" if name == "logo" else name + ".bmp")


if __name__ == "__main__":
    app = QGuiApplication([])
    artwork()
