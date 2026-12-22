# AGENTS.md - GTA Forge runbook

## Sources of truth

- Version: `src/gtaforge/__init__.py` (`__version__`). Mirrors checked by tests:
  `CHANGELOG.md`, `STATE.md`, `README.md`, `skills/gta-forge/SKILL.md`.
- Domain facts: `src/gtaforge/knowledge/*.json` (facts with tier + source,
  frameworks, tools, routes, errors, vi watch) and `natives.json.gz`
  (alloc8or gta5-nativedb-data). Change data, not prose.
- Installed game beats docs: `gtaforge game`, `gtaforge rpf`, `gtaforge find`
  read the install/index before anything is written against a remembered name.
- Personal paths live in `%LOCALAPPDATA%\GTAForge\config.json`, never in the repo.

## Where the logic lives

| Module | Job |
|---|---|
| `cli.py` | argparse (errors -> exit 2), JSON, exit codes |
| `game.py` | discovery, editions, frameworks, inventory, GTA VI folders |
| `doctor.py`, `knowledge.py` | health, routing, docs, facts |
| `rpf7.py`, `rpf9.py`, `rpf.py` | archive formats; python vs ragekit routing; keys |
| `index.py` | asset index of the installed game |
| `natives.py`, `anims.py`, `menyoo.py` | lookups (real data only), natives.h generator |
| `scripts.py`, `check.py` | static checks |
| `compilemod.py`, `build.py` | MSVC/CMake and dotnet builds, archive packing |
| `project.py`, `package.py`, `deploy.py` | manifest + payload, zip, deploy receipt |
| `bindings.py`, `vi.py` | binding coverage; GTA VI kit |
| `logs.py`, `conflicts.py`, `nexus.py` | test loop and release text |

## Loop

1. `python tests/run_tests.py` (offline + real tests that skip without the game).
2. A fix starts with a failing test. Format facts come from a primary source
   (ragekit / 6to5m source, the installed files), cited in the module docstring.
3. Real install: `gtaforge doctor`, `gtaforge new T --kind <each>` + `gtaforge check --compile`.
4. Update `CHANGELOG.md`, `STATE.md`, README, SKILL and `__version__` together (`test_gtaforge.py` checks the mirrors).
5. Bad input is exit 1/2 with a fix, never a traceback (the fuzz test enforces it).

## Boundaries

Read-only on the game except `deploy` (receipt + original backups, write by rename).
No uploads, no game launch, no GTA Online, no invented asset/native names, no keys in the repo.

## Agent contract

Entry: `gtaforge <command>` (or `gtaforge.cmd` from a checkout). Start with the trio:

- `gtaforge doctor` - brief health: `summary` first (section statuses, counts, `next` command),
  `problems` (forge or game findings, exit 1) and `warnings` (what this PC lacks or has let drift:
  configured paths that are gone, an installed skill copy whose content differs from source; never
  exit 1). `--full` keeps every tool and framework record.
- `gtaforge plan "<task>"` - route, docs and what to avoid, under 1.5 KB.
- `gtaforge capabilities` - every command with one line, under 8 KB; `capabilities <command>` for that
  command's options; `capabilities --full` for all of them.

Rules every command keeps:

- Output is one JSON document on stdout (indented at a terminal, compact when piped). `--json` is
  accepted anywhere and changes nothing. Nothing is written to stderr.
- Errors are one envelope: `{"ok": false, "error", "fix", "next", "exit"}`. `next` is the exact
  command to run next (for a usage error `gtaforge capabilities <command>`).
- Exit codes: 0 ok, 1 findings (check/validate/doctor/find), 2 usage or named failure, 3 forge bug
  (traceback included), 130 interrupted.
- `--help` (usage text) and `--version` (the bare version) print and exit 0; no command prompts. Only `deploy` writes to the game,
  `vi watch` reads the public GitHub API, `vi build-6to5m` runs cargo.
- MCP: `python forge_mcp.py` (stdio, opt-in, never auto-started): `plan`, `capabilities`, `doctor`, `run`.

Tested by `tests/test_agent_contract.py` (envelope, byte ceilings, help) and `tests/test_repo_hygiene.py`
(this file, public text, release path).

## Release

One path: `docs/RELEASE.md`. It ends on this PC with `Install.ps1 -SkipTests` and `gtaforge doctor`
showing the skill copies as `match`.

## Learning loop

- Before working, read `lesson-inbox/` and judge each lesson on its merits: reproduce a defect and fix it with a
  test, apply anything else that holds, then close it with `lesson.py done <file> --into "<file or commit>"`
  (or `--into "rejected: <reason>"`).
- What you learn about another owner's tool, forge or skill that the next agent should not have to rediscover
  goes to that owner with the bundle's `lesson.py drop <owner>`; a defect is only one case of that.
