[Setup]
AppName=SpeakToFR
AppVersion=1.0.1
VersionInfoVersion=1.0.1.0
VersionInfoProductVersion=1.0.1.0
VersionInfoProductName=SpeakToFR
VersionInfoCompany=SpeakToFR
InfoBeforeFile=PRIVACY.txt
UsePreviousTasks=no
AppPublisher=SpeakToFR
DefaultDirName={pf32}\SpeakToFR
DefaultGroupName=SpeakToFR
DisableProgramGroupPage=yes
OutputBaseFilename=SetupSpeakToFR
Compression=lzma
SolidCompression=yes
UninstallDisplayIcon={app}\SpeakToFR.exe
PrivilegesRequired=admin
CloseApplications=yes
CloseApplicationsFilter=SpeakToFR.exe
AppMutex=SpeakToFR.Singleton

[Files]
Source: "LICENSE"; DestDir: "{app}"; DestName: "LICENSE.txt"; Flags: ignoreversion
Source: "dist\SpeakToFR\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "PRIVACY.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "help.html"; DestDir: "{app}"; Flags: ignoreversion

[InstallDelete]
; Ancienne version (exe unique) : les bibliotheques sont maintenant dans _internal
Type: filesandordirs; Name: "{app}\_internal"

[Icons]
Name: "{group}\SpeakToFR"; Filename: "{app}\SpeakToFR.exe"
Name: "{group}\Desinstaller SpeakToFR"; Filename: "{uninstallexe}"

[Tasks]
Name: "translation"; Description: "Envoyer à Google les textes à traduire"; Flags: unchecked
Name: "remote"; Description: "Charger les images et styles depuis les sites d’origine"; Flags: unchecked
Name: "autorun"; Description: "Lancer SpeakToFR au demarrage de Windows"; Flags: unchecked

[INI]
Filename: "{app}\privacy.ini"; Section: "privacy"; Key: "installation"; String: "{code:InstallStamp}"; Flags: uninsdeletesection
Filename: "{app}\privacy.ini"; Section: "privacy"; Key: "translation"; String: "0"; Tasks: not translation
Filename: "{app}\privacy.ini"; Section: "privacy"; Key: "translation"; String: "1"; Tasks: translation
Filename: "{app}\privacy.ini"; Section: "privacy"; Key: "remote"; String: "0"; Tasks: not remote
Filename: "{app}\privacy.ini"; Section: "privacy"; Key: "remote"; String: "1"; Tasks: remote

[Registry]
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "SpeakToFR"; ValueData: """{app}\SpeakToFR.exe"""; Tasks: autorun

[Run]
Filename: "{app}\SpeakToFR.exe"; Description: "Demarrer SpeakToFR"; Flags: nowait postinstall skipifsilent
Filename: "{app}\help.html"; Description: "Ouvrir l'aide"; Flags: postinstall shellexec skipifsilent

[Code]
function InstallStamp(Param: String): String;
begin
  Result := GetDateTimeString('yyyymmddhhnnss', '-', ':');
end;
