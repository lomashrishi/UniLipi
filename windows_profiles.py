"""Respect the native Win+Space switcher and follow its selected profile."""

import ctypes as c
import winreg

from ime_engine import P, focus, user

kernel = c.WinDLL("kernel32", use_last_error=True)
kernel.OpenEventW.argtypes = [c.c_uint, c.c_int, c.c_wchar_p]
kernel.OpenEventW.restype = P
kernel.CloseHandle.argtypes = [P]
user.GetWindowThreadProcessId.argtypes = [P, P]
user.GetKeyboardLayout.restype = P
INDIA = 0x40094009
US = 0x04090409
HINDI = 0x04390439


def registered():
    try:
        with winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE,
            r"SOFTWARE\Classes\CLSID\{546027EA-E335-476B-8E78-E34511A71ACD}\InprocServer32",
        ):
            return True
    except OSError:
        return False


def available():
    count = user.GetKeyboardLayoutList(0, None)
    items = (P * count)()
    n = user.GetKeyboardLayoutList(count, items)
    return {v & 0xFFFFFFFF for v in items[:n] if v}


def current(native):
    tid = user.GetWindowThreadProcessId(focus(), None)
    if not tid:
        return None
    if native:
        handle = kernel.OpenEventW(0x100000, False, "Local\\UniLipi.546027ea." + str(tid))
        if handle:
            kernel.CloseHandle(handle)
            return "UniLipi"
    return (user.GetKeyboardLayout(tid) or 0) & 0xFFFFFFFF


class Switcher:
    def __init__(self, ime):
        self.ime = ime
        self.native = registered()
        self.pair = not self.native and {INDIA, US} <= available()
        self.last = None
        self.pending = 0

    def watch(self):
        # Never suppress the OS shortcut. Windows may commit on Win release.
        self.pending = 40

    def poll(self):
        self.observe(current(self.native))

    def observe(self, value):
        if not value:
            return
        previous = self.last
        self.last = value
        if self.pending:
            self.pending -= 1
        if value == previous:
            return
        if value == "UniLipi":
            self.ime.select(active=True)
        elif previous == "UniLipi":
            self.ime.select(active=False)
        elif previous is not None and self.pending:
            if value == HINDI and not self.native:
                self.ime.select(lang="Hindi")
            else:
                self.ime.select(active=self.pair and value == INDIA)
