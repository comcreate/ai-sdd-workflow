#!/usr/bin/env python3
"""plan_check.py - Is there a human-approved plan for this ticket?

Single source of truth for the rules in
``shared/references/approved_plan.md`` that a script can decide. Used by

- ``/implement`` and the ``implementer`` agent (command line, before starting)
- ``pre-agent-implementer.py`` (PreToolUse hook that stops the agent's start)
- ``/check-spec``'s ``collect-changes.py`` (which documents count as the plan)

It checks that an approval is *recorded*, and that the documents agree. It cannot
tell whether a person really gave the approval.

Usage::

    plan_check.py --ticket <task directory name> [--design <v4.x design doc>]

stdout is a JSON object (see :func:`check_plan`). Exit 0 when the implementation
may start, 3 when it may not, 2 for a usage error, 1 for an unexpected error.
"""

import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fm_parser import parse_front_matter, split_front_matter  # noqa: E402
from hook_common import load_sdd_paths, resolve_project_root  # noqa: E402

DRAFT_NAME = "design-draft.md"
TASKS_NAME = "tasks.md"
LOG_NAME = "implementation_progress.md"

APPROVED_HEADING = re.compile(r"^##\s+(?:承認された計画|Approved Plan)\s*$", re.IGNORECASE)
SOURCE_HEADING = re.compile(r"^##\s+(?:元にした計画|Source Plan)\s*$", re.IGNORECASE)
PLAN_START = "<!-- plan:start -->"
PLAN_END = "<!-- plan:end -->"
# A real date only: the template's "YYYY-MM-DD" and "{...}" examples never count.
APPROVAL_LINE = re.compile(
    r"^\s*[-*]\s+(\d{4}-\d{2}-\d{2})\s+(?:承認|approved)\s*[:：]\s*(?!\{)(\S.*)$",
    re.IGNORECASE,
)

KIND_DRAFT = "design-draft"
KIND_V4 = "v4-design"
KIND_RECORDED = "recorded-plan"

NO_PLAN = "no-plan"
NOT_APPROVED = "not-approved"
NO_RECORD = "no-approval-record"
BROKEN_RECORD = "broken-plan-record"
TASKS_MISMATCH = "tasks-mismatch"

TASKS_ABSENT = "absent"
TASKS_MATCH = "match"
TASKS_NO_SECTION = "no-source-plan"
TASKS_DIFFERENT = "different-plan"

TICKET_SEGMENT = re.compile(r"^[^\s/\\.][^/\\]*$")


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig", errors="replace")


def _normalize(body: str) -> str:
    """Ignore line endings, trailing spaces and surrounding blank lines only."""
    return "\n".join(line.rstrip() for line in body.splitlines()).strip("\n")


def read_section(text: str, heading: "re.Pattern[str]") -> Optional[Tuple[List[str], Optional[str]]]:
    """Return ``(lines before the plan body, plan body)`` of a plan section.

    None when the heading is absent. The body is None when the markers are
    missing, empty or still hold only the template's placeholder.
    """
    lines = text.splitlines()
    start = next((i for i, line in enumerate(lines) if heading.match(line)), None)
    if start is None:
        return None
    before: List[str] = []
    for i in range(start + 1, len(lines)):
        line = lines[i].strip()
        if line == PLAN_START:
            for j in range(i + 1, len(lines)):
                if lines[j].strip() == PLAN_END:
                    body = _normalize("\n".join(lines[i + 1:j]))
                    if not body or re.fullmatch(r"\{[^{}]*\}", body):
                        return before, None
                    return before, body
            return before, None
        if lines[i].startswith("## "):
            break  # the next section began before any plan body
        before.append(lines[i])
    return before, None


def without_plan_bodies(text: str) -> str:
    """Drop the copied plan texts: free text that may look like the document's own
    records. An unclosed body drops everything after its start marker."""
    kept, inside = [], False
    for line in text.splitlines():
        marker = line.strip()
        if marker == PLAN_START:
            inside = True
        elif inside and marker == PLAN_END:
            inside = False
        elif not inside:
            kept.append(line)
    return "\n".join(kept)


