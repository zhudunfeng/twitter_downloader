# Trellis quality review: Windows CI Python UTF-8 output

- Date: 2026-12-03.
- Scope: `.github/workflows/build.yml` and `PACKAGING.md` against the current PRD, `check.jsonl`, application-icons spec and persisted Python 3.10 encoding research.
- Ownership: reviewer records this report; parent owns runtime experiments, specs, PRD, final verification results, task metadata and temporary-file cleanup.

## Findings

No actionable defects found; no workflow or documentation edits were required during this review.

- `PYTHONUTF8: "1"` and `PYTHONIOENCODING: "utf-8"` are defined in `jobs.build.env`, before any Python step, so both matrix platforms and normally inherited build subprocesses receive them.
- Both values are double-quoted YAML strings with Chinese parameter explanations. No step-level environment or shell assignment overrides them.
- The environment corrects the redirected Python output encoder while preserving the Chinese Qt success message and generator diagnostics. It does not replace or catch import/platform errors, suppress tracebacks, select a lossy error handler or add `continue-on-error`.
- Removing only these two new environment entries from the parsed current workflow produces a structure exactly equal to the parsed HEAD workflow. Existing Qt/Linux provisioning, six-package apt baseline, matrix, Python/dependency versions, absolute resource collection and all failure-propagation behavior are preserved.
- Documentation and the seven-section application-icons spec agree on startup timing, redirected cp1252 output, default UTF-8 mode, explicit standard-stream encoding, normally inherited subprocess scope and why a shell code-page change alone is insufficient.
- No product Python, icon assets, generator, installer configuration or application behavior changed. No generated unit-test classes were added.

## Checks executed by reviewer

- Parsed workflow YAML using PyYAML BaseLoader and inspected composed scalar nodes: passed; both encoding values are strings with double-quote style.
- Asserted both job environment values, Chinese comments, no step override and no shell reassignment: passed.
- Parsed workflow structural comparison against HEAD after removing only the two encoding additions: passed.
- Passed all six workflow Bash `run` blocks to WSL Ubuntu-22.04 `bash -n`: passed.
- Parsed all three embedded Python fragments with Python 3.10 grammar (`ast.parse(feature_version=(3, 10))`) and compiled them without execution: passed. This checks syntax compatibility, not execution under Python 3.10.
- Asserted the actual Qt preflight retains Chinese output, the explicit unexpected-platform error path and no exception suppression: passed.
- Asserted unchanged absolute PyInstaller icon/data arguments plus documentation/spec encoding parity: passed.
- `git diff --check`: passed, with only existing LF/CRLF conversion notices.
- Product Python lint/static typing: not applicable to this environment/documentation-only change. Maintained tests and full builds were not repeated.

## Parent-owned runtime evidence and boundaries

- Parent reported Windows Python 3.14.4 ran the actual Qt preflight through redirected pipes: forced cp1252 reproduced the failure, and workflow UTF-8 environment preserved the full Chinese output. Parent also checked UTF-8 mode/stream/default encodings and ran the unchanged generator in a temporary copy, checking PNG/ICO metadata and original asset hashes.
- Parent additionally reported the exact Windows Python 3.10.11 interpreter from the official embeddable ZIP passed the actual preflight cp1252 negative/UTF-8 positive cases and assertions for `sys.flags.utf8_mode`, stdin/stdout/stderr/default UTF-8 and Chinese output on both standard streams. For that isolated test only, its temporary `python310._pth` was removed to allow normal environment processing, and `PYTHONPATH` loaded the installed ABI3 PySide6 6.11.1; no product dependency installation or runtime file modification is claimed.
- The detailed runtime evidence, exact experimental environment and cleanup confirmation belong in the parent's `check-results.md`; this review did not repeat those experiments or independently establish a GitHub-hosted rerun.
- No commit, push, workflow dispatch, release or user-data changes were performed by the reviewer.
