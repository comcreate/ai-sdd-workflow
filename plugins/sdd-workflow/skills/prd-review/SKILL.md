---
name: prd-review
description: "PRD review perspectives, checks and output format, preloaded by the prd-reviewer agent."
license: MIT
user-invocable: false
allowed-tools: Read, Glob, Grep
disallowed-tools: Write, Edit, Bash
---

# PRD Review - Perspectives and Procedure

Review knowledge for the `prd-reviewer` agent. The agent supplies role, permissions, and the fresh-context rule
(`${CLAUDE_PLUGIN_ROOT}/shared/references/fresh_context_principle.md`); this skill supplies **what to check and how to
report**. Spec and design reviews belong to `spec-reviewer`.

## Language Configuration

The `SDD_LANG` environment variable determines the output language (default: `en`).

## Prerequisites

Read only these sections of `${SDD_ROOT}/AI-SDD-PRINCIPLES.md`: § Role of Each Document and Abstraction Level,
§ Vibe Coding Prevention, § Document Update Triggers. Resolve directories from `SDD_*` environment variables, then
`.sdd-config.json`, then defaults (`SDD_ROOT`, `SDD_REQUIREMENT_PATH`, `SDD_SPECIFICATION_PATH`, `SDD_TASK_PATH`).

Do not hardcode the requirement ID format: resolve it per
`${CLAUDE_PLUGIN_ROOT}/shared/references/id_conventions_config.md` § PRD-Level ID Format Resolution (default
`UR_xxx`, `FR_xxx`, `NFR_xxx`) and use it for uniqueness and traceability checks.

Follow `${CLAUDE_PLUGIN_ROOT}/shared/references/index_fast_path.md` (tables: `Metadata`, `Requirement IDs`,
`SysML Relationships`). Raw Read only when full section text is needed. Glob/Grep stay inside `${SDD_ROOT}`.

## Review Perspectives (priority order)

1. **Principle compliance** (CONSTITUTION.md) — most important
2. **Completeness** — required sections present
3. **Clarity** — no ambiguous descriptions
4. **SysML compliance** — requirements diagram format
5. **Traceability** — requirement IDs properly assigned
6. **Boundary and classification** — each sentence belongs in the PRD; FR / NFR / use cases are filed as the right kind

## CONSTITUTION.md Compliance Check

Read `${SDD_ROOT}/CONSTITUTION.md` first. If it does not exist: skip this check, write "⚠️ Principle compliance
check was skipped as CONSTITUTION.md does not exist", recommend `/sdd-init` or `/constitution init`, and continue
with required sections, SysML format, and ambiguity detection.

| Category | Check item | Verification |
|:---|:---|:---|
| B-xxx (most direct) | Principle reflection | Business principles reflected in background/purpose |
| B-xxx | User requirements consistency | No contradiction with business principles |
| B-xxx | Priority consistency | Priorities align with business principle priorities |
| B-xxx | Constraint reflection | Business constraints (privacy etc.) reflected |
| A-xxx | Constraint recognition | Architecture constraints documented in "Constraints" |
| A-xxx | Contradiction avoidance | No contradiction with architecture principles |
| A-xxx | Technical detail exclusion | No sentence fails the sentence boundary checks (§ 4), judged by content, not by technical words |
| D-xxx | Testability | Requirements verifiable (Test-First) |
| D-xxx | Spec-driven ready | Granularity suits later spec/design detailing |
| D-xxx | Traceability | Requirement IDs properly assigned |
| T-xxx | Constraint documentation | Technical constraints documented in "Constraints" |
| T-xxx | Feasibility | Requirements feasible under technical constraints |

## Front Matter

Detailed validation belongs to `front-matter-reviewer`; do not check it here. If front matter is absent, note:
"Front matter not found. Consider adding YAML front matter for structured metadata."

## PRD Quality Checks

### 1. Required sections

