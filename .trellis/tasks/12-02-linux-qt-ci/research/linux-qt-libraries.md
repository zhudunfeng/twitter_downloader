# Research: Linux Qt runtime libraries for CI

- Query: Fix Ubuntu PySide6 icon generation failing with `ImportError: libEGL.so.1`, while keeping a small runtime dependency set and checking the desktop module import chain.
- Scope: mixed; repository workflow and official Qt, Ubuntu and GitHub sources.
- Date: 2026-12-02.

## Findings

### Failure and repository mapping

- The provided public job page confirms commit `f91e097`, the `Build linux` job and failure of `Generate application icons` on December 2, 2026. Its full log panel says sign-in is required. The exact `libEGL.so.1` traceback therefore comes from the user-provided log, not independently retrieved job text.
- `.github/workflows/build.yml` installs pip packages, compiles source, generates icons with `QT_QPA_PLATFORM=offscreen`, then runs PyInstaller. It has no Ubuntu native-runtime installation step.
- `scripts/generate_icons.py:11` imports `QtCore`, `QtGui` and `QtSvg` before creating `QGuiApplication`. Missing shared objects can fail at this import, before any QPA platform is selected.
- `twitter_downloader/gui/main.py:9` imports `QtWidgets`; `gui/video_player.py:9-10` imports `QtMultimedia` and `QtMultimediaWidgets`. A pre-build check should cover all these modules, rather than prove only icon rendering.
- CodeGraph was queried first to locate player symbols but returned no current result; current source imports were inspected directly. No index was changed.

### Small runtime installation step

The verified direct provider of the missing file is Ubuntu `libegl1`. A compact baseline covering the project's GUI/OpenGL/keymap/DBus dependency chain is:

```yaml
- name: Install Linux Qt runtime libraries
  if: runner.os == 'Linux'
  shell: bash
  run: |
    set -euo pipefail
    sudo apt-get update
    sudo apt-get install --no-install-recommends -y \
      libegl1 libgl1 libopengl0 libxkbcommon0 libdbus-1-3 libpulse0
```

Place this before the first Python Qt import/icon generator/PyInstaller analysis. It can precede the pip installation step. These are runtime packages, not Qt source-build `-dev` packages. No Xvfb, display server, GPU driver package or full desktop environment is required merely to perform the offscreen SVG render.

| Runtime package | File verified in Ubuntu Noble amd64's official package file list | Relevance |
| --- | --- | --- |
| `libegl1` | `/usr/lib/x86_64-linux-gnu/libEGL.so.1` | Exact missing SONAME from reported import failure |
| `libgl1` | `/usr/lib/x86_64-linux-gnu/libGL.so.1` | GL compatibility dispatch required by builds linking desktop GL |
| `libopengl0` | `/usr/lib/x86_64-linux-gnu/libOpenGL.so.0` | GLVND OpenGL dispatch for Qt OpenGL/multimedia module linkage |
| `libxkbcommon0` | `/usr/lib/x86_64-linux-gnu/libxkbcommon.so.0` | Qt GUI keyboard mapping dependency |
| `libdbus-1-3` | `/usr/lib/x86_64-linux-gnu/libdbus-1.so.3` | Qt platform/DBus linkage, including modules discovered during packaging |
| `libpulse0` | `/usr/lib/x86_64-linux-gnu/libpulse.so.0` | Actual QtMultimedia/QtMultimediaWidgets ELF dependency found by the parent's WSL `ldd` inspection of the pinned PySide6 6.11.1 cp310 Linux wheels |

The initial five-package baseline was extended to six after actual Linux wheel inspection identified `libpulse.so.0`. This is a deliberately small practical baseline, not a claim that every package is absent or strictly required by the one failing icon import on the GitHub image. The exact immediate fix remains `libegl1`. Use actual wheel/module `ldd` results and the proposed import/render check to validate the complete build chain in the local Linux environment.

### Measured multimedia follow-up

The parent downloaded the pinned PySide6 6.11.1 cp310 Linux wheels in isolated WSL Ubuntu 22.04/Python 3.10.12. Its ELF/`ldd` inspection found that QtMultimedia and QtMultimediaWidgets directly link `libpulse.so.0`, which was absent from that WSL installation. Consequently a check covering these modules needs `libpulse0` in addition to the original GUI baseline. This requirement was discovered from the actual wheels, rather than inferred from a generic desktop dependency list. The parent is still resolving a separate local QtCore loader issue; this observation does not claim the complete import/render/build chain has passed.

Ubuntu's official Noble file list verifies that `libpulse0` provides both `libpulse.so.0` and its private companion library `pulseaudio/libpulsecommon-16.1.so`. Install the package normally in CI so its dependencies and library configuration are handled by apt; copying only one `.so` is not equivalent.

Qt 6.11's Linux multimedia platform notes say Linux audio features require PipeWire or PulseAudio, recommending PipeWire for modern distributions and falling back to PulseAudio when needed. Its multimedia source-build page separately says an FFmpeg-enabled Qt Multimedia configuration needs PipeWire or PulseAudio development packages. These source-build instructions support the audio dependency relationship but are not a reason to install `-dev` packages for prebuilt PySide6 wheels. This task needs the PulseAudio **client runtime library**, not a running audio server, daemon startup or an entire desktop audio stack, to satisfy import-time linkage. Import/preflight success still does not prove playback works.

