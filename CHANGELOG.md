# Changelog

## 1.4.1 - 2026-12-29
- Fixed: `deploy` could lose original game files. Two games shared one receipt, so deploying to the second left the mod in the first with no way back; and removing a mod whose file you had edited, then deploying again, wrote over the saved original. Every game now has its own receipt and backups, a backup is never overwritten, and an existing receipt is taken over.
- Fixed: lookups (`find`, `anims`, `bindings`) answered from the index of another edition without saying so, for example an Enhanced index for a Legacy game. That is now an error that names both, with `gtaforge index build` as the next step. `doctor` reports an index of an older build as stale.

## 1.4.0 - 2026-12-22
- Fixed: `--game` and `--project` given before the command were ignored, although `capabilities` lists them as global options. `gtaforge --game <copy> deploy` would have used the discovered game instead of the copy. Both now work before and after the command.
- `gtaforge plan` answered "no keyword matched" for most ordinary mod ideas (a trainer, a mod menu, spawning things on a key, weather, a new car, handling, infinite ammo, a new weapon, sounds, missions). It now routes them: new routes `gameplay`, `vehicle`, `weapon` and `audio`. Its answer no longer repeats keyword lists and names other matching routes in one line each.
- New knowledge doc `gtaforge knowledge data`: which game file holds handling, vehicles, weapons, weather and sound, and how an add-on pack is built, read from the archives of the installed Enhanced build.
- A mistyped command or action names the closest real one in `fix` (`gtaforge pln` -> `gtaforge plan`).
- Every command a route suggests is now checked against the real command line; one of them could not be run as written.

## 1.3.2 - 2026-12-18
- Agent docs: `AGENTS.md` has a learning-loop rule. An agent reads the local `lesson-inbox/` before working and closes each lesson on its merits, and hands anything another tool's owner should not have to rediscover to that owner with the AI bundle's `lesson.py drop`, not only defects.
- Ships the `upstreams.json` dependency pins recorded since 1.3.1 (vendored ragekit, 6to5m and CodeWalker commits; GTA VI index marked manual).

## 1.3.1 - 2026-12-15
- Fixed: the documented installer (`powershell -ExecutionPolicy Bypass -File Install.ps1`) exited 1 with `NameError: name '_base_executable' is not defined` under Windows PowerShell 5.1. The 1.3.0 base-interpreter probe passed `python -c '... "_base_executable" ...'`, and 5.1 strips inner double quotes from native-command arguments. The probe now uses outer double and inner single quotes, fails with a named message when python exits non-zero, and runs before the dry-run return, so `Install.ps1 -DryRun` prints the `base python` it will use.
- New tests: every tracked `.ps1` is checked for `python -c` with inner double quotes, and `Install.ps1 -DryRun` runs under `powershell.exe` (5.1) on Windows. CI's Windows legs also run the dry run under Windows PowerShell 5.1.

