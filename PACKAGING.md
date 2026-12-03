# Windows 构建与打包

本文说明如何在 Windows 上完整构建 `TwitterDownloader`：先使用
PyInstaller 构建 `onedir` 应用目录，再使用 Inno Setup 将该目录制作成
Windows 安装程序。除非命令中另有说明，所有命令都应在项目根目录执行。

采用 `onedir` 模式是有意的。Qt、`yt-dlp` 及其运行时文件会保留在应用目录
中，便于检查目标机器缺少的系统依赖。

## 应用图标

图标采用黑色圆角底、白色斜线 X 与小型下载标记。唯一可编辑源文件为
`twitter_downloader/gui/assets/app-icon.svg`，不依赖系统字体或网络。
修改 SVG 后，从项目根目录重新生成配套资源：

```powershell
D:\adunsoftware\python\python3.14.4\python.exe scripts/generate_icons.py
if ($LASTEXITCODE -ne 0) { throw "Application icon generation failed" }
```

脚本使用已有 PySide6 和 Pillow 生成透明的 `app-icon.png`（512px）及
`app-icon.ico`（16、20、24、32、40、48、64、128、256px 共九个尺寸）。
三个资源应一同提交，避免界面与打包图标不一致。GitHub Actions 在构建前也会
重新生成资源；离屏渲染无需打开桌面窗口。

Qt 优先读取 SVG 保证高分屏清晰，PNG 作为备用。窗口、对话框、宽窄侧栏使用
同一图标；Windows 任务栏与安装快捷方式统一使用稳定标识
`TwitterDownloader.Desktop`。运行资源按模块位置定位，打包后位于
`_internal/twitter_downloader/gui/assets`，不依赖启动时的工作目录，也不写入用户数据目录。

## Ubuntu CI 的 Qt 原生依赖

GitHub Actions 的 Linux 构建在安装 Python 依赖前，使用 `apt-get` 安装
`libegl1`、`libgl1`、`libopengl0`、`libxkbcommon0`、`libdbus-1-3` 和 `libpulse0`
运行库。其中 `libegl1` 提供 `libEGL.so.1`，用于解决 PySide6 导入时的缺库错误。
`QT_QPA_PLATFORM=offscreen` 只选择离屏显示平台，不能替代 Qt 所链接的原生共享库；
生成 SVG 图标和 PyInstaller 分析同样需要这些库，无需为此安装开发包或启动 Xvfb。
`libpulse0` 提供多媒体模块直接依赖的 `libpulse.so.0`，并由 apt 安装其传递依赖。

安装 Python 依赖后，Linux 和 Windows 构建均先验证 QtCore、QtGui、QtSvg、
QtWidgets、QtMultimedia、QtMultimediaWidgets 导入，并创建离屏 `QApplication`。
检查输出 Qt 版本和实际平台，任何导入或初始化失败都会中止构建，再进行图标生成与打包。
这一检查覆盖构建所需的 Qt 运行时，不证明目标系统的实际视频解码或播放能力。

## CI 的 Python 中文输出编码

构建 job 统一设置 `PYTHONUTF8="1"` 和 `PYTHONIOENCODING="utf-8"`。
前者启用 Python UTF-8 模式，后者明确指定标准输入、输出和错误流的编码。
两项设置覆盖 Linux、Windows 上所有 Python 构建阶段及继承环境的子进程，
包括依赖安装、Qt 预检、图标生成和 PyInstaller。

Windows 构建日志经过管道或重定向时，标准流可能采用 cp1252，无法编码中文。
因此需要在 Python 进程启动前设置上述变量；只修改 shell 代码页不能保证重定向
标准流使用 UTF-8。Qt 预检和图标生成继续保留中文诊断，编码或业务失败正常中止构建。

## 作品库与多媒体部署

作品库继续使用 PySide6 Widgets，内嵌播放需要 `QtMultimedia`、`QtMultimediaWidgets`、对应 Qt 多媒体插件及它们的运行时 DLL。代码中的显式导入让 PyInstaller 的 PySide6 hooks 收集这些组件；发布时须保留完整 `onedir` 目录，不可只复制主 EXE。

