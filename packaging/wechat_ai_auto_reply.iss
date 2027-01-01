#define AppName "微信AI自动回复"
#define AppVersion "0.1.0"
#define AppPublisher "Wan-1230"
#define AppExeName "wechat_ai_control_center.exe"
#define PackageDir "..\test-package"

[Setup]
AppId={{B2B9F08E-1FBB-4EE0-9D51-7B5F36E4D27D}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher={#AppPublisher}
AppPublisherURL=https://github.com/Wan-1230/WeChat-AI
DefaultDirName={localappdata}\微信AI自动回复
DisableDirPage=no
UsePreviousAppDir=yes
AlwaysShowDirOnReadyPage=yes
LanguageDetectionMethod=none
UsePreviousLanguage=no
ShowLanguageDialog=yes
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesInstallIn64BitMode=x64
OutputDir=..\installer
OutputBaseFilename=微信AI自动回复-安装包
SetupIconFile=..\wechat_ai_auto_reply.ico
UninstallDisplayIcon={app}\wechat_ai_auto_reply.ico
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes
RestartApplications=no
Uninstallable=yes
AllowNoIcons=yes

[Languages]
Name: "chinesesimp"; MessagesFile: "compiler:Languages\ChineseSimplified.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[CustomMessages]
chinesesimp.CreateDesktopShortcut=创建桌面快捷方式
english.CreateDesktopShortcut=Create a desktop shortcut
chinesesimp.AdditionalShortcuts=附加快捷方式：
english.AdditionalShortcuts=Additional shortcuts:
chinesesimp.StartApp=启动{#AppName}
english.StartApp=Start {#AppName}

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopShortcut}"; GroupDescription: "{cm:AdditionalShortcuts}"

[Files]
Source: "{#PackageDir}\wechat_ai_control_center.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#PackageDir}\wechat_ai_bot_dev.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#PackageDir}\wechat_ai_auto_reply.ico"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#PackageDir}\wechat_config_dev.json"; DestDir: "{app}"; Flags: ignoreversion onlyifdoesntexist
Source: "{#PackageDir}\README.txt"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#AppName}"; Filename: "{app}\{#AppExeName}"; WorkingDir: "{app}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExeName}"; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExeName}"; Description: "{cm:StartApp}"; Flags: nowait postinstall skipifsilent
