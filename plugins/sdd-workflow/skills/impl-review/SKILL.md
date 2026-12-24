---
name: impl-review
description: "Review perspectives for checking an implementation against its specs and plan, preloaded by the impl-reviewer agent."
license: MIT
user-invocable: false
allowed-tools: Read, Glob, Grep
disallowed-tools: Write, Edit, Bash
---

# Impl Review - Perspectives and Procedure

Review knowledge for the `impl-reviewer` agent. The agent supplies role, permissions and the fresh-context rule
(`${CLAUDE_PLUGIN_ROOT}/shared/references/fresh_context_principle.md`); this skill supplies **what to check and how to
report**. The spec is the persistent source of truth, so it is the first-class comparison baseline.

## Language Configuration

You cannot read environment variables. The output language is the `--lang <lang>` option the caller passes; without it,
use the `lang` value of `.sdd-config.json` (Read it), else `en`. Then read the output template
`${CLAUDE_PLUGIN_ROOT}/shared/templates/{lang}/impl_review_output.md`. The template writes paths as variables such as
`${SDD_SPECIFICATION_PATH}`: in the report, write the real paths (the ones you were passed, or resolved from
`.sdd-config.json`).

## Input (what the caller passes)

Paths only. Never rely on anything else the caller says about how or why the code was written.

