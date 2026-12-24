---
id: "prd-{feature-name}"
title: "{Feature Name}"
type: "prd"
status: "draft"
created: "YYYY-MM-DD"
updated: "YYYY-MM-DD"
depends-on: []
tags: []
category: ""
priority: "medium"
risk: "medium"
---

# Requirement (PRD and Requirements Definition) Template

This document is a template for creating a Requirement under `${SDD_REQUIREMENT_PATH}/`.
A Requirement **serves as both the PRD (product requirements document) and the requirements definition**. It holds
the user requirements (UR) and every requirement derived from them (functional, non-functional, interface, and
design constraints) in this one document. Do not copy requirement definitions into the Specification (no double bookkeeping).
The filename should be `{feature-name}.md`.

> **Note**: This template is a fallback for the plugin.
> When using in a project, customize it according to your project structure and
> save it as `${SDD_ROOT}/PRD_TEMPLATE.md`.

## ID System

| Prefix | Name | Level | Content |
|--------|------|-------|---------|
| `UR_xxx` | User requirement | User need | What the user wants to achieve (the user's point of view) |
| `FR_xxx` | Functional requirement | Requirement | A function the system provides |
| `NFR_xxx` | Non-functional requirement | Requirement | Quality (performance, security, reliability, ...) with a measurable target |
| `IR_xxx` | Interface requirement | Requirement | A requirement on the contact points with other systems and users |
| `DC_xxx` | Design constraint | Requirement | A constraint that must be respected (technology-selection constraints go here) |

Derive each functional requirement (FR) from a user requirement (UR) with `derives`, and write that UR in the FR's "Derived from" field. One UR may yield several FRs.
Only an FR has a "Derived from" field. NFR / IR / DC do not (show which requirement they apply to with `traces` in the requirements diagram).

```
UR_001 ──derives──> FR_001
       ──derives──> FR_002
NFR_001 ──traces──> FR_001
```

A requirement ID is the starting point of traceability to the Specification (e.g. `SPEC_FR_001`) and the Design.
Always use the `FR_001` form (underscore) and never `FR-001`.

## Difference from the Downstream Documents

| Document                               | SDD Phase              | Role and Focus                                                                            | Abstraction           | Persistence                                  |
|----------------------------------------|------------------------|-------------------------------------------------------------------------------------------|-----------------------|----------------------------------------------|
| `requirement/*.md` (this file)         | **Specify**            | **"What is needed" "Why"** - Defines user requirements (UR) and the requirements (FR / NFR / IR / DC). No technical details| Highest (Abstract)    | **Persistent**                               |
| `specification/{feature-name}_spec.md` | **Specify**            | **"How it behaves" "What to build"** - Defines observable behavior per requirement ID. No "how to build it"| High (Abstract)       | **Persistent**                               |
| `task/{ticket-number}/design-draft.md` | **Plan (Design)**      | **"How to implement"** - Concrete technical plan for one ticket                           | Medium-Low (Concrete) | **Temporary** - deleted after implementation |
| `adr/{feature-name}.md`                | **Implement & Review** | **"Why it was decided this way"** - Decisions, rationale, and rejected alternatives       | Medium                | **Persistent** (append-only)                 |

---

# {Feature Name} Requirements Specification `<MUST>`

## Overview `<MUST>`

Briefly describe the purpose and scope of this document.

## Background and Purpose `<MUST>`

State why this feature is needed (whose problem it solves) and the outcome it should achieve. Child PRDs keep this section too.
If the background is the same as the parent PRD's, say "inherits the background of the parent PRD (`index.md`)" and add one or two sentences on this feature's own purpose.

## Current Problems `<RECOMMENDED>`

Describe how things are now and what hurts. Add numbers or observed facts when you have them.

## Success Metrics `<RECOMMENDED>`

State the measures by which this feature counts as a success, in measurable form (e.g. steps to finish drop from 5 to 2).
The pass/fail of each requirement goes in its "Acceptance condition"; put only feature-level outcome metrics here.

## Stakeholders and Personas `<OPTIONAL>`

| Kind | Name | Interest / expectation |
|------|------|------------------------|
| User | {persona} | {what they want to achieve} |
| Stakeholder | {role} | {interest} |

## Release Scope `<OPTIONAL>`

State what the first release includes and what follows later. The rationale for priorities goes in 4.6.

---

# 1. How to Read Requirements Diagrams `<OPTIONAL>`

Omit this section when the readers are familiar with SysML requirements diagrams.

| Kind | Values | Meaning |
|------|--------|---------|
| Requirement type | `requirement` / `functionalRequirement` / `performanceRequirement` / `interfaceRequirement` / `designConstraint` | General / functional (`FR_xxx`) / non-functional (`NFR_xxx`) / interface (`IR_xxx`) / design constraint (`DC_xxx`) |
| Risk | `high` / `medium` / `low` | Business critical or hard to implement / important but replaceable / nice to have |
| Verification method | `analysis` / `test` / `demonstration` / `inspection` | Analysis / test / demonstration / inspection (review) |
| Relationship | `contains` / `derives` / `satisfies` / `verifies` / `refines` / `traces` | Containment / derivation (UR → FR) / satisfaction / verification / refinement / traceability |

---

# 2. Requirements List `<MUST>`

## 2.1. Use Case Diagram (Overview) `<RECOMMENDED>`

Overview diagram showing the relationship between main functions and actors.

```mermaid
graph TB
    subgraph "System Name"
        Actor1((Actor 1))
        Actor2((Actor 2))
        Func1[Function 1]
        Func2[Function 2]
        Func3[Function 3]
    end

    Actor1 --- Func1
    Actor1 --- Func2
    Actor2 --- Func3
    Func1 -.->|"&lt;&lt;include&gt;&gt;"| Func3
```

## 2.2. Use Case Diagram (Detailed) `<OPTIONAL>`

### {Function Category 1}

```mermaid
graph TB
    subgraph "Function Category 1"
        Actor((Actor))
        UseCase1[Use Case 1]
        UseCase2[Use Case 2]

        subgraph "Details"
            Detail1[Detail 1]
            Detail2[Detail 2]
        end
    end

    Actor --- UseCase1
    Actor --- UseCase2
    Detail1 -.->|"&lt;&lt;extend&gt;&gt;"| UseCase1
    Detail2 -.->|"&lt;&lt;extend&gt;&gt;"| UseCase1
```

## 2.3. Function List (Text Format) `<MUST>`

- Function Category 1
    - Sub-function 1-1
        - Detail 1-1-1
        - Detail 1-1-2
    - Sub-function 1-2
- Function Category 2
    - Sub-function 2-1

---

# 3. Requirements Diagram (SysML Requirements Diagram) `<MUST>`

## 3.1. Overall Requirements Diagram

```mermaid
requirementDiagram
    requirement SystemRequirement {
        id: REQ_001
        text: "Overall system requirement"
        risk: high
        verifymethod: demonstration
    }

    requirement CoreFunctionality {
        id: REQ_002
        text: "Core functionality requirements"
        risk: high
        verifymethod: demonstration
    }

    requirement Architecture {
        id: REQ_003
        text: "Architecture requirements"
        risk: high
        verifymethod: inspection
    }

    requirement Quality {
        id: REQ_004
        text: "Quality requirements (Non-functional)"
        risk: high
        verifymethod: test
    }

    functionalRequirement Function1 {
        id: FR_001
        text: "Functional requirement 1 description"
        risk: high
        verifymethod: test
    }

    functionalRequirement Function2 {
        id: FR_002
        text: "Functional requirement 2 description"
        risk: medium
        verifymethod: test
    }

    performanceRequirement Performance1 {
        id: NFR_001
        text: "Non-functional requirement 1 (e.g. Performance: p95 response time under X ms)"
        risk: high
        verifymethod: test
    }

    interfaceRequirement Interface1 {
        id: IR_001
        text: "Interface requirement 1"
        risk: high
        verifymethod: inspection
    }

    designConstraint Constraint1 {
        id: DC_001
        text: "Design constraint 1"
        risk: high
        verifymethod: inspection
    }

    SystemRequirement - contains -> CoreFunctionality
    SystemRequirement - contains -> Architecture
    SystemRequirement - contains -> Quality
    CoreFunctionality - contains -> Function1
    CoreFunctionality - contains -> Function2
    Quality - contains -> Performance1
    Architecture - contains -> Interface1
    Architecture - contains -> Constraint1
    Function1 - traces -> Interface1
    Performance1 - traces -> Function1
```

## 3.2. Major Subsystem Detail Diagrams `<OPTIONAL>`

### {Subsystem Name}

```mermaid
requirementDiagram
    requirement Subsystem {
        id: REQ_002
        text: "Subsystem requirement"
        risk: high
        verifymethod: demonstration
    }

    functionalRequirement SubFunction1 {
        id: FR_001_01
        text: "Sub-function 1"
        risk: high
        verifymethod: test
    }

    functionalRequirement SubFunction2 {
        id: FR_001_02
        text: "Sub-function 2"
        risk: medium
        verifymethod: test
    }

    Subsystem - contains -> SubFunction1
    Subsystem - contains -> SubFunction2
```

---

# 4. Detailed Description of Requirements `<MUST>`

Every requirement (FR / NFR / IR / DC) has an **acceptance condition**: the pass/fail criterion that tells whether the
requirement is satisfied. It is one to three lines. It is not the Specification's acceptance criteria (concrete
behavior scenarios written as Given / When / Then); those belong to the specification for the requirement ID.

