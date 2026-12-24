#!/usr/bin/env python3
"""
collect-changes.py
Write the change list and diff that /check-spec hands to the read-only
``impl-reviewer`` agent, and verify them again right before it starts.

``impl-reviewer`` is read-only (no Bash), and ``/check-spec`` cannot write
files (``disallowed-tools: Write, Edit``). This script therefore does every
write and every git call for them, into ``<sdd root>/.cache/check-spec/``.

Usage::

    collect-changes.py [--ticket <n>] [--checklist <path>] [--verify]
                       [--max-bytes <n>]

Write mode (default)
    Reads the start commit and the changes that were already uncommitted at
    start from ``<task>/<ticket>/implementation_progress.md``, then writes
    ``changed-files.txt`` / ``started-dirty.txt`` / ``started-dirty.diff`` /
    ``changes.diff`` / ``meta.json``. The script's own five files are removed
    first and ``meta.json`` is written last, so a failed run never leaves a
    stale ``verified: true``. Other files in the directory (the output of
    ``find-spec-docs.py``) are left alone.

``--verify``
    Re-reads the current commit and the work tree fingerprint and rewrites
    ``verified`` in ``meta.json``. ``verified`` becomes true only when both
    ``head`` and ``worktree`` equal the values written in write mode and the
    write-mode ``reason`` is neither ``base-missing`` nor ``plan-missing``.

Index and paths
    git runs against a private copy of the index (``git diff`` would otherwise
    refresh and rewrite the real one) and from the repository top level, so every
    listed path is relative to the top level even when the project root is a
    subdirectory. Entries of the implementation log's start-time
    ``git status --porcelain`` list are read in that shape (quoted and
    octal-escaped paths, ``dir/`` for an untracked directory).

Ticket resolution
    ``--ticket`` selects ``<task>/<ticket>/``. Without it, the one
    ``implementation_progress.md`` under the task directory is used when there
    is exactly one. With no ticket and no implementation log at all, no
    implementation is under way (the normal state after ``/task-cleanup``): the
    reason is ``not-applicable`` ("nothing to check", not "could not be
    checked"). Anything else that leaves the start commit unknown (a ticket
    without a log, several logs, an unreadable record) is ``base-missing``.

Which documents are the plan
    ``plan_check.py`` (shared with ``/implement``) decides: the design draft and the
    tasks.md derived from it, or else the plan recorded in the implementation log
    with its approval and the tasks.md whose "Source Plan" text equals it. The
    documents it does not count are listed with the reason in ``plan_excluded``;
    when nothing counts the reason is ``plan-missing``.

Output and exit codes
    stdout is the content of ``meta.json``. Exit 0 whenever a write or a
    verification could be carried out (whatever ``verified`` is), 2 for a usage
    error (bad arguments, ``--verify`` without a previous write), 1 for an
    unexpected error.
"""

import contextlib
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Optional

# Shared modules live in plugins/sdd-workflow/scripts (three levels up + scripts).
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from hook_common import load_sdd_paths, resolve_project_root  # noqa: E402
from plan_check import check_plan, without_plan_bodies  # noqa: E402

CACHE_SUBDIR = "check-spec"
OWN_FILES = (
    "changed-files.txt",
    "started-dirty.txt",
    "started-dirty.diff",
    "changes.diff",
    "meta.json",
)
LOG_NAME = "implementation_progress.md"
DEFAULT_MAX_BYTES = 200 * 1024
PATH_CHUNK = 200

REASON_BASE_MISSING = "base-missing"
REASON_PLAN_MISSING = "plan-missing"
REASON_HEAD_CHANGED = "head-changed"
REASON_WORKTREE_CHANGED = "worktree-changed"
REASON_NOT_APPLICABLE = "not-applicable"
STICKY_REASONS = (REASON_BASE_MISSING, REASON_PLAN_MISSING, REASON_NOT_APPLICABLE)

