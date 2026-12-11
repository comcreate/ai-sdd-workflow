---
id: "spec-{feature-name}"
title: "{Feature Name}"
type: "spec"
status: "draft"
sdd-phase: "specify"
impl-status: "not-implemented"
created: "YYYY-MM-DD"
updated: "YYYY-MM-DD"
depends-on: []
tags: []
category: ""
priority: "medium"
risk: "medium"
---

# Abstract Specification Template

This document is a template for creating abstract specifications under `${SDD_SPECIFICATION_PATH}/`.
The filename should be `{feature-name}_spec.md`.

> **Note**: This template is a fallback for the plugin.
> When using in a project, customize it according to your project structure,
> and save it as `${SDD_ROOT}/SPECIFICATION_TEMPLATE.md`.

## Difference from the Other Technical Documents

| Document                                | SDD Phase              | Role and Focus                                                                                          | Abstraction           | Persistence                                        |
|-----------------------------------------|------------------------|---------------------------------------------------------------------------------------------------------|-----------------------|----------------------------------------------------|
| `{feature-name}_spec.md` (this file)    | **Specify**            | **"How it behaves" "What to build"** - Defines observable behavior per requirement ID. No "how to build it" | High (Abstract)       | **Persistent**                                     |
| `task/{ticket-number}/design-draft.md`  | **Plan (Design)**      | **"How to implement"** - Concrete technical plan for one ticket                                         | Medium-Low (Concrete) | **Temporary** - deleted after implementation       |
| `adr/{feature-name}.md`                 | **Implement & Review** | **"Why it was decided this way"** - Append-only log of decisions, rationale, and rejected alternatives  | Medium                | **Persistent** (append-only)                       |

---

# {Feature Name} `<MUST>`

**Related Design Draft:** [link to task/{ticket-number}/design-draft.md] (temporary — may already be deleted)
**Related Decision Log:** [link to adr/{feature-name}.md]
**Related Requirement (PRD and requirements definition):** [link to requirement/{feature-name}.md]

> This specification **does not define requirements**. Requirements (UR / FR / NFR / IR / DC) live in the Requirement;
> here you write "how it behaves" and "what to build" for each requirement ID. A specification ID is derived from
> the requirement ID (never numbered independently).

---

# 1. Background `<MUST>`

Explain why this feature is needed.

# 2. Overview `<MUST>`

Describe the purpose of the feature and the main design principles.
**Leave out "how to build it" and focus on "how it behaves and what to build".**

# 3. Requirement-to-Specification Map `<MUST>`

Maps each requirement ID in the Requirement to a specification ID in this document. Build a specification ID by
prefixing the requirement ID with `SPEC_`. Spell IDs as the Requirement does (`FR_001`, with an underscore); never `FR-001`.

| Requirement ID | Requirement (heading in the Requirement) | Specification ID | Section |
|----------------|------------------------------------------|------------------|---------|
| FR_001 | [Requirement name] | SPEC_FR_001 | 4.1 |
| NFR_001 | [Requirement name] | SPEC_NFR_001 | 4.2 |
| IR_001 | [Requirement name] | SPEC_IR_001 | 5 |
| DC_001 | [Requirement name] | — (Requirement only) | — |

- To split the specification of one requirement into several, append an uppercase letter (`SPEC_FR_001_A`, `SPEC_FR_001_B`).
  Do not append a number: it could not be told apart from `SPEC_FR_001_01`, derived from the child PRD requirement `FR_001_01`.
- Only a design constraint (DC) may be marked "— (Requirement only)". Every FR / NFR / IR has a specification ID.
  Write the specification of an FR in §4.1, of an NFR in §4.2, and of an IR in §5 (the operations list; put `SPEC_IR_001` in its row).
- Every requirement ID in the Requirement appears in this table. A missing requirement ID counts as a gap in the specification.

# 4. Specifications (per Requirement ID) `<MUST>`

For each requirement, write the externally observable behavior. How it is realized (architecture, data structures,
algorithms) goes in the Design Draft and the ADR, not here. If a field does not apply, write "Not applicable" and why.