## 4.1. User Requirements `<MUST>`

Describe what users want to achieve, from the user's point of view. Functional requirements (FR) derive from these.
When a child PRD's UR is the same as one in the parent PRD, state "inherits UR_00x of the parent PRD `index.md`" (do not omit the section).

### UR_001: {User Requirement Name}

{What the user wants to achieve}

## 4.2. Functional Requirements

### FR_001: {Functional Requirement Name}

**Derived from:** UR_001

{Detailed description of the function}

**Included functions:**

- FR_001_01: {Sub-function 1}
- FR_001_02: {Sub-function 2}

**Acceptance condition:** {Pass/fail criterion. e.g. a registered item appears in the list within 1 second}

**Verification method:** Test

### FR_002: {Functional Requirement Name}

**Derived from:** UR_001

{Detailed description of the function}

**Acceptance condition:** {Pass/fail criterion}

**Verification method:** Test

## 4.3. Non-Functional Requirements `<MUST>`

If no non-functional requirement applies, write "Not applicable" with the reason (do not omit the section).

<!--
Category: Performance / Security / Reliability / Scalability / Usability / Maintainability / Compatibility
State each target so a third party can judge pass/fail (number with unit, or named standard with version).
See nfr_checklist.md (shared/references) for the levels and examples.
-->

