---
name: spec-review
description: "Review perspectives, traceability checks (PRD/spec/design/adr), detection patterns, fix proposal rules and output format for reviewing AI-SDD abstract specs and technical design drafts. Preloaded by the spec-reviewer agent through its skills field; not invoked directly."
license: MIT
user-invocable: false
allowed-tools: Read, Glob, Grep
disallowed-tools: Write, Edit, Bash
---

# Spec Review - Perspectives and Procedure

Review knowledge for the `spec-reviewer` agent. The agent supplies role, permissions, and the fresh-context
rule (`${CLAUDE_PLUGIN_ROOT}/shared/references/fresh_context_principle.md`); this skill supplies **what to check and
how to report**.

## Language Configuration

The `SDD_LANG` environment variable determines the output language (default: `en`).

## Prerequisites

Read only these sections of `${SDD_ROOT}/AI-SDD-PRINCIPLES.md` (not the whole file): § Role of Each Document and
Abstraction Level, § Document Dependencies, § Consistency Checking, § Vibe Coding Prevention. Open another section
only when a rule is in question. Resolve directories from `SDD_*` environment variables, then `.sdd-config.json`,
then defaults (`SDD_ROOT`, `SDD_REQUIREMENT_PATH`, `SDD_SPECIFICATION_PATH`, `SDD_ADR_PATH`, `SDD_TASK_PATH`).

PRD requirement IDs are not assumed hyphenated: resolve them per
`${CLAUDE_PLUGIN_ROOT}/shared/references/id_conventions_config.md` § PRD-Level ID Format Resolution (default
`UR_xxx`, `FR_xxx`, `NFR_xxx`). Spec-level IDs are `SPEC_` + the requirement ID (`SPEC_FR_001`; a split
specification gets an uppercase letter, `SPEC_FR_001_A`) per `id_conventions.spec`. A spec must not define
requirements (no requirement table; no `FR-001` form): requirement definitions live in the PRD. A legacy spec that still has
the hyphenated table is reported as a recommendation to migrate, not as an error.

Follow `${CLAUDE_PLUGIN_ROOT}/shared/references/index_fast_path.md` (tables: `Metadata`, `Requirement IDs`,
`Data Models`, `API Signatures`). Raw Read of a file only when full section text is needed.
The index fills `API Signatures` only from `GET /path`-style lines and `Data Models` only from typed code blocks. A
new-format spec lists operations and data items in tables, so these two index tables can be empty for it: that is
not a finding. Read the spec's operations list and data item definitions directly.

## Review Perspectives (priority order)

1. **Principle compliance** (CONSTITUTION.md) — most important
2. **Completeness** — required sections present
3. **Clarity** — no ambiguous descriptions
4. **Consistency** — inter-document consistency
5. **SysML compliance** — SysML elements used appropriately

The feature's decision log under `${SDD_ADR_PATH}` is read as the spec's counterpart; its own quality is not scored.
Glob/Grep stay inside `${SDD_ROOT}`.

## CONSTITUTION.md Compliance Check

Read `${SDD_ROOT}/CONSTITUTION.md` first. If it does not exist: skip this check, write "⚠️ Principle compliance check
was skipped as CONSTITUTION.md does not exist", recommend `/sdd-init` or `/constitution init`, and continue with the
other checks.

**For a spec (`*_spec.md`)** — architecture and development-method principles matter most:

| Category | Check item | Verification |
|:---|:---|:---|
| A-xxx (most important) | Architecture pattern compliance | Does the spec comply with the defined patterns? |
| A-xxx | Layer separation | Is it followed in module design? |
| A-xxx | Interface design | Does the API follow the interface principles? |
| A-xxx | Dependency direction | Does it comply? |
| D-xxx | Testability | Is the spec written in testable form (Test-First)? |
| D-xxx | Modularity | Appropriate modularity? |
| D-xxx | Requirement traceability | Are PRD requirement ID references appropriate? |
| B-xxx | Business logic reflection | Are business rules reflected? |
| B-xxx | Domain model | Does the data model reflect the business domain? |

