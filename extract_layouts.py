"""Build keyboard data from Windows KBDTABLES (64-bit)."""

import ctypes as c
import json
from pathlib import Path


class Table(c.Structure):
    _fields_ = [("rows", c.c_void_p), ("count", c.c_ubyte), ("size", c.c_ubyte)]


def extract(name):
    dll = c.WinDLL("kbdin" + name + ".dll", winmode=0x800)
    dll.KbdLayerDescriptor.restype = c.POINTER(c.c_void_p)
    tables = dll.KbdLayerDescriptor()
    entries = c.cast(tables[1], c.POINTER(Table))
    result = {}
    for table in entries:
        if not table.rows:
            break
        ptr = table.rows
        while vk := c.c_ubyte.from_address(ptr).value:
            for shift in range(min(2, table.count)):
                char = c.c_wchar.from_address(ptr + 2 + shift * 2).value
                if vk < 255 and char and ord(char) < 0xF000 and char.isprintable():
                    result[str(vk + 256 * shift)] = char
            ptr += table.size
    return result


if __name__ == "__main__":
    layouts = {name: extract(name) for name in "dev be2 asa pun guj ori tam tel kan mal".split()}
    Path("layouts.json").write_text(json.dumps(layouts), encoding="utf8")