## 4.1. Specifications for Functional Requirements `<MUST>`

### SPEC_FR_001: {Specification name} (requirement: FR_001)

| Field | Content |
|-------|---------|
| Preconditions | [What must hold before this operation starts] |
| Postconditions | [What holds when it ends normally] |
| Behavior (normal case) | [What happens for the input and what is returned] |
| State transitions `<OPTIONAL>` | [State A → State B (trigger). Omit when there is no state] |
| Input conditions and validation | [Allowed range, required, and format per item, and what happens on violation] |
| Errors and exceptions | [Which condition returns which error; the meaning of each error] |
| Boundary values and edge cases | [Empty, maximum, minimum, duplicate, concurrent operation, etc.] |

**Acceptance criteria (Given / When / Then):**

- Given [precondition], When [operation], Then [observable result]
- Given [precondition], When [invalid input], Then [error result]

> Write acceptance criteria as concrete scenarios (an input and the expected result). The Requirement's "acceptance
> condition" is the pass/fail criterion for the requirement; here you show, with concrete examples, behavior that meets it.

## 4.2. Specifications for Non-Functional Requirements `<MUST>`

Required whenever the Requirement has at least one NFR. If it has none, write "Not applicable" (do not omit the section).

Write a non-functional requirement (NFR) specification as **externally observable behavior** and **measurement
conditions**. Do not write how it is achieved (caching, indexes, parallelism); that goes in the Design Draft.

### SPEC_NFR_001: {Specification name} (requirement: NFR_001)