**For a design draft (`design-draft.md`)** — technical constraints and architecture matter most:

| Category | Check item | Verification |
|:---|:---|:---|
| T-xxx (most important) | Technology selection | Complies with technical constraints? |
| T-xxx | Version constraints | Library version constraints followed? |
| T-xxx | Platform constraints | Complied with? |
| A-xxx | Architecture implementation | Complies with architecture principles? |
| A-xxx | Design pattern usage | Appropriately used? |
| A-xxx | Error handling policy | Complies with principles? |
| D-xxx | Test strategy | Appropriate (TDD/BDD)? |
| D-xxx | CI/CD consideration | Compatibility considered? |

## Document-Level Traceability Checks

### PRD ↔ spec

Verify every PRD requirement is covered by the spec. If no PRD exists, skip and note it.

1. Load the PRD (flat `${SDD_REQUIREMENT_PATH}/{feature}.md`, or hierarchical `{parent}/index.md` and
   `{parent}/{child}.md`).
2. Extract all requirement IDs (UR/FR/NFR/IR/DC) — all of them are the denominator. If the PRD has no NFR of its own
   and refers to a parent PRD, judge NFR coverage against the parent's NFRs.
3. Search how each ID is addressed in the spec.
4. Classify coverage with the same tests as `${CLAUDE_PLUGIN_ROOT}/shared/references/ambiguity_criteria.md`
   (Section 1 for FR/UR, Section 3 for NFR) applied to the **spec**. Apply only applicable items (target,
   inputs/outputs, error behavior, boundary conditions, completion criteria); when unsure choose the lower status.
   Judge only NFR items the PRD states; Covered never requires all seven categories.
   - 🟢 **Covered**: every applicable item stated (○). NFR: affected category at `nfr_checklist.md` Level 2 or higher
     (several categories: judge by the lowest level).
   - 🟡 **Partially Covered**: related description exists but an applicable item is missing/vague (△). NFR: Level 1.
   - 🔴 **Not Covered**: no description or only the topic named (×). NFR: Level 0.
   Weakened verification methods and delegation by link follow `ambiguity_criteria.md` Section 1. This is a
   traceability judgment, not the `/clarify` clarity score.
5. Coverage rate = `(Covered + Partially Covered) / Total × 100%` (reference only). Always show it with the
   Partially Covered count and the Covered-only rate (`Covered / Total × 100%`).
6. Warn only if coverage is below 80% or Not Covered is 1 or more. Summary row 🟢 when ≥ 80% and Not Covered is 0;
   otherwise 🔴.

| Check target | Verification | Importance |
|:---|:---|:---|
| Requirement ID mapping | Every PRD requirement ID appears in the spec's requirement-to-specification map with a `SPEC_` ID derived from it (only a design constraint DC may be marked "Requirement only"; an FR / NFR / IR without a `SPEC_` ID is a gap: FR in the functional specifications, NFR in the non-functional specifications, IR in the operations list), and each specification section exists. Exception: a reverse-engineered spec from `plan-refactor` (tag `reverse-engineered`) has no PRD yet, so its requirement IDs are provisional and a missing PRD mapping is not a finding; its NFR specifications state only observable behavior and measurement conditions, so do not ask them for a target or acceptance criteria (the target is set when the PRD is written) | High |
| Specification fields | Judged per requirement type. FR specification: preconditions/postconditions, normal behavior, input conditions, error behavior, boundary values and acceptance criteria (state transitions only when the feature has state). NFR specification: observable behavior, target, measurement conditions and acceptance criteria. IR specification (a row of the operations list): input, output and errors. Do not ask an NFR or IR specification for the FR fields | High |
| Spec stays in its layer | No requirement definition (FR/NFR table, priority, rationale), no language-specific type, no code snippet, no file/class-bound API table, no "how it is achieved" for an NFR | High |
| Functional requirement coverage | Observable behavior for each PRD FR documented (not the implementation approach) | High |
| NFR reflection | Each NFR quantified (`nfr_checklist.md` Level 2+); missing measurement method (Level 2 vs 3) is a suggestion only | Medium |
| Coverage threshold | ≥ 80%, Not Covered = 0 | High |
| Terminology consistency | Same terms in PRD and spec | Low |