### Why offscreen does not remove these dependencies

Qt's official QPA documentation defines `QT_QPA_PLATFORM` as selecting a platform plugin. It does not relink `libQt6Gui` or its transitive ELF dependencies. Qt's Linux deployment guide separately describes deployment of Qt shared libraries and runtime plugins. Consequently `offscreen` removes the need to connect to an X11/Wayland display for the icon-rendering application, but cannot repair an unresolved ELF dependency during `import QtGui`.

### Optional X11/XCB set

Do not add an unmeasured blanket XCB package list to fix an EGL import failure. Qt's Linux requirements explicitly scope its XCB table to GUI/Widgets running against X11. This pipeline chooses offscreen for SVG generation and smoke checks.

If the task is expanded to verify actual X11 startup or if `ldd` proves packaging lacks XCB plugin dependencies, resolve the specific missing SONAMEs. Packages commonly corresponding to Qt's documented XCB table include `libxcb-cursor0`, `libxcb-icccm4`, `libxcb-image0`, `libxcb-keysyms1`, `libxcb-render-util0`, `libxcb-xkb1`, `libxkbcommon-x11-0` and `libx11-xcb1`; several are pulled transitively by others. This is a conditional investigation list, not a required install command or a fully verified package-to-file mapping in this task. Avoid blindly installing all `libxcb*-dev` entries copied from the Qt source-build instructions.

### Focused verification

1. Set `QT_QPA_PLATFORM=offscreen` for the Linux check. Import `QtCore`, `QtGui`, `QtSvg`, `QtWidgets`, `QtMultimedia` and `QtMultimediaWidgets` in one fresh process.
2. Construct `QtWidgets.QApplication([])` so a platform plugin is actually loaded. Verify the intended offscreen platform and run the real icon generator to exercise QSvgRenderer and QPainter.
3. Preserve generated icon hashes across the check, or verify PNG/ICO metadata, so a successful no-op import is not mistaken for rendering success.
4. Run the actual PyInstaller command. If missing library warnings remain, inspect `ldd` on the relevant installed Qt `.so`/plugin and resolve measured omissions instead of adding speculative desktop packages.
5. A multimedia import or offscreen QWidget check does not validate audio/video decoding, an X11 desktop, Wayland or the final GUI on a clean user's distribution. State that limit accurately.

## Primary references

- Qt 6.11 Linux requirements: https://doc.qt.io/qt-6.11/linux-requirements.html . Its platform-plugin section says the listed dependencies are for XCB/X11 and distinguishes runtime libraries from development packages needed to build Qt itself. Its OpenGL section confirms Qt GUI's OpenGL integration. Successfully read via `web.run` and direct HTTPS.
- Qt QPA selection: https://doc.qt.io/qt-6.11/qpa.html . `QT_QPA_PLATFORM` overrides the default platform plugin; QPA addresses window-system integration. Successfully read via `web.run`.
- Qt 6.11 deployment: https://doc.qt.io/qt-6.11/linux-deployment.html . Shared libraries and plugin location are separate deployment requirements; use `ldd` to inspect linkage. Successfully read via direct HTTPS.
- Qt 6.11 multimedia Linux platform notes: https://doc.qt.io/qt-6.11/qtmultimedia-linux.html . Audio features require PipeWire or PulseAudio. Requested via `web.run` and verified via direct HTTPS.
- Qt 6.11 multimedia build notes: https://doc.qt.io/qt-6.11/qtmultimedia-building-from-source.html . FFmpeg-enabled Linux source builds need PipeWire or PulseAudio development packages; do not confuse these with runtime packages for prebuilt wheels. Verified via direct HTTPS.
- Ubuntu package/file providers, all successfully fetched via read-only Python urllib after `web.run` could not access them:
  - https://packages.ubuntu.com/noble/amd64/libegl1/filelist
  - https://packages.ubuntu.com/noble/amd64/libgl1/filelist
  - https://packages.ubuntu.com/noble/amd64/libopengl0/filelist
  - https://packages.ubuntu.com/noble/amd64/libxkbcommon0/filelist
  - https://packages.ubuntu.com/noble/amd64/libdbus-1-3/filelist
  - https://packages.ubuntu.com/noble/amd64/libpulse0/filelist
- Referenced Actions job: https://github.com/zhudunfeng/twitter_downloader/actions/runs/46821649266/job/143256587574 . Public status/annotation accessible via `web.run`; full logs require sign-in.

## Related specs

- `.trellis/spec/backend/application-icons.md`: icon assets regenerate through QtSvg; CI uses offscreen and all packaging paths must remain consistent.
- `.trellis/spec/backend/portable-storage.md`: isolate data/profile paths before importing GUI config/main in verification; do not migrate real user data.

## Caveats / Not Found

- Parent agent owns local Linux reproduction, actual wheel linkage inspection and workflow changes; this research did not modify code or run a build.
- Ubuntu Noble provider pages verify package identities. They do not prove that moving `ubuntu-latest` will forever represent Noble; avoid documenting a permanent image-version guarantee.
- The main cause is not an unavailable display and is not corrected by moving the offscreen variable earlier, using Xvfb alone, or changing SVG design. The shared-library provider must be present before import.
- Do not claim an actual GitHub rerun passed based on local checks. No workflow dispatch, repository push or authenticated log retrieval was performed.