### NFR_001: {Non-Functional Requirement Name} (Category: {Performance, etc.})

{Detailed description and target values (with load/environment conditions and measurement method)}

**Acceptance condition:** {Pass/fail criterion written with the target and measurement conditions}

**Verification method:** Test

## 4.4. Interface Requirements `<OPTIONAL>`

### IR_001: {Interface Requirement Name}

{Detailed description of interface requirement}

**Acceptance condition:** {Pass/fail criterion}

**Verification method:** Inspection

## 4.5. Design Constraints `<OPTIONAL>`

### DC_001: {Design Constraint Name}

{Detailed description of design constraint. Technology-selection constraints go here (rationale and alternatives go in the ADR)}

**Acceptance condition:** {Criterion showing the constraint is respected}

**Verification method:** Inspection

## 4.6. Priority (MoSCoW) `<MUST>`

Give each requirement a priority and its reason (the Specification carries neither). Assign one of Must / Should / Could / Won't. The front matter `priority` is the priority of the whole PRD and does not replace this table.

| Requirement ID | Priority | Reason |
|----------------|----------|--------|
| FR_001 | Must | {reason} |

---

# 5. Constraints `<MUST>`

## 5.1. Technical Constraints

- Technical constraints

## 5.2. Business Constraints

- Business constraints (schedule, budget, etc.)

---

# 6. Assumptions `<OPTIONAL>`

- Prerequisites for this feature to work
- Dependent systems/features

---

# 7. Out of Scope `<OPTIONAL>`

The following are out of scope for this PRD:

- Items not included in this feature
- May be considered in the future but excluded for now

---

# 8. Glossary `<RECOMMENDED>`

> **Note**: If the glossary becomes large, consider managing it as a separate file (`glossary.md`).

| Term   | Definition   |
|--------|--------------|
| [Term] | [Definition] |

---

# Additional Rules for Child PRDs (when a parent PRD exists) `<OPTIONAL>`

> These are authoring rules for the generator, not PRD content. A child PRD with a parent must follow them, but never output this section (the rules, the quote) into the PRD itself. Only the results (parent-derived IDs, external reference nodes, the parent-child mapping table) appear in the PRD.

A child PRD placed under a category's `index.md` (the parent PRD) keeps all the required sections above (Background and Purpose / User Requirements / Functional Requirements / Non-Functional Requirements / Constraints / Priority).
Content identical to the parent may be written as one line, "inherits UR_00x of the parent PRD"; the section itself is still present.