# Labels in the implementation log record (ja / en). The commit is the first
# 40- or 64-hex value on the line that names the start commit.
COMMIT_LINE = re.compile(
    r"(開始時点のコミット|start(?:ing)?[ -]commit|base commit)", re.IGNORECASE
)
HEX_VALUE = re.compile(r"\b([0-9a-f]{64}|[0-9a-f]{40})\b")
DIRTY_LINE = re.compile(
    r"(開始時点で未コミットだった変更|uncommitted changes at start|dirty at start)",
    re.IGNORECASE,
)
NONE_WORDS = {"なし", "none", "n/a", "-"}


class UsageError(Exception):
    """Bad arguments or a call that cannot be carried out (exit 2)."""


def log(message: str) -> None:
    print(f"[collect-changes] {message}", file=sys.stderr)


# --- git helpers ----------------------------------------------------------


# Set by private_index(): every git call then reads and refreshes a private copy
# of the index. Even with GIT_OPTIONAL_LOCKS=0, ``git diff`` rewrites the real
# index's stat data, and the index must stay as the user left it.
_INDEX_FILE = None


@contextlib.contextmanager
def private_index(root: Path):
    global _INDEX_FILE
    real = Path(git(root, "rev-parse", "--git-path", "index").decode().strip())
    if not real.is_absolute():
        real = root / real
    tmpdir = tempfile.mkdtemp(prefix="collect-changes-")
    try:
        copy = Path(tmpdir) / "index"
        if real.is_file():
            shutil.copyfile(real, copy)
        _INDEX_FILE = str(copy)
        yield
    finally:
        _INDEX_FILE = None
        shutil.rmtree(tmpdir, ignore_errors=True)


def git(root: Path, *args: str, check: bool = True, literal: bool = False,
        input_bytes: bytes = None, ok_codes=(0,)) -> bytes:
    """Run a read-only git command in ``root`` and return stdout bytes.

    ``GIT_OPTIONAL_LOCKS=0`` keeps ``git status`` from refreshing the index, so
    the index is never rewritten.
    """
    env = dict(os.environ)
    env["GIT_OPTIONAL_LOCKS"] = "0"
    if _INDEX_FILE:
        env["GIT_INDEX_FILE"] = _INDEX_FILE
    if literal:
        env["GIT_LITERAL_PATHSPECS"] = "1"
    proc = subprocess.run(
        ["git", "-c", "core.quotepath=off", *args],
        cwd=str(root),
        env=env,
        input=input_bytes,
        capture_output=True,
    )
    if check and proc.returncode not in ok_codes:
        raise RuntimeError(
            f"git {' '.join(args)} failed: {proc.stderr.decode('utf-8', 'replace').strip()}"
        )
    return proc.stdout


def split_nul(data: bytes) -> list:
    return [p.decode("utf-8", "replace") for p in data.split(b"\0") if p]


def toplevel(root: Path) -> Path:
    """The repository's top level. ``git status`` / ``git diff`` print paths
    relative to it, so every git call runs from there (the project root may be a
    subdirectory)."""
    return Path(git(root, "rev-parse", "--show-toplevel").decode().strip())


def head_commit(root: Path) -> str:
    return git(root, "rev-parse", "HEAD").decode().strip()


def commit_exists(root: Path, commit: str) -> bool:
    proc = subprocess.run(
        ["git", "cat-file", "-e", f"{commit}^{{commit}}"],
        cwd=str(root), capture_output=True,
    )
    return proc.returncode == 0


def cache_prefix(top: Path, cache_dir: Path) -> str:
    """The cache directory's repository-relative prefix (``.sdd/.cache``), or ""."""
    try:
        return (cache_dir.parent).resolve().relative_to(top.resolve()).as_posix()
    except ValueError:
        return ""


def under(path: str, prefix: str) -> bool:
    return bool(prefix) and (path == prefix or path.startswith(prefix + "/"))


# --- implementation log ---------------------------------------------------


PORCELAIN_ENTRY = re.compile(r"^([ MADRCU?!]{2}) (.+)$")
LOOSE_ENTRY = re.compile(r"^([MADRCU?!]{1,2})\s+(.+)$")  # leading space lost in the log


