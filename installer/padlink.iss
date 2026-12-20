; Pad Link installer (Inno Setup 6). Built by CI from dist\PadLink:
;   iscc /DAppVersion=1.0.0 installer\padlink.iss
; Installs per user (no admin prompt), adds Start Menu / optional desktop shortcut,
; and can install the ViGEmBus driver that ships with the app.

#ifndef AppVersion
  #define AppVersion "1.0.0"
#endif

[Setup]
AppId={{6F1F3C52-6A4B-4C53-9C1D-5A1E0D2B7A11}
AppName=Pad Link
AppVersion={#AppVersion}
AppPublisher=Pad Link contributors
AppPublisherURL=https://github.com/NixxyHorwitz/padlink
AppSupportURL=https://github.com/NixxyHorwitz/padlink/issues
DefaultDirName={localappdata}\Programs\Pad Link
DefaultGroupName=Pad Link
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir=..\dist
OutputBaseFilename=PadLink-{#AppVersion}-setup
SetupIconFile=..\assets\padlink.ico
UninstallDisplayIcon={app}\PadLink.exe
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
CloseApplications=yes

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[CustomMessages]
english.DriverTask=Install the ViGEmBus driver (required once, asks for admin)
english.DriverGroup=Driver:

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked
Name: "driver"; Description: "{cm:DriverTask}"; GroupDescription: "{cm:DriverGroup}"; Check: not ViGEmInstalled

[Files]
Source: "..\dist\PadLink\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Pad Link"; Filename: "{app}\PadLink.exe"
Name: "{group}\{cm:UninstallProgram,Pad Link}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\Pad Link"; Filename: "{app}\PadLink.exe"; Tasks: desktopicon

[Run]
Filename: "msiexec.exe"; Parameters: "/i ""{app}\_internal\vgamepad\win\vigem\install\x64\ViGEmBusSetup_x64.msi"""; \
  StatusMsg: "ViGEmBus..."; Tasks: driver; Flags: shellexec waituntilterminated
Filename: "{app}\PadLink.exe"; Description: "{cm:LaunchProgram,Pad Link}"; Flags: nowait postinstall skipifsilent

[Code]
function ViGEmInstalled: Boolean;
begin
  Result := RegKeyExists(HKLM, 'SYSTEM\CurrentControlSet\Services\ViGEmBus');
end;
