# Trellis quality review: Linux Qt CI runtime dependencies

- Date: 2026-12-02.
- Scope: `.github/workflows/build.yml` and `PACKAGING.md` against the current PRD, `check.jsonl`, icon build contract and persisted Linux runtime research.
- Ownership: reviewer may fix the workflow/documentation; parent owns WSL reproduction, specs, PRD, final check results and task metadata.

## Findings

No actionable defects found; no workflow or documentation edits were required during this review.

- The apt step is guarded by `if: runner.os == 'Linux'`, preserving the Windows host's package behavior.
- It installs the verified `libEGL.so.1` provider `libegl1` together with `libgl1`, `libopengl0`, `libxkbcommon0`, `libdbus-1-3` and `libpulse0` before Python dependencies and before the first runtime Qt import. The sixth package supplies the `libpulse.so.0` dependency measured by the parent's `ldd` inspection of the actual QtMultimedia/QtMultimediaWidgets wheel modules.
- `apt-get update`, installation and the preflight use `set -euo pipefail`, so failures stop the job rather than allowing packaging to proceed with an unresolved native library.
- The new preflight runs on both supported OS targets after pip installation. It imports exactly QtCore, QtGui, QtSvg, QtWidgets, QtMultimedia and QtMultimediaWidgets, exercising the icon and desktop module import chain.
- `QT_QPA_PLATFORM=offscreen` is set in the preflight environment; creating `QApplication([])` actually loads the platform plugin. The code checks `app.platformName()` and raises on an unexpected value, then logs Qt version and selected platform.
- The existing icon-generation step still performs the actual SVG rendering; the import preflight is not represented as proof that rendering or multimedia decoding succeeded.
- Existing canonical black/white X assets, icon generator, application code, absolute PyInstaller asset inputs, Windows identity, dependency versions and installer file allowlist are untouched.
- Documentation clearly distinguishes an ELF/native-library dependency from selecting the offscreen QPA plugin and limits the check's claim to build prerequisites. It does not claim a target desktop or audio/video playback was verified.

## Checks executed by reviewer

- Parsed the workflow YAML using PyYAML BaseLoader, preserving the literal `on` key and scalar conditions: passed.
- Asserted Linux-only apt condition, the six requested package names, matrix preservation, and order `native packages -> pip dependencies -> Qt preflight -> SVG generation -> PyInstaller`: passed.
- Passed all six workflow Bash `run` blocks to WSL Ubuntu-22.04 `bash -n`: passed.
- Extracted the YAML-decoded Python heredoc, parsed its AST and compiled it without execution: passed.
- Asserted all six Qt module imports, an actual `QApplication([])`, the explicit offscreen comparison/error path, and shell fail-fast behavior: passed.
- `git diff --check`: passed, with only Git's existing LF/CRLF conversion notice.
- Product Python lint/static typing: not applicable to this change; no product Python file was modified. No generated unit-test classes were added.

## Incremental six-package review

- Repeated YAML parsing and asserted the exact ordered apt list is `libegl1 libgl1 libopengl0 libxkbcommon0 libdbus-1-3 libpulse0`: passed.
- Verified all six packages occur in `PACKAGING.md`, `.trellis/spec/backend/application-icons.md` and the persisted library research, including the measured `libpulse.so.0` provider relationship: passed.
- Rechecked the Linux-only condition, step order, all six Bash blocks with WSL `bash -n`, inline Python AST/compilation, all six module imports and offscreen error contract: passed.
- Rechecked `git diff --check`: passed, with only existing LF/CRLF notices.
- No other files were modified by the reviewer. The maintained test suite was not repeated.

## Verification boundaries

- Parent already reported Windows runtime preflight and the maintained 14-test suite passed; this reviewer did not repeat either suite.
- Parent owns WSL Python 3.10/PySide6 6.11.1 import/render/linkage/build verification. Those outcomes belong in the final task check results rather than being inferred from this static review.
- No GitHub Actions rerun, workflow dispatch, push, commit or release was performed. Passing local syntax checks does not establish a GitHub-hosted run succeeded.
- The six packages are a compact CI runtime baseline supported by persisted research and measured wheel linkage, not a promise that every package was missing from the moving `ubuntu-latest` image or that every Linux desktop plugin dependency is covered.
- The parent reports the local WSL1 kernel 4.4 is blocked by the QtCore wheel's Linux 4.11 ABI note. Any temporary-venv copy with that note removed is a constrained diagnostic experiment, not proof that the unmodified wheel runs on this host or that GitHub's Ubuntu runner passed. The parent will record the exact runtime/build limits in `check-results.md`; this review makes no unmodified-wheel Linux runtime success claim.
