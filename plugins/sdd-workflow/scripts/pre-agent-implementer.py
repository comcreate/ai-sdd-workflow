#!/usr/bin/env python3
"""pre-agent-implementer.py - PreToolUse hook (Agent): no approved plan, no implementer.

Denies the start of the ``implementer`` agent unless ``plan_check.py`` finds a
recorded human approval for the ticket named in the agent's prompt. The skills say
the same thing in prose; this hook holds when the prose is skipped, and on every
start, a resumed run (``--continue``) included. Every other agent passes untouched.

It checks that an approval is recorded, not that a person really gave it.
Registered for Claude Code only; in Codex the skills' own run of ``plan_check.py``
is the check. Codex can hook a subagent start: on Codex CLI 0.180.0, against a mock
model server, a ``PreToolUse`` hook with matcher ``.*`` fired for ``spawn_agent`` as
``collaborationspawn_agent``, and a deny stopped the start. Not confirmed: whether a
hook can read the plan path there, since the real service treats ``message`` as
encrypted.
"""

import re
import sys
from pathlib import Path
from typing import List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hook_common import (  # noqa: E402
    SddPaths,
    emit_permission_deny,
    get_claude_project_root,
    load_sdd_paths,
    read_stdin_json,
)
from plan_check import check_plan, describe, valid_ticket  # noqa: E402

AGENT = "sdd-workflow:implementer"
QUOTES = "\"'`\n"


def _base_of(before: str, project_root: Path) -> Path:
    """The directory an absolute path in the prompt starts from (another worktree),
    else the project root. ``before`` is the text in front of the SDD root."""
    tail = re.split(f"[{QUOTES}]", before)[-1]
    while tail:
        if Path(tail).is_absolute() and Path(tail).is_dir():
            return Path(tail)
        cut = re.search(r"\s|[=:(（、：](?=/)", tail)
        if not cut:
            break
        tail = tail[cut.end():]
    return project_root


def find_targets(prompt: str, project_root: Path, paths: SddPaths) -> List[Tuple[Path, Optional[Path], Path]]:
    """``(ticket directory, v4.x design doc or None, spec directory)`` per ticket."""
    text = prompt.replace("\\", "/")
    task_prefix = Path(paths.task_prefix).as_posix()
    spec_prefix = Path(paths.specification_prefix).as_posix()
    designs = []
    for m in re.finditer(re.escape(spec_prefix) + rf"/([^\s{QUOTES}]+?_design\.md)", text):
        designs.append(_base_of(text[:m.start()], project_root) / spec_prefix / m.group(1))
    targets = {}
    names = r"(?:design-draft|tasks|implementation_progress)\.md"
    for m in re.finditer(re.escape(task_prefix) + rf"/([^\s{QUOTES}]+?)/{names}", text):
        if not valid_ticket(m.group(1)):
            continue
        base = _base_of(text[:m.start()], project_root)
        targets[base / task_prefix / m.group(1)] = base / spec_prefix
    return [(d, designs[0] if designs else None, spec) for d, spec in targets.items()]


def main() -> None:
    payload = read_stdin_json()
    tool_input = payload.get("tool_input") or {}
    if tool_input.get("subagent_type") != AGENT:
        return
    root = Path(get_claude_project_root(payload))
    targets = find_targets(str(tool_input.get("prompt") or ""), root, load_sdd_paths(str(root)))
    if not targets:
        emit_permission_deny(
            "PreToolUse",
            "[AI-SDD] implementer was not started: the prompt names no plan path. Pass the path of the "
            "approved plan (the ticket's design-draft.md, or implementation_progress.md with the recorded plan).",
        )
        return
    for ticket_dir, design, spec_dir in targets:
        result = check_plan(ticket_dir, design=design, spec_dir=spec_dir)
        if not result["ready"]:
            emit_permission_deny(
                "PreToolUse",
                f"[AI-SDD] implementer was not started for {ticket_dir.name}: {describe(result)}. "
                "Do not implement inline and do not write the approval yourself: ask the person (with --ci, "
                "end with an error). Rules: shared/references/approved_plan.md of the sdd-workflow plugin.",
            )
            return


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001 - only exit 2 blocks; exit 1 would let the agent start
        print(f"[AI-SDD] the approved-plan check failed and blocked the agent start "
              f"({type(exc).__name__}: {exc})", file=sys.stderr)
        sys.exit(2)
