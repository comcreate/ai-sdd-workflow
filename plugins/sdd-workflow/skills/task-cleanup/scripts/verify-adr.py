#!/usr/bin/env python3
"""
verify-adr.py
Checker for /task-cleanup step 5 (snapshot, before the append) and step 8 (verify, after
the append). It never modifies or deletes the ADR; the only file it can write is the
snapshot JSON named by ``--out``, which must be under ``<sdd root>/.cache/task-cleanup/``.

  snapshot <adr> [--out <json>]       -> JSON on stdout (also written to --out): existence, one
                                         sha256 per existing ``##`` entry, and the front matter
  verify <adr> --snapshot <json> --expect-heading "<date> <title>" [...] [--ticket X]
                                      -> ``{"ok": bool, "failures": [...]}``; exit 0 when ok, 1 otherwise

Facts only. ``ok: true`` means the mechanical checks passed; whether the Rationale is good or the
Rejected alternatives are real stays a judgement of the skill and the user.
"""

import hashlib
import json
import os
import re
import sys
from pathlib import Path

# Shared modules live in plugins/sdd-workflow/scripts (three levels up + scripts).
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from fm_parser import find_front_matter_bounds, parse_front_matter  # noqa: E402
from hook_common import resolve_lang_and_root, resolve_project_root  # noqa: E402

REQUIRED_KEYS = ("id", "type", "status", "title", "created", "updated", "sdd-version", "sdd-phase")
SUPERSEDE_KEYS = ("supersedes", "superseded-by")
ITEMS = ("Decision", "Rationale", "Rejected alternatives")
HEADING_RE = re.compile(r"^## \d{4}-\d{2}-\d{2} \S")


def log(message: str) -> None:
    print(f"[verify-adr] {message}", file=sys.stderr)


def parse_adr(text: str) -> dict:
    """Split an ADR into front matter info, title lines and ``##`` entries (code fences ignored)."""
    lines = text.splitlines()
    has_fm, closing = find_front_matter_bounds(lines)
    fm = parse_front_matter("\n".join(lines[1:closing])) if has_fm else {}
    body_start = closing + 1 if has_fm else 0
    entries, titles = [], []
    in_fence = False
    extra_fm = False
    for idx in range(body_start, len(lines)):
        line = lines[idx]
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
        if in_fence:
            if entries:
                entries[-1]["lines"].append(line)
            continue
        if line.strip() == "---":
            # a second front matter block: a closing '---' within the parser's window and an
            # 'id:' / 'type:' key between (a horizontal rule followed by 'Note: ...' is not one)
            block = lines[idx + 1: idx + 50]
            if "---" in [b.strip() for b in block]:
                inner = block[: [b.strip() for b in block].index("---")]
                if any(re.match(r"^type:\s*[\"']?adr[\"']?\s*$", b) for b in inner):
                    extra_fm = True
        if line.startswith("## "):
            entries.append({"heading": line[3:].strip(), "lines": [line]})
        elif entries:
            entries[-1]["lines"].append(line)
        elif line.startswith("# "):
            titles.append(line)
    for e in entries:
        e["text"] = "\n".join(e["lines"]).rstrip()
        e["sha256"] = hashlib.sha256(e["text"].encode("utf-8")).hexdigest()
    return {"has_fm": has_fm, "fm": fm, "extra_fm": extra_fm, "titles": titles, "entries": entries}


def read_adr(path: Path):
    try:
        return parse_adr(path.read_text(encoding="utf-8")), None
    except (OSError, UnicodeDecodeError) as e:
        return None, f"cannot read {path}: {e}"


def item_values(entry: dict) -> dict:
    """Return {item: text} for ``- **Item**:`` lines; continuation lines belong to the previous item."""
    values, current = {}, None
    for line in entry["lines"][1:]:
        m = re.match(r"^- \*\*([^*]+)\*\*:\s*(.*)$", line)
        if m:
            current = m.group(1).strip()
            values[current] = m.group(2).strip()
        elif current and line.strip() and not line.startswith("#"):
            values[current] += " " + line.strip()
    return values


def find_project_root() -> Path:
    """CLAUDE_PROJECT_DIR is not in the environment of Bash commands, so look for the nearest
    ``.sdd-config.json`` upward from cwd before falling back to the git top level: the project may
    be a subdirectory of its repository."""
    if not os.environ.get("CLAUDE_PROJECT_DIR"):
        cwd = Path.cwd()
        for d in (cwd, *cwd.parents):
            if (d / ".sdd-config.json").is_file():
                return d
    return Path(resolve_project_root())


def out_path_error(out: str):
    """Return why ``out`` may not be written, or None. The script is pre-approved with any
    arguments, so it must not write outside its own cache directory (symlinks resolved)."""
    project_root = find_project_root()
    _, sdd_root = resolve_lang_and_root(project_root)
    cache_dir = (project_root / sdd_root / ".cache" / "task-cleanup").resolve()
    if cache_dir not in Path(out).resolve().parents:
        return f"--out must be under {cache_dir}: {out}"
    return None


def emit_snapshot(snap: dict, out) -> int:
    text = json.dumps(snap, ensure_ascii=False, indent=2)
    if out:
        try:
            Path(out).parent.mkdir(parents=True, exist_ok=True)
            Path(out).write_text(text + "\n", encoding="utf-8")
        except OSError as e:
            log(f"ERROR: cannot write {out}: {e}")
            return 1
    print(text)
    return 0


