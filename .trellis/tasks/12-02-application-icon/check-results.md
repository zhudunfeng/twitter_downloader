# Application icon verification

- Date: 2026-12-02
- Final direction: Twitter/X style, mandatory recognizable X, black/white primary colors.
- Quality gate: passed with unavailable checks explicitly listed below.

## Delivered

- Canonical editable `twitter_downloader/gui/assets/app-icon.svg` plus generated transparent 512px PNG and nine-frame Windows ICO.
- Reproducible `scripts/generate_icons.py`, using existing QtSvg and Pillow.
- SVG-first Qt application/window icon, PNG fallback, permanent sidebar mark and responsive title visibility; 36 logical pixels rendered at actual DPR.
- Stable Windows `TwitterDownloader.Desktop` identity configured before UI, matching installer shortcuts.
- Local and GitHub Actions PyInstaller icon embedding and asset collection; Inno setup, uninstall entry and shortcut icon configuration; README preview and packaging documentation.
- Executable/runtime installer allowlist and portable personal-data behavior preserved.

## Executed checks

| Check | Result |
| --- | --- |
| Existing unittest suite | 14 tests passed |
| Changed-source Ruff | Passed for GUI resources/main and icon generator |
| Python compileall | Passed for application, launcher and generator |
| CLI `--help` | Passed |
| Trellis context validation and `git diff --check` | Passed |
| PNG | 512x512 RGBA, transparent corners, grayscale-only channels |
| ICO | 16, 20, 24, 32, 40, 48, 64, 128, 256px frames verified |
| Regeneration | Byte-for-byte identical generated PNG/ICO |
| Visual assets | Light/dark backgrounds and small/large sizes inspected |
| Source GUI | 1220x820 and 700x500 captures at scale 1/1.5/2; brand visible, title hides in compact navigation, no icon clipping |
| Qt icon scaling | Non-null icon rendering for all target sizes and sufficient pixels at DPR 1/1.5/2 |
| Runtime fallback | Missing/corrupt SVG uses PNG; all missing assets produce Chinese diagnostic |
| Windows identity | Actual process AppUserModelID read back and matched shortcut ID |
| Packaging syntax | PowerShell parsed; Windows absolute data-source mapping parsed by installed PyInstaller |
| Inno configuration | Same icon/identity and exactly two allowed file entries asserted |
| Actual PyInstaller build | Passed, 144 seconds, clean DLL search PATH, no verification hook in the release executable |
| EXE PE resources | All nine icon frames embedded and each frame byte-equal to canonical ICO |
| Frozen asset collection | SVG/PNG/ICO hashes match source under `_internal/twitter_downloader/gui/assets` |
| Frozen Python payload | GUI main/resources code matches final source after normalizing bundled filenames |
| Frozen startup | Actual EXE remained running, loaded bundled SVG, set Windows identity, created isolated catalog; launched from `C:/Windows/Temp` with isolated storage |

Source GUI captures use Qt offscreen and explicitly load already-installed Windows fonts only in the verification harness. No product font dependency was added. Frozen startup was an offscreen smoke test, not an interactive verification of a pinned taskbar shortcut or installer execution.

## Build correction

The first real build exposed PyInstaller resolving relative data sources against the separate spec output directory. Both local documentation and CI now derive absolute icon/resource source paths; only the destination remains package-relative. The corrected build passed. The rule is recorded in `.trellis/spec/backend/application-icons.md` and the independent review.

## Unavailable checks

- Inno Setup compiler (`ISCC`) was not found; setup configuration is integrated and reviewed, but no setup executable was compiled or installed.
- Static type checking was unavailable because neither mypy nor pyright is installed. Typed signatures and runtime checks do not constitute a static type-check pass.
- GitHub Actions/Linux runners were not executed locally. The existing CI workflow was updated and inspected; the Windows artifact was built locally.

## Evidence and handoff

Ignored verification artifacts live under `.build-verification/icon-release/`: `icon-sizes.png`, `source-wide-*.png`, `source-compact-*.png`, `source-result-*.json`, `build.log`, `build-result.json` and `dist/TwitterDownloader/TwitterDownloader.exe` with its complete `_internal` runtime.

No generated unit-test classes remain; maintained tests were preserved. Feature changes remain uncommitted for human review. Archive this task only after the user commits them.
