---
id: "design-{ticket-number}"
title: "{Feature Name}"
type: "design"
status: "draft"
sdd-phase: "plan"
impl-status: "not-implemented"
created: "YYYY-MM-DD"
updated: "YYYY-MM-DD"
depends-on: []
tags: ["light"]
category: ""
priority: "medium"
risk: "low"
---

# Lightweight Design Draft Template (`--light`)

Template for a Technical Design Document **draft** for a small change, written to
`${SDD_TASK_PATH}/{ticket-number}/design-draft.md`. It has the same location, front matter and approval flow as the
standard draft (`design_template.md`); only the items to write are reduced to the four minimum items below.
The standard-template sections omitted here are listed at the end so the draft can be widened to the standard form later.
Approval is not skipped: the draft starts as `status: draft` and a person approves it.

---

# {Feature Name}

**Related Spec:** [link to specification/{feature-name}_spec.md]

---

# 1. Target Requirements

Spec requirement IDs this ticket realizes, and the scope realized in this ticket.

| Requirement ID | Scope in this ticket |
|----------------|----------------------|
| [SPEC_xxx]     | [Scope]              |

---

# 2. What Changes

Files/components to change, and the approach for each change.

| File / Component | Approach   |
|------------------|------------|
| [Path]           | [Approach] |

---

# 3. How to Verify

Checks that show this ticket is satisfied (tests to add or run, commands, observable behavior).

- [Check]

---

# 4. Design Decisions

Chosen option and the reason. If there is no decision, write "None".

| Decision   | Chosen   | Rationale   |
|------------|----------|-------------|
| [Decision] | [Chosen] | [Rationale] |

---

# Omitted in the Lightweight Form

Sections of `design_template.md` not written here: Implementation Status, Design Goals, Technology Stack,
Architecture, Data Model, Interface Definition, Non-Functional Requirements Implementation, Test Strategy,
Unresolved Issues, Change History. Add them (switch to `design_template.md`) when the change turns out not to be small.
