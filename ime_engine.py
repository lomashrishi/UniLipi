"""Offline Unicode composition, conversion and Win32 keyboard delivery."""

import ctypes as c
import json
import re
from pathlib import Path

from indic_transliteration import sanscript
from PySide6.QtCore import QObject, Signal
from PySide6.QtQml import QJSEngine, QJSValue

ROOT = Path(__file__).resolve().parent
LANG = dict(
    zip(
        "Hindi Marathi Nepali Sanskrit Bengali Assamese Punjabi Gujarati Odia Tamil Telugu Kannada Malayalam".split(),
        "dev dev dev dev be2 asa pun guj ori tam tel kan mal".split(),
    )
)
CODES = dict(zip(LANG, "HI MR NE SA BN AS PA GU OR TA TE KN ML".split()))
SCRIPTS = dict(
    zip(
        dict.fromkeys(LANG.values()),
        "devanagari bengali assamese gurmukhi gujarati oriya tamil telugu kannada malayalam".split(),
    )
)
TABLES = json.loads((ROOT / "layouts.json").read_text())
LAYOUTS = ["Phonetic", "Universal InScript", "Remington GAIL", "Remington CBI"]
ROWS = ["`1234567890-=", "qwertyuiop[]\\", "asdfghjkl;'", "zxcvbnm,./"]
KEYS = "".join(ROWS)
UPPER = '~!@#$%^&*()_+QWERTYUIOP{}|ASDFGHJKL:"ZXCVBNM<>?'
VK = dict(
    zip(
        KEYS,
        [
            192,
            *map(ord, "1234567890"),
            189,
            187,
            *map(ord, "QWERTYUIOP"),
            219,
            221,
            220,
            *map(ord, "ASDFGHJKL"),
            186,
            222,
            *map(ord, "ZXCVBNM"),
            188,
            190,
            191,
        ],
    )
)
REV = {v: k for k, v in VK.items()}
GAIL = dict(
    zip(
        KEYS + UPPER,
        (
            "ृ 1 2 3 4 5 6 7 8 9 0 . त्र "
            "ु ू म त ज ल न प व च ख् , ? "
            "ं े क ि ह ी र ा स य श् "
            "्र ग ब अ इ द उ ए ण् ध् "
            "् ! / ः + ज्ञ - क्ष द्व ( ) ऋ = "
            "फ ॅ म् त् ज् ल् न् प् व् च् छ द्व । "
            "। ै क् थ् ळ भ् श्र ज्ञ स् रू ष् "
            "र् ग् ब् ट ठ छ ड ढ झ घ्"
        ).split(),
        strict=True,
    )
)
CBI = {**GAIL, "`": "्", "~": "ृ", "+": "्", "\\": "।", "|": "?", "J": "ऱ"}
WORDS = dict(
    namaste="नमस्ते",
    hindi="हिंदी",
    bharat="भारत",
    mera="मेरा",
    naam="नाम",
    hai="है",
    hain="हैं",
    aap="आप",
    kaise="कैसे",
    main="मैं",
    kya="क्या",
    mein="में",
    hoon="हूँ",
    dhanyavad="धन्यवाद",
    dhanyavaad="धन्यवाद",
    ram="राम",
    shri="श्री",
    swagat="स्वागत",
    aur="और",
    ek="एक",
    ki="की",
    se="से",
    ke="के",
    ko="को",
    nahi="नहीं",
    namaskar="नमस्कार",
)


def translate(text, src, dest):
    return text if src == dest else sanscript.transliterate(text, src, dest)


def phonetic(word, lang):
    target = SCRIPTS[LANG[lang]]
    if word.lower() in WORDS:
        return translate(WORDS[word.lower()], "devanagari", target)
    roman = word.replace("w", "v").replace("chh", "Ch")
    text = translate(roman, "itrans", target)
    if lang in ("Hindi", "Marathi", "Nepali", "Punjabi", "Gujarati", "Bengali", "Assamese"):
        text = text.removesuffix(translate("्", "devanagari", target))
    return text


