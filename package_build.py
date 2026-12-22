"""Validate bundled offline resources, then refresh source and checksums."""

from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from PyInstaller.archive.readers import CArchiveReader

dist = Path("dist")
exe = dist / "UniLipi_All_In_One.exe"
setup = dist / "UniLipi_Setup.exe"
pdf = dist / "UniLipi-User-Guide.pdf"
source = dist / "UniLipi-Source.zip"
files = """.gitignore windows_profiles.py profile.cpp branding.py version.txt UniLipi-small.svg UniLipi.svg UniLipi.ico UniLipi-Logo.png UniLipi.png main.py ime_engine.py floating_bar.py font_install.py guide.py tests.py
check_focus.py extract_layouts.py package_build.py build.ps1 requirements.txt
installer.iss finish.inc README.md LICENSE TypeSetu-LICENSE.txt engines.js
UNILIPI_ULTIMATE_SPEC.md layouts.json fonts/README.txt""".split()


def package():
    for path in (exe, setup):
        with path.open("rb") as stream:
            if stream.read(2) != b"MZ":
                raise ValueError(f"Invalid Windows executable {path}")
    if not pdf.read_bytes().rstrip().endswith(b"%%EOF"):
        raise ValueError("Incomplete guide")
    archive = CArchiveReader(str(exe))
    for path in (
        pdf,
        Path("UniLipi.ico"),
        Path("UniLipi-Logo.png"),
        Path("layouts.json"),
        Path("engines.js"),
        Path("TypeSetu-LICENSE.txt"),
        Path("LICENSE"),
    ):
        if archive.extract(path.name) != path.read_bytes():
            raise ValueError(f"Bundled resource differs from {path}")
    if not any(name.endswith("_devanagari_vowel_to_marks.toml") for name in archive.toc):
        raise ValueError("Missing transliteration data")
    tmp = source.with_suffix(".tmp")
    with ZipFile(tmp, "w", ZIP_DEFLATED) as z:
        for name in files:
            z.write(name)
    with ZipFile(tmp) as z:
        if z.testzip() or set(z.namelist()) != set(files):
            raise ValueError("Source validation failed")
    tmp.replace(source)
    sums = []
    for path in (exe, setup, pdf, source):
        sums.append(f"{sha256(path.read_bytes()).hexdigest()}  {path.name}\n")
    (dist / "SHA256SUMS.txt").write_bytes("".join(sums).encode("ascii"))
    print("Offline resources, source archive and checksums verified.")


if __name__ == "__main__":
    package()
