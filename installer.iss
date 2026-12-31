; Inno Setup script. Run build.ps1, which compiles the game first.
#ifndef AppVersion
  #define AppVersion "1.2.0"
#endif

[Setup]
AppId={{206DB0A1-C9BE-566E-BB9E-19B571BC2853}
AppName=Brain Baffler
AppVersion={#AppVersion}
AppVerName=Brain Baffler {#AppVersion}
DefaultDirName={autopf}\LED Word Arcade
DefaultGroupName=Brain Baffler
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
; The game had another name before 1.1.0.
Type: files; Name: "{autoprograms}\LED Word Arcade.lnk"
Type: files; Name: "{autodesktop}\LED Word Arcade.lnk"

[Files]
Source: "dist\LEDWordArcade\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{autoprograms}\Brain Baffler"; Filename: "{app}\LEDWordArcade.exe"
Name: "{autodesktop}\Brain Baffler"; Filename: "{app}\LEDWordArcade.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\LEDWordArcade.exe"; Description: "&Play Brain Baffler now"; Flags: nowait postinstall skipifsilent
Filename: "{app}\LEDWordArcade.exe"; Flags: nowait; Check: Reopen

[Code]
{ When the program itself starts this installer to update, it gives its
  number. Wait until it has closed, then open the new version. }
function OpenProcess(Access: Cardinal; Inherit: Boolean;
  Process: Cardinal): THandle; external 'OpenProcess@kernel32.dll stdcall';
function WaitForSingleObject(Handle: THandle;
  Milliseconds: Cardinal): Cardinal;
  external 'WaitForSingleObject@kernel32.dll stdcall';
function CloseHandle(Handle: THandle): Boolean;
  external 'CloseHandle@kernel32.dll stdcall';

function InitializeSetup: Boolean;
var
  Process: THandle;
begin
  Process := OpenProcess($100000, False,
    StrToIntDef(ExpandConstant('{param:WAITFOR|0}'), 0));
  if Process <> 0 then
  begin
    WaitForSingleObject(Process, 30000);
    CloseHandle(Process);
  end;
  Result := True;
end;

function Reopen: Boolean;
begin
  Result := WizardSilent and (ExpandConstant('{param:REOPEN|0}') = '1');
end;