def unquote_path(text: str) -> str:
    """Undo git's C-style quoting (``"a b"``, ``"\\346\\227..."``) of a path."""
    text = text.strip()
    if not (len(text) >= 2 and text[0] == '"' and text[-1] == '"'):
        return text
    body = text[1:-1]
    out = bytearray()
    i = 0
    simple = {"n": 10, "t": 9, "r": 13, "a": 7, "b": 8, "f": 12, "v": 11,
              '"': 34, "\\": 92}
    while i < len(body):
        ch = body[i]
        if ch == "\\" and i + 1 < len(body):
            nxt = body[i + 1]
            if nxt in "01234567":
                j = i + 1
                while j < len(body) and j < i + 4 and body[j] in "01234567":
                    j += 1
                out.append(int(body[i + 1:j], 8) & 0xFF)
                i = j
                continue
            if nxt in simple:
                out.append(simple[nxt])
                i += 2
                continue
        out.extend(ch.encode("utf-8"))
        i += 1
    return out.decode("utf-8", "replace")


def parse_dirty_entry(raw: str) -> list:
    """Paths named by one entry of the log's start-time ``git status --porcelain``
    list (``<status> <path>``; a rename names both sides). A trailing ``/`` marks
    an untracked directory, which git reports as one entry."""
    inner = raw.strip().strip("`")  # keep the status column's leading space
    if inner.strip().lower() in NONE_WORDS:
        return []
    m = PORCELAIN_ENTRY.match(inner) or LOOSE_ENTRY.match(inner.strip())
    path = (m.group(2) if m else inner).strip()
    parts = path.split(" -> ") if " -> " in path else [path]
    return [p for p in (unquote_path(x) for x in parts)
            if p and p.lower() not in NONE_WORDS]


def matches_dirty(path: str, dirty: list) -> bool:
    for d in dirty:
        if path == d or (d.endswith("/") and path.startswith(d)):
            return True
    return False


def parse_log(text: str):
    """Return (start commit or "", [paths that were uncommitted at start]).

    The plan copied into the log is skipped: it may contain the same labels."""
    lines = without_plan_bodies(text).splitlines()
    base = ""
    for line in lines:
        if COMMIT_LINE.search(line):
            m = HEX_VALUE.search(line)
            if m:
                base = m.group(1)
                break  # the first record wins; --continue never rewrites it

    dirty = []
    for i, line in enumerate(lines):
        if not DIRTY_LINE.search(line):
            continue
        for child in lines[i + 1:]:
            if not child.strip():
                continue
            if not re.match(r"^\s{2,}[-*]\s+", child):
                break
            dirty.extend(parse_dirty_entry(re.sub(r"^\s*[-*]\s+", "", child)))
        break
    return base, dirty


TICKET_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")


def resolve_log_and_plan(task_dir: Path, spec_dir: Optional[Path], ticket: str):
    """Return (log path or None, [plan documents], [(uncounted document, reason)],
    no_implementation). ``plan_check.py`` decides which documents count.

    ``no_implementation`` is true when no ticket was given and the task directory
    holds no implementation log at all."""
    if ticket and (not TICKET_NAME.match(ticket) or ".." in ticket):
        raise UsageError(f"invalid --ticket value: {ticket!r}")
    log_path = None
    ticket_dir = None
    no_implementation = False
    if ticket:
        ticket_dir = task_dir / ticket
        candidate = ticket_dir / LOG_NAME
        log_path = candidate if candidate.is_file() else None
    else:
        found = sorted(task_dir.glob(f"*/{LOG_NAME}")) if task_dir.is_dir() else []
        no_implementation = not found
        if len(found) == 1:
            log_path = found[0]
            ticket_dir = log_path.parent
    plans, excluded = [], []
    if ticket_dir is not None:
        result = check_plan(ticket_dir, spec_dir=spec_dir)
        plans, excluded = result["counted"], result["excluded"]
    return log_path, plans, excluded, no_implementation