def mapped(lang, layout, key, shift):
    char = UPPER[KEYS.index(key)] if shift else key
    if layout == LAYOUTS[0]:
        return char
    if layout == LAYOUTS[1]:
        table = LANG[lang]
        if shift and key in "345678" and table == "dev":
            return ["्र", "र्", "ज्ञ", "त्र", "क्ष", "श्र"][int(key) - 3]
        return TABLES[table].get(str(VK[key] + 256 * shift), char)
    return (GAIL if layout == LAYOUTS[2] else CBI)[char]


def remington(keys, layout):
    chars = "".join((GAIL if layout == LAYOUTS[2] else CBI)[k] for k in keys)
    for old, new in [
        ("्ा", ""),
        ("अा", "आ"),
        ("आे", "ओ"),
        ("आै", "औ"),
        ("एे", "ऐ"),
        ("ाे", "ो"),
        ("ाै", "ौ"),
    ]:
        chars = chars.replace(old, new)
    base = r"[क-हक़-य़]़?(?:्[क-हक़-य़]़?)*"
    chars = re.sub("ि(" + base + ")", r"\1ि", chars)
    return re.sub("(" + base + "[ा-ौ]*ं?)र्", r"र्\1", chars)


class Converter:
    def __init__(self):
        self.engine = QJSEngine()
        result = self.engine.evaluate(
            "var window=this;\n" + (ROOT / "engines.js").read_text(encoding="utf8")
        )
        if result.isError():
            raise RuntimeError(result.toString())
        self.fn = self.engine.evaluate("TypeSetu.convert")

    def legacy(self, src, dst, text):
        value = self.fn.call([QJSValue(x) for x in (src, dst, text)])
        if value.isError():
            raise ValueError(value.toString())
        return value.toString()

    def convert(self, src, dst, text):
        if src == dst:
            return text
        if src in ("krutidev", "chanakya"):
            text = self.legacy(src, "unicode", text)
            src = "devanagari"
        if dst in ("krutidev", "chanakya"):
            return self.legacy("unicode", dst, translate(text, src, "devanagari"))
        return translate(text, src, dst)


user = c.WinDLL("user32", use_last_error=True)
P = c.c_void_p
L = c.c_ssize_t
HOOK = c.WINFUNCTYPE(L, c.c_int, c.c_size_t, L)
user.SetWindowsHookExW.restype = P
user.SetWindowsHookExW.argtypes = [c.c_int, HOOK, P, c.c_uint]
user.CallNextHookEx.restype = L
user.CallNextHookEx.argtypes = [P, c.c_int, c.c_size_t, L]
user.GetForegroundWindow.restype = P
user.UnhookWindowsHookEx.argtypes = [P]


class KeyboardInput(c.Structure):
    _fields_ = [
        ("key", c.c_ushort),
        ("scan", c.c_ushort),
        ("flags", c.c_ulong),
        ("time", c.c_ulong),
        ("extra", P),
    ]


class Event(c.Structure):
    _fields_ = [("type", c.c_ulong), ("data", KeyboardInput), ("pad", c.c_byte * 8)]


def send(text):
    events = []
    raw = text.encode("utf-16-le")
    for unit in (int.from_bytes(raw[i : i + 2], "little") for i in range(0, len(raw), 2)):
        special = unit in (8, 13, 32)
        for flag in (0, 2):
            events.append(
                Event(
                    1,
                    KeyboardInput(
                        unit if special else 0,
                        0 if special else unit,
                        flag if special else flag | 4,
                    ),
                )
            )
    if events and user.SendInput(
        len(events), (Event * len(events))(*events), c.sizeof(Event)
    ) != len(events):
        raise OSError("Windows did not accept the keystrokes. Check the target app permissions.")


def down(vk):
    return bool(user.GetAsyncKeyState(vk) & 0x8000)


class ThreadInfo(c.Structure):
    _fields_ = [
        ("size", c.c_uint),
        ("flags", c.c_uint),
        ("active", P),
        ("focus", P),
        ("other", P * 4),
        ("rect", c.c_long * 4),
    ]


