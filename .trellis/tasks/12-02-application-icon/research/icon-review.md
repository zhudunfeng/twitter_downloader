# Review: Application icon integration

- Date: 2026-12-02
- Scope: canonical SVG/generator, GUI resources/startup/branding, local and CI build commands, Inno Setup and icon contracts.
- Final user direction: Twitter/X style, mandatory X letter, predominantly black and white.

## Findings fixed

### Absolute PyInstaller resource inputs

The parent's real build exposed that `--add-data` source paths are resolved relative to the generated spec directory. The first build with a separate `--specpath` searched for assets below `.build-verification/icon-release/twitter_downloader/gui/assets` and failed.

Fixed both supported build paths:

- `PACKAGING.md`: derive `$IconAssets` from the project root, pass an absolute ICO path and `"$($IconAssets):twitter_downloader/gui/assets"` as the data mapping. Explain the spec-directory rule.
- `.github/workflows/build.yml`: derive `ICON_ASSETS` with Python `Path.resolve().as_posix()`, quote the absolute icon/data arguments, and stop on shell errors with `set -euo pipefail`.

Verified the installed PyInstaller `SourceDestAction` parses the Windows drive-qualified source plus the package-relative destination correctly. Parsed the documented PowerShell build block successfully with PowerShell's native parser. The parent will rerun the full build using absolute asset inputs.

## Review results

- Canonical SVG uses a prominent white diagonal X, black rounded tile, subordinate white download mark and transparent corners. No font-dependent branding or runtime network dependency.
- Shared SVG-first loader resolves from the module directory and caches a reusable QIcon. Global and main-window icons use the same loader; PNG fallback remains available.
- Windows ctypes ABI is declared, HRESULT failures produce Chinese warnings, and the stable `TwitterDownloader.Desktop` ID is configured once before QApplication/UI creation. The same value appears in both Inno shortcuts.
- Startup logs are buffered before identity/icon initialization; persistent logging still begins only after portable storage preparation.
- Sidebar uses a 36-logical-pixel pixmap with current DPR and refreshes on DPR events. Compact layout hides the title, preserving the icon. Parent separately verified normal/compact captures at scales 1, 1.5 and 2.
- Inno setup/uninstall/shortcut icons share the EXE/ICO identity. Installer file collection retains exactly the executable and `_internal` entries; no user-data root is included.
- Both local and CI commands regenerate/collect/embed the same canonical assets. No runtime dependency or dependency version changes were made.
- New methods have type annotations and Chinese docstrings; added state/configuration constants have Chinese explanations. No generated unittest classes were added.

## Verification executed by reviewer

- Changed-source Ruff: passed for `resources.py`, `main.py`, `scripts/generate_icons.py`.
- Compilation: passed for the same files.
- `git diff --check`: passed (only Git's existing CRLF conversion notices).
- Isolated Qt assertions: global icon nonempty; missing SVG falls back to PNG; invalid SVG falls back to PNG; total asset loss yields an empty icon plus actionable Chinese error; restoring the asset directory and clearing the cache recovers the canonical icon.
- Windows process identity: read `GetCurrentProcessExplicitAppUserModelID` and asserted exact parity with `WINDOWS_APP_ID`; freed Windows-owned memory correctly.
- PyInstaller absolute data argument parsing: passed.
- Packaging PowerShell syntax: passed.
- Installer shortcut identity parity and two-entry allowlist assertions: passed.
- Static type checking: unavailable (`mypy` and `pyright` are not installed); annotations/runtime checks are not represented as a static type-check pass.

## Parent-owned final validation

The parent reported 14 maintained regressions and source GUI/DPR checks passed. Full PyInstaller rebuild, PE icon group/resource inspection and frozen startup smoke testing remain parent-owned; do not infer their final outcome from this review. ISCC was not available in the research environment, so no installer compilation is claimed here.

No additional actionable code findings remain after the absolute-path fix.
