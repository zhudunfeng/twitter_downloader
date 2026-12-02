# Linux Qt CI verification

- Date: 2026-12-02.
- Result: implementation and Trellis review passed. GitHub-hosted CI must still be rerun after the user commits/pushes the fix.

## Change and cause

The reported exception occurs during the generator's Qt import, before rendering or platform initialization. The Ubuntu workflow now installs `libegl1 libgl1 libopengl0 libxkbcommon0 libdbus-1-3 libpulse0` before the first Qt use. `libegl1` supplies the reported `libEGL.so.1`; inspection of the actual Linux PySide6 6.11.1 wheels also found that the multimedia imports require `libpulse.so.0`, supplied by `libpulse0`.

The new `Verify Qt runtime` step runs after pip installation on both platforms. It imports the six icon/widget/multimedia modules, constructs `QApplication([])` with `QT_QPA_PLATFORM=offscreen`, requires the actual platform to match, and prints the Qt version/platform in Chinese. The existing real SVG-rendering step follows it. Canonical icons, product Python, dependency pins, PyInstaller inputs and installer allowlist are unchanged.

## Passed checks

- Workflow parsed with PyYAML; exact six-package baseline, Linux-only condition and order `apt -> pip -> Qt preflight -> icon generation -> PyInstaller` asserted.
- All six workflow Bash `run` blocks passed WSL `bash -n`; the exact inline Python parsed/compiled and its import/platform failure paths were inspected.
- Windows: executed the actual YAML preflight with PySide6/Qt 6.11.1 and `offscreen`: passed.
- Windows: all 14 maintained tests passed using an isolated `TWITTER_DOWNLOADER_DATA_DIR`, offscreen Qt and `PYTHONDONTWRITEBYTECODE=1`. No generated unittest classes were added.
- Linux wheel linkage: checked `QtCore`, `QtGui`, `QtSvg`, `QtWidgets`, `QtMultimedia` and `QtMultimediaWidgets`. After provisioning missing runtime providers inside a temporary extraction directory and applying the WSL1-only compatibility adaptation below, `ldd` reported no missing libraries.
- WSL: executed the exact YAML Qt preflight and icon-generation command with Python 3.10.12, PySide6 6.11.1 and Pillow 12.3.0 in a temporary venv/project copy. Both commands exited zero; Qt reported `offscreen`.
- Generated PNG assertions: 512x512 RGBA, transparent corner and monochrome channels. ICO assertions: exactly 16, 20, 24, 32, 40, 48, 64, 128 and 256px frames. Tracked assets were not regenerated.
- Trellis reviewer checked workflow, packaging documentation and updated application-icon spec; no actionable findings remain. Task context validation and `git diff --check` passed.
- Product lint/type-check: no product Python changed; inline Python syntax and contract checks cover the new code. No additional project-wide type-check configuration exists for this change.

## Linux verification boundary

The available distro is Ubuntu 22.04 on **WSL1**, reporting kernel `4.4.0-19041-Microsoft`. The official Qt 6.11.1 wheel's `libQt6Core.so.6` declares Linux ABI 4.11.0. The local loader therefore rejected the unmodified library despite its presence; this is separate from the user's missing-EGL failure on GitHub Ubuntu.

For supplementary local verification only, `objcopy --remove-section=.note.ABI-tag` produced a temporary copy of QtCore, loaded through `LD_PRELOAD`. The original library remained unchanged. Missing Ubuntu packages were downloaded/extracted below the temporary verification root and supplied via `LD_LIBRARY_PATH`; no WSL system packages were installed. This allowed the actual import/render commands to execute but **does not establish an unmodified wheel passed on a GitHub runner**. Neither compatibility environment variable nor binary change was added to the workflow.

Qt logged optional PipeWire symbol-resolution warnings; both tested commands still returned zero. Actual audio/video decoding, desktop/XCB/Wayland operation and a new PyInstaller build were not tested in this focused workflow fix. No remote workflow was dispatched, and no code was committed/pushed.

## Temporary-file cleanup

Requested by the user after verification. Cleanup completed and absence was asserted for:

- `.build-verification/linux-qt-ci`: temporary scripts/logs, downloaded Linux wheels and isolated test data.
- `/tmp/twitter-qt-ci.RyeEaC`: Linux venv, original/compatibility Qt libraries, downloaded/extracted debs and staged generated icons.
- Five orphaned `pip-*` temporary directories from the interrupted setup attempt, identified by the setup timestamp and exact paths.

Also removed seven newly created Windows pip wheel-cache responses and their headers after verifying their SHA256 hashes matched this task's downloaded wheels. Existing unrelated caches and verification artifacts were preserved. Permanent research, specs and this result summary are retained; no new unit-test classes remain.
