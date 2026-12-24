; Inno Setup script. Run build.ps1, which compiles the game first.
#ifndef AppVersion
  #define AppVersion "1.0.0"
#endif

[Setup]
AppId={{206DB0A1-C9BE-566E-BB9E-19B571BC2853}
AppName=LED Word Arcade
AppVersion={#AppVersion}
AppVerName=LED Word Arcade {#AppVersion}
DefaultDirName={autopf}\LED Word Arcade
DefaultGroupName=LED Word Arcade
DisableProgramGroupPage=yes
; Installs for the current user, so no administrator password is needed.
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
OutputDir=dist
OutputBaseFilename=LEDWordArcadeSetup-{#AppVersion}
UninstallDisplayIcon={app}\LEDWordArcade.exe
SetupIconFile=assets\icon.ico
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Tasks]
Name: "desktopicon"; Description: "Put a shortcut on the &desktop"

[InstallDelete]
; Clear the old version's libraries when upgrading.
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "dist\LEDWordArcade\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{autoprograms}\LED Word Arcade"; Filename: "{app}\LEDWordArcade.exe"
Name: "{autodesktop}\LED Word Arcade"; Filename: "{app}\LEDWordArcade.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\LEDWordArcade.exe"; Description: "&Play LED Word Arcade now"; Flags: nowait postinstall skipifsilent
