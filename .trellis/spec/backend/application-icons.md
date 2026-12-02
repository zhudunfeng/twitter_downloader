# Application Identity and Icon Assets

## 1. Scope / Trigger

Applies to application/window/sidebar icons, Windows process identity, icon asset regeneration, PyInstaller and Inno Setup. The user selected Twitter/X styling with a mandatory recognizable X and black/white primary colors. Navigation action icons remain separate from application branding.

## 2. Signatures

```python
app_icon() -> QtGui.QIcon
ensure_app_metadata(app: QtWidgets.QApplication) -> None
```

Regenerate immutable assets with `python scripts/generate_icons.py`. The single editable source is `twitter_downloader/gui/assets/app-icon.svg`; outputs are a transparent 512px PNG and ICO containing 16, 20, 24, 32, 40, 48, 64, 128, 256px frames.

## 3. Contracts

- Resolve runtime assets relative to `resources.py.__file__`, never CWD, application data or the EXE's writable directory. PyInstaller mirrors the package-relative resource path under `_internal`.
- Use the SVG icon engine first for scalable Qt rendering. Keep generated raster assets synchronized and allow the loader's documented raster fallback when SVG cannot load.
- Set `QApplication` and main-window icons consistently. Show the same icon in the sidebar; hide only the adjacent title in compact navigation. Render its 36 logical pixels at the widget's actual device pixel ratio.
- Configure a stable Windows process AppUserModelID before creating visible UI, matching Inno shortcuts. Do not repeat platform configuration for each window or import modules with filesystem side effects.
- Both `PACKAGING.md` and `.github/workflows/build.yml` must resolve `twitter_downloader/gui/assets` to an **absolute source path** before passing `--icon <assets>/app-icon.ico` and `--add-data "<assets>:twitter_downloader/gui/assets"`. Relative resource sources are resolved against the generated spec directory, so using the project-relative path fails when `--specpath` points at a separate build directory. Keep only the destination package-relative. Regenerate assets before building; headless CI uses Qt offscreen.
- Inno `SetupIconFile` reads the repository ICO at compile time. Installed/uninstall/shortcut icons use the embedded EXE icon. Preserve the existing EXE plus `_internal` installer allowlist from [Portable Storage](./portable-storage.md).

## 4. Validation & Error Matrix

| Condition | Expected behavior |
| --- | --- |
| Source app launched from unrelated CWD | Module-relative assets load normally |
| Frozen application | Runtime assets are present under the mirrored package directory |
| SVG invalid during generation | Log the Chinese error and return nonzero |
| Runtime SVG unavailable | Apply documented raster fallback and log an actionable error if all assets fail |
| Navigation width below compact breakpoint | Icon stays visible; title hides without clipping |
| Display scale 150% or 200% | Icon uses sufficiently large physical pixels for 36 logical pixels |
| Setup build | ICO is embedded without expanding installer collection to user data |

## 5. Good / Base / Bad Cases

- Base: black rounded tile and white X are recognizable at 16/32px and share geometry with the 512px preview.
- Good: one vector edit followed by regeneration updates Qt, Windows Explorer and setup inputs together; source and frozen startup work from other directories.
- Bad: replacing only a titlebar icon leaves the application/dialog/taskbar default and silently omits resources from CI.

## 6. Tests Required

Use isolated data/profile paths before importing GUI modules; never test against real personal databases. Temporary assertion harnesses may live in `.build-verification`; leave no generated unittest classes after completion.

- Assert all ICO sizes, PNG transparency and deterministic regeneration.
- Check application/window icons, normal/compact sidebar, 36px logical size and DPR 1/1.5/2. Inspect Qt captures.
- Verify changed-source Ruff, compilation and maintained regressions.
- Build an actual Windows executable; inspect PE icon group entries and bundled asset hashes. Start from an unrelated directory with isolated data.
- Compile setup when ISCC exists; otherwise report the unavailable check without claiming an installer build passed.

## 7. Wrong vs Correct

Wrong: draw a font-dependent X placeholder at runtime and add `--icon` only to local documentation. CI then produces a default icon, and the frozen sidebar cannot find its source asset.

Correct: use the shared SVG-first loader, regenerate PNG/ICO from the canonical SVG and update every collection/embedding path. Treat icon assets as immutable runtime files, distinct from portable user data.