1. **Draw the link to the parent in the requirements diagram**: show the parent's UR / NFR / DC as external reference nodes, and draw `FR - derives -> UR` and `constraint - traces -> requirement`. Do not leave it to prose only.
2. **Child IDs derive from the parent's ID; references carry the file name**: a child PRD's ID is the ID of the parent requirement it refines plus `_NN` (a two-digit serial unique under the same parent), for example `FR_006_01` for parent `FR_006`. A sub-requirement adds another `_NN` (`FR_006_01_01`). A child requirement keeps its own type (UR / FR / NFR / IR / DC). When the parent has no corresponding requirement of the same type, borrow the number of the parent requirement it refines (for example, a non-functional requirement refining parent `FR_006` is `NFR_006_01`). Keep the serial unique within the same prefix, and always state in the parent-child mapping table which parent requirement it refines. A reference across files always pairs the file name and ID, as in `index.md#FR_006`.
3. **Add a parent-child mapping table**: map each child requirement to the parent requirement it corresponds to.

| Child PRD requirement | Parent PRD requirement | Relation |
|-----------------------|------------------------|----------|
| FR_006_01 | `index.md#FR_006` | derives |

4. **Direction of inclusion**: in use case diagrams, the `<<include>>` arrow points from the base use case to the included use case.
5. **No technical detail**: judge by content, not by a word list. A requirement sentence stays in the PRD only if the user can see it and it does not pin down one way of doing it (the two tests of `prd-review` §4). Behavior rules go to the spec; how it is built goes to the design draft; project-wide principles go to CONSTITUTION.md.

---

# Section Requirement Legend

> Authoring aid. Do not output this section into the generated PRD.

| Marker          | Meaning     | Description                  |
|-----------------|-------------|------------------------------|
| `<MUST>`        | Required    | Must be included in all PRDs |
| `<RECOMMENDED>` | Recommended | Include whenever possible    |
| `<OPTIONAL>`    | Optional    | Include as needed            |

---

# Guidelines

> Authoring aid. Do not output this section into the generated PRD.

## What to Include

- ✅ Overview, purpose, current problems and success metrics
- ✅ Use case diagrams (overview and detailed)
- ✅ SysML requirements diagrams (requirementDiagram syntax)
- ✅ Detailed descriptions of user requirements (UR) and requirements (functional, non-functional, interface, design constraints), with an acceptance condition per requirement
- ✅ The ID system and derivation from UR to requirements
- ✅ Requirement relationships (contains, derives, satisfies, verifies, refines, traces)
- ✅ Constraints and assumptions
- ✅ Explicit out of scope
- ✅ Glossary

## What NOT to Include (→ Spec / Design Doc)

- ❌ Technical implementation details
- ❌ Architecture and module structure
- ❌ Technology stack selection
- ❌ API definitions and type definitions
- ❌ Database schema
- ❌ Any sentence that fails the two tests of `prd-review` §4 (not visible to the user, or pins down one way of doing it), whatever words it uses; send it to the spec, design draft or CONSTITUTION.md per that table

## Downstream Propagation Checklist for New Requirement IDs

When adding or renaming requirement IDs (FR/PR/IR/DC, etc.), ensure all of the following:

- [ ] IDs within the PRD remain in ascending order (`XX_001`, `XX_002`, ...)
- [ ] Added corresponding rows to the traceability table in the spec (requirement ID to specification ID; the specification ID is `SPEC_` + the requirement ID)
- [ ] Added corresponding rows to the traceability table in the design
- [ ] IDs follow the naming convention defined by the project (e.g., `FR_001`)
- [ ] Ran the requirement-analyzer agent to verify consistency
- [ ] Trace rows across all 3 layers (PRD / spec / design) are included in the same PR

---

# Customization Guidelines for Projects

When customizing this template for your project, update the following:

1. **Requirement ID naming convention**: Adjust to project conventions (if using prefixes other than REQ/FR/PR/IR/DC)
2. **Risk level classification**: Adjust to project's risk evaluation criteria
3. **Verification method classification**: Adjust to project's verification process
4. **Use case diagram style**: Adjust to project's actor and function structure
5. **Glossary management**: Decide whether to manage as separate file or include in PRD

---

**This Requirement serves as the source of truth for user requirements and requirements that AI agents reference during the Specify phase.**