def rel(root: Path, path: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return str(path)


# --- change collection ----------------------------------------------------


def untracked_files(root: Path, prefix: str) -> list:
    out = split_nul(git(root, "ls-files", "--others", "--exclude-standard", "-z"))
    return sorted(p for p in out if not under(p, prefix))


def changed_since(root: Path, base: str, prefix: str):
    """All paths that differ from ``base`` (committed, staged, unstaged,
    untracked). Returns (sorted paths, set of untracked paths)."""
    tracked = split_nul(git(root, "diff", "--name-only", "--no-renames", "-z", base))
    untracked = untracked_files(root, prefix)
    paths = {p for p in tracked if not under(p, prefix)} | set(untracked)
    return sorted(paths), set(untracked)


def diff_of(root: Path, base: str, paths: list, untracked: set) -> bytes:
    """Unified diff against ``base`` for ``paths``; untracked files are shown
    as additions without touching the index."""
    chunks = []
    tracked = [p for p in paths if p not in untracked]
    # Paths go on the command line, in chunks so a large change set cannot
    # exceed the argument limit. GIT_LITERAL_PATHSPECS keeps names literal.
    for i in range(0, len(tracked), PATH_CHUNK):
        chunks.append(git(
            root, "diff", "--no-renames", "--no-color", base, "--",
            *tracked[i:i + PATH_CHUNK], literal=True,
        ))
    for p in paths:
        if p in untracked:
            try:
                chunks.append(git(
                    root, "diff", "--no-index", "--no-renames", "--no-color",
                    "--", "/dev/null", p, ok_codes=(0, 1),
                ))
            except RuntimeError:  # unreadable file, nested repository, ...
                chunks.append(f"# diff could not be produced for {p}\n".encode("utf-8"))
    return b"".join(chunks)


def truncate(data: bytes, limit: int) -> bytes:
    if len(data) <= limit:
        return data
    cut = data[:limit]
    nl = cut.rfind(b"\n")
    if nl > 0:
        cut = cut[: nl + 1]
    marker = (
        f"\n[TRUNCATED: this diff exceeded {limit} bytes; the remaining content "
        f"was not written]\n"
    )
    return cut + marker.encode("utf-8")


def fingerprint(root: Path, prefix: str) -> str:
    """Hash of the work tree state: ``git status --porcelain``, ``git diff HEAD``
    and the ``git hash-object`` of every untracked file. ``git diff HEAD`` does
    not show untracked contents, so they are added. ``.gitignore``d files and the
    cache directory are left out, so this script's own output never changes it."""
    h = hashlib.sha256()
    status = git(root, "status", "--porcelain=v1", "-z", "--no-renames", "--untracked-files=all")
    entries = [e for e in status.split(b"\0") if e]
    kept = [e for e in entries if not under(e[3:].decode("utf-8", "replace"), prefix)]
    h.update(b"status\0" + b"\0".join(kept))
    diff_args = ["diff", "HEAD", "--no-renames", "--no-color", "--full-index", "--", "."]
    if prefix:
        diff_args.append(f":(exclude){prefix}")
    h.update(b"\0diff\0" + git(root, *diff_args))
    for p in untracked_files(root, prefix):
        try:
            oid = git(root, "hash-object", "--", p, literal=True).decode().strip()
        except RuntimeError:
            oid = "unreadable"
        h.update(b"\0untracked\0" + p.encode("utf-8") + b"\0" + oid.encode())
    return h.hexdigest()


# --- modes ----------------------------------------------------------------


def write_meta(cache_dir: Path, meta: dict) -> None:
    tmp = cache_dir / "meta.json.tmp"
    tmp.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, cache_dir / "meta.json")


def write_lines(path: Path, lines: list) -> None:
    path.write_text("".join(f"{line}\n" for line in lines), encoding="utf-8")


