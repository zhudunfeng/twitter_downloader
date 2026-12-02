# Application icon design and Windows build integration

## Goal

Design an original icon for TwitterDownloader and apply the same identity to the PySide6 desktop frontend and Windows distribution.

## Requirements

- User-confirmed visual direction: Twitter/X styling, mandatory clearly recognizable X letter, predominantly black and white. Use a black rounded tile, a prominent white diagonal X, and a subordinate white download/tray mark. Do not use blue as the icon's main color. Avoid installed fonts and remote runtime assets.
- Maintain one editable SVG source and reproducibly generate a transparent 512px PNG plus a Windows ICO with 16, 20, 24, 32, 40, 48, 64, 128 and 256px frames.
- Display the identity in the application/window icon and sidebar brand, including compact navigation.
- Set a stable Windows application identity before window creation so the taskbar uses the application icon.
- Integrate icon embedding and runtime resource collection into the supported PyInstaller build; use the same icon for the Inno Setup executable, uninstall entry and shortcuts.
- Keep existing download, personal data and portable-storage behavior. Keep installer file collection restricted to the executable and `_internal` runtime.
- Document regeneration, packaging commands and icon verification.
- Follow Chinese method/field comments, typed signatures and Chinese operational logs. Leave no generated unit-test classes after completion.

## Assumptions and scope

- The user authorizes the design and integration; select a coherent direction based on the current UI without requiring an additional approval round.
- Frontend means the existing PySide6 desktop app; there is no browser frontend.
- No dependency upgrades, application renaming, business feature changes, installer execution or release publication.
- Use PySide6 SVG rendering and Pillow already installed in the project to generate assets; runtime loading must work independently of the current working directory.

## Acceptance Criteria

- [x] Editable original SVG, generated PNG and complete multiresolution ICO exist and are visually checked at small and large sizes.
- [x] Source application and window icons are nonempty; full and compact sidebar branding remain legible at normal and high DPI.
- [x] The documented/reusable PyInstaller build embeds the icon and includes runtime assets.
- [x] Frozen app launches from an unrelated directory with the branded icon and isolated storage.
- [x] Inno Setup configuration uses consistent setup/uninstall/shortcut icons; ISCC unavailable, so installer compilation is explicitly unverified.
- [x] Maintained tests, changed-source lint, compilation and cross-layer checks pass; unavailable static type checker, setup compiler and Linux CI checks reported in check-results.md.
- [x] Build/icon contracts and check results are recorded in Trellis.

## Technical Notes

- Existing identity functions: `twitter_downloader/gui/resources.py`; main window/sidebar/startup: `twitter_downloader/gui/main.py`.
- Frozen entry: `gui_launcher.py`; packaging currently uses commands in `PACKAGING.md` and `installer/TwitterDownloader.iss`.
- Canonical assets will live in `twitter_downloader/gui/assets/`; use module-relative paths to work in source and `_internal`.
- Previous completed portable-storage task has been committed by the user and archived before starting this task.

## Research References

- `research/icon-integration.md`: local entry points, packaging contracts, and primary-source platform guidance.
- `research/icon-review.md`: completed quality review, runtime fallback checks and the corrected absolute-source build contract.