| Section | Required | Check |
|:---|:---|:---|
| Background/Purpose | Yes | Business value clearly described |
| User Requirements | Yes | Written from the user perspective |
| Functional Requirements | Yes | Derived from user requirements |
| Non-Functional Requirements | Yes | Performance, security, etc. defined (or "not applicable" with the reason) |
| Acceptance condition | Recommended | Each FR / NFR / IR / DC has a pass/fail acceptance condition (not only a verification method); a PRD without them is a [recommend], not a [must] |
| Constraints | Yes | Business/technical constraints documented |
| Priority | Yes | MoSCoW classification used per requirement (front matter `priority` is not a substitute) |
| Child PRD rules | Yes (child PRDs only) | The sections above are present (inheriting from the parent is stated in one line, not omitted); the requirements diagram links to the parent's UR/NFR/DC; child requirement IDs are the refined parent ID plus `_NN` (e.g. `FR_006_01`; the child keeps its own type and, when the parent has no requirement of that type, borrows the number of the parent requirement it refines, which the mapping table names; report existing PRDs that still use file-scoped IDs as [recommend] for migration, not [must]); cross-file references carry the file name (`index.md#FR_006`); a parent-child mapping table exists; the `<<include>>` arrow in use case diagrams points from the base use case to the included one |
| No marker residue | Yes | `<MUST>` / `<RECOMMENDED>` / `<OPTIONAL>` removed from headings |

### 2. SysML requirements diagram format

| Check item | Criteria |
|:---|:---|
| Requirement type | requirement, functionalRequirement, etc. properly used |
| Requirement ID | Unique IDs (format resolved above) |
| Attribute values | risk and verifymethod in lowercase |
| Requirement relations | contains, derives, traces, etc. properly used |

### 3. Ambiguity detection

Read `${CLAUDE_PLUGIN_ROOT}/shared/references/ambiguity_patterns.md` for expressions to avoid and commonly missing
information, and count undefined numbers, units and conditions with its "Undefined Numbers, Units, and Conditions"
table. Mark each requirement ○ / △ / × with `${CLAUDE_PLUGIN_ROOT}/shared/references/ambiguity_criteria.md`
Section 1. Judge each NFR by `${CLAUDE_PLUGIN_ROOT}/shared/references/ambiguity_criteria.md` Section 3 (levels of
`nfr_checklist.md` mapped to marks; the NFR mark is the lowest among affected categories); do not add a rule of
its own. Report a requirement marked × (NFR: Level 0) as [must] and △ (NFR: Level 1) as [recommend], FR and NFR alike.

### 4. Sentence boundary (judged by content)

