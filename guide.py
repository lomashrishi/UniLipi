"""Build the illustrated A4 manual using real UniLipi widgets and engine tables."""

from pathlib import Path

from pypdf import PdfWriter
from pypdf.annotations import Link
from PySide6.QtCore import QMarginsF, QRect, Qt
from PySide6.QtGui import (
    QColor,
    QFont,
    QImage,
    QPageSize,
    QPainter,
    QPdfWriter,
    QPixmap,
)

from ime_engine import CODES, KEYS, LANG, LAYOUTS, UPPER, mapped, phonetic
from main import STYLE, Dashboard, QApplication, icon

NAVY = "#10345e"
GREEN = "#116852"
INK = "#203750"
LIGHT = "#eef4f9"
ORANGE = "#ff9933"
TITLES = [
    "UniLipi All-in-One",
    "Contents",
    "Before you install",
    "Setup and first launch",
    "Your first Hindi document",
    "Floating bar and settings",
    "Languages and scripts",
    "Phonetic typing",
    "Remington GAIL",
    "Remington CBI",
    "Universal InScript",
    "Virtual keyboard and help",
    "Convert text and files",
    "Install and check fonts",
    "Troubleshooting",
    "Updates, removal and support",
]


def pictures():
    w = Dashboard()
    w.tray.hide()
    w.ime.select()
    w.sync()
    w.live.setPlainText("नमस्ते भारत\nमेरी भाषा, मेरी लिपि।")
    w.setAttribute(Qt.WA_DontShowOnScreen)
    from floating_bar import Panel

    def prepare(self, pos):
        self.setAttribute(Qt.WA_DontShowOnScreen)
        self.adjustSize()
        self.show()

    Panel.place = prepare
    w.show()
    app.processEvents()
    shots = {"Home": w.grab(), "Bar": w.bar.grab()}
    w.bar.popup("settings")
    shots["Menu"] = w.bar.menu.grab()
    w.bar.menu.hide()
    w.ime.select(layout=LAYOUTS[1])
    w.sync()
    w.bar.keys()
    shots["Keys"] = w.bar.keyboard.grab()
    w.bar.keyboard.hide()
    w.tabs.setCurrentIndex(1)
    w.input.setPlainText("ueLrs")
    w.convert()
    app.processEvents()
    shots["Convert"] = w.grab()
    w.hide()
    return shots


def rect(x, y, w, h, color):
    p.fillRect(x, y, w, h, QColor(color))


def label(x, y, w, h, value, size=19, color=INK, bold=False, center=False):
    font = QFont("Segoe UI")
    font.setPixelSize(size)
    font.setBold(bold)
    p.setFont(font)
    p.setPen(QColor(color))
    align = Qt.AlignCenter if center else Qt.AlignLeft | Qt.AlignTop
    bounds = p.drawText(QRect(x, y, w, h), align | Qt.TextWordWrap, value)
    if bounds.height() > h + 2 or bounds.width() > w + 2:
        raise ValueError((page, value, bounds, w, h))


