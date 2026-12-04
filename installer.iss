
#define MyAppName "NKLauncher"
#define MyAppVersion "1.25.0"
#define MyAppExeName "NKLauncher.exe"

[Setup]
AppId={{C3D1B7A1-7B28-4A6E-9E8B-5F31B8A1E1D0}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
DefaultDirName={autopf}\NKLauncher
DefaultGroupName=NKLauncher
OutputDir=dist
OutputBaseFilename=NKLauncher-Setup
SetupIconFile=assets\icon.ico
Compression=lzma
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64

[Files]
Source: "dist\NKLauncher\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion

[Icons]
Name: "{group}\NKLauncher"; Filename: "{app}\NKLauncher.exe"
Name: "{autodesktop}\NKLauncher"; Filename: "{app}\NKLauncher.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional icons:"

[Run]
Filename: "{app}\NKLauncher.exe"; Description: "Launch NKLauncher"; Flags: postinstall nowait skipifsilent
