#ifndef SourceDir
  #define SourceDir "..\dist\TwitterDownloader"
#endif

#define AppName "TwitterDownloader"
#define AppVersion "0.1.0"
#define AppPublisher "TwitterDownloader"
#define AppExeName "TwitterDownloader.exe"
; 与 GUI 启动设置保持一致，确保固定到任务栏后的分组和图标稳定。
#define AppUserModelID "TwitterDownloader.Desktop"

[Setup]
AppId={{A5EEA0A9-9623-4A64-BB70-24D38FECF72B}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher={#AppPublisher}
DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
OutputDir=..\dist\installer
OutputBaseFilename=TwitterDownloader-Setup
Compression=lzma
SolidCompression=yes
WizardStyle=modern
; 编译时使用多尺寸 ICO；安装后从应用 EXE 读取同源图标。
SetupIconFile=..\twitter_downloader\gui\assets\app-icon.ico
UninstallDisplayIcon={app}\{#AppExeName}

[Files]
; 只收集 onedir 程序和运行时，避免发布默认/自定义数据、下载、引导配置或迁移暂存目录。
Source: "{#SourceDir}\{#AppExeName}"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#SourceDir}\_internal\*"; DestDir: "{app}\_internal"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\{#AppExeName}"; IconFilename: "{app}\{#AppExeName}"; IconIndex: 0; AppUserModelID: "{#AppUserModelID}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExeName}"; IconFilename: "{app}\{#AppExeName}"; IconIndex: 0; AppUserModelID: "{#AppUserModelID}"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional shortcuts:"; Flags: unchecked

[Run]
Filename: "{app}\{#AppExeName}"; Description: "Launch {#AppName}"; Flags: nowait postinstall skipifsilent