def recorded_plan(log_path: Path) -> Dict[str, Any]:
    """The plan recorded in the implementation log and whether it is approved."""
    result: Dict[str, Any] = {"exists": False, "approved": False, "body": None, "reason": NO_PLAN}
    if not log_path.is_file():
        return result
    section = read_section(_read(log_path), APPROVED_HEADING)
    if section is None:
        return result
    before, body = section
    approvals = [m.group(1) for m in map(APPROVAL_LINE.match, before) if m]
    if body is None:
        if approvals:
            result.update(exists=True, reason=BROKEN_RECORD)
        return result  # an unfilled template section is no plan at all
    result.update(exists=True, body=body)
    if approvals:
        result.update(approved=True, reason=None)
    else:
        result["reason"] = NO_RECORD
    return result


def tasks_state(tasks_path: Path, design_exists: bool, plan_body: Optional[str]) -> str:
    """How tasks.md relates to the plan in force.

    Without a "Source Plan" section it was derived from the design document; with
    one, from the plan whose text the section holds.
    """
    if not tasks_path.is_file():
        return TASKS_ABSENT
    section = read_section(_read(tasks_path), SOURCE_HEADING)
    if design_exists:
        return TASKS_MATCH if section is None else TASKS_DIFFERENT
    if section is None:
        return TASKS_NO_SECTION
    body = section[1]
    return TASKS_MATCH if body is not None and body == plan_body else TASKS_DIFFERENT


def design_status(path: Path) -> Optional[str]:
    front_matter, _ = split_front_matter(_read(path))
    if not front_matter:
        return None
    value = parse_front_matter(front_matter).get("status")
    return value if isinstance(value, str) and value else None


def find_v4_design(spec_dir: Path, ticket_dir: Path) -> Optional[Path]:
    """The v4.x persistent design doc this ticket's documents name, if any.

    File names repeat across features (``index_design.md``), so the most exact way
    of naming that leaves one document wins: ID, then path, then file name."""
    if not spec_dir.is_dir():
        return None
    tasks, log = ticket_dir / TASKS_NAME, ticket_dir / LOG_NAME
    text = "\n".join(without_plan_bodies(_read(p)) for p in (tasks, log) if p.is_file())
    if not text:
        return None
    depends: List[str] = []
    for path in (tasks, log):
        if path.is_file():
            value = parse_front_matter(split_front_matter(_read(path))[0]).get("depends-on")
            depends += value if isinstance(value, list) else []
    by_id, by_path, by_name = [], [], []
    for path in sorted(spec_dir.rglob("*_design.md")):
        doc_id = parse_front_matter(split_front_matter(_read(path))[0]).get("id")
        relative = re.escape(path.relative_to(spec_dir).as_posix())
        if doc_id and doc_id in depends:
            by_id.append(path)
        if re.search(rf"(?:(?<![\w./-])|(?<![\w-]){re.escape(spec_dir.name)}/){relative}", text):
            by_path.append(path)
        if re.search(r"(?<![\w-])" + re.escape(path.name), text):
            by_name.append(path)
    return next((found[0] for found in (by_id, by_path, by_name) if len(found) == 1), None)