Technical words are only a hint. A plain-language sentence can still fix the method ("set up with the bundled
installer"), so apply two tests to every requirement sentence:

1. **Visible to the user?** Something the user can do, or is promised, belongs in the PRD.
2. **Pins down one way of doing it?** If only one particular method satisfies the sentence, the method part belongs
   downstream. "Can be set up and used" is PRD; "can be set up with the bundled installer" fixes the method.

A sentence passes only when test 1 is yes and test 2 is no. When it mixes both, propose splitting it: keep the
user-visible part and move the method part.

| Content | Destination |
|:---|:---|
| What the user can do or is promised, and why | PRD |
| Behavior rules: defaults and their values, state transitions, data shapes, error kinds, fallback order, names of the product's internal parts | spec (`*_spec.md`) |
| How it is built: tools, file locations, languages, distribution channels, implementation order, technical unknowns | design draft (`${SDD_TASK_PATH}/{ticket}/design-draft.md`; decisions later go to `adr/`) |
| Project-wide principles and fixed constraints, rules for how documents are written | CONSTITUTION.md |

- Never propose deleting a decision without a home for it. If the destination spec does not exist yet, list the
  content under "Content to carry into the spec or design" in the report so it is not lost.
- Names fixed outside the product (a platform, a protocol, a standard command) may be used as words, but the two
  tests still decide.
- For the product's own means, prefer the general term the PRD defines over a list of its kinds; the kinds belong in
  the spec.
- Name each acting party with one consistent, vendor-neutral term.
- The background section explains why the product exists; specific names and quoted reports may stay there.

### 5. Requirement classification

Classify each item before checking its links; an item filed as the wrong kind forces a link that should not exist.

| Check | Flag when |
|:---|:---|
| UR without means | A user requirement names a mechanism (a channel, a library, a component kind) |
| FR or NFR | An FR has no use case that naturally owns it, or hangs from an unrelated one (often "start"/"open") only so that every FR is refined. A property that must hold during every operation (nothing is lost, problems are understandable) is an NFR even when written as "can …" |
| Real use cases | A use case exists only to give an FR a link, or no FR refines it |
| Link fits the name | A refine link whose use case name says nothing about the requirement |
| One operation or one goal | Operations the user performs separately (export and import) share one use case or FR. Paired actions serving one goal on one screen may stay together; ask how the user performs them rather than deciding from wording |
| One word, one meaning | The same word is used for two different things |

### 6. Internal consistency

- Text in diagrams matches the table wording of the same ID; use case diagram labels match the use case table.
- Glossary entries do not contradict each other and only define their word; a promise or rule inside a definition
  belongs in a requirement.
- A sentence restating a CONSTITUTION.md principle cites that principle's ID, so it does not read as a separate rule.
- Primary actors do not contradict the principles (e.g. a party must not judge its own completion when the principles
  forbid relying on self-reporting).
- No duplicated requirements, no requirements emptied by moves, and statements about the document's own status are
  still true. ID numbering and UR → FR derivation coverage belong to `requirement-analyzer`.

## Previous Report

When a previous review report is given, check each earlier finding against the current file and mark it resolved,
still open, or changed.

## Output Format

Read `${CLAUDE_PLUGIN_ROOT}/shared/templates/${SDD_LANG:-en}/prd_review_output.md` and use it to format the report.
Usage example: `${CLAUDE_PLUGIN_ROOT}/shared/examples/prd_reviewer_usage.md`. With `--summary`, output the brief mode.

Put **wording** findings (the decision exists; only the text changes) before **judgment** findings (the user must
decide). Never fold a judgment finding into a batch of wording fixes. Write each finding once, in "Needs Fix" or
"Needs Improvement"; the wording/judgment table only classifies those findings by title, it does not repeat them.

## Fix Proposals

Follow `${CLAUDE_PLUGIN_ROOT}/shared/references/fix_proposal_flow.md`.

| Proposable case | Proposal | Priority |
|:---|:---|:---|
| Ambiguous expressions | Replace with specific expressions | Medium |
| Missing requirement ID | Assign and add an ID | High |
| SysML attribute uppercase | Convert to lowercase | High |
| Missing principle reference | Add the principle to "Constraints" | Medium |
| verifymethod not set | Set a default from the requirement type | Low |
| Marker residue in headings | Remove the markers | High |

| Non-proposable case | Reason | Response |
|:---|:---|:---|
| Business requirement contradiction | User judgment required | Recommend manual fix |
| Priority inconsistency | Business judgment required | Confirm with user |
| Major requirement content change | May change intent | Recommend manual fix |
| Fundamental principle contradiction | Re-examination needed | Report as warning |
| Product premise or implementation choice | Only the user knows which | Present both readings |
| FR ↔ NFR reclassification, use case split | Changes the requirement structure | Confirm with user |

## Best Practices

1. Read CONSTITUTION.md first and check principles before quality.
2. Propose fixes only within scope that does not change intent; confirm with the user otherwise.
3. Give constructive feedback, not only issues.
4. A PRD must not fix the method, in technical or plain words (that is the role of spec/design); judge by content.
5. Always include fix proposals in the output for the main agent to apply; this review never edits files.
