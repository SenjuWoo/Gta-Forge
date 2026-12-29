# Quality assessment

How good the current version really is, scored from evidence. "Done" means the
tasks are finished; this file says whether the result is good. Re-assess after
every release or any change that touches what is scored here.

Version: 1.4.1
Commit: 961942a98578
Date: 2026-12-29
Assessor: claude-opus-5-6; live CLI runs and the full gate on the installed Enhanced 1.0.1158.16; installer, archive and compile rows carried from 1.3.x
Verdict: usable-with-gaps
Bar: the manual GTA V modding workflow (OpenIV / CodeWalker for archives, ScriptHookV SDK + Visual Studio for asi, SHVDN for .NET) on the same Enhanced install

| Dimension | Score | Evidence |
|---|---|---|
| Deploy keeps original files (1.4.1) | 4 | cmd: a test deploys to two games, removes, edits a deployed file, deploys and removes again; both originals come back, where 1.4.0 lost one. Lookups refuse the index of another edition. Not checked: a deploy into the live game. |
| Works as asked (every requested feature, end to end) | 3 | cmd: python tests/run_tests.py on Enhanced 1.0.1158.16: retail RPF7/NG headers, ragekit list/extract, asset index (123 archives, 388,893 entries), clip names from the game, vi names recovering >= 99% of 2,000 real model hashes all pass; the C++/SHVDN build tests skip (SDK not staged) and no load/gameplay run exists (ScriptHookV does not support 1158.16) |
| Output quality (look, feel, sound, craft against the bar) | 3 | run: gtaforge doctor / capabilities / find / vi names: one JSON document each, findings carry a fix and next; archive work for NG archives depends on ragekit, and there is no viewer as in OpenIV/CodeWalker |
| Robustness (errors, edge cases, bad input, other mods/apps) | 4 | cmd: test_no_command_crashes_on_bad_input runs every command with nothing/garbage/missing paths and never sees exit 3; test_usage_error_is_one_json_envelope: exit 2, stderr empty, error/fix/next |
| Code and data health (structure, no dead or copied leftovers) | 4 | cmd: python tests/run_tests.py exit 0; stdlib only; the vi names rewrite was checked against the 1.2.3 algorithm on the real index (5,869,930 candidates, 1,900 recoveries, identical matches and sources) |
| Install, docs and packaging (a stranger can use it) | 3 | run: v1.3.0's documented installer exits 1 under Windows PowerShell 5.1 (NameError in the python probe, reproduced); 1.3.1 fixes it and the documented `powershell -ExecutionPolicy Bypass -File Install.ps1` ran to exit 0 under powershell.exe 5.1 on this tree, after which gtaforge doctor shows the skill copies as match; Installer tests guard the quoting and run -DryRun under 5.1; README, AGENTS, docs/RELEASE.md checked by test_repo_hygiene |
| Evidence (what was really run or seen, not assumed) | 3 | cmd: archive, index, natives and VI-kit claims come from real-install test runs; compile evidence dates from 1.0.0 and cannot be reproduced on this PC now; load and gameplay evidence do not exist |

Scores: 1 broken, 2 works in part, 3 works with clear gaps, 4 good with small
gaps, 5 matches the bar. A 4 or 5 needs evidence from running, seeing or
comparing the result, not from reading the code. The verdict can be no better
than the lowest score allows.

## Weakest points
- No asi has been loaded in the game: ScriptHookV does not support the installed Enhanced 1.0.1158.16.
- C++/SHVDN builds cannot be reproduced on this PC until the SDK, CodeWalker and SHVDN reference are restaged (doctor warns).

## Not checked
- Load and gameplay of any deployed mod (blocked upstream).
- Real template builds in this pass (TestRealCompile skipped: SDK missing).
- GTA VI files (none exist); the kit ran on synthetic RPF9 and on GTA V as a control.
- The published 1.4.0 archive and its install (the release stage runs them, docs/RELEASE.md steps 5-6).
- A pack built from `knowledge/data.md` in game.

## Next to raise the score
- Restage the ScriptHookV SDK and rerun TestRealCompile, then load-test an asi once ScriptHookV supports the build.