def check_plan(ticket_dir: Path, *, design: Optional[Path] = None,
               spec_dir: Optional[Path] = None) -> Dict[str, Any]:
    """Decide which document is the plan and whether the implementation may start.

    Keys: ``ready``, ``reason`` (None when ready), ``kind``, ``plan`` (Path or
    None), ``approved``, ``status`` (front matter value of a design document),
    ``tasks`` (state of tasks.md), ``counted`` / ``excluded`` (the documents
    /check-spec may and may not treat as the plan).
    """
    draft = ticket_dir / DRAFT_NAME
    tasks, log = ticket_dir / TASKS_NAME, ticket_dir / LOG_NAME
    record = recorded_plan(log)

    document: Optional[Path] = None
    kind: Optional[str] = None
    if draft.is_file():
        document, kind = draft, KIND_DRAFT
    elif not record["exists"]:
        # An explicit path comes from the caller; otherwise the documents name it.
        v4 = design if design and design.is_file() else (
            find_v4_design(spec_dir, ticket_dir) if spec_dir else None)
        if v4 is not None:
            document, kind = v4, KIND_V4

    status: Optional[str] = None
    if document is not None:
        status = design_status(document)
        approved = status == "approved"
        reason = None if approved else NOT_APPROVED
    else:
        approved, reason = record["approved"], record["reason"]
        if record["exists"]:
            document, kind = log, KIND_RECORDED

    state = tasks_state(tasks, kind in (KIND_DRAFT, KIND_V4), record["body"])
    if approved and state not in (TASKS_ABSENT, TASKS_MATCH):
        reason = TASKS_MISMATCH

    counted: List[Path] = []
    excluded: List[Tuple[Path, str]] = []
    # /check-spec judges a finished change: design-draft.md counts whatever its status
    # is now, a v4.x design doc and a recorded plan only when approved.
    usable = kind == KIND_DRAFT or (document is not None and approved)
    if usable:
        counted.append(document)
    elif document is not None:
        excluded.append((document, reason or NOT_APPROVED))
    if state != TASKS_ABSENT:
        if usable and state == TASKS_MATCH:
            counted.append(tasks)
        else:
            excluded.append((tasks, TASKS_MISMATCH if usable else "plan-approval-not-confirmed"))
    if kind in (KIND_DRAFT, KIND_V4) and record["exists"]:
        excluded.append((log, "superseded-by-design-draft"))

    return {
        "ready": approved and reason is None,
        "reason": reason,
        "kind": kind,
        "plan": document,
        "approved": approved,
        "status": status,
        "tasks": state,
        "counted": counted,
        "excluded": excluded,
    }


def valid_ticket(ticket: str) -> bool:
    """A relative task directory name; `/implement auth/login` uses a nested one."""
    parts = ticket.split("/")
    return all(TICKET_SEGMENT.match(part) for part in parts)


def describe(result: Dict[str, Any]) -> str:
    """One sentence for a person: why the implementation may not start."""
    reason = result["reason"]
    if reason == NO_PLAN:
        return "no plan is recorded for this ticket (no design draft, and no approved plan in the implementation log)"
    if reason == NOT_APPROVED:
        return f"the design document's status is {result['status'] or 'missing (no front matter or no status)'}, not approved"
    if reason == NO_RECORD:
        return "the implementation log holds a plan but no record of the person's approval"
    if reason == BROKEN_RECORD:
        return "the implementation log has an approval line but the plan text between the plan markers is missing"
    if reason == TASKS_MISMATCH:
        return "tasks.md was not derived from the approved plan (its Source Plan section is missing or differs)"
    return ""


def main(argv: List[str]) -> int:
    options = {"--ticket": "", "--design": ""}
    i = 0
    while i < len(argv):
        flag, sep, value = argv[i].partition("=")
        if flag not in options:
            print(f"[plan_check] error: unknown argument: {argv[i]}", file=sys.stderr)
            return 2
        if not sep:
            i += 1
            value = argv[i] if i < len(argv) else ""
        options[flag] = value
        i += 1
    ticket = options["--ticket"].strip("/")
    if not ticket or not valid_ticket(ticket):
        print("[plan_check] error: --ticket <task directory name> is required", file=sys.stderr)
        return 2
    root = Path(resolve_project_root())
    paths = load_sdd_paths(str(root))
    design = root / options["--design"] if options["--design"] else None
    if design is not None and not design.is_file():
        print(f"[plan_check] error: no such design document: {options['--design']}", file=sys.stderr)
        return 2
    result = check_plan(root / paths.task_prefix / ticket, design=design,
                        spec_dir=root / paths.specification_prefix)

    def rel(path: Optional[Path]) -> Optional[str]:
        if path is None:
            return None
        try:
            return path.resolve().relative_to(root.resolve()).as_posix()
        except ValueError:
            return str(path)

    print(json.dumps({
        "ready": result["ready"], "reason": result["reason"], "message": describe(result),
        "kind": result["kind"], "plan": rel(result["plan"]), "status": result["status"],
        "tasks": result["tasks"],
    }, ensure_ascii=False))
    return 0 if result["ready"] else 3


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Exception as exc:  # noqa: BLE001 - never read as "ready"
        print(f"[plan_check] unexpected error: {exc}", file=sys.stderr)
        sys.exit(1)
