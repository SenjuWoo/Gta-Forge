"""Install / remove a project's payload in the game for testing, with a receipt and backups.

- Writes only the resolved payload (build outputs, data), each file by copy to a temp name + rename.
- The first time a game file is replaced its original is backed up; later deploys keep that original,
  so `--remove` always restores the game as it was before the forge touched it.
- Every game folder has its own receipt and its own backups; a backup is never overwritten.
- Every destination must stay inside the game folder.
"""
from __future__ import annotations

import hashlib
import os
import shutil
from pathlib import Path

from .package import resolve_payload
from .project import load_manifest
from .util import ForgeError, home_dir, load_json, replace_retry, save_json, sha256


def _game_key(game) -> str:
    folder = Path(game).resolve()
    return f"{folder.name}-{hashlib.sha256(os.path.normcase(str(folder)).encode('utf-8')).hexdigest()[:8]}"


def _receipt_path(name: str, game: Path) -> Path:
    """This game's receipt. Up to 1.4.0 all games shared one file: it moves to the game it names."""
    path = home_dir() / "deploy" / _game_key(game) / f"{name}.json"
    shared = home_dir() / "deploy" / f"{name}.json"
    if not path.exists() and shared.is_file() and _game_key(load_json(shared).get("game") or shared) == _game_key(game):
        path.parent.mkdir(parents=True, exist_ok=True)
        replace_retry(shared, path)
    return path


def _free(path: Path) -> Path:
    """`path`, or the next free name beside it: an older original must never be written over."""
    n, out = 1, path
    while out.exists():
        out = path.with_name(f"{path.name}.{n}")
        n += 1
    return out


def _inside(root: Path, p: Path) -> bool:
    try:
        p.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def _prune_empty_dirs(game: Path, dirs: list[Path]) -> None:
    """Remove folders the deploy created and left empty, walking up to (never including) the game root."""
    root = game.resolve()
    todo = set()
    for d in dirs:
        d = d.resolve()
        while d != root and _inside(root, d):
            todo.add(d)
            d = d.parent
    for d in sorted(todo, key=lambda p: len(p.parts), reverse=True):
        if d.is_dir() and not any(d.iterdir()):
            d.rmdir()


def remove(m: dict, game: Path) -> dict:
    rp = _receipt_path(m["name"], game)
    if not rp.is_file():
        raise ForgeError("no deploy receipt; nothing was deployed by the forge", "gtaforge deploy first")
    rec = load_json(rp)
    restored, deleted, missing, changed, kept = [], [], [], [], []
    for item in rec["files"]:
        dst = Path(item["dest"])
        if not _inside(game, dst):
            raise ForgeError(f"receipt points outside the game: {dst}", f"inspect {rp}")
        if not dst.is_file():
            missing.append(str(dst))
        elif item.get("sha256") and sha256(dst) != item["sha256"]:
            changed.append(str(dst))  # someone replaced it after us: leave it alone
            kept.append(item)
            continue
        backup = Path(item["backup"]) if item.get("backup") else None
        if backup and backup.is_file():
            shutil.copy2(backup, dst)
            restored.append(str(dst))
        elif dst.is_file():
            dst.unlink()
            deleted.append(str(dst))
    _prune_empty_dirs(game, [Path(i["dest"]).parent for i in rec["files"]])
    if kept:
        # The receipt still knows where their originals are.
        save_json(rp, {**rec, "files": kept})
    else:
        rp.unlink()
    return {"removed": len(deleted), "restored": len(restored), "already_gone": missing, "changed_since_deploy": changed,
            "originals_kept": [i["backup"] for i in kept if i.get("backup")], "receipt": str(rp)}


def run(project: Path, game: Path, remove_: bool = False, dry_run: bool = False) -> dict:
    m = load_manifest(project)
    if remove_:
        return remove(m, game)
    if "lua" in m.get("kinds", []) and len(m["kinds"]) == 1:
        raise ForgeError("a FiveM Lua resource is not deployed into single-player GTA V", "copy the resource into your FiveM server")
    files = resolve_payload(project, m)
    if not files:
        raise ForgeError("payload is empty", "build first (gtaforge compile) or add payload rules to gtaforge.json")
    rp = _receipt_path(m["name"], game)
    old = load_json(rp) if rp.is_file() else {"files": []}
    originals = {i["dest"]: i.get("backup") for i in old.get("files", [])}
    backup_dir = home_dir() / "deploy" / _game_key(game) / "backups" / m["name"]
    plan = []
    for src, rel in files:
        dst = game / rel
        if not _inside(game, dst):
            raise ForgeError(f"payload escapes the game folder: {rel}", "fix the payload rule's 'to'")
        plan.append((src, dst, rel))
    if dry_run:
        return {"dry_run": True, "target": str(game), "files": [{"from": str(s), "to": str(d)} for s, d, _r in plan]}
    rec = {"name": m["name"], "version": m["version"], "game": str(game), "files": []}
    for src, dst, rel in plan:
        dst.parent.mkdir(parents=True, exist_ok=True)
        backup = originals.get(str(dst))
        if str(dst) not in originals and dst.is_file():
            b = _free(backup_dir / rel)
            b.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(dst, b)
            backup = str(b)
        tmp = dst.with_name(dst.name + ".gtaforge_tmp")
        shutil.copy2(src, tmp)
        replace_retry(tmp, dst)
        rec["files"].append({"src": str(src), "dest": str(dst), "backup": backup, "sha256": sha256(dst)})
    # files deployed last time but no longer in the payload: take them out (restore originals)
    stale, taken, changed = [i for i in old.get("files", []) if i["dest"] not in {r["dest"] for r in rec["files"]}], 0, []
    for i in stale:
        d = Path(i["dest"])
        if not _inside(game, d) or (d.is_file() and i.get("sha256") and sha256(d) != i["sha256"]):
            changed.append(str(d))      # not the file we put there: leave it, and remember its original
            rec["files"].append(i)
            continue
        taken += 1
        if i.get("backup") and Path(i["backup"]).is_file():
            shutil.copy2(i["backup"], d)
        elif d.is_file():
            d.unlink()
    save_json(rp, rec)
    return {"deployed": len(plan), "target": str(game), "receipt": str(rp), "stale_removed": taken,
            "changed_since_deploy": changed, "files": [str(d) for _s, d, _r in plan],
            "note": "story mode only; launch with -nobattleye (Enhanced: args.txt or PlayGTAV.exe -nobattleye)"}
