# STATE

Latest change, 1.4.1 (2026-12-29): see the top of `CHANGELOG.md`; evidence in `QUALITY.md`. The open rows of the audit of that day are in the bundle's `PLAN.md` (T01).

Version: **1.4.1** (released 2026-12-29)
Last known good: v1.4.1 (tag on 2ca9f09; CI run 52630667099 green, 0 open alerts, SHA256SUMS OK, gta-forge-v1.4.1.zip
fae9cc4453ebd660f64af4fc3b642c041566ea78febc3ddfdfa47982a0179141), installed on this PC with `Install.ps1 -SkipTests`, doctor skills ok.
1.4.0: full gate with the real-install tests OK, 2 skipped (the C++ and SHVDN builds need the SDK).
CI keeps six legs because the GitHub ruleset `checks` requires those six names. Release steps: `docs/RELEASE.md`.

## Goal

Local-first GTA V mod toolkit that is correct on the real install (archives, asset index, natives,
builds, release loop) plus a GTA VI day-one kit that runs and is tested before any GTA VI file exists.

## Next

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