在构建输出 `_internal/PySide6` 中检查 `Qt6Multimedia.dll`、`Qt6MultimediaWidgets.dll`、`plugins/multimedia/ffmpegmediaplugin.dll` 及所需 FFmpeg 运行时库。具体文件名依安装的 PySide6 版本而定；外部 `ffmpeg.exe` 只负责下载合并/预览封面，不能替代 Qt 播放插件。

发布前在目标 Windows 上导入一个离线作品目录，实际检查 JPEG 大图、H.264/AAC MP4 的画面与音轨、进度拖动、全屏返回、切换视频只保留一个音源，以及窄窗口/150%/200% 显示缩放。再检查损坏视频、缺少封面工具、无网络与未设置 cookies 的降级提示。仅运行 `offscreen` 启动检查不能证明实际音视频可用。

默认配置、作品索引、喜欢与收藏数据库、日志和预览缓存统一写入 EXE 旁的 `data`，默认下载写入 EXE 旁的 `downloads`。因此便携使用应将完整应用目录放在用户可写的位置；从其他工作目录或快捷方式启动也使用相同位置。此功能不新增 Python 运行时依赖；仍使用 `requirements.txt` 中的 PySide6。

“设置 → 数据目录”可修改位置，保存后重启生效。引导配置为 EXE 旁的 `storage.json`（`data_dir` 支持绝对路径或相对 EXE 目录的路径）；环境变量 `TWITTER_DOWNLOADER_DATA_DIR` 优先级更高，可用于只读安装目录。默认目录不可写或引导配置无效时显示启动错误，不会自动改用 C 盘。安装到 `%ProgramFiles%` 等受保护目录时，应事先通过环境变量指定可写数据目录，并在首次下载前设置可写的下载目录，或者在安装向导选择可写的应用目录。

升级首次启动会将旧 `%APPDATA%\TwitterDownloader` 的持久数据复制至空的新目录，原件保留，预览缓存重新生成。切换到其他已有软件数据的目录不会自动合并。更新、卸载和发布清理都不应删除 `data`、`storage.json`、自定义数据目录或用户原始下载；特别是 `personal.sqlite3` 不能从原始作品重建。备份应先关闭应用。Python、Qt、浏览器和系统自行管理的临时文件不属于本功能迁移范围。

## 1. 准备构建环境

构建机器需要准备以下环境：

- Windows 10 或更高版本。
- 项目使用的 Python：
  `D:\adunsoftware\python\python3.14.4\python.exe`。如果使用其他 Python 3
  安装路径，请同步修改下面命令中的路径。
- 可在 `PATH` 中找到的 `ffmpeg`。`yt-dlp` 需要它将独立的视频流和音频流
  合并为 MP4。PyInstaller 不会自动打包 `ffmpeg`。
- Inno Setup 6，用于构建安装程序。下载地址：
  <https://jrsoftware.org/isinfo.php>。

先检查工具是否可用：

```powershell
Set-Location E:\pyprojects\twitter_downloader

$Python = "D:\adunsoftware\python\python3.14.4\python.exe"
$Pip = "D:\adunsoftware\python\python3.14.4\Scripts\pip.exe"

if (-not (Test-Path -LiteralPath $Python)) {
    throw "Python was not found at $Python"
}
if (-not (Test-Path -LiteralPath $Pip)) {
    throw "pip was not found at $Pip"
}

& $Python --version
& $Pip --version
ffmpeg -version
```

如果找不到 `ffmpeg`，请先安装 Windows 版本，并将其 `bin` 目录加入
`PATH`，然后重新打开 PowerShell 窗口再执行上述检查。

## 2. 安装 Python 依赖

安装项目运行时依赖以及固定版本的 PyInstaller：

```powershell
Set-Location E:\pyprojects\twitter_downloader

$Pip = "D:\adunsoftware\python\python3.14.4\Scripts\pip.exe"
& $Pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    throw "Application dependency installation failed"
}

& $Pip install pyinstaller==6.22.0
if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller installation failed"
}
```

