#!/usr/bin/env python3
"""pre-tool-use.py - PreToolUse hook script (Write|Edit).

Validates AI-SDD file naming conventions before writing to .sdd/ documents:
- requirement/: no _spec/_design suffix allowed
- specification/ / adr/: suffix optional (not validated)

Blocks the tool call via JSON Decision Control (permissionDecision: "deny")
on violation.

When the write target is implementation source code, injects the project's
CONSTITUTION.md principles as additionalContext. To avoid context bloat:
- only source files inside the project are targeted (files outside the
  project, e.g. under an absolute .sdd-config.json root, are out of scope)
- injection happens at most once per session (marker file keyed by session_id)
- the injected text is truncated to CONSTITUTION_MAX_CHARS
"""

import json
import os
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hook_common import (  # noqa: E402
    SOURCE_EXTENSIONS,
    codex_patch_paths,
    emit_additional_context,
    emit_permission_deny,
    get_claude_project_root,
    get_project_root,
    is_within_project,
    load_naming_ignore_patterns,
    load_sdd_paths,
    read_sdd_config_json,
    read_stdin_json,
    relative_to_project,
    resolve_project_root,
    run_failopen,
)
from naming import validate_naming  # noqa: E402,F401

CONSTITUTION_MAX_CHARS = 3000


def session_marker_path(session_id: str) -> str:
    safe_id = re.sub(r"[^A-Za-z0-9_-]", "_", session_id)
    return str(Path(tempfile.gettempdir()) / f"sdd-constitution-injected-{safe_id}")


def load_constitution(project_root: str, sdd_root: str) -> str:
    """Return the CONSTITUTION.md content (truncated), or '' if absent."""
    path = Path(project_root) / sdd_root / "CONSTITUTION.md"
    if not path.is_file():
        return ""
    try:
        text = path.read_text(encoding="utf-8").strip()
    except OSError:
        return ""
    if len(text) > CONSTITUTION_MAX_CHARS:
        text = text[:CONSTITUTION_MAX_CHARS] + "\n... (truncated; see the full file)"
    return text


def maybe_inject_constitution(rel_path: str, project_root: str, sdd_root: str, session_id: str) -> None:
    if Path(rel_path).suffix not in SOURCE_EXTENSIONS:
        return

    marker = ""
    if session_id:
        marker = session_marker_path(session_id)
        if Path(marker).exists():
            return

    text = load_constitution(project_root, sdd_root)
    if not text:
        return

    if marker:
        try:
            Path(marker).write_text(rel_path, encoding="utf-8")
        except OSError:
            pass

    constitution_rel = str(Path(sdd_root) / "CONSTITUTION.md")
    emit_additional_context(
        "PreToolUse",
        f"[AI-SDD] You are editing implementation code ('{rel_path}'). "
        f"Follow the project principles defined in '{constitution_rel}':\n\n{text}",
    )


_TARGETS: list = []  # raw target paths of this call, set by main() for the error path


_PROJECT_ROOT: list = []  # project root main() decided on (same base as the normal path)


def _project_dir() -> str:
    if _PROJECT_ROOT:
        return _PROJECT_ROOT[0]
    return os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()


def _sdd_root_candidates() -> list:
    """`.sdd` plus the raw `root` of .sdd-config.json, read tolerantly (no validation)."""
    roots = [".sdd"]
    try:
        raw = json.loads((Path(_project_dir()) / ".sdd-config.json").read_text(encoding="utf-8"))
        root = raw.get("root")
        if isinstance(root, str) and root.strip():
            roots.append(os.path.normpath(root.strip()).replace("\\", "/"))
    except Exception:  # noqa: BLE001
        pass
    return roots


def _under_sdd_root(path: str, roots: list) -> bool:
    """True if `path` is inside the project and starts with one of the roots."""
    try:
        rel = relative_to_project(path, _project_dir())
    except Exception:  # noqa: BLE001
        return False
    if not rel:
        return False  # outside the project: the hook does not cover it
    rel = rel.replace("\\", "/")
    return any(r not in ("", ".") and (rel == r or rel.startswith(r.rstrip("/") + "/")) for r in roots)


def main() -> None:
    payload = read_stdin_json()
    cwd = get_project_root(payload)
    if payload.get("tool_name") == "apply_patch":
        project_root = resolve_project_root(cwd=cwd)
        if not (Path(project_root) / ".sdd-config.json").is_file():
            return
        file_paths = codex_patch_paths(payload, include_removed=False)
    else:
        # cwd は cd に追従するため、プロジェクトルートには CLAUDE_PROJECT_DIR を使う（#442）。
        project_root = get_claude_project_root(payload)
        file_paths = [payload.get("tool_input", {}).get("file_path", "")]
    _PROJECT_ROOT[:] = [project_root]
    _TARGETS[:] = [p for p in file_paths if p]

    # プロジェクト外のファイルは既存フックと同様に対象外とする。
    rel_paths = []
    for path in file_paths:
        if path:
            relative = relative_to_project(path, project_root)
            if relative:
                rel_paths.append(relative)
    if not rel_paths:
        return

    # Read .sdd-config.json once and share it, rather than letting each of
    # load_sdd_paths / load_naming_ignore_patterns re-read and re-parse the
    # same file on every single Write/Edit tool call.
    raw_config = read_sdd_config_json(project_root)
    paths = load_sdd_paths(project_root, raw_config)

    ignore_patterns = load_naming_ignore_patterns(project_root, raw_config)
    for rel_path in rel_paths:
        error = validate_naming(rel_path, paths.requirement_prefix, ignore_patterns)
        if error:
            emit_permission_deny("PreToolUse", error)
            return

    # Injection is not enforcement: an internal error here must not stop the
    # tool call (#445). The naming deny above stays fail-closed.
    def inject() -> None:
        for rel_path in rel_paths:
            path = Path(rel_path)
            if path.suffix in SOURCE_EXTENSIONS and not path.is_relative_to(paths.root):
                maybe_inject_constitution(
                    rel_path, project_root, paths.root, payload.get("session_id", ""),
                )
                break

    run_failopen(inject, "pre-tool-use CONSTITUTION injection")


def main_failclosed() -> None:
    """Run main(); turn an internal error into exit 2 (a real block) when it matters.

    Claude Code treats exit 1 (what an uncaught Python exception gives) as a
    non-blocking error and lets the tool call run, so only exit 2 keeps the
    naming deny fail-closed (verified on Claude Code 2.1.352). The block is
    limited to writes under the SDD root (`.sdd` or the configured `root`), where the naming check applies
    (or a target we could not determine). An error while handling any other
    file (e.g. a broken config) only warns, so it never freezes unrelated edits.
    """
    try:
        main()
    except Exception as e:  # noqa: BLE001
        detail = f"{type(e).__name__}: {e}"
        if not _TARGETS or any(_under_sdd_root(p, _sdd_root_candidates()) for p in _TARGETS):
            print(
                f"[AI-SDD] pre-tool-use naming check failed internally and blocked "
                f"the write under the SDD root ({detail}). Check .sdd-config.json and the hook.",
                file=sys.stderr,
            )
            sys.exit(2)
        print(f"[AI-SDD] Warning: pre-tool-use failed and was skipped ({detail})", file=sys.stderr)


if __name__ == "__main__":
    main_failclosed()
