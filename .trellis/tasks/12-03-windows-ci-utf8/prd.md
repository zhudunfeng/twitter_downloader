# Fix Windows CI Python output encoding

## Goal

Fix the Windows GitHub Actions build failing in the Qt preflight when a Chinese success message is encoded through redirected cp1252 stdout. Preserve readable Chinese diagnostics throughout the build job.

## Known facts and scope

- The user's traceback uses Python 3.10.11 and `encodings/cp1252.py`; `<stdin>` line 6 matches the existing Qt preflight's Chinese `print`.
- The job uses Bash on both platforms and currently has no explicit Python UTF-8 environment configuration.
- The previous Linux native-library fix is committed as `abaf2a6`; its completed task has been archived without making a commit in this session.
- No user clarification is required: UTF-8 output is a build-environment correction. Keep Chinese logs and meaningful failures intact.

## Requirements

- Configure Python UTF-8 mode and standard-stream encoding at build-job scope before any Python process, covering preflight, icon generation and PyInstaller subprocesses.
- Quote configuration values in YAML and explain each added environment parameter in Chinese.
- Keep existing Qt checks, Linux library provisioning, matrix, Python/dependency versions, application code and icon assets.
- Document the build encoding contract and why changing the shell code page alone is insufficient.
- Reproduce cp1252 failure and verify the actual Qt preflight succeeds with the new workflow environment; inspect UTF-8 bytes for stdout/stderr and verify later icon-generation logging in an isolated copy.
- Remove temporary validation files after recording results; add no persistent generated unittest classes.

## Acceptance criteria

- [x] Job-level UTF-8 environment covers all Python build steps on Windows and Linux.
- [x] Actual Qt preflight fails under simulated cp1252 and succeeds with UTF-8, preserving the full Chinese message, on Windows Python 3.10.11 and 3.14.4.
- [x] Later icon-generation stdout/stderr log path succeeds with the same environment; real generator exercised on Python 3.14.4 in a temporary project copy.
- [x] YAML, all Bash blocks, inline Python syntax and focused Trellis review pass.
- [x] Packaging docs/spec, final verification record and task metadata updated; task-specific temporary files removed and absence asserted.

## Research references

- `research/python-encoding.md`: Python 3.10 official semantics for `PYTHONUTF8` and `PYTHONIOENCODING`.
- `research/review.md`: focused Trellis review of job scope, syntax and preserved build behavior.
- `check-results.md`: actual Python 3.10.11/3.14.4 encoding reproductions, generator result and cleanup status.

## Out of scope

No application behavior change, dependency upgrades, GitHub dispatch/push/release or feature commit. Local verification is distinct from a GitHub-hosted rerun.