## 1.3.0 - 2026-12-15
- `gtaforge capabilities` is brief by default (each command with one line, about 3 KB instead of 27 KB). `capabilities <command>` returns that command's options and `capabilities --full` returns every option. `--game` and `--project` are listed once, under `global`. The MCP bridge's `capabilities(command=...)` and `full=true` now call these.
- `gtaforge doctor` is brief by default: `summary` comes first (section statuses, counts and the `next` command), and tools and frameworks are reduced to id -> found/installed. `--full` keeps every record.
- Doctor now reports what was silently skipped before. `config` lists every configured tool path and whether it exists, and a missing one is a warning with a fix. `skills` compares the installed agent skill copies with the source by content hash. `build.fix` names the ScriptHookV SDK when MSVC and CMake are present without it. These PC gaps go to a new `warnings` list and do not change the exit code.
- `vi names` runs about 4x faster (5.87M candidates against the real index: 33.7 s -> 7.8 s, with identical output). Each name is hashed once and its joaat state is extended per suffix, and candidates are streamed instead of collected. It now reports `index_used`, plus `index_fix` when the GTA V index was not available. New `--no-variants`.
- Usage errors name the right command: `gtaforge nosuch` used to suggest `gtaforge gtaforge --help`. Every error envelope carries `next`, the exact command to run next.
- JSON is compact when stdout is not a terminal. `gtaforge.cmd` sets `PYTHONSAFEPATH`, so a `gtaforge` folder in the caller's directory cannot shadow the package. `deploy` retries the final rename briefly when another process holds the file for a moment. `Install.ps1` builds the venv from the base interpreter (`sys._base_executable`), never from a venv's python that happens to be first on PATH.
- Agent docs: `AGENTS.md` is the one home of the contract (rewritten and tested), `CLAUDE.md` points at it, and the skill no longer repeats the contract. New `docs/RELEASE.md` and `QUALITY.md`. STATE and PLAN now hold current truth only, and assumptions and risks moved to DECISIONS. New tests cover the error envelope, the byte ceilings, the public-text guard and skill drift.

## 1.2.3 - 2026-12-11

AI-first contract: --json accepted on every command, capabilities and plan on every forge, an opt-in stdio MCP bridge (python forge_mcp.py: plan, capabilities, doctor, run), and an agent-contract test in the suite.

## 1.2.2 - 2026-12-01
- Release workflow: `softprops/action-gh-release` v2 -> v3 (v3.0.5). The only breaking change in v3 is the Node 24 action runtime (GitHub-hosted runners have it); the `files` and `body_path` inputs used here are unchanged, and the v3.0.5 notes-rerun change only affects `generate_release_notes`, which this workflow does not use.
- Re-checked the SHVDN template's `Microsoft.NETFramework.ReferenceAssemblies` 1.0.3 pin against NuGet: still the newest version, listed, no deprecation or vulnerability. Pin unchanged.

## 1.2.1 - 2026-11-24
- New identity: an anvil in front of a setting sun over a neon grid (`docs/icon.svg`, rendered to `docs/icon.png`), a 16:9 cover and a 1280x640 social preview.
- README rewritten around real proof: screenshots of real command runs (doctor + find + clip read, a ScriptHookV build and package, the GTA VI kit) and two casino props pulled out of a local install and rendered; workflow diagram; honest limits.
- `tools/make_presentation.py` rebuilds every README image from live runs; `tools/render_glb.py` renders extracted assets headless in Blender.
- CONTRIBUTING.md, issue and pull-request templates; release notes now come from this changelog with the cover image.

## 1.2.0 - 2026-11-24
- `gtaforge anim clips --dict <d>`: clip names read from the installed game (ragekit pulls the .ycd, `ragekit info -v` lists it), cached per game version.
- `gtaforge anim build --batch <dicts.txt>`: game clip index for many dicts (Enhanced 1.0.1158.16: 3,485 dicts / 51,401 clips in under a minute) at `<home>/anim_index_game/`; `anim` lookups and `bindings` clip checks use it automatically.
- Anim index keys are matched case-insensitively.

## 1.1.1 - 2026-11-24
- Exe/dll versions are read from the PE version resource in Python (cached, any OS) instead of one PowerShell process per call; `find --batch` over 2,745 names went from minutes to 1.4 s. Output matches Windows' FileVersion on the installed game, ScriptHookV and SHVDN files.

## 1.1.0 - 2026-11-24
- `gtaforge find --batch <file>`: many exact lookups with one index load; per name: found, archive paths, kinds, and whether an Enhanced-generation `*_g9ec` pack also holds it. Exit 1 when any name is missing. Used by the GTA 6.5 V-base inventory.

## 1.0.0 - 2026-11-24
Rebuilt after an audit of 0.2.0 against the real Enhanced install and toolchain.