应用依赖在 `requirements.txt` 中声明。PyInstaller 是构建阶段依赖，单独
安装可以避免普通运行环境必须安装它。

## 3. 执行构建前检查

创建发布产物前，先运行单元测试和 Python 编译检查：

```powershell
Set-Location E:\pyprojects\twitter_downloader

$Python = "D:\adunsoftware\python\python3.14.4\python.exe"
$env:PYTHONDONTWRITEBYTECODE = "1" # 验证期间不生成源码字节码缓存。
$PreviousTestDataDirectory = $env:TWITTER_DOWNLOADER_DATA_DIR # 验证完成后恢复原来的覆盖配置。
$env:TWITTER_DOWNLOADER_DATA_DIR = Join-Path (Get-Location) ".build-verification\test-data" # 隔离测试数据，避免修改个人数据库。
& $Python -m unittest discover -s tests -p 'test*.py' -v
if ($LASTEXITCODE -ne 0) {
    throw "Unit tests failed"
}

& $Python -m compileall -q twitter_downloader gui_launcher.py
if ($LASTEXITCODE -ne 0) {
    throw "Python compilation check failed"
}
```

同时检查命令行入口：

```powershell
& $Python -m twitter_downloader --help
```

验证完成后恢复当前会话原有的数据目录覆盖，再启动日常应用：

```powershell
$env:TWITTER_DOWNLOADER_DATA_DIR = $PreviousTestDataDirectory
```

## 4. 构建 PyInstaller 应用

`gui_launcher.py` 是冻结应用的入口文件。它使用绝对导入，确保 PyInstaller
启动可执行文件时能够稳定解析 GUI 包。

安装脚本只收集根目录的 `TwitterDownloader.exe` 和 `_internal` 运行时，避免将运行后产生的默认或自定义数据目录、下载、`storage.json` 和迁移暂存内容带给其他用户。不要将用户数据放进 `_internal`；制作发布包应使用新构建的干净产物。若以后增加需发布的根目录资源，应明确添加收集项，不要恢复递归打包整个应用目录。

下面的命令会将临时文件统一写入 `.build\windows`，不会与源代码目录中常规的
`dist` 或 `build` 目录混用：

```powershell
Set-Location E:\pyprojects\twitter_downloader

$Python = "D:\adunsoftware\python\python3.14.4\python.exe"
$BuildRoot = Join-Path (Get-Location) ".build\windows"
$IconAssets = Join-Path (Get-Location) "twitter_downloader\gui\assets" # 使用绝对资源路径，避免相对 spec 输出目录解析。

& $Python scripts/generate_icons.py
if ($LASTEXITCODE -ne 0) {
    throw "Application icon generation failed"
}

New-Item -ItemType Directory -Force -Path $BuildRoot | Out-Null
$PreviousBuildPath = $env:PATH # 构建完成后恢复原有工具搜索路径。
$PythonDirectory = Split-Path -Parent $Python # 当前 Python 的运行时目录。
try {
    # 避免 Poppler、Conda 等第三方目录的同名 DLL 混入 Qt 依赖。
    $env:PATH = "$PythonDirectory;$PythonDirectory\Scripts;$env:SystemRoot\System32;$env:SystemRoot"
    & $Python -m PyInstaller `
        --noconfirm `
        --clean `
        --noconsole `
        --onedir `
        --name TwitterDownloader `
        --icon (Join-Path $IconAssets "app-icon.ico") `
        --add-data "$($IconAssets):twitter_downloader/gui/assets" `
        --paths . `
        --distpath (Join-Path $BuildRoot "dist") `
        --workpath (Join-Path $BuildRoot "work") `
        --specpath $BuildRoot `
        gui_launcher.py

    if ($LASTEXITCODE -ne 0) {
        throw "PyInstaller failed"
    }
}
finally {
    $env:PATH = $PreviousBuildPath
}
```

构建完成后，应用目录和可执行文件应位于：

