---
name: check-spec
description: "Check consistency between implementation code and abstract specifications (spec), detecting discrepancies"
argument-hint: "[feature-name] [--ticket <number>] [--full] [--ci]"
arguments: [feature-name]
license: MIT
user-invocable: true
allowed-tools: Read, Glob, Grep, AskUserQuestion, Agent, Bash(python3 "${CLAUDE_PLUGIN_ROOT}/skills/check-spec/scripts/find-spec-docs.py" *), Bash(python3 "${CLAUDE_PLUGIN_ROOT}/skills/check-spec/scripts/collect-changes.py" *)
disallowed-tools: Write, Edit
---

# Check Spec - Specification & Implementation Consistency Check

Verifies consistency between implementation code and the abstract specifications under
`${SDD_SPECIFICATION_PATH}/`, detecting discrepancies.

**Role**: This command specializes in **spec <-> implementation consistency checking** and in confirming that a
change stays within its approved plan. The spec is the persistent source of truth, so it is the **first-class
comparison baseline**. This skill is the **caller**: it confirms the scope (asking the user when needed), collects the
inputs, starts the read-only `impl-reviewer` agent in a **fresh context** (it never sees the implementation
conversation) and assembles its report. The judgments themselves (discrepancies, `impl-status` classification, literal
value drift, whether the change stays within the plan) are made by `impl-reviewer` with the preloaded `impl-review`
skill. **Document-level consistency** (PRD <-> spec, spec <-> adr) is handled by the `spec-reviewer` agent when called
with the `--full` option.

**Design drafts are optional**: the technical design document lives at
`${SDD_TASK_PATH}/{ticket-number}/design-draft.md` and is deleted once implementation completes.
When a draft exists it is used as an **auxiliary input** for details the spec cannot express
(module structure, technology stack). Its absence is the normal state and is never reported as a
problem.

**v4.x persistent design docs (`specification/*_design.md`)**: a project that started on AI-SDD v4.x may
still contain these. They **remain valid** — read them as **supplementary input, and treat their absence as
normal**. Do not create new ones (new technical design goes to `task/{ticket-number}/design-draft.md`), and
never report an existing one as a naming violation or propose deleting it; it may stay until its decisions
have been migrated to `adr/{feature}.md`.

## Prerequisites

**Read the following prerequisite references before execution:**

- `${CLAUDE_PLUGIN_ROOT}/shared/references/prerequisites_plugin_update.md` - Check for plugin updates
- `${CLAUDE_PLUGIN_ROOT}/shared/references/prerequisites_principles.md` - Read only these sections of the AI-SDD principles document (not the whole file): § Document Dependencies, § Consistency Checking, § Document Update Triggers, § Role of Each Document and Abstraction Level → 1. Requirement: PRD and Requirements Definition, § Role of Each Document and Abstraction Level → 2. Abstract Specification, § Role of Each Document and Abstraction Level → 3. Technical Design Document, § Role of Each Document and Abstraction Level → 4. Task Logs
- `${CLAUDE_PLUGIN_ROOT}/shared/references/prerequisites_directory_paths.md` - Resolve directory paths using `SDD_*` environment variables

### Document Dependencies

See `${CLAUDE_PLUGIN_ROOT}/shared/references/document_dependencies.md` for the document dependency chain and direction meaning.

### Language Configuration

Output templates are located under `templates/${SDD_LANG:-en}/` within this skill directory.
The `SDD_LANG` environment variable determines the language (default: `en`).

## Input

- `feature-name`: $feature-name

Full argument string: $ARGUMENTS

> **Fallback**: If the value above is empty, remains a literal `$` placeholder, or starts with `--`
> (a flag captured positionally), treat the argument as omitted and interpret the full argument
> string instead (e.g., `/check-spec --full` means all specs with the `--full` option).

| Argument       | Required | Description                                                                                                |
|:---------------|:---------|:-----------------------------------------------------------------------------------------------------------|
| `feature-name` | -        | Target feature name or path (e.g., `user-auth`, `auth/user-login`). If omitted, all specs are targeted     |

