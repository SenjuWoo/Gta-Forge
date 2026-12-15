# PLAN - GTA Forge

Pending and active rows only. Finished rows leave at release (CHANGELOG and git keep them).

| ID | Task | Status | Verify |
|---|---|---|---|
| P02 | Restage the ScriptHookV SDK (download, owner TOOL GATE), CodeWalker and the SHVDN reference, then fix `tool_dirs` | pending | `gtaforge doctor`: `build.cpp_ready` true, no config warning; `tests/test_real.py` TestRealCompile runs |
| P03 | First load test of a deployed asi once ScriptHookV supports the installed Enhanced build | blocked (upstream) | `gtaforge logs` shows the script loaded |