Fixed (0.2.0 defects)
- Every external tool call crashed: `run(args)` entry points shadowed the process helper (now `run_proc`).
- RPF7 magic was compared as `RPF7`; real archives store `7FPR`, so every game archive was rejected.
- ragekit was called with a CLI it does not have; now `ragekit rpf ls|cat --enhanced|--legacy`.
- `hash --tweakdb` imported a missing function (Cyberpunk leftover); now `hash --joaat`.
- C++ template called natives from a raw thread without `scriptRegister`, un-namespaced: it could not compile and would crash. Now a correct ScriptHookV entry point, built against the SDK.
- `compile` built in a temp copy and deleted the output, and had no compiler without a dev prompt.
- `package`/`deploy` shipped the source tree into the game; a second deploy backed up the mod as the "original".
- `asi_loader` required all three loader dlls at once; `shv_supported` was never a boolean, so the unsupported-patch warning never fired.
- Native DB was a 201-name subset with double-encoded params; routes pointed at missing docs.

Added
- Pure-Python RPF7 reader (list/find/extract incl. nested, resource RSC7 header rebuild) and OPEN writer (`rpf pack`, `build` packs `<name>.rpf/` folders); RPF9 header reader.
- `rpf keys`: game keys from your own exe + CodeWalker's magic.dat (read from the staged CodeWalker.Core.dll); NG retail archives through ragekit.
- Asset index (`index build`, `find`): every entry of every archive, nested (Enhanced 1.0.1158.16: 123 archives, 388,893 entries).
- Full native DB (6,701, alloc8or) with old names; `natives --header` writes a current natives.h with a variadic invoker (natives take up to 32 args; the SDK caller stops at 25).
- Static checks: native exists, namespace, argument count for C++ and SHVDN; entry-point rules; Menyoo ModelHash = joaat(HashName).
- MSVC discovery (vswhere + captured vcvars64), CMake + Ninja builds into `build/`; SHVDN v3 builds with the .NET SDK and reference assemblies.
- Payload rules in gtaforge.json (schema 2); deterministic zips; validation of path escapes, framework dlls, sources, secrets; deploy dry-run, original backups kept across redeploys, stale-file and empty-folder cleanup, payload escape guard.
- Menyoo Spooner template; `bindings` coverage checker (content keys -> game assets).
- GTA VI kit: `vi probe` (content-signature census, RPF9 headers + nested archives), `vi checklist` (12 first checks), `vi names` (joaat recovery), `vi extract` (6ixpack), `vi watch` (live GitHub status of the community tools).
- `doctor` sections: build toolchain, archive keys, asset index, GTA VI folders; personal tool dirs in `%LOCALAPPDATA%\GTAForge\config.json` instead of machine paths in the repo.
- Bad usage and environment errors are exit 2 with a fix; a fuzz test runs every command with bad input.
- Real tests (skip without the game/tools): retail archive headers, ragekit list/extract, index lookups, GTA V control probe, name recovery, real C++ and SHVDN template builds.

## 0.2.0 - 2026-11-24
- Tool discovery: `GTA_FORGE_TOOLS` / `%LOCALAPPDATA%\GTAForge\tools` scan;
  staged CodeWalker, ragekit, 6to5m and the ScriptHookV SDK are found automatically.
- `vi build-6to5m` no longer forces `--offline`.
- README + icon (`tools/make_icon.py`), CI badge, release workflow.
- Verified online: ScriptHookV still 1158.13, CodeWalker v1.0.0, Sollumz v2.9.1.
- Built ragekit (`rk.exe`) and 6to5m (`6ixpack.exe`); doctor finds CodeWalker,
  ragekit, 6to5m and the SHV SDK via the staged tools dir.

## 0.1.0 - 2026-11-24
- First release: GTA V mod toolkit (asi/SHVDN/Lua/XML, RPF7/RPF9 watch, anim
  index, casino/activity routing, package/deploy/logs/conflicts), JSON CLI,
  knowledge data with sources, templates, vendored GTA VI tool index.