### Options

- `--ticket <number>`: Ticket whose design draft (`${SDD_TASK_PATH}/{ticket-number}/design-draft.md`) is used as
  the auxiliary design input. Both `--ticket <number>` and `--ticket=<number>` are accepted. Omit it when no
  ticket is in flight — see "Auxiliary design input" below for how a draft is otherwise selected
- `--full`: In addition to consistency checking, also runs quality review by the `spec-reviewer` agent
    - CONSTITUTION.md compliance check
    - Completeness, clarity, and SysML compliance check
    - Vague description detection
- `--ci`: CI/non-interactive mode. Skips the scope confirmation below and checks every spec when
  `feature-name` is omitted. This skill changes neither the implementation nor the documents (`disallowed-tools:
  Write, Edit`; only the scripts write the cache), so there is nothing else to confirm; the report is the same as in
  interactive mode. `--ci` never skips the review: when the review cannot run or could not be confirmed, the run ends
  with an error (see "Stopping"). With no ticket and no implementation log (nothing is under way, e.g. after
  `/task-cleanup`) the plan check is "not applicable", which is not an error

### Input Examples

- `/check-spec user-auth` — Consistency check only (default)
- `/check-spec --ci` — All specs, no scope confirmation (for CI)
- `/check-spec user-auth --ticket 123` — Consistency check with ticket 123's design draft as auxiliary input
- `/check-spec task-management --full` — Consistency check + quality review
- `/check-spec --full` — Comprehensive check for all specifications
- `/check-spec` — Without arguments, targets all specifications (consistency check only)

### Scope Confirmation for No-Argument Execution

**When executed without arguments, display the list of target files and ask for user confirmation before starting the process.**

**Reference**: `examples/scope_confirmation.md`

Replace placeholders with actual file names and counts.

**Post-confirmation behavior**:

- User approves -> Execute check on all files
- User cancels or specifies a particular file -> Re-execute with the specified scope

**`--ci` mode**: do not ask. Treat the full list as approved and proceed to Phase 1 directly.

## Processing Flow

**Optimized Execution Flow**:

**Phase 1: Shell Script** - Execute `python3 "${CLAUDE_PLUGIN_ROOT}/skills/check-spec/scripts/find-spec-docs.py" [feature-name] [--ticket <number>]` to scan specification documents.

This script:
1. Finds all spec documents under `${SDD_SPECIFICATION_PATH}/` in flat or hierarchical structure,
   with or without the `_spec` suffix (`{feature}.md` / `{feature}_spec.md`)
2. Selects the design drafts (`${SDD_TASK_PATH}/{ticket-number}/design-draft.md`) that belong to this run
   as an optional auxiliary input; an empty list is normal, not an error. Drafts of other tickets are
   **not** attached (see "Auxiliary design input" below)
3. Resolves each target spec's decision log under `${SDD_ADR_PATH}/` — the suffix-free `{feature}.md` and the
   legacy `{feature}-decisions.md`, at the same relative position as the spec (so
   `specification/auth/user-login.md` maps to `adr/auth/user-login.md`); when neither name exists, an adr whose
   front matter `depends-on` references the spec's ID. An empty result is normal, not an error
4. Generates file mapping JSON: per spec, its feature name, auxiliary design doc, `adr` documents and the
   attribution basis `adr_basis` (`name` / `depends-on` / `none`); plus the selected draft list, the
   selection basis `design_draft_scope`, any `unscoped_design_drafts`, and the flat `adr_documents` list
