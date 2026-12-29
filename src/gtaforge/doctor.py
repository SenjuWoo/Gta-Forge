"""Health check. Sections: cli, payload, game, build toolchain, archive tools + keys, asset index, GTA VI,
configured paths, installed skill copies.

`problems` are findings about the forge or the game (exit 1). `warnings` are what this PC lacks or has let
drift (a configured folder that is gone, a stale skill copy): named with a fix, never a red forge.
Brief by default (tools and frameworks as id -> path/installed, plus a summary with the next command);
--full keeps every record.

Exit: 0 healthy, 1 findings, 2 the --game passed is not a game folder.
"""
from __future__ import annotations

import hashlib
import json
import os
import platform
import sys
from pathlib import Path

from . import __version__
from .game import edition, find_game, find_vi, frameworks, game_version, inventory
from .project import templates
from .util import KNOWLEDGE_DIR, TEMPLATES_DIR, ForgeError, configured_paths, find_tool, home_dir, msvc_install, tools

REQUIRED_KNOWLEDGE = ("facts.json", "frameworks.json", "routes.json", "errors.json", "tools.json", "vi.json")
CORE = ("scripthookv", "asi_loader")
REPO_ROOT = Path(__file__).resolve().parents[2]
SKILL_SRC = REPO_ROOT / "skills" / "gta-forge"


def _tree_hash(folder: Path) -> str:
    """sha256 over every file's relative path and bytes: an installed copy matches only when its content does."""
    h = hashlib.sha256()
    for f in sorted(p for p in folder.rglob("*") if p.is_file()):
        h.update(f.relative_to(folder).as_posix().encode("utf-8") + b"\0")
        h.update(f.read_bytes() + b"\0")
    return h.hexdigest()


def skill_roots() -> list[Path]:
    """Agent skill folders the installer writes to (GTA_FORGE_SKILL_ROOTS overrides, os.pathsep-separated)."""
    env = os.environ.get("GTA_FORGE_SKILL_ROOTS")
    if env is not None:
        return [Path(x) for x in env.split(os.pathsep) if x]
    return [Path.home() / ".claude" / "skills", Path.home() / ".agents" / "skills"]


def _skills() -> dict:
    """Installed skill copies vs the source, by content hash (a version stamp can match while the text drifts)."""
    if not SKILL_SRC.is_dir():
        return {"status": "n/a", "source": None, "note": "no skills/ folder beside this install (installed from a wheel)"}
    want = _tree_hash(SKILL_SRC)
    copies = []
    for root in skill_roots():
        if not root.is_dir():
            continue  # that agent is not on this PC; the installer skips it too
        dst = root / "gta-forge"
        state = "missing" if not dst.is_dir() else ("match" if _tree_hash(dst) == want else "drift")
        copies.append({"path": str(dst), "state": state})
    bad = [c for c in copies if c["state"] != "match"]
    return {"status": "ok" if not bad else "drift", "source": str(SKILL_SRC), "sha256": want[:16], "copies": copies}