| Item | Meaning |
|:--|:--|
| Spec path(s) | The abstract specs to compare against (the review targets) |
| Cache directory | The resolved path of the cache the caller wrote (default `.sdd/.cache/check-spec/`): `meta.json`, `changed-files.txt`, `changes.diff`, `started-dirty.txt`, `started-dirty.diff` written by `collect-changes.py` |
| Design draft path(s) | Auxiliary input, only when the caller lists one. A v4.x persistent `{feature}_design.md` is auxiliary input too. Never glob `${SDD_TASK_PATH}/` for drafts yourself |
| Checklist path | Only when `meta.json` has a `checklist` value |
| Options | `--lang <lang>`; `--summary`; `--skip-shared-checks` (skip Sections F and G: neither depends on the spec, so the caller has another run judge them once); `--plan-unverified` (the caller's `collect-changes.py` failed: Section F is "could not be confirmed" with reason `script-failure`, whatever `meta.json` says) |

Glob and Grep may search the project's source tree (the implementation is the object of review); never search outside
the project. If no spec path was passed, stop and report the missing input (see the fresh-context rule).

## Prerequisites

Read only these sections of the AI-SDD principles document (`AI-SDD-PRINCIPLES.md` under the SDD root; not the whole
file): § Document Dependencies, § Consistency Checking, § Role of Each Document and Abstraction Level. Resolve
directories from `.sdd-config.json` (Read it), then defaults (`.sdd`, `requirement`, `specification`, `adr`, `task`);
use the paths the caller passed first.

## Review Perspectives

1. spec ↔ implementation consistency (Sections A–E)
2. Whether the change stays within the approved plan (Section F)
3. Post-implementation checklist items that need reading (Section G)

If the spec list is empty, report "no target" and finish; it is a normal state, never an error.

## A. Load the spec

The spec states "what to build", not the technical detail of "how". Extract only what a spec can express:

| Item | Typical spec section |
|:--|:--|
| Public API (names, arguments, return values, CLI options, environment variables) | Operations list, I/O definitions |
| Data model (entities, fields, types, output structures) | Data item definitions, I/O definitions, glossary |
| Behavior per requirement ID (FR_xxx / NFR_xxx), branch conditions | Specifications per requirement ID (`SPEC_` IDs; legacy specs: Functional requirements), acceptance criteria, behavior diagrams |
| Constraints (explicitly excluded behavior, prerequisites) | Constraints that affect behavior |
| Literal values (thresholds, enum values, CHECK constraint values, durations) | Registry section, body text |

Only when a design draft (or a v4.x persistent design doc) was passed, also extract module structure, technology stack
and implementation approach. Without one, omit those items entirely and never report them as missing.

Literal value sources, in priority order: (1) the spec's registry table (`{value-id, value, unit,
source-requirement-id, section}`), (2) literal values in the spec body, (3) a design draft may refine a value but the
spec holds the authoritative value.

## B. Verify the implementation

Search for the code that corresponds to each spec item: APIs and functions, type definitions and data models, module
and file existence. Extract literal values from the implementation as well. Look in configuration files (`config.py`, `settings.py`, `*.toml`, `*.yaml`, `*.json`, `.env.example`), ORM CHECK
constraints and DB migrations (`CheckConstraint`, `CHECK (... IN (...))`), validation constraints (Pydantic
`Field(ge=..., le=...)`, zod, Bean Validation) and language enums and constants (`Enum`, `const`, `Literal[...]`, union
types). Only read-only tools are available: do not run the code or the tests.

**Serena MCP (optional)**: what you may use is decided by the `impl-reviewer` agent's `tools`, not by this skill's
`allowed-tools`. When Serena is configured as `serena`, you also have `find_symbol`,
`find_referencing_symbols` and `get_symbols_overview`. Use them for symbol-level verification: whether each API or
function documented in the spec is implemented (symbol search), whether argument and return types match the spec
(signature match), symbols implemented but not documented (unused-code detection), and how modules reference each
other (dependencies). When Serena is not configured, do the same with `Read` / `Glob` / `Grep`: the check works on
any language, with less precision. Never report a missing Serena as a finding. Report the symbol results in the
"Serena symbol analysis" section of the output template (layout example:
`${CLAUDE_PLUGIN_ROOT}/skills/check-spec/examples/serena_symbol_analysis.md`).

## C. Consistency check items

| Check target | Verification | Importance |
|:--|:--|:--|
| Public API | Names, arguments, return values, CLI options, environment variables match | High |
| Data model | Entities, fields, types, output structures match | High |
| Behavior | Observable behavior matches the spec per requirement ID | High |
| Functional requirements | Each `FR_xxx` (in a new-format spec, each `SPEC_FR_xxx` specification) is matched individually; a closing sentence like "all FRs are implemented" does not count. Show the matching implementation or its absence per ID | High |
| Non-functional requirements | Each `NFR_xxx` (`SPEC_NFR_xxx`) is matched individually in the same way | High |
| Literal values | Thresholds, enum values, constraint values match between spec and implementation | High |
| Constraints | The implementation stays within the spec's stated constraints | Medium |
| Module structure / technology stack | Only when a design draft was passed | Medium / Low |

### Unimplemented functions: classify by the spec's `impl-status`

A function the spec documents but the implementation lacks is not automatically a defect. Read the spec's `impl-status`
front matter field:

| Spec `impl-status` | Classification |
|:--|:--|
| `implemented` | **Critical** (regression: removed, or never matched the declared status) |
| `not-implemented` / `in-progress` | **Info** (expected: the spec intentionally precedes the implementation) |
| Missing | **Warning** (undecidable; counted in the downgrade summary) |

The branching applies only to "specified but missing". Public API, data model and behavior mismatches stay Critical
whatever `impl-status` says.

When the field is missing, recommend this sequence instead of an automatic fix: run `/recommend-front-matter` to list
the specs that lack it (it never writes a value), check for each whether its behavior is actually implemented, then
set `impl-status` by hand to match reality. Never describe the field as something a command fills in.

Front matter validity itself (and the `impl-status` finding of the front matter review) is the caller's job; use the
value you read from the spec.

### Downgrade summary (always emit, even when zero)

Findings downgraded from Critical because of `impl-status` were unconditional Critical in AI-SDD v4.x, and a v4-era
document set carries no `impl-status` at all. Always report: `Downgraded to Warning (impl-status absent): N` with the
specs lacking the field, and `Downgraded to Info (impl-status not-implemented / in-progress): N`. State that these N
findings are not resolved defects and are excluded from the Critical count.

## D. Literal value consistency

1. Build a value table: for each spec value, find the corresponding implementation value (and the design draft's, when
   passed), matching by value identifier, requirement ID or context (setting, column, enum name).
2. Normalize before comparing (`70%` = `0.7`, `15s` = `15000ms`); report in each layer's original notation.
3. A layer whose value differs from the spec is a **Warning**, with the drifting layer marked:

   ```
   [WARN] Value drift detected: rag_confidence_threshold
     spec: 0.7 (§4.1, NFR-AI-005)
     config.py: 0.6 ← drift
   ```

   Add a `design draft:` line only when a draft was passed.
4. Enumerations: compare the full member sets. A member present on one side only is a drift.
5. If a registry entry references a requirement ID, check that the ID appears in the PRD ↔ spec traceability table;
   report a missing ID as a Warning.

A value present in only one layer goes under "Implementation not documented in specs", not under drift.

## E. Classify the discrepancies

Severity is about impact, not detection confidence. How sure you are that a finding is real (confirmed by reading the
code, or inferred from indirect evidence) is a different axis from how much it matters (does it touch a public
interface, observable behavior or the data model, or stay inside an internal detail?). Do not substitute a confidence
label for the classification, and do not let findings default to one severity because your confidence happens to be
equal. A finding you are sure about can be low severity (an internal-only detail); one you are less sure about can be
Critical if, once confirmed, it touches a public interface or the data model.

- **Critical**: public API mismatch; specified function missing with `impl-status: implemented`; data model mismatch;
  behavior contradicting the spec.
- **Warning**: specified function missing with `impl-status` absent; literal value drift; a requirement ID missing from
  the traceability table; implementation exceeding a spec constraint; module structure mismatch (only with a design
  draft); classes or functions existing but undocumented; naming convention mismatch.
- **Info**: specified function missing with `impl-status` `not-implemented` / `in-progress`; minor technology stack
  differences; missing comments. adr ↔ implementation drift is outside this review's scope: always state that gap in
  the report (an adr is not verified here).

Detail the spec deliberately omits (internal structure, private helpers) is out of scope; record it under
"Implementation not documented in specs" only when it changes observable behavior.

## F. Does the change stay within the approved plan?

Skip this section when `--skip-shared-checks` was passed, and say so in the summary row. When `--plan-unverified` was
passed, report "could not be confirmed" with reason `script-failure` and skip the rest of this section. Otherwise read
`meta.json` in the cache directory first.

**`reason` is `not-applicable`**: there is no ticket and no implementation log, so no implementation is under way (the
normal state after the task files were cleaned up). Report the plan check as "not applicable (not checked)", never as
"within the plan" and never as "could not be confirmed". It is not a failure. Skip the rest of this section; Sections
A–E and G still run.

**`verified` is not true for another reason, or the file is missing**: report "could not be confirmed" with the
`reason` (`base-missing`, `plan-missing`, `head-changed`, `worktree-changed`, `script-failure`, or "meta.json missing").
Never treat the change as within the plan.
If `reason` is `base-missing`, no change list exists: say the start commit's record was not found. If `plan-missing`,
say that no approved plan was found (a design draft, or a plan recorded in the implementation log with its approval), and
list `plan_excluded` (path and reason) when it is not empty. Skip the rest of this section; Sections A–E and G still run.

**`verified` is true**: compare the change against the plan documents listed in `meta.json` `plan` and the
documents they reference. The script decides which documents are the plan: a design draft, or the implementation log's
"Approved Plan" (承認された計画) section, and tasks.md when it was made from that plan. When the log is the plan, only that
section of it is. Never judge from a document in `plan_excluded`; name it in the report with its reason.

| Source | Meaning | How to report |
|:--|:--|:--|
| `changed-files.txt`, `changes.diff` | Files and diff since the start commit (staged, unstaged and untracked included) | Match each changed file and each hunk to a task or a design item. A change with no counterpart is **outside the plan**: report it. A change where implementation and spec were both edited consistently is still outside the plan unless the plan names it |
| `meta.json` `plan`, `plan_excluded` and `log` paths, and the paths in the implementation log's "反映したファイル" / "Reflected files" entries under its stop-point section | Plan documents and the log are rewritten while implementing | Report them separately as "plan documents / implementation log updates". Do not call them outside the plan |
| `started-dirty.txt`, `started-dirty.diff` | Changes that were already uncommitted when the implementation started | Read them, report them separately as "uncommitted at start". Neither call them outside the plan nor treat them as within it; a human decides |
| A diff ending with a `[TRUNCATED ...]` marker | The diff exceeded the size limit | Report the cut-off range as "could not be confirmed" |

Spec files changed other than those named above are outside the plan: report them and let a human decide. Judge only
from the change, the plan and the documents they reference. Never accept an explanation of why a change was made.

## G. Post-implementation checklist (only when `meta.json` has `checklist`)

Skip this section when `--skip-shared-checks` was passed (another run judges it once). Otherwise read the checklist. For each item that can be judged by reading the code or the documents, give a verdict with
evidence (file and line). Items that need running something (tests, linters, scanners, build) are decided by
`run-checklist`, not here: list them as "not judged here (run `/run-checklist`)". Never tick or edit the checklist.

## Output

Use `${CLAUDE_PLUGIN_ROOT}/shared/templates/{lang}/impl_review_output.md`. Findings only, plus the "Checked sections" table (every section / requirement ID compared, consistent ones included): never apply fixes, and
give every fix proposal as a proposal for the caller and the human to decide. When the caller passes `--summary`,
shorten each finding to a line but keep the severity counts, the downgrade summary, the "Checked sections" table and Section F's status.
