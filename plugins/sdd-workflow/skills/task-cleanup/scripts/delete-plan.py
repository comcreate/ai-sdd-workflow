#!/usr/bin/env python3
"""
delete-plan.py
Read-only planner for /task-cleanup steps 2 and 9 (before the deletion).
Resolves the target under ``task/``, validates the path, lists each file with
its last commit date and whether git tracks it, and prints the delete commands
to show the user. It NEVER deletes, moves or writes anything.

Used by /task-cleanup. Facts only: whether the integration landed (step 8) and
whether to delete are decisions the skill and the user keep.
"""

import json
import os
import shlex
import subprocess
import sys
from pathlib import Path

# Shared modules live in plugins/sdd-workflow/scripts (three levels up + scripts).
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from hook_common import (  # noqa: E402
    load_sdd_paths,
    read_sdd_config_json,
    resolve_project_root,
)


class GitError(Exception):
    pass


def log(message: str) -> None:
    print(f"[delete-plan] {message}", file=sys.stderr)


def parse_ticket(argv):
    """Return (ticket or None, error or None). Accepts positional, ``--ticket X``, ``--ticket=X``.

    ``--ci`` is accepted and ignored (the skill passes its own arguments through).
    """
    ticket = None
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg == "--ci":
            pass
        elif arg == "--ticket":
            i += 1
            if i >= len(argv):
                return None, "--ticket needs a value"
            ticket = argv[i]
        elif arg.startswith("--ticket="):
            ticket = arg[len("--ticket="):]
        elif arg.startswith("--"):
            return None, f"unknown option: {arg}"
        elif ticket is None:
            ticket = arg
        else:
            return None, f"unexpected argument: {arg}"
        i += 1
    if ticket is not None and ticket == "":
        return None, "ticket-number is empty"
    return ticket, None


def validate_target(name: str, task_root: Path):
    """Return (resolved Path or None, reason or None).

    The target must be a relative path below ``task/`` with no ``..`` part, and
    after resolving symlinks it must lie strictly under the resolved task root.
    """
    if not name or not name.strip():
        return None, "empty target"
    if os.path.isabs(name) or name.startswith(("/", "\\")):
        return None, "absolute path"
    parts = Path(name).parts
    if ".." in parts or ".." in name.replace("\\", "/").split("/"):
        return None, "contains '..'"
    if not [p for p in parts if p not in (".", "")]:
        return None, "resolves to the task root"
    resolved = (task_root / name).resolve()
    root_resolved = task_root.resolve()
    if resolved == root_resolved:
        return None, "resolves to the task root"
    try:
        resolved.relative_to(root_resolved)
    except ValueError:
        return None, "resolves outside the task root"
    return resolved, None


def git(project_root: Path, *args):
    try:
        proc = subprocess.run(
            ["git", *args], cwd=str(project_root), capture_output=True, text=False
        )
    except FileNotFoundError:
        return None
    if proc.returncode != 0:
        return None
    return proc.stdout


def inside_git_repo(project_root: Path) -> bool:
    """True when a ``.git`` entry exists at or above the project root.

    Checked on disk, not through git, so a git that fails to run (missing
    binary, dubious ownership, broken index) is still known to be a repo.
    """
    root = project_root.resolve()
    return any((d / ".git").exists() for d in [root, *root.parents])


def tracked_set(project_root: Path, target: Path):
    """Return (set of absolute tracked paths, git_available).

    ``git_available`` is False only when the project is not a git repository
    at all. Inside a repository, a git failure raises GitError: it must never
    be reported as "untracked", because that would propose ``rm`` for files git
    tracks.
    """
    out = git(project_root, "ls-files", "-z", "--", str(target))
    if out is None:
        if inside_git_repo(project_root):
            raise GitError("git ls-files failed inside a git repository")
        return set(), False
    root = project_root.resolve()
    return {
        str(root / p.decode("utf-8", "surrogateescape"))
        for p in out.split(b"\0") if p
    }, True


def last_commit_date(project_root: Path, path: Path):
    out = git(project_root, "log", "-1", "--format=%cs", "--", str(path))
    if not out:
        return None
    return out.decode("utf-8", "replace").strip() or None