| Field | Content |
|-------|---------|
| Observable behavior | [e.g. waiting time until search results first appear] |
| Target | [Number and unit (quote the Requirement's target)] |
| Measurement conditions | [Load, data volume, environment, how it is measured and aggregated (e.g. p95)] |

**Acceptance criteria:** Given [measurement conditions], When [operation], Then [the target is met]

## 4.3. Operation Specification (features with screens or operations) `<OPTIONAL>`

Write this only for features with screens or user operations. State the requirement ID.
Write only what happens on screen (trigger, input, display); pass/fail criteria belong to the acceptance criteria in §4.1.

| Operation | Requirement ID | Trigger | Screen / input behavior | Result shown |
|-----------|----------------|---------|-------------------------|--------------|
| [Operation name] | FR_001 | [e.g. button press] | [What can be entered and how the screen changes] | [Success / failure display] |

# 5. Operations (Public Interface) `<MUST>`

List the operations visible to users or other features by operation name, input, output, and errors.
Specifications of interface requirements (IR) go in this table, with their specification ID (`SPEC_IR_001`).
Do not write file or class placement or package structure.

| Operation | Requirement ID / Specification ID | Input | Output | Errors |
|-----------|----------------|-------|--------|--------|
| [Operation name] | FR_001 | [Input items] | [Output items] | [Kinds of error] |
| [Operation name] | IR_001 / SPEC_IR_001 | [Input items] | [Output items] | [Kinds of error] |

## 5.1. Data Item Definitions `<OPTIONAL>`

Logical, language-independent definitions of data items. Do not write programming-language types.

| Data | Item | Meaning | Required | Constraints |
|------|------|---------|----------|-------------|
| [Data name] | [Item name] | [Meaning] | Yes / No | [Allowed range, format, uniqueness, etc.] |

# 6. Glossary `<OPTIONAL>`

| Term   | Description   |
|--------|---------------|
| [Term] | [Description] |

# 7. Behavior Examples (Scenarios) `<RECOMMENDED>`

Give concrete examples from input to output. Do not write code fragments.
The acceptance criteria in §4.1 are the authority for pass/fail. Put here only examples they do not convey well,
such as a flow across several requirements, and do not repeat them.

| # | Requirement ID | Input / operation | Result |
|---|----------------|-------------------|--------|
| 1 | FR_001 | [Concrete input values] | [Concrete output or state change] |

# 8. Behavior Diagram `<OPTIONAL>`

Describe behavior in Mermaid format.

```mermaid
sequenceDiagram
    participant User
    participant System
    User ->> System: Operation
    System -->> User: Result
```

# 9. Constraints That Affect Behavior `<OPTIONAL>`

Write only constraints that affect behavior as users see it (e.g. the maximum number of items handled at once, inputs
that are out of scope). Technology-selection constraints go in the Requirement's design constraints (DC) and the ADR.

---

# Example (requirement ID → specification ID → acceptance criteria)

This section explains the template. Do not include it in a generated specification.

| Step | Content |
|------|---------|
| Requirement | `FR_003`: A user can register a task with a due date. **Acceptance condition:** a task registered with a due date appears in the list |
| Map (§3) | `FR_003` → `SPEC_FR_003` (§4.1) |
| Specification (§4.1) | `SPEC_FR_003`: Precondition: the user is signed in. Normal case: takes a task name and a due date, registers the task, returns its ID. Input: task name 1–100 characters; due date today or later. Error: an empty task name returns "input error" and registers nothing. Boundary: a due date of today is accepted |
| Acceptance criteria | Given signed in, When registering "Write report" due tomorrow, Then an ID is returned and "Write report" appears in the list. Given signed in, When registering with an empty name, Then "input error" is returned and the list is unchanged |

---

# Section Requirement Legend

> **Note:** These markers are author-facing guides that indicate section requirement levels. Remove them from the generated document — they must not appear in the final output.

| Marker          | Meaning     | Description                            |
|-----------------|-------------|----------------------------------------|
| `<MUST>`        | Required    | Must be included in all specifications |
| `<RECOMMENDED>` | Recommended | Include whenever possible              |
| `<OPTIONAL>`    | Optional    | Include as needed                      |

---

# Guidelines

## What to Include

- ✅ Feature purpose and background
- ✅ The map between requirement IDs and specification IDs (traceability)
- ✅ Specification per requirement ID: preconditions and postconditions, behavior, state transitions, input conditions, errors, boundary values, acceptance criteria
- ✅ Names, inputs, outputs, and errors of operations (the public interface)
- ✅ Logical, language-independent data items
- ✅ Concrete behavior examples (scenarios)
- ✅ Constraints that affect behavior
- ✅ Glossary

## What NOT to Include

Technical content goes to one of two other documents. Pick the destination by how long the content must live.

### → `requirement/{feature-name}.md` (Requirement)

- ❌ Definitions of requirements (FR / NFR / IR / DC tables, targets, priorities, rationale). Refer to them by requirement ID

### → `task/{ticket-number}/design-draft.md` (temporary draft, deleted after implementation)

- ❌ Implementation status and progress
- ❌ Type definitions, code fragments, and API tables tied to file or class names
- ❌ How non-functional requirements are achieved (caching, indexes, parallelism, etc.)
- ❌ Architecture and module structure
- ❌ Implementation patterns and design patterns
- ❌ Directory structure and file placement
- ❌ Test strategy and coverage goals
- ❌ Change history and migration guides

### → `adr/{feature-name}.md` (persistent, append-only decision log)

- ❌ Design decision records — the decision, its rationale, and the rejected alternatives
- ❌ Technology stack selection rationale (the constraint itself goes in the Requirement as a design constraint DC)

**A decision that must outlive the ticket does not survive in the design draft.** The draft is deleted once
implementation completes, so append its decisions, rationale, and rejected alternatives to
`adr/{feature-name}.md` before deletion (the `task-cleanup` skill does this). Recording a decision only in the
draft loses it.

---

# Customization Guidelines for Projects

When customizing this template for your project, update the following:

1. **Specification ID format**: The default is `SPEC_` + the requirement ID. If you change it, still derive it from the requirement ID (never number independently)
2. **Specification fields**: Add fields the project needs (e.g. permissions, audit). Do not add a field for "how to build it"
3. **Operation list columns**: Adjust to the project's unit of operation (command, endpoint, screen operation)
4. **Related document link format**: Adjust to project's document management method
