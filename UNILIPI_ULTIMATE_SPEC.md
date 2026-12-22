# UniLipi All-in-One 4.0 Ultimate

Windows x64. Run UniLipi_Setup.exe or the standalone UniLipi_All_In_One.exe. Setup places UniLipi-User-Guide.pdf beside the program. Its completion page links to the local guide. Use Finish to close setup. The PDF requires no network.

## Operation

The process starts in English. Select a language or press Ctrl+Shift+T. The tray menu restores the dashboard or exits. Switch to English for private fields. The bar displays uncommitted words. No text history is saved by the typing engine.

The Python low-level keyboard hook intercepts mapped keys and sends Unicode with SendInput. The optional x64 TSF selector registers a UniLipi profile under English (India). The desktop process must be running to handle input. Use a US English physical layout. A change of focus can discard pending text. Standard Windows password edits are excluded, but custom and browser fields may not be detected. Avoid using this tool for sensitive entry. Some elevated, remote and protected apps may reject simulated input.

Phonetic uses indic-transliteration, ITRANS and a small Hindi word list. Hindi, Marathi, Nepali and Sanskrit share Devanagari. Assamese, Bengali, Punjabi, Gujarati, Odia, Tamil, Telugu, Kannada and Malayalam use separate tables. InScript normal and Shift mappings were generated from Windows KBD tables with extract_layouts.py. AltGr and extended combinations are not implemented. Remington maps are preliminary, including CBI-specific keys. Check critical documents manually.

Converter uses TypeSetu under the included MIT license and indic-transliteration. Input supports UTF-8, BOM-marked UTF-16 and Windows-1252 fallback. Output is UTF-8 with BOM. Conversion between scripts can lose distinctions. Verify results before replacing a source.

## Fonts

Supply licensed Aparajita.ttf, Kokila.ttf, Chanakya.ttf, Kruti_Dev_010.ttf and Mangal.ttf in fonts before building or in the fonts folder beside the EXE. No font binaries supplied. Installation uses Windows Fonts, HKLM font registration and WM_FONTCHANGE. Existing files and registered families are skipped. Installed system fonts remain after uninstall.

## Build

Use 64-bit CPython 3.12 and Inno Setup 6. Install requirements.txt in a virtual environment. Run python tests.py, then run build.ps1 with -Python pointing to python.exe and -Iscc pointing to ISCC.exe. Output is in dist. The requested admin manifest prompts for elevation. Builds are unsigned. Review dependency licensing before redistribution.

## References

- https://github.com/ozairexe/typesetu
- https://github.com/indic-transliteration/indic_transliteration_py
- https://indiatyping.com/images/Hindi-remington-gail-keyboard-layout.pdf
- https://indiatyping.com/images/Hindi-remington-cbi-keyboard-layout.pdf