```text
.build\windows\dist\TwitterDownloader\
.build\windows\dist\TwitterDownloader\TwitterDownloader.exe
```

请保留整个应用目录。可执行文件依赖旁边的 DLL、Qt 平台插件、Python 扩展
和其他数据文件，不能只复制 `.exe` 文件。

`--icon` 把 ICO 嵌入 EXE，`--add-data` 把 SVG、PNG、ICO 收集为运行资源；
两项都必须保留。仅指定 `--icon` 不能让界面读取到 SVG。资源源路径必须为绝对路径，
因为 `--specpath` 将 spec 放到其他目录时，PyInstaller 会相对该目录解析数据源路径。

构建时隔离 PATH 只影响该次依赖分析，不改变系统设置；恢复后仍按正常 PATH
查找外部 `ffmpeg`。不能仅以“构建成功”判断 Qt 可用，还应实际启动冻结程序。
若 `QtCore` 报 `DLL load failed` 且提示找不到指定过程，可使用控制台构建查看
异常，并检查 Analysis TOC 中 `icuuc.dll` 等同名依赖的来源。Windows 系统 ICU
与带版本导出符号的第三方 ICU 不能互换；清理构建缓存并在隔离 PATH 下重建，
不要往安装目录随意复制或替换系统 DLL。

## 5. 测试冻结后的应用

需要交互测试时，直接启动可执行文件：

```powershell
$Executable = (Resolve-Path ".build\windows\dist\TwitterDownloader\TwitterDownloader.exe").Path
& $Executable
```

在没有桌面显示器的构建机上，可以使用 Qt 的 `offscreen` 平台进行冒烟测试。
该测试会确认冻结后的 Qt 运行时和插件能够加载，并让进程短暂保持运行：

```powershell
$Executable = (Resolve-Path ".build\windows\dist\TwitterDownloader\TwitterDownloader.exe").Path
$PreviousQtPlatform = $env:QT_QPA_PLATFORM
$PreviousDataDirectory = $env:TWITTER_DOWNLOADER_DATA_DIR # 测试完成后恢复原数据目录覆盖。
$PreviousAppData = $env:APPDATA # 隔离旧版目录探测，避免冒烟测试复制真实用户数据。
$env:QT_QPA_PLATFORM = "offscreen"
$env:TWITTER_DOWNLOADER_DATA_DIR = Join-Path (Get-Location) ".build-verification\frozen-data"
$env:APPDATA = Join-Path (Get-Location) ".build-verification\empty-profile"
$Process = $null

try {
    $Process = Start-Process -FilePath $Executable -PassThru -WindowStyle Hidden
    Start-Sleep -Seconds 4
    if ($Process.HasExited) {
        throw "Frozen application exited early with code $($Process.ExitCode)"
    }
}
finally {
    if ($Process -and -not $Process.HasExited) {
        Stop-Process -Id $Process.Id -Force
    }
    $env:QT_QPA_PLATFORM = $PreviousQtPlatform
    $env:TWITTER_DOWNLOADER_DATA_DIR = $PreviousDataDirectory
    $env:APPDATA = $PreviousAppData
}
```

该冒烟测试不会下载推文，数据写入隔离目录。还需从不同的当前工作目录测试无环境覆盖的便携默认值，并检查数据均位于 EXE 旁；迁移测试须使用复制的旧版数据夹，验证多收藏夹记录及原件保留。要进行下载端到端测试，请使用真实的推文 URL 和有效的 Cookie 文件。

## 6. 构建 Inno Setup 安装程序

安装脚本为 `installer\TwitterDownloader.iss`。它需要一个包含
`TwitterDownloader.exe` 及其全部依赖文件的目录。`SourceDir` 预处理变量
用于指定上一步生成的 `.build\windows\dist` 应用目录。

安装器编译时通过 `SetupIconFile` 使用源码中的 ICO；卸载列表和开始菜单、
桌面快捷方式从应用 EXE 读取同源图标。安装器继续只收集 EXE 和 `_internal`，
无需额外复制图标到安装根目录。生成安装器时需保留源码中的 ICO。