def cmd_snapshot(path: Path, out) -> int:
    if not path.is_file():
        return emit_snapshot({"exists": False, "entries": [], "front_matter": {}}, out)
    adr, err = read_adr(path)
    if err:
        log(f"ERROR: {err}")
        return 1
    snap = {
        "exists": True,
        "front_matter": adr["fm"],
        "entries": [{"heading": e["heading"], "sha256": e["sha256"]} for e in adr["entries"]],
    }
    return emit_snapshot(snap, out)


def verify(path: Path, snap: dict, expected: list, ticket) -> list:
    fails = []
    if not path.is_file():
        return [f"adr file does not exist: {path}"]
    adr, err = read_adr(path)
    if err:
        return [err]
    old = snap.get("entries", [])
    cur = adr["entries"]
    # front matter
    if not adr["has_fm"]:
        fails.append("front matter block is missing")
    if adr["extra_fm"]:
        fails.append("more than one front matter block")
    fm = adr["fm"]
    for k in REQUIRED_KEYS:
        if not fm.get(k):
            fails.append(f"front matter: required key '{k}' is missing or empty")
    if fm.get("type") and fm["type"] != "adr":
        fails.append(f"front matter: type is '{fm['type']}', expected 'adr'")
    if fm.get("status") and fm["status"] != "approved":
        fails.append(f"front matter: status is '{fm['status']}', expected 'approved'")
    if not fm.get("ticket"):
        fails.append("front matter: 'ticket' is missing or empty")
    elif ticket is not None and fm["ticket"] != ticket:
        fails.append(f"front matter: ticket is '{fm['ticket']}', expected '{ticket}'")
    old_fm = snap.get("front_matter", {}) if snap.get("exists") else {}
    for k in SUPERSEDE_KEYS:
        if fm.get(k) and fm.get(k) != old_fm.get(k):
            fails.append(f"front matter: '{k}' was added or changed (it retires a whole file, not one entry)")
    # entries: existing ones unchanged and in order, new ones at the end
    if not snap.get("exists") and not adr["titles"]:
        fails.append("new file has no '# ' title line")
    if len(cur) < len(old):
        fails.append(f"entries were removed: {len(old)} before, {len(cur)} now")
    for i, o in enumerate(old[: len(cur)]):
        if cur[i]["heading"] != o["heading"]:
            fails.append(f"entry {i + 1} changed or reordered: '{o['heading']}' is now '{cur[i]['heading']}'")
        elif cur[i]["sha256"] != o["sha256"]:
            fails.append(f"existing entry '{o['heading']}' was modified")
    new = cur[len(old):]
    new_headings = [e["heading"] for e in new]
    for h in expected:
        if h not in new_headings:
            fails.append(f"expected heading not found among new trailing entries: '## {h}'")
    # every new entry is checked, expected or not
    for e in new:
        h = e["heading"]
        if not HEADING_RE.match("## " + h):
            fails.append(f"heading is not '## YYYY-MM-DD title': '## {h}'")
        if ":" in h or "：" in h:
            fails.append(f"heading contains a colon: '## {h}'")
        vals = item_values(e)
        for item in ITEMS:
            if not vals.get(item):
                fails.append(f"entry '{h}': '- **{item}**:' is missing or empty")
    if not new and not expected:
        fails.append("no new entry was appended and no --expect-heading given")
    return fails


def main(argv) -> int:
    if len(argv) < 2 or argv[0] not in ("snapshot", "verify"):
        log("usage: verify-adr.py snapshot <adr> | verify <adr> --snapshot <json> --expect-heading <h> [--ticket X]")
        return 2
    cmd, path = argv[0], Path(argv[1])
    rest = argv[2:]
    if cmd == "snapshot":
        out = None
        if len(rest) == 2 and rest[0] == "--out":
            out = rest[1]
        elif len(rest) == 1 and rest[0].startswith("--out="):
            out = rest[0][6:]
        elif rest:
            log(f"unexpected argument: {rest[0]}")
            return 2
        if out is not None:
            err = out_path_error(out)
            if err:
                log(f"ERROR: {err}")
                return 2
        return cmd_snapshot(path, out)
    snap_path, expected, ticket = None, [], None
    i = 0
    while i < len(rest):
        a = rest[i]
        name, eq, val = a.partition("=")
        if name in ("--snapshot", "--expect-heading", "--ticket"):
            if not eq:
                i += 1
                if i >= len(rest):
                    log(f"{name} needs a value")
                    return 2
                val = rest[i]
            if name == "--snapshot":
                snap_path = val
            elif name == "--ticket":
                ticket = val
            else:
                expected.append((val[3:] if val.startswith("## ") else val).strip())
        else:
            log(f"unknown argument: {a}")
            return 2
        i += 1
    failures = []
    snap = None
    if not snap_path:
        failures.append("--snapshot is required (run 'snapshot' before step 5)")
    else:
        try:
            snap = json.loads(Path(snap_path).read_text(encoding="utf-8"))
            if not isinstance(snap, dict):
                raise ValueError("not a JSON object")
        except (OSError, ValueError) as e:
            failures.append(f"snapshot unreadable: {e}")
    if snap is not None:
        failures += verify(path, snap, expected, ticket)
    print(json.dumps({"ok": not failures, "failures": failures}, ensure_ascii=False, indent=2))
    return 0 if not failures else 1


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Exception as e:  # noqa: BLE001
        log(f"ERROR: {e}")
        sys.exit(1)