def list_files(target: Path):
    files = []
    for dirpath, dirnames, filenames in os.walk(target, followlinks=False):
        dirnames.sort()
        for fn in sorted(filenames):
            files.append(Path(dirpath) / fn)
        # A symlink to a directory is listed as a file: rm removes the link only.
        for dn in list(dirnames):
            if os.path.islink(os.path.join(dirpath, dn)):
                files.append(Path(dirpath) / dn)
                dirnames.remove(dn)
    return files


def plan_target(name: str, project_root: Path, task_root: Path) -> dict:
    entry = {"name": name, "valid": False, "reason": None, "path": None}
    resolved, reason = validate_target(name, task_root)
    if resolved is None:
        entry["reason"] = reason
        entry["classification"] = "invalid"
        return entry
    entry["path"] = str(resolved)
    if not resolved.is_dir():
        entry["reason"] = "not a directory" if resolved.exists() else "does not exist"
        entry["classification"] = "missing"
        # The whole directory may be gone from disk while the index still tracks it.
        # A tracked regular file at the path exists on disk, so it is not "missing".
        if resolved.exists():
            return entry
        try:
            gone, _ = tracked_set(project_root, resolved)
        except GitError as e:
            # Tracking is unknown, not "nothing tracked": same policy as an existing directory.
            entry["reason"] = str(e)
            entry["classification"] = "git_error"
            return entry
        entry["tracked_missing"] = sorted(gone)
        return entry

    try:
        tracked, git_ok = tracked_set(project_root, resolved)
    except GitError as e:
        entry["reason"] = str(e)
        entry["classification"] = "git_error"
        return entry
    entry["valid"] = True
    entry["git_available"] = git_ok
    files = []
    for f in list_files(resolved):
        # Compare on the unresolved-leaf path so a tracked symlink matches itself.
        key = str(resolved / f.relative_to(resolved))
        is_tracked = key in tracked
        files.append({
            "path": str(f),
            "tracked": is_tracked,
            "on_disk": True,
            "last_commit": last_commit_date(project_root, f) if is_tracked else None,
        })
    on_disk = {f["path"] for f in files}
    # Tracked files absent from disk (``rm``-ed but not yet ``git rm``-ed) still sit in the index.
    tracked_missing = sorted(p for p in tracked if p not in on_disk)
    for p in tracked_missing:
        files.append({
            "path": p,
            "tracked": True,
            "on_disk": False,
            "last_commit": last_commit_date(project_root, Path(p)),
        })
    entry["tracked_missing"] = tracked_missing
    entry["files"] = files
    n_tracked = sum(1 for f in files if f["tracked"])
    if not files:
        entry["classification"] = "empty"
    elif n_tracked == len(files):
        entry["classification"] = "tracked"
    elif n_tracked == 0:
        entry["classification"] = "untracked"
    else:
        entry["classification"] = "mixed"
    entry["tracked_count"] = n_tracked
    entry["untracked_count"] = len(files) - n_tracked

    q = shlex.quote
    tracked_files = [f["path"] for f in files if f["tracked"]]
    if entry["classification"] == "tracked":
        commands = [f"git rm -r -- {q(str(resolved))}"]
    elif entry["classification"] == "mixed":
        commands = [
            "git rm -- " + " ".join(q(p) for p in tracked_files),
            f"rm -r -- {q(str(resolved))}",
        ]
    else:  # untracked or empty
        commands = [f"rm -r -- {q(str(resolved))}"]
    entry["commands"] = commands
    return entry


def main(argv=None) -> None:
    ticket, err = parse_ticket(sys.argv[1:] if argv is None else argv)
    if err:
        log(f"ERROR: {err}")
        sys.exit(2)
    try:
        project_root = Path(resolve_project_root())
        raw = read_sdd_config_json(str(project_root))
        paths = load_sdd_paths(str(project_root), raw)
        task_root = project_root / paths.root / paths.task_dir

        if ticket is not None:
            names = [ticket]
        elif task_root.is_dir():
            names = sorted(p.name for p in task_root.iterdir() if p.is_dir())
        else:
            names = []

        root_entries = []
        if ticket is None and task_root.is_dir():
            root_entries = sorted(p.name for p in task_root.iterdir() if not p.is_dir())

        result = {
            "task_root": str(task_root),
            "mode": "single" if ticket is not None else "all",
            "targets": [plan_target(n, project_root, task_root) for n in names],
            # Files directly under task/ are never deletion targets of this skill.
            "ignored_root_files": root_entries,
        }
        json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
    except Exception as e:  # noqa: BLE001 - reported to the skill as a log line
        log(f"ERROR: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