查找 `ISCC.exe` 并构建安装程序：

```powershell
Set-Location E:\pyprojects\twitter_downloader

$IsccCandidates = @(
    (Join-Path ${env:ProgramFiles(x86)} "Inno Setup 6\ISCC.exe"),
    (Join-Path $env:ProgramFiles "Inno Setup 6\ISCC.exe")
)
$Iscc = $IsccCandidates |
    Where-Object { Test-Path -LiteralPath $_ } |
    Select-Object -First 1

if (-not $Iscc) {
    throw "ISCC.exe was not found. Install Inno Setup 6 first."
}

$SourceDir = (Resolve-Path ".build\windows\dist\TwitterDownloader").Path
& $Iscc "/DSourceDir=$SourceDir" "installer\TwitterDownloader.iss"
if ($LASTEXITCODE -ne 0) {
    throw "Inno Setup compilation failed"
}
```

安装程序生成位置为：

```text
dist\installer\TwitterDownloader-Setup.exe
```

该路径由 `.iss` 文件中的 `OutputDir=..\dist\installer` 定义，路径是相对
于 `installer\TwitterDownloader.iss` 所在目录计算的。

运行生成的 `TwitterDownloader-Setup.exe`，按照安装向导完成安装。默认安装
位置在 `%ProgramFiles%` 下，同时创建开始菜单快捷方式，并提供创建桌面快捷
方式的选项。安装结束后，安装向导默认会启动应用。

## 7. 发布前检查清单

分发安装程序前，请确认：

1. `requirements.txt` 中的依赖版本正确。
2. `VERSION` 与 `installer\TwitterDownloader.iss` 中的 `AppVersion` 一致。
3. 单元测试和 `compileall` 检查均通过。
4. `TwitterDownloader.exe` 能在干净的 Windows 用户环境中启动。
5. 如果视频需要合并音视频流，目标机器的 `PATH` 中包含 `ffmpeg`。
6. 使用测试 URL 下载后，能够在输出目录中得到预期的 `tweet.json`、
   `tweet.md`、JPEG 和 MP4 文件。
7. 检查 EXE、安装器、卸载列表、快捷方式和运行中的任务栏图标均为黑白 X；
   从其他工作目录启动仍显示图标，宽窄侧栏及 100%/150%/200% 缩放下无模糊或裁切。
   `_internal/twitter_downloader/gui/assets` 包含三个图标文件。离屏启动检查不能证明
   Explorer 或任务栏的实际显示；旧的固定快捷方式可能需要取消固定后重新固定。

## 8. 常见问题

### 找不到 Python 或 pip

将命令中的 `$Python` 和 `$Pip` 修改为实际路径。两个路径必须来自同一个
Python 安装，否则依赖可能被安装到 PyInstaller 无法访问的位置。

### 可执行文件启动后立即退出

先通过 Python 模块入口启动 GUI，以便在控制台中查看 traceback：

```powershell
& $Python -m twitter_downloader.gui
```

确认问题后，使用 `--clean --noconfirm` 重新构建，并检查是否完整复制了
`TwitterDownloader` 目录，而不是只复制 `.exe` 文件。

### 视频下载或 MP4 合并失败

安装 `ffmpeg`，确认在同一个 PowerShell 会话中执行 `ffmpeg -version` 成功，
然后从能访问该 `PATH` 的环境启动打包应用。`ffmpeg` 是应用明确依赖的外部
运行时组件。

### Inno Setup 报告找不到源文件

确认 `$SourceDir` 指向包含 `TwitterDownloader.exe` 的目录。传入目录路径，
不要传入 `.exe` 文件路径：

```powershell
Test-Path ".build\windows\dist\TwitterDownloader\TwitterDownloader.exe"
```

### 从干净目录重新构建

确认路径无误后，只删除生成目录并重新构建：

```powershell
Remove-Item -LiteralPath ".build" -Recurse -Force
Remove-Item -LiteralPath "dist" -Recurse -Force
```

上述目录只包含构建和安装程序产物，不包含源代码。
