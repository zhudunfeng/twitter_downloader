# Research: Application icon integration

- Query: Identify source/frozen icon, sidebar, taskbar and packaging entry points and the smallest consistent integration.
- Scope: mixed (current repository and official documentation).
- Date: 2026-12-02.

## Findings

### Current code and tools

- `twitter_downloader/gui/resources.py:8`: `ensure_app_metadata` sets application/organization names. `:21` paints a font-based placeholder X; replace its use with a shared canonical app icon loader. `:184` styles sidebar brand text.
- `twitter_downloader/gui/main.py:113`: `MainWindow` repeats metadata setup; `:128` assigns the placeholder window icon. `:147` creates one text-only `brand` label. `:679` compact navigation switches that label between X and X + text below 1080px. Keep an always-visible fixed-size icon widget and hide only its adjacent title in compact mode.
- `twitter_downloader/gui/main.py:704`: `run` creates `QApplication` at :708, calls metadata setup at :709, then initializes portable storage/file logging and creates the first window. Set the Windows process identity once in startup before showing any UI; set global `QApplication` icon before constructing windows so dialogs inherit it. Avoid repeated platform calls/logging when `MainWindow` invokes metadata setup again.
- `gui_launcher.py` and `twitter_downloader/gui/__main__.py` both call the same `run` entry.
- `PACKAGING.md:139` documents a direct PyInstaller command with no icon or data collection. `.github/workflows/build.yml:63` independently invokes PyInstaller for Windows and Linux; update both paths. CI uses bash, so use cross-platform `--add-data "source:destination"` syntax supported by the pinned PyInstaller.
- `installer/TwitterDownloader.iss` currently has no custom setup icon, uninstall icon or explicit shortcut AppUserModelID. Its `[Files]` allowlist copies only root EXE and `_internal`; retain it.
- Installed tools verified: Python 3.14.4, PySide6 6.11.1 including QtSvg, Pillow 12.3.0, PyInstaller 6.22.0. ISCC was not found on PATH, conventional Program Files locations, or a depth-3 scan of D:/adunsoftware and D:/soft_workspace.
- CodeGraph CLI exists but its icon results contain outdated August line positions; it is useful to find files, then inspect current files for precise lines. No index mutation was needed.

### Recommended integration

1. Parent owns the original vector design. Keep `twitter_downloader/gui/assets/app-icon.svg` as the editable source, generate `app-icon.png` (512) and `app-icon.ico` (nine requested sizes) using installed QtSvg/Pillow. No new dependency is needed.
2. Resolve immutable assets from `Path(__file__).resolve().parent / "assets"`, independent of CWD and portable-data paths. Load SVG first for a scalable Qt icon and retain PNG/ICO fallback where appropriate. Qt documents that SVG must be added before non-SVG icon files to select the SVG icon engine.
3. Use a stable, version-independent Windows ID such as `TwitterDownloader.Desktop`, call `SetCurrentProcessExplicitAppUserModelID` before presenting any UI, and assign exactly the same ID in Inno shortcut `AppUserModelID`. Set `QApplication.setWindowIcon` and main window icon from the shared loader.
4. Both PyInstaller commands need `--icon twitter_downloader/gui/assets/app-icon.ico` plus `--add-data "twitter_downloader/gui/assets:twitter_downloader/gui/assets"`. The existing `_internal` installer allowlist then includes assets without adding root files or user-data globs.
5. Inno `SetupIconFile` can point at the repository ICO relative to the .iss file; it is a compile-time input. `UninstallDisplayIcon={app}\\TwitterDownloader.exe` uses the embedded runtime icon. Shortcuts can explicitly use the EXE as `IconFilename`, index 0, alongside the stable `AppUserModelID`.

## Official references

- PyInstaller 6.22.0 source documentation, verified fetched successfully: https://raw.githubusercontent.com/pyinstaller/pyinstaller/v6.22.0/doc/runtime-information.rst . Frozen module `__file__` points into the bundle; `--add-data` destination should mirror the package-relative file location.
- PyInstaller user documentation: https://pyinstaller.org/en/stable/runtime-information.html and https://pyinstaller.org/en/stable/usage.html . Direct HTTP retrieval returned 403; versioned official repository documentation above was used instead.
- Microsoft API timing, verified: https://learn.microsoft.com/en-us/windows/win32/api/shobjidl_core/nf-shobjidl_core-setcurrentprocessexplicitappusermodelid . Explicit process identity must be set during initial startup before UI/Jump List operations.
- Qt QIcon, verified: https://doc.qt.io/qt-6/qicon.html . SVG icon engines provide scalable images; SVG should be added before raster files.
- Inno Setup directives, verified: https://jrsoftware.org/ishelp/topic_setup_setupiconfile.htm and https://jrsoftware.org/ishelp/topic_setup_uninstalldisplayicon.htm . SetupIconFile controls setup/uninstall program icon; UninstallDisplayIcon controls the installed app's uninstall entry.
- Inno shortcut parameters, verified: https://jrsoftware.org/ishelp/topic_iconssection.htm . `IconFilename`, `IconIndex` and `AppUserModelID` configure shortcut icon/identity; unspecified icon defaults to target file's icon.

## Related specs

- `.trellis/spec/backend/portable-storage.md`: frozen assets under `_internal` are immutable runtime resources, distinct from EXE-relative user data; installer remains an executable/runtime allowlist.
- `.trellis/spec/guides/code-reuse-thinking-guide.md`: share icon loading and use the same canonical assets in every build path.
- `.trellis/spec/guides/cross-layer-thinking-guide.md`: verify SVG -> exported assets -> Qt UI -> frozen runtime -> setup/shortcuts as one chain.

## Caveats / Not Found

- Installing the app or creating desktop shortcuts is outside this task's authorized verification scope. Compile only if ISCC becomes available.
- Verify actual frozen resources and Windows PE icon groups; a non-null QIcon or successful PyInstaller command alone does not prove proper taskbar/Explorer rendering.
- Official web tool calls returned no usable payload in this agent; primary-source pages were retrieved read-only with Python urllib instead. No unsupported external assertions were added.
- No files outside this research directory were changed and no builds were run.
