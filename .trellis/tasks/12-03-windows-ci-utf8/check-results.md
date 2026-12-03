# Windows CI UTF-8 verification

- Date: 2026-12-03.
- Scope: two build-job environment settings and packaging/spec documentation. Existing application code, icon assets and build-step bodies are unchanged.
- Result: local Windows encoding regression checks and focused Trellis review passed. No GitHub-hosted workflow was rerun.

## Cause and correction

The supplied traceback reaches `encodings/cp1252.py` at `<stdin>` line 6, matching the Qt preflight's Chinese success `print`. Qt import/initialization had reached the success output, but the redirected stdout encoder could not represent Chinese.

The build job now exports quoted YAML string settings `PYTHONUTF8: "1"` and `PYTHONIOENCODING: "utf-8"`, each with a Chinese explanation. Settings apply before every Python step and to inherited subprocess environments. This preserves the preflight's Chinese stdout and the generator's Chinese stderr logging without swallowing actual failures or changing individual messages.

## Executed regression checks

### Windows Python 3.14.4 / Qt 6.11.1

- Parsed the actual workflow and extracted the exact `Verify Qt runtime` Python heredoc.
- Executed it with redirected Windows stdin/stdout/stderr, `PYTHONUTF8=0`, and `PYTHONIOENCODING=cp1252`: nonzero exit, `UnicodeEncodeError` and `cp1252.py` reproduced.
- Applied the actual YAML job environment to the same process invocation: exit zero, full `Qt 运行时验证通过` message decoded as UTF-8 and actual Qt platform `offscreen`.
- Asserted `sys.flags.utf8_mode == 1`, stdin/stdout/stderr encoding UTF-8, default text encoding UTF-8 and complete Chinese messages from both stdout and stderr.
- Ran the unchanged actual icon generator in a temporary project copy beneath a Chinese-named directory. Exit zero; the full Chinese generation log and `ICO 共 9 个尺寸` arrived through UTF-8 stderr. Asserted PNG 512x512 RGBA and ICO frames 16/20/24/32/40/48/64/128/256px. SHA256 comparison proved tracked icon assets were unchanged.

### Windows Python 3.10.11 / Qt 6.11.1

Downloaded the official `python-3.10.11-embed-amd64.zip` from Python.org into the task-specific temporary directory. Removed only that temporary interpreter's `python310._pth` isolation file so startup reads the environment variables under test. Used `PYTHONPATH` to load the already-installed compatible ABI3 PySide6 modules; did not install or change system Python/packages.

- Confirmed the process version is 3.10.11, matching the user's Windows traceback version.
- The unchanged Qt preflight body reproduced cp1252 `UnicodeEncodeError` under the negative environment and exited zero with the workflow's UTF-8 environment, reporting Qt 6.11.1 and `offscreen` in the complete Chinese message.
- Asserted UTF-8 mode, all three redirected standard-stream encodings, default text encoding, and complete Chinese stdout/stderr logging.

This is a local redirected-pipe reproduction on Windows. It does not claim the entire GitHub-hosted build, artifact upload or frozen executable was rerun.

## Static quality gate

- PyYAML: job-level values are strings; Windows/Linux matrix steps receive them without step overrides.
- All six Bash `run` blocks passed WSL `bash -n`; inline Python syntax passed AST/compilation checks.
- Reviewer compared the parsed workflow against HEAD after removing the two added environment fields: otherwise identical. Linux package list/condition, Qt checks and fail-fast behavior, dependency versions, matrix, icon/PyInstaller inputs and installer behavior are preserved.
- Packaging documentation and all seven application-icon spec sections reflect the encoding contract; official Python 3.10 references are recorded in `research/python-encoding.md`.
- No product Python changed, so no product lint/type-check or full unit-test/build rerun was needed. Targeted real-process regression checks cover the change; no new unittest classes were generated.
- Trellis context validation and `git diff --check` passed.

## Cleanup and delivery

Removed `.build-verification/windows-ci-utf8` after verifying its resolved path was the exact intended task directory. Its absence was asserted after removal. This cleared the temporary assertion harness, official Python 3.10 ZIP/interpreter and any staged generated assets; no temporary test classes or data directories remain from this task. Permanent PRD, research, spec and this summary remain. The previously committed Linux task was archived with `--no-commit`; no commit, push, dispatch or release was performed in this session.
