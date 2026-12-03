# Research: Python encoding in redirected Windows CI

- Query: Verify Python 3.10 startup encoding variables, redirected Windows streams, source input and the smallest job-wide fix for Chinese `print` failing through cp1252.
- Scope: mixed; repository workflow and Python 3.10 official documentation.
- Date: 2026-12-03.

## Findings

### Current failure and change boundary

- `.github/workflows/build.yml` has a matrix-wide job `env` containing only `PIP_INDEX_URL`. `Verify Qt runtime` runs a Bash heredoc through `python -`; its Chinese success `print` matches the reported `<stdin>` line 6 failure. Later icon-generation Python logging also writes Chinese diagnostics.
- The user-provided traceback reaches `encodings/cp1252.py` while printing. This indicates that parsing and Qt initialization reached the success output; the failure is the standard-output encoder. It is not evidence of invalid Python source bytes.
- Configure these two values alongside the existing job-level environment entry before any Python process starts:

```yaml
PYTHONUTF8: "1" # 启动 Python UTF-8 模式，统一构建进程的默认文本编码。
PYTHONIOENCODING: "utf-8" # 标准输入输出和错误流使用 UTF-8，支持重定向日志中的中文。
```

This applies the same environment contract to dependency installation, preflight, icon generation, PyInstaller and normally inherited Python subprocess environments. It requires no changes to the Chinese messages or application runtime.

### Python 3.10 documented semantics and precedence

1. **`PYTHONUTF8=1`** enables Python UTF-8 mode; `0` disables it. Other nonempty values cause interpreter initialization failure. This is a startup setting, rather than a toggle that can be enabled by assigning `os.environ` after the interpreter has initialized. [1][2]
2. **UTF-8 mode** uses UTF-8 for standard text streams and the default encoding of `open()`, `io.open()` and `codecs.open()`. Explicit encodings passed to file APIs remain explicit. `PYTHONIOENCODING` can override the standard-stream settings of UTF-8 mode; it does not change the default encoding of unrelated text files. [2]
3. **`PYTHONIOENCODING=utf-8`** overrides Python's standard input/output/error encoding when set before launch. Its syntax permits an optional error handler, but stderr retains `backslashreplace`. The Windows interactive-console exception does not exclude redirected files/pipes: the documented override applies to those redirected streams. No `PYTHONLEGACYWINDOWSSTDIO` setting is needed for this CI case. [1]

Thus both values agree on UTF-8. Explicit standard-stream configuration resolves this failure; UTF-8 mode also makes later default text I/O independent of the Windows locale. These variables do not re-encode output produced directly by arbitrary native libraries or non-Python tools.

### Why console code page alone is insufficient

Python 3.10 distinguishes Windows console devices from files and pipes. The console uses UTF-8; redirected non-character devices normally use the system locale/ANSI code page. Therefore changing a console code page alone does not establish a reliable encoding contract for Python output captured by the CI runner. This conclusion follows from the documented distinction; it does not claim an independent `chcp` experiment. [3]

Windows default text-file encoding is also locale-dependent without UTF-8 mode. The Python Windows guide recommends temporary environment settings or the command-line UTF-8 option instead of permanently affecting unrelated applications. Job-level environment configuration fits this boundary. [4]

### Standard input versus Python source decoding

`PYTHONIOENCODING` affects the `sys.stdin` text stream used by normal Python input operations. It is not an instruction to transcode arbitrary shell bytes. Python source text has its own encoding rules: UTF-8 by default or a source encoding declaration; undecodable source raises `SyntaxError`. Keep workflow/heredoc source in UTF-8 and do not describe the reported `UnicodeEncodeError` as a source decoder failure. [1][5]

Deleting or translating only the currently failing message would remove that one encoder trigger but leave later Chinese logging exposed to the same locale-dependent stream. Catching the encoding error or using a lossy handler would likewise weaken diagnostics. Preserve Chinese logs and fix the process environment.

## Official references

1. Python 3.10 command line/environment, `PYTHONIOENCODING` and `PYTHONUTF8`: https://docs.python.org/3.10/using/cmdline.html#envvar-PYTHONIOENCODING and https://docs.python.org/3.10/using/cmdline.html#envvar-PYTHONUTF8 . Verified through `web.run`.
2. Python 3.10 UTF-8 mode: https://docs.python.org/3.10/library/os.html#python-utf-8-mode . Startup scope, file/default stream behavior and explicit `PYTHONIOENCODING` priority. Verified through `web.run`.
3. Python 3.10 standard streams: https://docs.python.org/3.10/library/sys.html#sys.stdin . Windows console versus ANSI-encoded files/pipes. Verified through `web.run`.
4. Python 3.10 Windows UTF-8 guidance: https://docs.python.org/3.10/using/windows.html#utf-8-mode . Default text-file encoding and temporary enablement. Verified through `web.run`.
5. Python 3.10 lexical analysis: https://docs.python.org/3.10/reference/lexical_analysis.html#encoding-declarations . Source encoding defaults/declarations. Verified through `web.run`.

## Related specs and validation boundary

- `.trellis/spec/backend/application-icons.md`: preserve Chinese Qt preflight output and icon-generation diagnostics; no application identity/asset changes are required.
- `.trellis/spec/guides/cross-layer-thinking-guide.md`: distinguish shell source bytes, Python standard-stream encoding and downstream log capture.
- The default local Windows interpreter is Python 3.14.4. This research did not execute runtime reproductions; the parent subsequently prepared an official temporary Python 3.10.11 interpreter and verified both versions. Runtime setup, forced-cp1252/UTF-8 results and cleanup are recorded in `../check-results.md`.
- No product/workflow files, tests, commits or pushes were created by this research. No actual GitHub-hosted rerun was performed.