def _payload() -> tuple[dict, list]:
    bad = []
    for name in REQUIRED_KNOWLEDGE:
        try:
            json.loads((KNOWLEDGE_DIR / name).read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            bad.append(f"{name}: {e}")
    try:
        from .natives import _db
        n_natives = len(_db())
    except (ForgeError, OSError, ValueError) as e:
        n_natives = 0
        bad.append(f"natives.json.gz: {e}")
    routes = json.loads((KNOWLEDGE_DIR / "routes.json").read_text(encoding="utf-8")) if not bad else {"routes": []}
    for r in routes.get("routes", []):
        for d in r.get("docs", []):
            if not (KNOWLEDGE_DIR / d).is_file():
                bad.append(f"route {r['id']} names missing doc {d}")
    tpls = templates() if TEMPLATES_DIR.is_dir() else {}
    if not tpls:
        bad.append("templates/ missing or empty")
    return {"status": "ok" if not bad else "fail", "templates": sorted(tpls), "natives": n_natives,
            "knowledge_docs": len(list(KNOWLEDGE_DIR.glob("*.md"))), "problems": bad}, bad


def run(game_arg: str | None = None, require_game: bool = False, full: bool = False) -> tuple[dict, int]:
    report: dict = {"forge": {"version": __version__, "python": platform.python_version(), "platform": sys.platform,
                              "home": str(home_dir())}}
    problems: list[dict] = []
    warnings: list[dict] = []
    py_ok = sys.version_info >= (3, 10)
    report["cli"] = {"status": "ok" if py_ok else "fail", "python_3_10_plus": py_ok}
    if not py_ok:
        problems.append({"section": "cli", "problem": "Python 3.10+ required", "fix": "install Python 3.10 or newer"})
    report["payload"], bad = _payload()
    if bad:
        problems.append({"section": "payload", "problem": "; ".join(bad), "fix": "git checkout / reinstall the forge"})

    try:
        root, how, checked = find_game(game_arg)
    except ForgeError as e:
        root, how, checked = None, "", [str(e)]
    if root is None:
        report["game"] = {"status": "missing", "checked": checked,
                          "fix": "pass --game <folder with GTA5_Enhanced.exe or GTA5.exe> or set GTA5_ROOT"}
        if require_game or game_arg:
            problems.append({"section": "game", "problem": "game not found", "fix": report["game"]["fix"]})
    else:
        fws = frameworks(root)
        missing_core = [f["id"] for f in fws if f["id"] in CORE and not f["installed"]]
        gv = game_version(root)
        inv = inventory(root)
        warn = []
        if gv.get("file_version") and gv.get("shv_supported") is False:
            warn.append({"problem": f"ScriptHookV does not support {gv['file_version']} (supports {', '.join(gv['shv_supports'])}; "
                                    f"checked {gv.get('shv_checked')})",
                         "fix": "asi mods cannot load on this build: wait for a ScriptHookV update or use a supported copy (knowledge rig)",
                         "command": "gtaforge knowledge rig"})
        if gv.get("note"):
            warn.append({"problem": gv["note"], "fix": "add the version to knowledge/facts.json game.versions"})
        has_mods = bool(inv["asi"] or inv["shv"])
        if has_mods and gv.get("edition") == "enhanced" and "-nobattleye" not in (inv.get("args_txt") or ""):
            warn.append({"problem": "mods installed but args.txt lacks -nobattleye (BattlEye blocks asi in Enhanced)",
                         "fix": "add -nobattleye to args.txt, story mode only"})
        status = "ok" if not missing_core and not warn else "warn"
        report["game"] = {"status": status, "root": str(root), "found_by": how, "version": gv, "frameworks": fws,
                          "missing_core": missing_core, "warnings": warn, "inventory": inv}
        if missing_core:
            problems.append({"section": "game", "problem": "missing core: " + ", ".join(missing_core),
                             "fix": "install ScriptHookV + its dinput8.dll (gtaforge knowledge frameworks); story mode only",
                             "command": "gtaforge knowledge frameworks"})
        for w in warn:
            problems.append({"section": "game", **w})

    msvc = msvc_install()
    sdk = find_tool("shv_sdk")
    cmake = find_tool("cmake")
    report["build"] = {"msvc": msvc, "cmake": cmake, "ninja": find_tool("ninja"), "dotnet": find_tool("dotnet"),
                       "shv_sdk": sdk, "shvdn_ref": find_tool("shvdn_ref"),
                       "cpp_ready": bool(msvc and msvc.get("vcvars64") and sdk and cmake),
                       "note": "C++ asi needs MSVC + CMake + the SDK; SHVDN needs dotnet + ScriptHookVDotNet3.dll"}
    if msvc and cmake and not sdk:
        report["build"]["fix"] = ("ScriptHookV SDK not found: get it from https://dev-c.com/gtav/scripthookv/, extract the "
                                  "ScriptHookV_SDK folder under a tool_dir (or set SHV_SDK to it)")
    from .rpf import keys_state
    ks = keys_state()
    report["archives"] = {"ragekit": find_tool("ragekit"), "codewalker": find_tool("codewalker"), "6ixpack": find_tool("6to5m"),
                          "keys": ks, "fix": None if ks["ng"] or not root else "gtaforge rpf keys"}
    try:
        from .index import current_index, index_file
        idx = current_index(root)
        meta = idx.with_suffix("").with_suffix(".json")
        report["index"] = {"file": str(idx), **({k: v for k, v in json.loads(meta.read_text(encoding="utf-8")).items()
                                                  if k in ("entries", "archives", "built")} if meta.is_file() else {})}
        if root is not None and idx != index_file(root):
            report["index"]["stale"] = f"{idx.name.removesuffix('.tsv.gz')}, game is {index_file(root).name.removesuffix('.tsv.gz')}"
            warnings.append({"section": "index", "problem": "the asset index is of another build: " + report["index"]["stale"],
                             "fix": "gtaforge index build", "command": "gtaforge index build"})
    except ForgeError as e:
        report["index"] = {"file": None, "problem": str(e), "fix": e.fix}
    report["vi"] = {"folders": find_vi(), "6ixpack": find_tool("6to5m"),
                    "note": "no PC-runnable GTA VI is known; vi probe works on any folder or dump"}

    cfg = configured_paths()
    gone = [c for c in cfg if not c["exists"]]
    report["config"] = {"status": "ok" if not gone else "warn", "file": str(home_dir() / "config.json"), "paths": cfg}
    if gone:
        warnings.append({"section": "config", "problem": "configured paths missing: " + "; ".join(c["path"] for c in gone),
                         "fix": f"edit tool_dirs/tools in {home_dir() / 'config.json'} or GTA_FORGE_TOOLS; tools that "
                                "lived there (SDK, CodeWalker, SHVDN reference) are not found until they are restaged"})
    report["skills"] = _skills()
    if report["skills"]["status"] == "drift":
        bad = [c for c in report["skills"]["copies"] if c["state"] != "match"]
        warnings.append({"section": "skills", "problem": "installed skill copy differs from source: " +
                         "; ".join(f"{c['path']} ({c['state']})" for c in bad),
                         "fix": "re-run the installer; it backs up and replaces the copies",
                         "command": f'powershell -ExecutionPolicy Bypass -File "{REPO_ROOT / "Install.ps1"}" -SkipTests'})

    all_tools = tools()
    report["tools"] = all_tools if full else {t["id"]: bool(t["path"]) for t in all_tools}
    if not full:  # brief: the static registry records (role, source, licence) are the same on every run
        if isinstance(report["game"].get("frameworks"), list):
            report["game"]["frameworks"] = {f["id"]: f["installed"] for f in report["game"]["frameworks"]}
        report["archives"]["keys"] = {k: ks[k] for k in ("folder", "aes", "ng") if k in ks}
    report["problems"] = problems
    report["warnings"] = warnings
    report["ok"] = not problems
    if problems:
        report["fix"] = problems[0]["fix"]
    first_cmd = next((p["command"] for p in problems + warnings if p.get("command")), None)
    report["summary"] = {
        "sections": {"cli": report["cli"]["status"], "payload": report["payload"]["status"], "game": report["game"]["status"],
                     "build": "ok" if report["build"]["cpp_ready"] else "warn", "archives": "ok" if ks["ng"] else "warn",
                     "index": "stale" if report["index"].get("stale") else "ok" if report["index"].get("file") else "missing", "config": report["config"]["status"],
                     "skills": report["skills"]["status"]},
        "problems": len(problems), "warnings": len(warnings),
        "next": first_cmd or ('gtaforge plan "<task>"' if not problems and not warnings else "gtaforge doctor --full")}
    report = {"summary": report.pop("summary"), **report}  # first key: an agent reads the verdict before the sections
    return report, (0 if not problems else (2 if game_arg and root is None else 1))