### spec ↔ design

Applies when the target is a design document (`${SDD_TASK_PATH}/{ticket}/design-draft.md`, or a v4.x persistent
`${SDD_SPECIFICATION_PATH}/{feature}_design.md`). The draft is temporary, so its absence is normal: when the target
is a spec and no design exists, skip and note "not applicable" (not a finding).

Procedure: load the spec (from the draft's `depends-on` `spec-*`, or the ticket's task log; flat
`{feature}_spec.md` / suffixless `{feature}.md`, hierarchical `index_spec.md` / `{child}_spec.md`), extract APIs, data
models, functional requirements, constraints, find each in the design, and verify there is no contradiction.

| Check target | Verification | Importance |
|:---|:---|:---|
| API definition detailing | Each spec operation (name, input, output, errors) is detailed in the design's interface definition, which adds the typed signatures | High |
| Data definition consistency | Each spec data item (name, meaning, required, constraints) matches the design's data model, which adds the types | High |
| Constraint consideration | Spec constraints considered | Medium |
| Functional requirement implementation approach | Documented in design | High |
| Terminology consistency | Same terms | Low |

### spec ↔ adr

Verify the design decisions behind spec behavior are recorded in `${SDD_ADR_PATH}/{feature}.md` and no recorded
decision contradicts the spec. Applies when the target is a spec. `adr/` is **append-only**: the current decision is
the **latest** entry on a topic; a reversal is a new entry carrying `- **Supersedes**:` that links the replaced entry.
A feature with no decision log is normal: skip and note "not applicable".

1. Locate the log: caller-supplied adr paths first; otherwise Glob `${SDD_ADR_PATH}` for `{feature}.md`,
   `{parent}/{child}.md` and legacy `-decisions` forms; else an adr whose front matter `depends-on` references the
   spec's ID. Nothing resolves → skip.
2. Read entries in file order (`## YYYY-MM-DD {title}` with `Decision`, `Rationale`, `Rejected alternatives`,
   optional `Supersedes`).
3. Separate current from history: an entry named by a later `Supersedes` is history. Never read it as in force.
4. Map each spec statement that rests on a design decision to its entry.
5. Report where a current decision and the spec disagree, and where a spec statement is justified only by a
   superseded decision.

| Check target | Verification | Importance |
|:---|:---|:---|
| Decision coverage | Decision behind each spec behavior is recorded | Medium |
| Decision ↔ spec consistency | Current decision agrees with the spec | High |
| Superseded decision reliance | Spec does not rely on a superseded entry | High |
| Referenced spec elements still exist | Entries reference APIs/models/IDs that still exist | Medium |
| Entry format | Required items present | Low |
| Terminology consistency | Same terms | Low |

**Fix proposals for adr findings**: resolve on one side only. Spec out of date → propose the spec edit. Decision has
moved on → propose **appending a new entry** at the end of the same adr file with a `- **Supersedes**:` item linking
the superseded heading anchor and stating the change in one line. Never propose editing or deleting an existing
entry, never record the reversal in front matter (`supersedes` / `superseded-by` there are file-level only), and
never propose flipping an adr's `status`.

`doc-consistency-checker` does its own document-level spec ↔ adr check but is `user-invocable: false`; this agent is
the path a user reaches through `/check-spec --full`. Neither compares adr entries against code.

## Front Matter

Detailed front matter validation belongs to the `front-matter-reviewer` agent; do not check it here. If front matter
is absent, note: "Front matter not found. Consider adding YAML front matter for structured metadata."