def collect(root: Path, cache_dir: Path, task_dir: Path, ticket: str,
            checklist: str, max_bytes: int, spec_dir: Optional[Path] = None) -> dict:
    cache_dir.mkdir(parents=True, exist_ok=True)
    for name in OWN_FILES + ("meta.json.tmp",):
        try:
            (cache_dir / name).unlink()
        except FileNotFoundError:
            pass

    top = toplevel(root)
    prefix = cache_prefix(top, cache_dir)
    log_path, plans, excluded, no_implementation = resolve_log_and_plan(task_dir, spec_dir, ticket)
    base, dirty = ("", [])
    if log_path is not None:
        base, dirty = parse_log(log_path.read_text(encoding="utf-8", errors="replace"))
    if base and not commit_exists(top, base):
        base = ""

    head = head_commit(top)
    worktree = fingerprint(top, prefix)
    reason = None
    if no_implementation:
        reason = REASON_NOT_APPLICABLE
    elif not base:
        reason = REASON_BASE_MISSING
    elif not plans:
        reason = REASON_PLAN_MISSING

    meta = {
        "base": base or None,
        "head": head,
        "worktree": worktree,
        "verified": reason is None,
        "reason": reason,
        "checklist": checklist or None,
        "plan": [rel(root, p) for p in plans],
        "plan_excluded": [{"path": rel(root, p), "reason": why} for p, why in excluded],
        "log": rel(root, log_path) if log_path else None,
    }

    if base:
        changed, untracked = changed_since(top, base, prefix)
        started = [p for p in changed if matches_dirty(p, dirty)]
        started_set = set(started)
        main = [p for p in changed if p not in started_set]
        write_lines(cache_dir / "changed-files.txt", main)
        write_lines(cache_dir / "started-dirty.txt", started)
        (cache_dir / "changes.diff").write_bytes(
            truncate(diff_of(top, base, main, untracked), max_bytes))
        (cache_dir / "started-dirty.diff").write_bytes(
            truncate(diff_of(top, base, started, untracked), max_bytes))

    write_meta(cache_dir, meta)  # last, so a failure above never leaves verified: true
    return meta


def verify(root: Path, cache_dir: Path) -> dict:
    meta_path = cache_dir / "meta.json"
    if not meta_path.is_file():
        raise UsageError("--verify needs a previous write (meta.json is missing)")
    try:
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise UsageError(f"meta.json is not valid JSON: {exc}")

    if meta.get("reason") in STICKY_REASONS:
        meta["verified"] = False
        write_meta(cache_dir, meta)
        return meta

    top = toplevel(root)
    prefix = cache_prefix(top, cache_dir)
    if head_commit(top) != meta.get("head"):
        meta["verified"], meta["reason"] = False, REASON_HEAD_CHANGED
    elif fingerprint(top, prefix) != meta.get("worktree"):
        meta["verified"], meta["reason"] = False, REASON_WORKTREE_CHANGED
    else:
        meta["verified"], meta["reason"] = True, None
    write_meta(cache_dir, meta)
    return meta


def parse_args(argv: list) -> dict:
    opts = {"ticket": "", "checklist": "", "verify": False, "max_bytes": DEFAULT_MAX_BYTES}
    i = 0

    def value(flag: str, arg: str) -> str:
        nonlocal i
        if arg.startswith(flag + "="):
            return arg.split("=", 1)[1]
        i += 1
        if i >= len(argv):
            raise UsageError(f"{flag} needs a value")
        return argv[i]

    while i < len(argv):
        arg = argv[i]
        if arg == "--verify":
            opts["verify"] = True
        elif arg == "--ticket" or arg.startswith("--ticket="):
            opts["ticket"] = value("--ticket", arg)
        elif arg == "--checklist" or arg.startswith("--checklist="):
            opts["checklist"] = value("--checklist", arg)
        elif arg == "--max-bytes" or arg.startswith("--max-bytes="):
            try:
                opts["max_bytes"] = int(value("--max-bytes", arg))
            except ValueError:
                raise UsageError("--max-bytes needs an integer")
        else:
            raise UsageError(f"unknown argument: {arg}")
        i += 1
    return opts


def main() -> int:
    try:
        opts = parse_args(sys.argv[1:])
        root = Path(resolve_project_root())
        paths = load_sdd_paths(str(root))
        sdd_dir = root / paths.root
        cache_dir = sdd_dir / ".cache" / CACHE_SUBDIR
        with private_index(root):
            if opts["verify"]:
                meta = verify(root, cache_dir)
            else:
                meta = collect(
                    root, cache_dir, sdd_dir / paths.task_dir,
                    opts["ticket"], opts["checklist"], opts["max_bytes"],
                    spec_dir=sdd_dir / paths.specification_dir,
                )
        print(json.dumps(meta, ensure_ascii=False))
        return 0
    except UsageError as exc:
        log(f"error: {exc}")
        return 2
    except Exception as exc:  # noqa: BLE001 - report any unexpected failure
        log(f"unexpected error: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
