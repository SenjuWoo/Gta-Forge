# Release

The one release path for GTA Forge. Builder: `.github/workflows/release.yml` (runs on a `v*` tag).
Asset names: `gta-forge-vX.Y.Z.zip` (a `git archive` of the tagged tree, so every tracked file ships)
and `SHA256SUMS`.

1. Bump `__version__` in `src/gtaforge/__init__.py` and its mirrors together: `STATE.md`, `README.md`,
   `skills/gta-forge/SKILL.md`, and a `CHANGELOG.md` entry headed `## X.Y.Z - YYYY-MM-DD` (the
   release notes are cut from that heading to the next `## `). Patch for fixes, minor when behaviour
   or the CLI contract changes. Update the header of `QUALITY.md`.
2. Local gate: `python tests/run_tests.py` exits 0 (real-install tests run when the game is present;
   say which skipped), and `python forge_mcp.py --check` exits 0.
3. Push `main`. Wait for CI (ubuntu + windows x Python 3.10 / 3.13 / 3.14) and CodeQL to pass on that
   exact SHA: `gh run list -R SenjuWoo/Gta-Forge --commit <sha>`. Check open alerts (Dependabot,
   code scanning, secret scanning) are 0.
4. Tag the green SHA `vX.Y.Z` and push the tag. Never tag before CI is green, never move a published
   tag, never `--clobber` a published asset: a mistake gets a new patch version.
5. Download the release assets and run `sha256sum -c SHA256SUMS`; record the tag SHA, the runs and
   the digest in the `STATE.md` last-known-good block.
6. Install on this PC: `powershell -ExecutionPolicy Bypass -File Install.ps1 -SkipTests` under Windows
   PowerShell 5.1 (from a pwsh 7 parent, clear `PSModulePath` for the child). It refreshes the venv, the
   launcher and the skill copies, with a backup. Then `gtaforge --version` prints X.Y.Z and
   `gtaforge doctor` shows `summary.sections.skills` as `ok`.
