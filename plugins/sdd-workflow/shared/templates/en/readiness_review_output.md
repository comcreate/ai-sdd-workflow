## Task Readiness Review Result (readiness-reviewer)

### Targets

- tasks.md: `${SDD_TASK_PATH}/{ticket-number}/tasks.md`
- Design source: {the design draft path, or "the Source Plan section of tasks.md"}
- Referenced documents read: {spec / PRD / adr paths, or "none"}

### Verdict

**Can start without a design decision: ✅ yes / ❌ no**

| Severity | Count |
|:--|:--|
| [must] | {n} |
| [recommend] | {n} |
| [nits] | {n} |

### [must]

#### 1. {Title}

- **Task**: {number}
- **Where**: `{document}` {section or line}
- **What the implementer would have to guess**: {the missing decision, the unverifiable criterion, or the contradiction}
- **Proposed fix** (for the caller and a human to decide): {proposal}

### [recommend]

- **{Task number}** `{document}` {place}: {finding}. Proposal: {proposal}

### [nits]

- **{Task number}** `{document}` {place}: {finding}

### Coverage of the design

| Design item (module / file / interface / requirement) | Task | Status |
|:--|:--|:--|
| {item} | {task number} | ✅ covered / ⚠️ no task / ➖ stated out of scope |

### Not covered

- Spec / design draft quality (`spec-reviewer`), front matter format (`front-matter-reviewer`), whether the
  implementation matches the spec (`impl-reviewer`) are checked elsewhere.