def pic(img, x, y, width, height):
    scaled = img.size().scaled(width, height, Qt.KeepAspectRatio)
    area = QRect(x + (width - scaled.width()) // 2, y, scaled.width(), scaled.height())
    p.drawPixmap(area, img)


def section(y, title, body):
    label(56, y, 688, 36, title, 23, GREEN, True)
    label(56, y + 39, 688, 119, body)


def note(y, text):
    rect(54, y, 692, 100, LIGHT)
    rect(54, y, 5, 100, ORANGE)
    label(76, y + 12, 646, 80, text, 18, NAVY)


def table(y, widths, rows, height=48, size=18):
    for i, row in enumerate(rows):
        rect(54, y, sum(widths), height, NAVY if not i else LIGHT if i % 2 else "#f9fbfd")
        x = 54
        for j, (value, width) in enumerate(zip(row, widths, strict=True)):
            label(
                x + 10,
                y + 8,
                width - 18,
                height - 11,
                value,
                size,
                "white" if not i else INK,
                not i or not j,
            )
            x += width
        y += height + 2


def draw(n):
    rect(0, 0, 800, 1132, "white")
    for k, c in enumerate([ORANGE, "white", "#138808"]):
        rect([0, 267, 533][k], 0, 267, 9, c)
    if n == 1:
        pic(logo, 46, 68, 430, 143)
        rect(0, 265, 800, 442, NAVY)
        label(56, 318, 688, 45, "WINDOWS  /  VERSION 4.0 ULTIMATE", 22, "#c3e0fb", True)
        label(52, 396, 700, 127, "User Guide", 86, "white", True)
        label(58, 543, 680, 70, "हिन्दी और भारतीय भाषाओं में टाइपिंग", 34, "#ffffff", True)
        label(
            58,
            636,
            680,
            45,
            "Installation     /     Settings     /     Keyboard reference",
            21,
            "#c3e0fb",
        )
        label(56, 775, 695, 53, "Offline Indic typing for Windows", 32, NAVY, True)
        label(
            56,
            851,
            675,
            89,
            "13 languages   •   4 keyboard layouts   •   Font conversion",
            22,
            GREEN,
        )
        label(56, 978, 688, 40, "Developed by Lomash Rishi", 24, NAVY, True)
        label(56, 1024, 688, 43, "devrx200@gmail.com", 21, GREEN)
        return
    pic(mark, 52, 36, 46, 46)
    label(111, 45, 405, 36, "UniLipi   /   All-in-One", 21, NAVY, True)
    label(542, 47, 216, 35, "USER GUIDE     •     4.0", 17, GREEN, True)
    label(52, 111, 703, 67, TITLES[n - 1], 38, NAVY, True)
    rect(54, 182, 690, 2, "#cfdde7")
    rect(54, 1050, 692, 2, "#cfdde7")
    label(54, 1068, 600, 34, "Lomash Rishi     /     devrx200@gmail.com", 16, NAVY)
    label(660, 1066, 92, 37, f"{n:02}   /   {len(TITLES)}", 17, GREEN, True)
    if n == 2:
        label(
            54,
            209,
            690,
            60,
            "Select a chapter to open it. Use the PDF bookmarks to return here.",
            19,
        )
        for i, t in enumerate(TITLES[2:]):
            y = 269 + 54 * i
            rect(54, y, 692, 50, LIGHT if i % 2 == 0 else "#f9fbfd")
            label(69, y + 10, 594, 34, t, 20, NAVY, True)
            label(691, y + 10, 55, 34, str(i + 3).zfill(2), 19, GREEN, True)
    elif n == 3:
        section(
            217,
            "What UniLipi does",
            "UniLipi converts physical or on-screen keystrokes to Unicode text in the focused editor. It runs in the system tray. You can also convert legacy Hindi text without enabling system typing.",
        )
        table(
            394,
            [180, 512],
            [
                ("Check", "What you need"),
                (
                    "Computer",
                    "Windows x64 with a desktop session. This build was tested from source on Windows 11.",
                ),
                (
                    "Keyboard",
                    "Select English (US) in Windows for the physical keys. Choose your Indic language inside UniLipi.",
                ),
                (
                    "Applications",
                    "Use an editor that accepts Unicode and simulated keystrokes. Test a short line before typing a document.",
                ),
                (
                    "Permissions",
                    "Setup and this packaged build request administrator permission. Check the source before granting it.",
                ),
            ],
            91,
            17,
        )
        note(
            914,
            "Windows may block an unsigned build. If that happens, stop setup and request a trusted, signed release from the developer or your IT team.",
        )
    elif n == 4:
        section(
            213,
            "1    Start the installer",
            "Save open work and exit any older copy from the tray. Open UniLipi_Setup.exe. Check the publisher information and only continue if the package is trusted.",
        )
        section(
            385,
            "2    Choose the installation folder",
            "For native switching, select Add UniLipi to Win+Space in Setup. Use English (India) on x64 desktops. Keep UniLipi running. Select Install. The default location is C:\\Program Files\\UniLipi. The installer creates desktop and Start menu shortcuts.",
        )
        section(
            557,
            "3    Read the local guide",
            "The interactive Finish page opens the PDF in a browser or PDF reader. Click Open User Guide to reopen it. Click Finish to close Setup. Silent installation skips the browser launch.",
        )
        section(
            727,
            "4    Launch UniLipi",
            "Open the desktop shortcut. UniLipi starts in English. Look for the navy pen icon in the tray. If already running, click the tray icon to restore the dashboard.",
        )
        note(
            920,
            "The app, PDF and conversion tables work offline. The contact link opens your email client. It does not send a message automatically.",
        )
    elif n == 5:
        pic(shots["Home"], 54, 210, 692, 489)
        section(
            718,
            "Try it in Home & Live Typing",
            "Choose Hindi and Phonetic. If the bar says EN English, press Ctrl + Shift + T. Click the editor. Type namaste and Space, then bharat and Enter. The result is नमस्ते भारत followed by a new line.",
        )
        note(
            927,
            "To type in another app, click its text area first. Commit your current word before changing windows. Switch to English before entering passwords.",
        )
    elif n == 6:
        pic(shots["Bar"], 54, 208, 692, 80)
        pic(shots["Menu"], 54, 307, 310, 514)
        label(393, 311, 351, 71, "Move and switch", 23, GREEN, True)
        label(
            393,
            369,
            347,
            422,
            "Drag the dotted handle to move the bar. Alt+Win+Space switches and shows languages.\n\nClick UniLipi or press Ctrl + Shift + T to switch between English and your last Indic language.\n\nSettings → Keyboard changes the layout. The dashboard and guide open in separate windows.",
            19,
        )
        note(
            907,
            "Win+Space opens Windows keyboards. With Home linking enabled, English (India) selects UniLipi and English (US) selects English. Switch to English before entering passwords.",
        )
    elif n == 7:
        table(
            211,
            [98, 230, 364],
            [("Code", "Language", "Script")]
            + [
                (
                    CODES[l],
                    l,
                    {
                        "dev": "Devanagari",
                        "asa": "Assamese",
                        "pun": "Gurmukhi",
                        "be2": "Bengali",
                    }.get(k, l),
                )
                for l, k in LANG.items()
            ],
            48,
        )
        note(
            921,
            "Hindi, Marathi, Nepali and Sanskrit share Devanagari and offer both Remington layouts. Other languages offer Phonetic and Universal InScript.",
        )
    elif n == 8:
        section(
            210,
            "Build a word with Roman letters",
            "Type a word, check the preview and press Space or Enter to commit. Capital letters affect vowel length. Common Hindi words use built-in spellings. Other words follow ITRANS rules.",
        )
        groups = [
            "a i u e o ka ku ma mi kha ga sha".split(),
            "aa I U ai au kaa kU maa mI namaste hindi bharat".split(),
        ]
        rows = [(a, phonetic(a, "Hindi"), b, phonetic(b, "Hindi")) for a, b in zip(*groups)]
        table(385, [175, 165, 182, 170], [("Type", "Result", "Type", "Result")] + rows, 37, 17)
        note(
            922,
            "Backspace edits the pending word. Esc cancels it. The preview is temporary and changing the language or switching windows can discard it.",
        )
    elif n in (9, 10, 11):
        layout = {9: LAYOUTS[2], 10: LAYOUTS[3], 11: LAYOUTS[1]}[n]
        label(
            54,
            213,
            692,
            103,
            (
                "Hindi example. Press k then f to type कि. InScript sends each key immediately. The table shows the base and Shift layers. AltGr combinations are not included."
                if n == 11
                else "Hindi example. Type f then d to compose कि. Space commits the word. The vowel sign moves after the consonant in Unicode. The table shows this build’s current mappings."
            ),
            19,
        )
        pairs = []
        for key in KEYS:
            pairs.append(
                (
                    key + "   " + UPPER[KEYS.index(key)],
                    mapped("Hindi", layout, key, False),
                    mapped("Hindi", layout, key, True),
                )
            )
        pairs += [("", "", "")]
        for j in range(2):
            x = 54 + j * 351
            for i, (key, normal, shift) in enumerate(
                [("Key", "Base", "Shift")] + pairs[j * 24 : j * 24 + 24]
            ):
                y = 326 + i * 24
                rect(x, y, 338, 24, NAVY if not i else LIGHT if i % 2 else "#fafbfc")
                for a, val in enumerate((key, normal, shift)):
                    label(x + a * 110, y, 108, 24, val, 16, "white" if not i else INK, not i, True)
        label(
            54,
            950,
            691,
            80,
            "Select a different language and open Keyboard Guide for its InScript table."
            if n == 11
            else "Remington mappings are preliminary. Check sample text against your required keyboard standard before using this layout for official work.",
            17,
            GREEN,
            True,
        )
    elif n == 12:
        pic(shots["Keys"], 54, 218, 692, 360)
        section(
            588,
            "Use the keyboard without moving the caret",
            "Click the destination first. Choose Settings → Show Virtual Keyboard. Click a key to type it. Shift toggles the upper layer. Click Shift again to return. Use the × button to hide the keyboard.",
        )
        section(
            757,
            "Check a key as you type",
            "Open Settings → On-the-Fly Help for a movable reference. For a larger view open the dashboard and choose Keyboard Guide. The guide changes with your language and layout.",
        )
        note(
            933,
            "Selecting a virtual key while in English switches Indic input on. In Phonetic and Remington, press Space or Enter before switching apps.",
        )
    elif n == 13:
        pic(shots["Convert"], 54, 207, 692, 488)
        section(
            716,
            "Test the direction before importing a file",
            "Choose Kruti Dev 010 on the left and Unicode (Mangal) on the right. Enter ueLrs and click Convert to get नमस्ते. The swap button reverses the direction and reuses the result. Chanakya works the same way.",
        )
        note(
            926,
            "Import .txt reads UTF-8, UTF-16 with BOM or Windows-1252 fallback. Export .txt writes UTF-8 with BOM. Keep the original. Script conversion changes writing systems, not meaning.",
        )
    elif n == 14:
        section(
            213,
            "Add licensed font files",
            "Open Install Bundled Fonts. Copy your licensed .ttf files to the fonts folder shown there and choose Refresh. A filename in the list does not mean the font is supplied.",
        )
        table(
            390,
            [330, 362],
            [
                ("Filename", "Use"),
                ("Aparajita.ttf", "Unicode Devanagari"),
                ("Kokila.ttf", "Unicode Devanagari"),
                ("Mangal.ttf", "Unicode Devanagari"),
                ("Kruti_Dev_010.ttf", "Legacy Kruti Dev 010"),
                ("Chanakya.ttf", "Legacy Chanakya"),
            ],
            50,
        )
        section(
            733,
            "Read the installation report",
            "Click Install available fonts with administrator permission. Ready means a source file was found. Already present means Windows has the file. File missing means you need to supply it.",
        )
        note(
            921,
            "Restart the editor after installing. Select a matching legacy font to display converted legacy text. Changing the font alone does not convert the encoding.",
        )
    elif n == 15:
        table(
            223,
            [215, 477],
            [
                ("Symptom", "What to check"),
                (
                    "Windows blocked the file",
                    "Check the source and ask for a signed package. Share the exact Windows message with support.",
                ),
                (
                    "No text appears",
                    "Confirm the language code, focused editor and layout. In Phonetic or Remington, press Space. Try Home and Copy text if the other app rejects input.",
                ),
                (
                    "Incorrect output",
                    "Choose English (US) as the physical layout. Check Shift, the selected language and any other input method.",
                ),
                (
                    "Bar is missing",
                    "Open the tray menu and select Show language bar. Check hidden icons near the clock.",
                ),
                (
                    "Legacy text looks wrong",
                    "Verify the source encoding. Apply the correct font to legacy output. Check punctuation and conjuncts against the original.",
                ),
                (
                    "PDF did not open",
                    "Use the dashboard User Guide button or open UniLipi-User-Guide.pdf in the installation folder.",
                ),
            ],
            106,
            17,
        )
    else:
        section(
            216,
            "Close or update",
            "Copy any unsaved text before exiting. Closing the dashboard normally keeps the tray running. Choose Exit from the tray menu to stop typing. Close UniLipi before running a trusted update.",
        )
        section(
            388,
            "Remove UniLipi",
            "In Windows Settings, open Apps → Installed apps. Locate UniLipi All-in-One and choose Uninstall. Fonts installed separately remain available to other Windows applications.",
        )
        section(
            562,
            "Report a problem",
            "Open Contact Us. Include the language, layout, Windows version, target app and steps that reproduce the issue. Remove sensitive content. Copy support report and paste it into a new email.",
        )
        rect(54, 772, 692, 213, LIGHT)
        pic(mark, 78, 823, 110, 110)
        label(220, 806, 497, 48, "Developed by Lomash Rishi", 26, NAVY, True)
        label(220, 866, 490, 43, "devrx200@gmail.com", 23, GREEN, True)
        label(220, 920, 477, 48, "UniLipi All-in-One   /   4.0 Ultimate", 18, NAVY)


if __name__ == "__main__":
    app = QApplication([])
    app.setStyleSheet(STYLE)
    app.setWindowIcon(icon())
    shots = pictures()
    logo = QPixmap("UniLipi-Logo.png")
    mark = QPixmap("UniLipi.png")
    Path("dist").mkdir(exist_ok=True)
    Path("compiler").mkdir(exist_ok=True)
    pdf = QPdfWriter("compiler/manual.pdf")
    pdf.setTitle("UniLipi All-in-One | User Guide")
    pdf.setCreator("Lomash Rishi")
    pdf.setPageSize(QPageSize(QPageSize.A4))
    pdf.setPageMargins(QMarginsF(0, 0, 0, 0))
    pdf.setResolution(96)
    painter = QPainter(pdf)
    try:
        for page in range(1, len(TITLES) + 1):
            if page > 1:
                pdf.newPage()
            p = painter
            p.setWindow(0, 0, 800, 1132)
            p.setRenderHint(QPainter.SmoothPixmapTransform)
            draw(page)
            img = QImage(800, 1132, QImage.Format_RGB32)
            with QPainter(img) as proof:
                p = proof
                p.setRenderHint(QPainter.SmoothPixmapTransform)
                draw(page)
            img.scaledToWidth(400, Qt.SmoothTransformation).save("compiler/page%d.png" % page)
    finally:
        painter.end()
    del pdf
    writer = PdfWriter(clone_from="compiler/manual.pdf")
    writer.add_metadata({"/Author": "Lomash Rishi", "/Subject": "Offline Indic typing for Windows"})
    for index, title in enumerate(TITLES):
        writer.add_outline_item(title=title, page_number=index)
        if index >= 2:
            y = 269 + 54 * (index - 2)
            writer.add_annotation(
                1,
                Link(
                    rect=(40, (1132 - y - 50) * 842 / 1132, 555, (1132 - y) * 842 / 1132),
                    target_page_index=index,
                ),
            )
    for i, y in [(0, 1020), (15, 862)]:
        writer.add_annotation(
            i,
            Link(
                rect=(42, (1132 - y - 45) * 842 / 1132, 524, (1132 - y) * 842 / 1132),
                url="mailto:devrx200@gmail.com",
            ),
        )
    writer.write("dist/UniLipi-User-Guide.pdf")
