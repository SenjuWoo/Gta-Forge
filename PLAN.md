# PLAN - GTA Forge

Pending and active rows only. Finished rows leave at release (CHANGELOG and git keep them).

| ID | Task | Status | Verify |
|---|---|---|---|
| P01 | Release 1.3.1 by `docs/RELEASE.md`, ending with the documented installer under `powershell.exe` 5.1 | pending | installer exit 0; `gtaforge --version` prints 1.3.1; `gtaforge doctor` shows `summary.sections.skills` = `ok` |
| P02 | Restage the ScriptHookV SDK (download, owner TOOL GATE), CodeWalker and the SHVDN reference, then fix `tool_dirs` | pending | `gtaforge doctor`: `build.cpp_ready` true, no config warning; `tests/test_real.py` TestRealCompile runs |
| P03 | First load test of a deployed asi once ScriptHookV supports the installed Enhanced build | blocked (upstream) | `gtaforge logs` shows the script loaded |
