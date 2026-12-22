# UniLipi 4.0

![UniLipi logo](UniLipi-Logo.png)

UniLipi is an offline Windows x64 typing and text conversion tool by **Lomash Rishi**. It supports 13 Indian languages, a floating language bar, a virtual keyboard, phonetic input, InScript and two preliminary Remington layouts. The converter supports Unicode, Kruti Dev 010, Chanakya and Indic script conversion.

**Development status** • Windows may block unsigned builds. The native Win+Space selector needs validation on a compatible Windows installation. Review the [technical notes](UNILIPI_ULTIMATE_SPEC.md) before deployment.

## Run from source

Use Windows x64, CPython 3.12 and PowerShell. From the project directory run

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe tests.py
.\.venv\Scripts\python.exe main.py
~~~

Select Hindi and Phonetic, click the editor and type **namaste** followed by Space. The expected result is **नमस्ते**. Closing the dashboard keeps the tray app running. Choose Exit from the tray menu to stop typing.

| Shortcut | Action |
| --- | --- |
| Ctrl+Shift+T | Toggle English and the selected language |
| Alt+Win+Space | Toggle and show the language list |
| Win+Space | Open the Windows keyboard switcher |
| Esc | Cancel the pending word |

When English (India) and English (US) are installed and the native selector is absent, the Home checkbox links those two layouts to UniLipi and English respectively. The optional x64 setup component adds a UniLipi selector under English (India). Keep the desktop app running.

## Privacy

The app uses a system-wide keyboard hook and processes keystrokes locally. Pending words can appear on the floating bar. Switch to English before sensitive entry because custom password controls may not be detected. The app does not upload typing history. The support link opens a mail client and lets you decide what to send.

## Build and test

Install Inno Setup 6 and Zig 0.13.0. Supply the tool paths if they are outside PATH.

~~~powershell
.\build.ps1 -Python .\.venv\Scripts\python.exe -Zig zig.exe -Iscc ISCC.exe
~~~

The build generates artwork, runs tests, creates the illustrated PDF, packages the application and installer, and verifies the offline resources. Find the results, source ZIP and SHA-256 checksums in **dist**. The optional **check_focus.py** test needs an interactive Windows desktop.

## Code signing policy

Development builds are unsigned. No signing service sponsorship is claimed. For a signed release, supply Windows SDK SignTool and a trusted RSA code-signing certificate in the current user's Personal store. Set UNILIPI_SIGNING_THUMBPRINT to its public thumbprint and use the -Release option. Signing requires network access for timestamping. Never commit credentials or private keys.

## License and support

[MIT license](LICENSE). The converter derives from [TypeSetu](https://github.com/ozairexe/typesetu) under its [MIT license](TypeSetu-LICENSE.txt). Third-party dependencies retain their own licenses. Font binaries are excluded. Supply only fonts you are licensed to use and distribute.

Contact [Lomash Rishi](mailto:devrx200@gmail.com) or [open an issue](https://github.com/lomashrishi/UniLipi/issues).
