"""Repository contracts no single module owns: public text, the agent docs, the release path."""
import os
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEXT = {".md", ".json", ".py", ".ps1", ".bat", ".cmd", ".yml", ".yaml", ".toml", ".txt", ".cs", ".cpp", ".lua", ".xml",
        ".csproj", ".svg", ""}
# A home folder or a drive-rooted private path, either slash. A placeholder (<name>, %USERPROFILE%, $env:...) is fine.
MACHINE_PATH = re.compile(r"[A-Za-z]:[\\/]+Users[\\/]+(?![<%$\{]|you\b|name\b|USER|Public\b)[A-Za-z0-9._-]+|\b[A-Z]:[\\/]+Backup\b",
                          re.I)
GUARDS = {"test_repo_hygiene.py"}  # spells the forbidden patterns itself
GENERIC_USERS = {"runner", "runneradmin", "root", "user", "admin", "administrator", "vssadministrator"}  # CI accounts
sys.path.insert(0, str(ROOT / "src"))


def tracked() -> list[Path]:
    try:
        out = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z"], capture_output=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return []
    if out.returncode != 0:
        return []
    return [ROOT / n for n in out.stdout.decode("utf-8").split("\0") if n]


class PublicText(unittest.TestCase):
    def test_no_tracked_text_names_a_machine_path_or_user(self):
        files = [p for p in tracked() if p.suffix.lower() in TEXT and p.is_file() and p.name not in GUARDS]
        if not files:
            self.skipTest("not a Git checkout")
        home = Path.home()
        for path in files:
            text = path.read_text(encoding="utf-8", errors="replace")
            hit = MACHINE_PATH.search(text)
            with self.subTest(file=str(path.relative_to(ROOT))):
                self.assertIsNone(hit, hit.group(0) if hit else "")
                if len(str(home)) > 8:
                    self.assertNotIn(str(home), text)
                    self.assertNotIn(home.as_posix(), text)
                if len(home.name) >= 4 and home.name.lower() not in GENERIC_USERS:
                    self.assertIsNone(re.search(rf"\b{re.escape(home.name)}\b", text, re.I), "Windows user name")

    def test_github_owner_links_name_only_senjuwoo(self):
        """Links to this project's own repos use the public handle; upstream projects keep their owners."""
        for path in (ROOT / "README.md", ROOT / "uabs-companion.json", ROOT / "CONTRIBUTING.md", ROOT / "AGENTS.md"):
            for owner in re.findall(r"github\.com/([A-Za-z0-9-]+)/Gta-Forge", path.read_text(encoding="utf-8")):
                self.assertEqual(owner, "SenjuWoo", path.name)


class AgentDocs(unittest.TestCase):
    def test_agents_md_is_the_one_home(self):
        agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        self.assertLess(len(agents.encode("utf-8")), 6 * 1024)
        self.assertEqual((ROOT / "CLAUDE.md").read_text(encoding="utf-8").strip(), "@AGENTS.md")
        skill = (ROOT / "skills" / "gta-forge" / "SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("Agent contract", skill)
        self.assertIn("gtaforge capabilities", skill)
        self.assertNotIn("``", agents + skill)  # the stamped block's broken double backticks

    def test_files_the_agent_docs_name_exist_and_ship(self):
        """The release zip is `git archive HEAD`: a file ships when it is tracked."""
        names = set(tracked())
        if not names:
            self.skipTest("not a Git checkout")
        for doc in ("AGENTS.md", "docs/RELEASE.md"):
            for ref in re.findall(r"`([\w./-]+\.(?:py|md|ps1|cmd|json|yml))`", (ROOT / doc).read_text(encoding="utf-8")):
                if "<" in ref or ref.startswith(("~", "%")):
                    continue
                cands = [ROOT / ref, ROOT / "src" / "gtaforge" / ref, ROOT / "tests" / ref]
                with self.subTest(doc=doc, ref=ref):
                    self.assertTrue(any(c in names for c in cands), f"{ref} named in {doc} is not tracked")

    def test_records_follow_the_fleet_shape(self):
        self.assertFalse((ROOT / "ROADMAP.md").exists())
        plan = (ROOT / "PLAN.md").read_text(encoding="utf-8")
        self.assertNotRegex(plan, r"\|\s*(complete|done)\s*\|", "finished rows leave PLAN at release")
        from gtaforge import __version__
        quality = (ROOT / "QUALITY.md").read_text(encoding="utf-8")
        self.assertIn(__version__, quality.split("\n## ", 1)[0], "QUALITY header names the current version")
        release = (ROOT / "docs" / "RELEASE.md").read_text(encoding="utf-8")
        steps = re.findall(r"^\d+\. .*$", release, re.M)
        self.assertIn("Install.ps1", steps[-2] + steps[-1], "a release ends with the install step on this PC")


class Installer(unittest.TestCase):
    """1.3.0 shipped `-c '... "_base_executable" ...'`: Windows PowerShell 5.1 strips the inner double
    quotes from native arguments, so the documented installer died with NameError."""

    def test_python_c_in_ps1_uses_outer_double_inner_single_quotes(self):
        scripts = [p for p in tracked() if p.suffix.lower() == ".ps1"] or list(ROOT.glob("*.ps1"))
        self.assertTrue(scripts)
        for path in scripts:
            text = path.read_text(encoding="utf-8")
            with self.subTest(script=path.name):
                self.assertIsNone(re.search(r"""\s-c\s+'[^'\n]*"[^'\n]*'""", text),
                                  "python -c with inner double quotes breaks under powershell.exe 5.1")

    def test_install_dry_run_under_windows_powershell(self):
        exe = shutil.which("powershell.exe") if os.name == "nt" else None
        if not exe:
            self.skipTest("Windows PowerShell 5.1 (powershell.exe) is not on this machine")
        if not shutil.which("python"):
            self.skipTest("no python on PATH for the installer to probe")
        env = {k: v for k, v in os.environ.items() if k.upper() != "PSMODULEPATH"}  # a pwsh 7 parent's modules break 5.1
        run = subprocess.run([exe, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ROOT / "Install.ps1"),
                              "-DryRun"], capture_output=True, text=True, timeout=120, env=env, cwd=str(ROOT))
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertNotIn("NameError", run.stdout + run.stderr)
        self.assertIn("Dry run: nothing will be changed.", run.stdout)
        base = re.search(r"^base python: (.+)$", run.stdout, re.M)
        self.assertIsNotNone(base, run.stdout)
        self.assertTrue(Path(base.group(1).strip()).is_file(), base.group(1))


if __name__ == "__main__":
    unittest.main()
