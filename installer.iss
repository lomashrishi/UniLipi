[Setup]
#ifdef SignedBuild
SignTool=uni
SignedUninstaller=yes
#endif
AppName=UniLipi All-in-One
AppVersion=4.0
AppPublisher=Lomash Rishi
AppSupportURL=mailto:devrx200@gmail.com
VersionInfoCompany=Lomash Rishi
VersionInfoDescription=UniLipi All-in-One Setup
VersionInfoVersion=4.0.0.0
SetupIconFile=UniLipi.ico
WizardImageFile=wizard.bmp
WizardSmallImageFile=badge.bmp
DisableWelcomePage=no
DefaultDirName={autopf}\UniLipi
DefaultGroupName=UniLipi
OutputDir=dist
OutputBaseFilename=UniLipi_Setup
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=admin
Compression=zip
WizardStyle=modern
UninstallDisplayIcon={app}\UniLipi_All_In_One.exe

[Messages]
WelcomeLabel1=Welcome to UniLipi All-in-One
WelcomeLabel2=Set up offline typing in 13 Indian languages on this computer.%n%nClose any running copy of UniLipi before continuing.%n%nDeveloped by Lomash Rishi%n devrx200@gmail.com
FinishedLabel=UniLipi is installed. Open the local user guide below or click Finish to close Setup.%n%nDeveloped by Lomash Rishi  |  devrx200@gmail.com

[Tasks]
Name: "profile"; Description: "Add UniLipi to Win+Space (English India, x64 desktop apps)"; Flags: unchecked

[Registry]
Root: HKLM64; Subkey: "SOFTWARE\Classes\CLSID\{{546027EA-E335-476B-8E78-E34511A71ACD}"; ValueType: string; ValueData: "UniLipi"; Flags: uninsdeletekey; Tasks: profile
Root: HKLM64; Subkey: "SOFTWARE\Classes\CLSID\{{546027EA-E335-476B-8E78-E34511A71ACD}\InprocServer32"; ValueType: string; ValueData: "{app}\UniLipiProfile.dll"; Tasks: profile
Root: HKLM64; Subkey: "SOFTWARE\Classes\CLSID\{{546027EA-E335-476B-8E78-E34511A71ACD}\InprocServer32"; ValueName: "ThreadingModel"; ValueType: string; ValueData: "Apartment"; Tasks: profile

[Files]
Source: "LICENSE"; DestDir: "{app}"
Source: "dist\UniLipi-User-Guide.pdf"; DestDir: "{app}"; Flags: ignoreversion
Source: "dist\UniLipi_All_In_One.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "compiler\UniLipiProfile.dll"; DestDir: "{app}"; Flags: regserver 64bit restartreplace uninsrestartdelete; Tasks: profile
Source: "UNILIPI_ULTIMATE_SPEC.md"; DestDir: "{app}"
Source: "TypeSetu-LICENSE.txt"; DestDir: "{app}"
Source: "fonts\README.txt"; DestDir: "{app}\fonts"

[Icons]
Name: "{group}\UniLipi"; Filename: "{app}\UniLipi_All_In_One.exe"
Name: "{commondesktop}\UniLipi"; Filename: "{app}\UniLipi_All_In_One.exe"
Name: "{group}\UniLipi User Guide"; Filename: "{app}\UniLipi-User-Guide.pdf"
#include "finish.inc"
