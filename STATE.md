# STATE

Version: **1.3.2** (2026-12-18, released)
Last known good: v1.3.2 (tag on 6156199; CI run 50405709749 (6 legs) and CodeQL run 50405708205 green on
that SHA; Release run 50407370525 green; `sha256sum -c SHA256SUMS` OK, gta-forge-v1.3.2.zip
993a17e2155dfce75c208bfe507279f8356bbbd44a634f76678ede802a261313; open alerts 0/0/0). 1.3.2 adds the
AGENTS.md learning-loop rule and the upstreams.json pins; no code change. Installed on this PC with
`Install.ps1 -SkipTests` under Windows PowerShell 5.1 (exit 0); `gtaforge --version` 1.3.2, `gtaforge doctor`
skills `ok` (both copies `match`), exit 1 on the two known game findings below. Offline gate
(`GTA_FORGE_REAL=0`) 79 tests OK, 10 skipped; real-install tests not rerun for this docs patch.
Previous: v1.3.1 (tag on 7b874b6; CI run 49634328638 (Windows legs ran `Install.ps1 -DryRun`
under powershell.exe 5.1), CodeQL run 49634326254 and Release run 49634738610 green on that SHA;
`sha256sum -c SHA256SUMS` OK, gta-forge-v1.3.1.zip
410b560cc0eb7347959ff03a800c763f3dc826a976af364f44713deeb531d341; open alerts 0). Installed on this PC
with `powershell -ExecutionPolicy Bypass -File Install.ps1 -SkipTests` under Windows PowerShell 5.1
(exit 0); `gtaforge --version` 1.3.1, `gtaforge doctor` skills `ok` (both copies `match`).
v1.3.0 (6c04500) stays published with its known defect: its documented installer exits 1 with NameError
under Windows PowerShell 5.1. Release steps: `docs/RELEASE.md`.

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
