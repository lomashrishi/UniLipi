import ctypes as c
import os
import shutil
import sys
import winreg
from pathlib import Path

from PySide6.QtGui import QRawFont

from ime_engine import ROOT, user

NAMES = ["Aparajita.ttf", "Kokila.ttf", "Chanakya.ttf", "Kruti_Dev_010.ttf", "Mangal.ttf"]
EXTERNAL = (Path(sys.executable).parent if getattr(sys, "frozen", False) else ROOT) / "fonts"
DEST = Path(os.environ["WINDIR"]) / "Fonts"


def source(name):
    return next(
        (path / name for path in (EXTERNAL, ROOT / "fonts") if (path / name).is_file()), None
    )


def status(name):
    if (DEST / name).exists():
        return "Already present"
    return "Ready" if source(name) else "File missing"


def install():
    if not c.windll.shell32.IsUserAnAdmin():
        return "Administrator rights required. Run UniLipi as administrator to install fonts."
    results = []
    for name in NAMES:
        path = source(name)
        target = DEST / name
        if status(name) != "Ready":
            results.append(name + " — " + status(name))
            continue
        try:
            font = QRawFont(str(path), 16)
            if not font.isValid():
                raise ValueError("Invalid font")
            label = font.familyName() + " (TrueType)"
            with winreg.OpenKey(
                winreg.HKEY_LOCAL_MACHINE,
                r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts",
                0,
                winreg.KEY_READ | winreg.KEY_SET_VALUE | winreg.KEY_WOW64_64KEY,
            ) as reg:
                try:
                    winreg.QueryValueEx(reg, label)
                except FileNotFoundError:
                    pass
                else:
                    raise ValueError("Family already registered")
                with path.open("rb") as src, target.open("xb") as out:
                    try:
                        shutil.copyfileobj(src, out)
                    except Exception:
                        out.close()
                        target.unlink()
                        raise
                loaded = False
                try:
                    loaded = c.windll.gdi32.AddFontResourceW(str(target))
                    if not loaded:
                        raise ValueError("Windows rejected font")
                    winreg.SetValueEx(reg, label, 0, winreg.REG_SZ, name)
                except Exception:
                    if loaded:
                        c.windll.gdi32.RemoveFontResourceW(str(target))
                    target.unlink()
                    raise
            results.append(name + " — Installed")
        except Exception as exc:
            results.append(name + " — " + str(exc))
    user.SendMessageTimeoutW(0xFFFF, 0x1D, 0, 0, 2, 1000, None)
    return "\n".join(results)
