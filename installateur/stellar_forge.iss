#define NomJeu "Stellar Forge VR"
#define VersionJeu "0.18"

[Setup]
AppId={{8F3C2A51-6B7D-4E19-9C2E-5A1F0B7D3E42}
AppName={#NomJeu}
AppVersion={#VersionJeu}
AppVerName={#NomJeu} {#VersionJeu}
AppPublisher=Tibo
DefaultDirName={autopf}\Stellar Forge VR
DefaultGroupName=Stellar Forge VR
DisableProgramGroupPage=yes
OutputDir=..\builds\installateur
OutputBaseFilename=StellarForge_Installation_{#VersionJeu}
SetupIconFile=..\assets\interface\icone.ico
UninstallDisplayIcon={app}\icone.ico
UninstallDisplayName={#NomJeu}
WizardStyle=modern
WizardSizePercent=110
WizardImageFile=assistant_grand_100.bmp,assistant_grand_150.bmp,assistant_grand_250.bmp
WizardSmallImageFile=assistant_petit_100.bmp,assistant_petit_150.bmp,assistant_petit_250.bmp
WizardImageStretch=yes
Compression=lzma2/ultra64
SolidCompression=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequiredOverridesAllowed=dialog

[Languages]
Name: "french"; MessagesFile: "compiler:Languages\French.isl"

[Messages]
french.WelcomeLabel1=Bienvenue dans Stellar Forge
french.WelcomeLabel2=Ce programme va installer le flipper Stellar Forge sur votre ordinateur.%n%nDeux raccourcis seront créés :%n- Stellar Forge VR, pour jouer avec un casque (Quest Link, SteamVR...)%n- Stellar Forge PC, pour jouer à l'écran au clavier ou à la manette.%n%nDeux rampes, deux trous de verrouillage, un multibille à trois billes et un écran à points animé vous attendent.
french.FinishedLabel=Stellar Forge est installé. Bonne partie !

[Tasks]
Name: "bureau"; Description: "Créer des raccourcis sur le Bureau"; GroupDescription: "Raccourcis :"

[Files]
Source: "..\builds\windows_vr\flipper_vr.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\builds\windows_bureau\flipper_vr_bureau.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\assets\interface\icone.ico"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Stellar Forge VR"; Filename: "{app}\flipper_vr.exe"; IconFilename: "{app}\icone.ico"
Name: "{group}\Stellar Forge PC"; Filename: "{app}\flipper_vr_bureau.exe"; IconFilename: "{app}\icone.ico"
Name: "{group}\Désinstaller Stellar Forge"; Filename: "{uninstallexe}"
Name: "{autodesktop}\Stellar Forge VR"; Filename: "{app}\flipper_vr.exe"; IconFilename: "{app}\icone.ico"; Tasks: bureau
Name: "{autodesktop}\Stellar Forge PC"; Filename: "{app}\flipper_vr_bureau.exe"; IconFilename: "{app}\icone.ico"; Tasks: bureau

[Run]
Filename: "{app}\flipper_vr_bureau.exe"; Description: "Lancer Stellar Forge PC"; Flags: nowait postinstall skipifsilent