5. Exports environment variables to `$CLAUDE_ENV_FILE`:
   - `CHECK_SPEC_SPEC_FILES` - List of spec files (the comparison baseline)
   - `CHECK_SPEC_DESIGN_DRAFT_FILES` - List of selected design drafts (empty when none apply)
   - `CHECK_SPEC_DESIGN_DRAFT_SCOPE` - How the drafts were selected: `none` / `ticket` / `depends-on` /
     `sole-draft` / `unscoped`
   - `CHECK_SPEC_ADR_FILES` - List of the decision logs attributed to the target specs (empty when the
     features' decisions are not recorded yet). Input for the `--full` spec ↔ adr review
   - `CHECK_SPEC_MAPPING` - JSON mapping file

**File writes (declared scope)**: the two scripts are the only writers in this skill (Claude itself has no `Write` /
`Edit`). `find-spec-docs.py` writes just the regenerable scan cache under `${SDD_ROOT}/.cache/check-spec/`
(`spec_files.txt`, `design_draft_files.txt`, `adr_files.txt`, `file_mapping.json`) and appends the `CHECK_SPEC_*`
exports to `$CLAUDE_ENV_FILE`. `collect-changes.py` writes the change list and diff for the reviewer into the same
directory (`changed-files.txt`, `changes.diff`, `started-dirty.txt`, `started-dirty.diff`, `meta.json`). Both read only
the `SDD_*` configuration (`.sdd-config.json` and the environment) and git state to resolve paths and changes, and
never modify specs, design drafts, adr documents, the implementation or the git index. The cache is not committed.

**Phase 2: Claude (caller)** - Identify the targets, collect the inputs, start `impl-reviewer`, assemble the report

### 1. Identify Target Documents

Target the spec documents under `${SDD_SPECIFICATION_PATH}/`. Both flat and hierarchical
structures are supported, and the `_spec` suffix is optional in every case.

**For flat structure**:

- With argument -> Target `${CLAUDE_PROJECT_DIR}/${SDD_SPECIFICATION_PATH}/{argument}_spec.md` and
  `${CLAUDE_PROJECT_DIR}/${SDD_SPECIFICATION_PATH}/{argument}.md` (whichever exist)
- Without argument -> Target all spec `.md` files under
  `${CLAUDE_PROJECT_DIR}/${SDD_SPECIFICATION_PATH}/` (recursively)

**For hierarchical structure** (when argument contains `/`, or when specifying hierarchical path):

- Argument in `"{parent-feature}/{feature-name}"` format -> Target
  `${CLAUDE_PROJECT_DIR}/${SDD_SPECIFICATION_PATH}/{parent-feature}/{feature-name}_spec.md` or
  the suffix-free `.../{feature-name}.md`
- Argument is `"{parent-feature}"` only -> Target every spec `.md` file under
  `${CLAUDE_PROJECT_DIR}/${SDD_SPECIFICATION_PATH}/{parent-feature}/` (the parent's
  `index[_spec].md` and its child features)

**Naming convention**:

- **Under specification**: `_spec` suffix optional (`index.md`, `index_spec.md`,
  `{feature-name}.md`, or `{feature-name}_spec.md`)
- **Not a spec**: `{feature-name}_design.md` under specification is a v4.x persistent design doc.
  It is excluded from the spec list and read as supplementary input (see the mapping JSON). It is
  never a naming violation and is never proposed for deletion

**Auxiliary design input** (use only if present):

- `${CLAUDE_PROJECT_DIR}/${SDD_TASK_PATH}/{ticket-number}/design-draft.md` — the in-progress
  technical design draft. The filename is fixed and ticket-scoped, so it cannot be matched to a
  spec by name. Use **only the drafts listed in `CHECK_SPEC_DESIGN_DRAFT_FILES`**; never glob
  `${SDD_TASK_PATH}/` yourself, because another ticket's design would be mixed into the check
- The `design` field of each mapping entry — a v4.x persistent `{feature}_design.md`, when present

**Decision logs (`--full` only)**:

The `adr` field of each mapping entry, and the flat list in `CHECK_SPEC_ADR_FILES`, hold the decision logs
resolved for the target specs. They are **not** used by the spec ↔ implementation check; they are passed to the
`spec-reviewer` agent for the spec ↔ adr document review under `--full` (see step 6). An empty list is the
normal state for a feature whose decisions are not recorded yet, and is never reported as a discrepancy.

**How a draft is selected** (`design_draft_scope` in the mapping JSON):

| Scope         | Meaning                                                                                   | Action |
|:--------------|:------------------------------------------------------------------------------------------|:-------|
| `none`        | No draft exists — the normal state after implementation completes                          | Skip every design ↔ implementation check; report nothing |
| `ticket`      | `--ticket <number>` was given; only that ticket's draft is used                             | Use it as auxiliary input |
| `depends-on`  | The draft's front matter `depends-on` references a target spec's ID (`spec-*`)              | Use it as auxiliary input |
| `sole-draft`  | Exactly one draft exists project-wide, and its `depends-on` (if declared) does not exclude the target spec(s) | Use it as auxiliary input |
| `unscoped`    | Several drafts exist and none could be tied to this run; **none** were selected             | Treat the run as having no draft, and report the notice below |

For the `unscoped` case, report an Info-level notice listing `unscoped_design_drafts` and stating that the
design ↔ implementation checks were skipped; recommend re-running with `--ticket <number>` (or
`--ticket=<number>`) for the ticket under work. Do not read those drafts.

**Hierarchical structure input examples**:

- `/check-spec auth/user-login` — Check user-login feature under auth domain
- `/check-spec auth` — Check entire auth domain

### 2. Validate Front Matter

If documents contain YAML front matter, call the `front-matter-reviewer` agent to validate
(a new subagent, paths only — `${CLAUDE_PLUGIN_ROOT}/shared/references/fresh_context_principle.md` § Caller Rules).
Pass all target document paths (the specs, plus any auxiliary design doc).

**If agent delegation is unavailable in the current execution environment**, do not silently skip this
check or report it as completed. State explicitly in the output that front matter validation was not
performed and why, and list it as a manual review item for a human to run separately. In `--ci` mode, end the run
with an error after the report.

Put the front matter findings (including the `impl-status` finding) in the report. `impl-reviewer` reads each spec's
`impl-status` itself to classify unimplemented functions; if its classification and the front matter finding disagree,
print both and do not pick one.

### 3. Collect the Change List and Diff

The change list and the diff are what `impl-reviewer` (read-only: Read, Glob, Grep and, when configured, Serena's read-only lookups) reads to confirm that the change
stays within the approved plan. Only `collect-changes.py` can write them (this skill has no `Write` / `Edit`, and the
reviewer has no Bash).

1. **Resolve the ticket**: `--ticket <number>` when given; otherwise the ticket directory of the single design draft
   selected in step 1 (scope `ticket` / `depends-on` / `sole-draft`); otherwise none.
2. **Find the checklist**: when a ticket is known and `${CLAUDE_PROJECT_DIR}/${SDD_TASK_PATH}/{ticket-number}/checklist.md`
   exists, remember its path. Look only at that one path; never glob `${SDD_TASK_PATH}/`.
3. **Write**: run `python3 "${CLAUDE_PLUGIN_ROOT}/skills/check-spec/scripts/collect-changes.py" [--ticket <number>]
   [--checklist <path>]`. It reads the start commit recorded in the implementation log
   (`${SDD_TASK_PATH}/{ticket-number}/implementation_progress.md`) and writes `changed-files.txt`, `changes.diff`,
   `started-dirty.txt`, `started-dirty.diff` and `meta.json` under `${SDD_ROOT}/.cache/check-spec/`. It also decides which
   documents are the approved plan (`plan` in `meta.json`) and which are not, with the reason (`plan_excluded`); the rules
   are in `${CLAUDE_PLUGIN_ROOT}/shared/references/approved_plan.md`. Do not decide this yourself.
4. **Verify right before starting the reviewer**: run the same script with `--verify`. It re-reads the current commit and
   the work tree and records `verified` in `meta.json`. If `verified` is false:
    - `reason` is `head-changed` or `worktree-changed`: **write once more** (step 3), then `--verify` again. Never
      repeat this more than once.
    - `reason` is `base-missing`, `plan-missing` or `not-applicable`: do not rewrite; what is missing does not appear by
      rewriting. `not-applicable` means no ticket and no implementation log exist, so no implementation is under way
      (the normal state after `/task-cleanup`): start the reviewer as usual; the plan check is reported as not applicable.
    - Still false after the one rewrite: do not rewrite again. Start the reviewer anyway; it reports "could not be
      confirmed" with the `reason` and never treats the change as within the plan.
5. **Script failure** (non-zero exit or output that is not JSON, in the write or in the `--verify` step): the cache may
   still hold a `verified: true` from an earlier successful write, so never rely on it. Start the reviewer with
   `--plan-unverified` (it then reports the plan check as "could not be confirmed", reason `script-failure`, whatever
   `meta.json` says). State the error in the report, tell the user, and in `--ci` mode end the run with an error after
   the report (see "Stopping").

### 4. Start `impl-reviewer`

Start one new `impl-reviewer` subagent per target spec, each time as a **new run** (never resume a previous run;
`${CLAUDE_PLUGIN_ROOT}/shared/references/fresh_context_principle.md` § Caller Rules). Pass **paths and options only**:

1. The **spec path** from `CHECK_SPEC_SPEC_FILES` (and a v4.x persistent `{feature}_design.md` from the mapping, when present)
2. The **design draft paths** from `CHECK_SPEC_DESIGN_DRAFT_FILES` (none when the list is empty) and the
   other paths listed in `meta.json` `plan` (tasks.md, or the implementation log that holds the plan). Never pass a
   document that is only in `plan_excluded`
3. The **resolved path** of the cache directory (`${SDD_ROOT}/.cache/check-spec/` with the variable expanded; the
   reviewer cannot expand variables). It holds `meta.json`, which also names the checklist (`checklist`), the plan
   documents (`plan`, and `plan_excluded` for those not counted) and the implementation log (`log`)
4. `--lang <lang>` with the resolved `SDD_LANG` (`en` or `ja`; the reviewer cannot read environment variables)
5. `--skip-shared-checks` for every run after the first (whether the change stays within the plan, and the checklist,
   do not depend on the spec: they are judged once and merged)
6. `--plan-unverified` when step 5 of "Collect the Change List and Diff" applied

Never pass the implementation conversation, your own reading of the change, or any explanation of why the code was
written as it is. When there are no target specs, report "no target" (not an error) and start nothing.

**Stopping**: if a subagent cannot be started, do not review inline and do not skip the review silently. Say in the
output that the implementation review was not run and why; in `--ci` mode end the run with an error. When the report
contains "could not be confirmed" (`verified` was still false, or the script failed), print the report, tell the user which `reason` applies,
and in `--ci` mode end the run with an error: a change that could not be checked must not look checked.
**`not-applicable` is not such a case**: with no ticket and no implementation log there is nothing to check, so the plan
check is reported as "not applicable (not checked)" and `--ci` does not end with an error for it.

### 5. Discrepancy Classification

`impl-reviewer` classifies each finding as **Critical / Warning / Info** by impact (not by detection confidence) and
classifies "specified but not implemented" by the spec's `impl-status`. See the `impl-review` skill for the rules;
this skill only assembles the result. Always keep the **downgrade summary** (counts, even when zero) and the statement
that **adr ↔ implementation drift is not checked**.

### 6. Comprehensive Review (--full option only)

When the `--full` option is specified, the `spec-reviewer` agent is invoked to perform comprehensive review.

#### Agent Invocation (what to pass)

Invoke `spec-reviewer` per target spec, as a new subagent each time (`${CLAUDE_PLUGIN_ROOT}/shared/references/fresh_context_principle.md` § Caller Rules), with:

1. The **spec path** from `CHECK_SPEC_SPEC_FILES` (the review target)
2. The spec's **decision logs** — the entry's `adr` field in `CHECK_SPEC_MAPPING`, or the flat
   `CHECK_SPEC_ADR_FILES` list. Pass them explicitly so the agent reviews the same files this run resolved
   instead of re-globbing `${SDD_ADR_PATH}/`. When the list is empty, say so: the agent then records spec ↔ adr
   as **not applicable**, which is the correct result for a feature whose decisions are not recorded yet — not
   a finding, and not "consistent" either
3. `--summary` when the review is embedded in this skill's report

#### Review Content

| Check Item                      | Description                                                              |
|:--------------------------------|:-------------------------------------------------------------------------|
| **PRD <-> spec Traceability**   | Verify PRD requirements are covered in spec (warn when coverage < 80% or Not Covered ≥ 1; Partially count shown only; Covered/Partially/Not per `ambiguity_criteria.md`, NFR quantification per `nfr_checklist.md`) |
| **spec <-> adr Consistency**    | Verify the decision log's current (latest, non-superseded) decisions agree with the spec, that the spec does not rely on a superseded decision, and that spec-driving decisions are recorded at all. Document level only — adr <-> implementation drift stays out of scope, see Known Limitations |
| **CONSTITUTION.md Compliance**  | Verify compliance with project principles                                |
| **Completeness**                | Verify required sections (purpose, API, constraints, etc.) are present   |
| **Clarity**                     | Detect vague descriptions ("nice to have", "appropriately", etc.)        |
| **SysML Compliance**            | Verify requirement ID format (`UR_xxx` / `FR_xxx` / `NFR_xxx`; specification IDs are `SPEC_` + the requirement ID) and traceability are proper |

#### Execution Timing

- Executes after spec <-> implementation consistency check is complete
- Performs comprehensive review for target documents (PRD, spec, adr)
- Generates traceability matrix (PRD -> spec -> implementation correspondence)

#### Reporting the spec <-> adr Result

Report the agent's spec ↔ adr outcome in one of three states, never collapsing them:

| Outcome              | When                                                                     |
|:---------------------|:-------------------------------------------------------------------------|
| Consistent           | A decision log was reviewed and no disagreement was found                 |
| Inconsistent ({n})   | A decision log was reviewed and disagreements were found                  |
| Not applicable       | No decision log resolved for the feature — normal, and **not** consistent |

A fix for an inconsistency lands either in the spec, or in a **new appended** adr entry carrying a
`Supersedes` item that links the entry it replaces; `adr/` is append-only, so never edit or delete an existing
entry.

"Not applicable" here is scoped to the **decision log**: no `adr/{feature}.md` was resolved for this feature.
It does not claim the feature's decisions are unrecorded — in a project carried over from v4.x they may still
live in a persistent `specification/{feature}_design.md`. The `doc-consistency-checker` skill covers that case
as **spec ↔ design (v4.x legacy)** and calls the no-source-at-all case `not checked`; both vocabularies mean
"this area was not verified", so neither report may render it as `Consistent`.

**Note**: Comprehensive review requires additional execution time. For quick checks during development, run without
`--full`, and use `--full` before PR creation or for periodic checks.

### 7. Assemble the Report

Merge the `impl-reviewer` reports (one per spec; the plan-scope result is judged once), the front matter findings and,
with `--full`, the `spec-reviewer` summaries into one report. Do not re-judge or soften what the reviewer reported:
copy its findings, severities and "could not be confirmed" statements as they are, and add only the cross-references
this skill owns (scope confirmation result, selected design drafts and their selection basis, front matter, `--full`).

## Output

Use the `templates/${SDD_LANG:-en}/check_spec_output.md` template for the assembled report. The findings
sections follow `${CLAUDE_PLUGIN_ROOT}/shared/templates/${SDD_LANG:-en}/impl_review_output.md`, the format
`impl-reviewer` writes in.

## Check Execution Timing

| Timing                           | Recommended Action                         |
|:---------------------------------|:-------------------------------------------|
| **Before Implementation Start**  | Verify specification existence and content |
| **At Implementation Completion** | Verify consistency with specifications     |
| **Before PR Creation**           | Run as final verification                  |
| **Periodic Check**               | Prevent documentation obsolescence         |

## Serena MCP Integration (Optional)

If Serena MCP is enabled, high-precision consistency checking through semantic code analysis is possible. The comparison is
made by the `impl-reviewer` agent, so the symbol lookups are done there, with read-only tools only.

### Usage Conditions

- `serena` is configured in `.mcp.json`. The server must be named `serena`: the agent's tool list names the tools as
  `mcp__serena__find_symbol`, `mcp__serena__find_referencing_symbols` and `mcp__serena__get_symbols_overview`. A server
  under another name is not used (the check falls back to text search)
- Target language's Language Server is supported (30+ languages supported)

### Additional Features When Serena is Enabled

#### Symbol-Based Consistency Check

| Feature                    | Description                                                             |
|:---------------------------|:------------------------------------------------------------------------|
| `find_symbol`              | Search implementation code for APIs/functions documented in spec        |
| `find_referencing_symbols` | Understand usage locations of specific symbols to identify impact scope |
| `get_symbols_overview`     | List the symbols of a file to compare its structure with the spec        |

Serena's write-capable tools (replacing or inserting symbols, executing shell commands, writing memories) are **not**
in the agent's tool list on purpose: the check must not change the implementation.

#### Enhanced Check Items

1. **API Implementation Verification**: Verify functions/classes documented in spec are implemented via symbol search
2. **Signature Match**: Verify function argument/return types match spec
3. **Unused Code Detection**: Detect symbols implemented but not documented in spec
4. **Dependency Understanding**: Analyze reference relationships between modules

#### Additional Output When Using Serena

The reviewer writes it in the "Serena symbol analysis" section of its report (layout example:
`examples/serena_symbol_analysis.md`).

### Behavior When Serena is Not Configured

Even without Serena, consistency checking is performed using traditional text-based search (Grep/Glob).
Features are limited but work language-agnostically. The Serena tools simply do not exist for the agent, and their
absence is never reported as a finding.

## Known Limitations

- **adr ↔ implementation drift is not detected automatically**. From v5.0.0 design decisions persist in
  `${SDD_ADR_PATH}/{feature}.md`, but this skill compares the **spec** with the implementation. An adr entry
  the implementation no longer follows (a library replaced, a rejected alternative later adopted, a decision
  quietly reverted) is not reported — neither by default nor with `--full`, which reviews spec ↔ adr
  **document** consistency only, not adr ↔ code. The one partial exception is a literal value that an adr
  entry states **and** the spec repeats: that value is covered by the literal value consistency check.
- Always state this gap in the report (the output template carries a row for it) so the check's scope is
  never mistaken for "adr verified".
- To cover it manually, read the latest entries of `adr/{feature}.md` for the feature under change and
  confirm the implementation still follows them. When a decision no longer holds, **append** a new entry
  whose body carries a `Supersedes` item pointing at the old entry — `adr/` is append-only, so never edit
  or delete the superseded entry.

## Notes

- If specifications don't exist, recommend creating them with `/generate-spec` first
- A missing design draft is **not** a problem: it is the normal state after implementation completes.
  Never ask the user to create one, and never report its absence as a discrepancy
- Never widen the design input beyond `CHECK_SPEC_DESIGN_DRAFT_FILES`. When several tickets are in flight,
  reading every draft under `${SDD_TASK_PATH}/` makes another ticket's module structure look like a
  discrepancy in this one; ask for `--ticket <number>` instead
- If many discrepancies exist, major specification updates may be needed
- If implementation is correct and specs are outdated, update specifications
- If specifications are correct and implementation is wrong, fix implementation
- Detail that the spec deliberately omits (internal structure, private helpers) is out of scope:
  record it under "Implementation not documented in specs" only when it changes observable behavior
- Serena MCP stays optional: when it is configured, `impl-reviewer` uses its read-only symbol lookups (see "Serena MCP
  Integration"); without it the check works through text search on any language
