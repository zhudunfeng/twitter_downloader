# Fix Linux CI Qt system dependencies

## Goal

Fix the GitHub Actions Linux job failing during `python scripts/generate_icons.py` with `ImportError: libEGL.so.1`, and verify the Qt dependency chain before building a distributable application.

## Known facts

- User provided the failing Linux Actions log and run/job URL. Runner uses Ubuntu, Python 3.10.22, Qt offscreen, and the project's PySide6 dependency.
- Offscreen rendering selects a platform plugin but does not remove ELF shared-library dependencies required when importing QtGui/QtSvg.
- `.github/workflows/build.yml` installs only Python dependencies before generating icons and running PyInstaller.
- Previous application icon work was committed as `f91e097`; archive its completed task before creating this follow-up.

## Requirements

- Install the necessary Ubuntu runtime libraries in a Linux-only workflow step before Qt imports, icon generation and PyInstaller analysis.
- Check importability of the relevant Qt modules and offscreen operation early enough to report dependency failures clearly.
- Keep the existing black/white X icon design, generator, application behavior, Python dependency versions, Windows workflow behavior and installer allowlist.
- Document why offscreen still needs native libraries and record the tested dependency contract in Trellis.
- Validate workflow syntax/order/OS condition and reproduce Linux import/render/build as available locally; accurately distinguish local verification from an actual GitHub-hosted rerun.
- Leave no newly generated unit-test classes.
- After verification, remove this task's temporary scripts, logs, downloaded wheels/debs, generated images, test data and WSL venv; retain the permanent task research/check conclusions.

## Acceptance criteria

- [x] Linux workflow installs a verified provider of `libEGL.so.1` and required Qt runtime libraries before use, including measured multimedia dependency `libpulse0`.
- [x] Qt import/offscreen checks cover icon generation and the desktop modules needed for building.
- [x] Local Linux verification succeeds or any environment limitation is explicitly recorded: WSL1's 4.4 kernel requires a temporary QtCore ABI-note compatibility copy; the unmodified GitHub environment was not rerun.
- [x] YAML/build shell checks, relevant maintained regressions and focused lint pass.
- [x] Documentation/spec and check results updated.
- [x] Task-specific temporary verification files and environments removed after results are recorded; absence asserted for the workspace verification directory, WSL root and orphaned pip temporary directories.

## Research references

- `research/linux-qt-libraries.md`: official Qt/Ubuntu guidance, measured PulseAudio dependency and local workflow mapping.
- `research/review.md`: independent Trellis checks of the final six-package workflow and its contracts.
- `check-results.md`: local test evidence, WSL1 compatibility boundary and cleanup record.

## Out of scope

No release publishing, workflow dispatch/push, dependency upgrades, icon redesign or application feature changes.
