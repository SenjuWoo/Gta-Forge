# STATE

Version: **1.3.1** (2026-12-15, committed on main, not yet released)
Last known good: v1.3.0 (tag on 6c04500; CI run 49620077021, CodeQL run 49620086879 and Release run
49620627947 green on that SHA; `sha256sum -c SHA256SUMS` OK, gta-forge-v1.3.0.zip
6c892c8521cdf4bb270ca2da8d436e42229175c295d45ef34bfe5f2ea02b412c; open alerts 0). Known defect in
v1.3.0: the documented installer exits 1 with NameError under Windows PowerShell 5.1 (inner double
quotes in its python probe); fixed in 1.3.1, v1.3.0 stays published as is. Release steps: `docs/RELEASE.md`.

## Goal

Local-first GTA V mod toolkit that is correct on the real install (archives, asset index, natives,
builds, release loop) plus a GTA VI day-one kit that runs and is tested before any GTA VI file exists.

## Next

- Release 1.3.1 by `docs/RELEASE.md`, ending with the documented installer run under `powershell.exe`
  (5.1) and `gtaforge doctor` showing the skill copies as `match`.
- When ScriptHookV supports the installed Enhanced build (or a supported copy exists): first load
  test of a deployed asi, recorded as load evidence.
- When GTA VI files exist: `gtaforge vi checklist <folder>` and follow it.

## Gaps (open limits)

- No load or gameplay evidence: ScriptHookV does not support Enhanced 1.0.1158.16 (dev-c.com lists
  1158.13 / 3889.0); doctor exits 1 with that finding, which is correct.
- Compile evidence cannot be reproduced on this PC right now: the two configured `tool_dirs` were
  removed with the old project tree, so the ScriptHookV SDK, CodeWalker and the SHVDN reference are
  not staged (`doctor` names them under `warnings` and `build.fix`). Restaging the SDK is a
  download. The real C++/SHVDN build tests skip until then.
- luajit not installed: `script lua` names the fix.
- No GTA VI runtime test (none can exist yet).
- GitHub social preview image is not set (repo Settings > Social preview > `docs/presentation/social-preview.png`).

## Dead ends

- Python NG decryption: needs the game's keys and 272 tables; ragekit does it (DECISIONS.md).
- Parenthesised block around the python call in `gtaforge.cmd`: `%ERRORLEVEL%` expands early and
  every exit code becomes 0.

## Map

| What | Where |
|---|---|
| Agent contract, module map | `AGENTS.md` |
| Decisions, assumptions, risks | `DECISIONS.md` |
| Live work | `PLAN.md` |
| Scores from runs | `QUALITY.md` |
| History | `CHANGELOG.md`, git |

## Commands

- Install: `powershell -ExecutionPolicy Bypass -File Install.ps1` (venv, launcher on PATH, skill copies).
- Run from source: `gtaforge.cmd <command>` or `python -m gtaforge` with `src` on PYTHONPATH.
- Gate: `python tests/run_tests.py` (counts: see its output; `GTA_FORGE_REAL=0` skips the real-install tests).
- Forge data: `%LOCALAPPDATA%\GTAForge` (index/, deploy/, vi/, keys/magic.dat, config.json); game keys
  in `~/.ragekit/keys`. No logs are written; every command prints JSON.