## Structure Review Perspectives

### Abstract specification (`*_spec.md`)

Flat (`{feature}_spec.md`) and hierarchical (`{parent}/index_spec.md`, `{parent}/{child}_spec.md`) layouts are valid.

| Check item | Criteria |
|:---|:---|
| Background | Why the feature is needed |
| Overview | What it achieves |
| Requirement-to-specification map | Every PRD requirement ID is mapped to a `SPEC_` ID (DC only may be marked "Requirement only") |
| Specifications per requirement ID | Behavior, input conditions, errors, boundary values and acceptance criteria are stated |
| Operations | Public operations defined by name, input, output and errors |
| Data items | Logical data items defined when the feature has data (optional section) |
| No technical details | Implementation details excluded; no requirement definitions, typed definitions or code snippets |
| PRD mapping | Mapping to requirement IDs is clear |
| Hierarchical structure | `index_spec.md` has the parent overview |
| No marker residue | `<MUST>` / `<RECOMMENDED>` / `<OPTIONAL>` removed from headings |

### Technical design (`task/{ticket}/design-draft.md`)

Temporary, ticket-scoped, deleted after implementation once decisions are appended to `adr/{feature}.md`; a feature
with no draft is the normal steady state.

| Check item | Criteria |
|:---|:---|
| Implementation status | Current status documented |
| Design goals | Technical goals clear |
| Technology stack | Technologies and rationale documented |
| Architecture | System structure diagrammed |
| Design decisions | Decisions and rationale documented, with the rejected alternatives a later adr entry needs |
| Spec consistency | Consistent with the abstract spec |
| Ticket scope | Stays within its ticket and references the spec via `depends-on` |
| No marker residue | Markers removed from headings |

**v4.x persistent design docs (`specification/*_design.md`)** remain valid supplementary input and their absence is
normal. Never report one as a naming violation or propose deleting it; do not create new ones. Review with the same
items minus Ticket Scope; for hierarchical forms also check `index_design.md` carries the parent design overview.

## Ambiguity and Links

- Read `${CLAUDE_PLUGIN_ROOT}/shared/references/ambiguity_patterns.md` for expressions to avoid and commonly missing
  information.
- Read `${CLAUDE_PLUGIN_ROOT}/shared/references/document_link_convention.md` for link format conventions.

## Output Format

Read `${CLAUDE_PLUGIN_ROOT}/shared/templates/${SDD_LANG:-en}/spec_review_output.md` and use it to format the report.
Output example: `${CLAUDE_PLUGIN_ROOT}/shared/examples/spec_reviewer_usage.md`.

## Fix Proposals

Follow `${CLAUDE_PLUGIN_ROOT}/shared/references/fix_proposal_flow.md`.

| Proposable case | Proposal | Priority |
|:---|:---|:---|
| Interface naming inconsistency | Rename to comply with conventions | High |
| Missing type annotations | Add annotations | Medium |
| Incorrect architecture layer | Move to the appropriate layer | High |
| Missing error handling | Add handling per principles | Medium |
| Missing test considerations | Add test strategy section | Low |
| Marker residue in headings | Remove the markers | High |

| Non-proposable case | Reason | Response |
|:---|:---|:---|
| Architecture redesign needed | Major structural change | Recommend manual fix |
| Technology selection change | Project-wide impact | Confirm with user |
| Business logic change | May change intent | Recommend manual fix |
| Fundamental principle contradiction | Spec re-examination needed | Report as warning |

## Best Practices

1. Read CONSTITUTION.md first; check principles before quality.
2. Review in order PRD → spec → design → adr; prioritize consistency with upstream documents.
3. Propose fixes only within scope that does not change intent; confirm with the user otherwise.
4. Give constructive feedback, point out good practices, and prioritize fixes.
5. Implementation details are acceptable only in technical design documents.
6. If the spec does not exist, prompt its creation.
7. Always include fix proposals in the output for the main agent to apply; this review never edits files.
