# Readiness Review Result (example)

Shown to the user after the task list, when `readiness-reviewer` has read `tasks.md` and the plan it came from (here, a design draft).

**Can start without a design decision: ❌ no** — [must] 1, [recommend] 2, [nits] 0

### [must]

1. **Task 2.2** `design-draft.md` §3.1 — the task says "pick a serialization format"; neither the task nor the design
   names one, so the implementer would have to choose. Proposal: record the choice in the design draft (it needs the
   design's owner; tasks.md is left as it is).

### [recommend]

- **Task 3.1** completion criterion "works end to end" is subjective. Proposal: "`pytest tests/test_export.py` passes".
- **Task 4.1** depends on 5.2, which comes later in the list (the dependencies themselves have no cycle, so the
  implementer can still follow them). Proposal: reorder the list to match the dependencies.

Interactive: ask which proposals to adopt and apply only those to tasks.md. `--ci`: list every proposal as
"not applied (CI)".
