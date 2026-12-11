---
id: "spec-{feature-name}"
title: "{FEATURE_NAME}"
type: "spec"
status: "review"
sdd-phase: "specify"
created: "YYYY-MM-DD"
updated: "YYYY-MM-DD"
depends-on: []
tags: ["reverse-engineered"]
category: ""
priority: "medium"
risk: "medium"
---

# {FEATURE_NAME} - Specification (Reverse Engineered)

> **⚠️ Note**: This specification was reverse-engineered from existing implementation on {DATE}.
> It may not reflect the original design intent. Please review and update as needed.

## Overview

**Current Implementation Summary:**

{BRIEF_DESCRIPTION_FROM_CODE}

**Original Purpose (Inferred):**

{INFERRED_PURPOSE}

## Observed Behavior (Specification per Requirement ID)

There is no Requirement (PRD) yet, so the requirement IDs below are **provisional**. When you write the PRD, move them
into the Requirement as `FR_001`-style requirement IDs and map them to the specification IDs here (`SPEC_` + the
requirement ID). Do not define requirements in this specification.

| Provisional requirement ID | Observed content (summary) | Specification ID | Implementation | Status |
|----------------------------|----------------------------|------------------|----------------|--------|
| FR_001 | {Function observed in the implementation} | SPEC_FR_001 | `{file_path}:{line_number}` | ✅ Implemented |
| FR_002 | {Another function} | SPEC_FR_002 | `{file_path}:{line_number}` | ✅ Implemented |

### SPEC_FR_001: {Specification name}

- Preconditions / postconditions: {as far as observable}
- Behavior (normal case): {what happens for an input and what is returned}
- Input conditions, errors, boundary values: {what can be read from the code}
- Acceptance criteria: Given {precondition}, When {operation}, Then {observable result}

### Non-Functional Specifications (as far as observable)

Write non-functional characteristics as specifications per requirement ID too: only externally observable behavior
and measurement conditions, never how it is achieved. Move the target values into the Requirement's NFRs when you
write the PRD.

### SPEC_NFR_001: {Specification name} (provisional requirement ID: NFR_001)

| Field | Content |
|-------|---------|
| Observable behavior | {Current performance, reliability, etc. that can be observed} |
| Measurement conditions | {Load, data volume, environment; "not measured" when unknown} |

### Known Gaps or Inconsistencies

- **Gap-001**: {Describe any missing functionality or inconsistencies}
- **Gap-002**: ...

## Operations (Public Interface)

| Operation | Provisional requirement ID | Input | Output | Errors |
|-----------|----------------------------|-------|--------|--------|
| {Public operation or endpoint extracted from code} | FR_001 | {Input items} | {Output items} | {Kinds of error} |

For internal boundaries that other code depends on, list only the boundary and the contract it offers (input, output,
errors) in the same table. Do not list the files or components behind the boundary.

## Data Items

{When applicable: language-independent logical data items (name, meaning, required, constraints). Do not write schemas or types}

## Behavior and Data Flow

**Externally observable flow only**: the entry points that accept input, the transformation the feature is
required to perform, the external calls and side effects it makes, and what it returns. The internal call
sequence between private components is not observable behavior — it stays in the ticket's design draft.

```mermaid
sequenceDiagram
    participant Caller
    participant Feature as {FEATURE_NAME}
    participant External as {External dependency}
    Caller ->> Feature: {input}
    Feature ->> External: {call or side effect}
    Feature -->> Caller: {output}
```

{Prose description of the flow, when a diagram adds nothing}

> "How it is built" is not recorded in this specification: dependencies, the architecture pattern and key files belong
> to the ticket's design draft and are discarded with it. Only a **decision** about the structure persists, appended to
> `adr/{feature-name}.md` by `/task-cleanup`. Constraints to respect, such as an external service, go in the PRD as
> design constraints (DC). See "Reverse-Engineered Analysis — What Persists and What Does Not" in the `plan-refactor` skill.

---

**Next Steps:**
1. Review this reverse-engineered specification for accuracy
2. Add missing requirements
3. Proceed to design draft creation or refactoring planning
