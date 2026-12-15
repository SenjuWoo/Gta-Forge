# Decisions

- **GTA V first, GTA VI kit now.** No playable VI PC build; the forge ships tools
  that run today on any folder (probe, checklist, names, extract, watch) and never
  claims VI mod support.
- **Python CLI, stdlib only, no MCP by default.** Works in a fresh shell; JSON + exit codes.
- **Facts as data with tiers.** Native DB is the full alloc8or set; asset names are
  confirmed in the installed game's index, never invented.
- **Pure-Python RPF7 for OPEN archives, ragekit for NG.** NG needs the game's keys and
  272 tables; ragekit already implements it and builds here. Keys are derived on the
  user's machine from their exe + CodeWalker's magic.dat and never committed or shipped.
- **Payload allowlist, not a denylist.** gtaforge.json says what ships (build outputs,
  data); package and deploy never walk the source tree.
- **Build in `<project>/build` with captured vcvars.** Outputs are the payload; a plain
  shell works without a developer prompt.
- **Generated natives.h with its own variadic invoker.** The SDK's natives.h is from
  2016 and its caller stops at 25 arguments; natives take up to 32.
- **Single-player only.** No GTA Online, no uploads, no game launch.
- **Vendored sources are git-ignored** (6to5m, ragekit, awesome index); referenced, not redistributed.
  The local clones stay as a takedown-preservation copy and as the build source for `vi build-6to5m`.
- **Doctor: problems vs warnings.** Findings about the forge or the game are `problems` (exit 1; the
  ScriptHookV-vs-Enhanced gap stays one). What the PC lacks or has let drift (configured paths that are
  gone, a stale installed skill copy) is a `warning` with a fix and never turns the forge red.
- **Installed skill drift by content hash,** never by the version stamp in its header.
- **Brief listings by default.** `capabilities` and `doctor` stay under 8 KB; `--full` returns everything.

## Assumptions

| Assumption | Check |
|---|---|
| alloc8or natives.json is the current V native DB | fetch + compare counts with the FiveM DB |
| GTA VI archives keep the `9FPR` magic seen in the console dump | 6to5m source container.rs; first real file |
| GTA VI names are joaat hashes like V/RDR2 | `vi names` on the first TOC with a known-name dictionary |

## Risks

- ragekit NOASSERTION licence: used locally, never redistributed.
- A GTA V patch can move NG tables: `rpf keys` re-runs from magic.dat.