def focus():
    info = ThreadInfo(c.sizeof(ThreadInfo))
    user.GetGUIThreadInfo(0, c.byref(info))
    return info.focus or user.GetForegroundWindow()


def password(hwnd):
    name = c.create_unicode_buffer(64)
    user.GetClassNameW(P(hwnd), name, len(name))
    return "edit" in name.value.lower() and user.GetWindowLongW(P(hwnd), -16) & 32


class IME(QObject):
    changed = Signal()
    switch_list = Signal()
    win_space = Signal()
    error = Signal(str)

    def __init__(self):
        super().__init__()
        self.lang, self.layout, self.active = "Hindi", LAYOUTS[0], False
        self.keys = ""
        self.target = None
        self.handle = None
        self.callback = HOOK(self.hook)
        self.blocked = set()

    def start(self):
        self.handle = user.SetWindowsHookExW(13, self.callback, None, 0)
        if not self.handle:
            raise c.WinError(c.get_last_error())

    def stop(self):
        if self.handle:
            user.UnhookWindowsHookEx(self.handle)
            self.handle = None

    def select(self, lang=None, layout=None, active=True):
        self.lang, self.layout, self.active = lang or self.lang, layout or self.layout, active
        if LANG[self.lang] != "dev" and self.layout in LAYOUTS[2:]:
            self.layout = LAYOUTS[0]
        self.keys = ""
        self.changed.emit()

    def preview(self):
        if not self.keys:
            return ""
        return (
            phonetic(self.keys, self.lang)
            if self.layout == LAYOUTS[0]
            else remington(self.keys, self.layout)
        )

    def process(self, vk, shift=False):
        target = focus()
        if target != self.target:
            self.keys = ""
            self.target = target
            self.changed.emit()
        if not target or password(target):
            return False
        if vk in (8, 27) and self.keys:
            self.keys = self.keys[:-1] if vk == 8 else ""
        elif vk in (13, 32) and self.keys:
            text = self.preview()
            if focus() == target:
                send(text + chr(vk))
            self.keys = ""
        elif vk in REV:
            key = REV[vk]
            char = UPPER[KEYS.index(key)] if shift else key
            if self.layout == LAYOUTS[1]:
                send(mapped(self.lang, self.layout, key, shift))
            elif self.layout in LAYOUTS[2:] or char.isalpha():
                self.keys += char
            elif self.keys:
                send(self.preview() + char)
                self.keys = ""
            else:
                return False
        else:
            if self.keys and vk in (9, 33, 34, 35, 36, 37, 38, 39, 40, 46):
                self.keys = ""
                self.changed.emit()
            return False
        self.changed.emit()
        return True

    def hook(self, code, msg, ptr):
        try:
            if code >= 0:
                vk, _, flags = c.cast(ptr, c.POINTER(c.c_uint))[:3]
                if not flags & 16:
                    if flags & 128:
                        if vk in self.blocked:
                            self.blocked.discard(vk)
                            return 1
                    elif vk == 32 and down(18) and (down(91) or down(92)) and not down(17):
                        if vk not in self.blocked:
                            self.select(active=not self.active)
                            self.switch_list.emit()
                        self.blocked.add(vk)
                        return 1
                    elif vk == 32 and (down(91) or down(92)) and not down(18):
                        self.win_space.emit()
                    elif (
                        vk == 84
                        and down(17)
                        and down(16)
                        and not down(18)
                        and not (down(91) or down(92))
                    ):
                        if vk not in self.blocked:
                            self.select(active=not self.active)
                        self.blocked.add(vk)
                        return 1
                    elif (
                        self.active
                        and not any(map(down, (17, 18, 91, 92)))
                        and self.process(vk, down(16))
                    ):
                        self.blocked.add(vk)
                        return 1
        except Exception as exc:
            self.select(active=False)
            self.error.emit(str(exc))
        return user.CallNextHookEx(None, code, msg, ptr)
