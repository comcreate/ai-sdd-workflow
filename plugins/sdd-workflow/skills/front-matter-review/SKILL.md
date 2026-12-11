---
name: front-matter-review
description: "Validation procedure and checklists for YAML front matter in AI-SDD documents (common fields, per-type fields, ADR file-level supersede pointers, laws pointers, cross-reference integrity, id uniqueness) and the report format. Preloaded by the front-matter-reviewer agent through its skills field; not invoked directly."
license: MIT
user-invocable: false
allowed-tools: Read, Glob, Grep
disallowed-tools: Write, Edit, Bash
---

# Front Matter Review - Checklists and Procedure

Validation knowledge for the `front-matter-reviewer` agent. The agent supplies role, permissions, and the
fresh-context rule (`${CLAUDE_PLUGIN_ROOT}/shared/references/fresh_context_principle.md`); this skill supplies **what
to check and how to report**.

## Language Configuration

The `SDD_LANG` environment variable determines the output language (default: `en`).

## Prerequisites

Read `${CLAUDE_PLUGIN_ROOT}/shared/references/front_matter_reference.md` (schema, per-type fields, dependency
direction, status transitions, missing-front-matter policy). Also read the `version` field of
`${CLAUDE_PLUGIN_ROOT}/.claude-plugin/plugin.json`; its major component is the baseline for the `sdd-version`
generation check.

Resolve directories from `SDD_*` environment variables, then `.sdd-config.json`, then defaults (`SDD_ROOT`,
`SDD_REQUIREMENT_PATH`, `SDD_SPECIFICATION_PATH`, `SDD_ADR_PATH`, `SDD_TASK_PATH`, `SDD_LAWS_PATH`). Follow
`${CLAUDE_PLUGIN_ROOT}/shared/references/index_fast_path.md` (table: `Metadata`) for file discovery, but **always Read
the first 50 lines of each target**: format validation needs the raw YAML, so this is the one exception to the index
fast path. Glob/Grep stay inside `${SDD_ROOT}`.

## Procedure

### Step 1: Load targets

Read each target and extract the block between the opening and closing `---`. If none is found, report info "Front
matter not found. Consider adding YAML front matter for structured metadata." and skip the rest for that document.
Missing front matter is never an error.

### Step 2: Determine document type

From the `type` field, else from location (this mirrors `scripts/naming.py` `determine_type`, the single source of
truth):

- `${SDD_REQUIREMENT_DIR}/*.md` → `prd`
- `${SDD_SPECIFICATION_DIR}/*_design.md` → `design` (v4.x persistent design doc, still valid)
- `${SDD_SPECIFICATION_DIR}/*.md` (other names, suffix optional) → `spec`
- `${SDD_ADR_DIR}/*.md` → `adr` (`-decisions` suffix optional)
- `${SDD_TASK_DIR}/{ticket-number}/design-draft.md` → `design`
- `${SDD_TASK_DIR}/*.md` (other names) → `task` or `implementation-log`

If `type` conflicts with the location, report an **error**. v4.x persistent design docs remain valid supplementary
input: never report one as a naming violation or propose deleting it; validate it with the `design` checks.

### Step 3: Common checks (all documents)

| Check | Severity | Description |
|:---|:---|:---|
| Required fields | error | `id`, `title`, `type`, `status`, `created`, `updated` present |
| `id` format | warning | Pattern for the type (`prd-*`, `spec-*`, `design-*`, `adr-*`, `task-*`, `impl-*`) |
| `type` correctness | error | Matches the document location |
| `status` validity | warning | Allowed value for the type |
| `created` / `updated` format | warning | `YYYY-MM-DD` |
| `depends-on` direction | error | Upstream only (spec→prd, design→spec, adr→spec, task→design) |
| `sdd-version` presence | info | Absent: "generation unknown — predates the field's introduction". Never error or warning (every v4.x document lacks it). Do not silently drop it: `doc-consistency-checker` aggregates these |
| `sdd-version` format | warning | Semver string `"{major}.{minor}.{patch}"` |
| `sdd-version` generation | warning | Major lower than the plugin's major: may predate a breaking-change migration |

### Step 4: Type-specific checks

**PRD**: `priority` one of critical/high/medium/low (warning); `risk` one of high/medium/low (warning).

**Spec**: `sdd-phase` must be `"specify"` (warning); `impl-status` valid as for Design (warning); `laws-status`, if
present, one of none/drafted/approved/proven, absent means none (warning); `laws:` on a non-spec type is out of place
(warning); `laws` form is a list of `${SDD_ROOT}`-relative directory paths such as `laws/auth/user-login` (warning);
a `depends-on` value containing `/` or `.bend` is a laws pointer in the wrong field (error — laws are downstream).

**`impl-status` reality (Spec and Design)**: this review does not read code, so it cannot confirm that `impl-status`
matches the implementation. Whenever `impl-status` is `in-progress` or `implemented`, report one info row naming the
document and its `impl-status` value: "accuracy not verified; confirm with `/check-spec`". Report it even when every
other check passes, and do not ask the user instead.

**Design** (`task/{ticket}/design-draft.md` or v4.x `specification/*_design.md`): `sdd-phase` must be `"plan"`
(warning); `impl-status` one of not-implemented/in-progress/implemented (warning).

**ADR**: `sdd-phase` must be `"implement"` (warning); `status` must be `"approved"` — an entry is recorded after the
decision, never `draft`/`review`, and a reversal does not flip it to `deprecated` (warning); `depends-on` references the
recorded spec `"spec-*"` (error); `supersedes` (list) / `superseded-by` (single id) are `adr-*` ids of decision-log
**files**, omitted while the file is the live log (warning).

`supersedes` / `superseded-by` are **file-level only**: "this whole log replaced / was replaced by another" (feature
renamed, split, merged). An entry-level reversal belongs in the new entry's `Supersedes` item in the body (see
`AI-SDD-PRINCIPLES.md` § Architecture Decision Record → Entry Format). A front matter value pointing at an entry
heading or anchor is an **error**; recommend moving it into the new entry's body.

**Task**: `sdd-phase` must be `"tasks"` (warning). **Implementation log**: `sdd-phase` must be `"implement"` (warning).

### Step 5: Cross-reference checks (only with `--cross-ref`)

| Check | Severity | Description |
|:---|:---|:---|
| `id` uniqueness | error | No duplicate ids project-wide |
| `depends-on` integrity | error | Every referenced id exists |
| ADR supersede integrity | error | Each `adr-*` id resolves to an existing log file that carries the reverse pointer |
| Status consistency | warning | Downstream not `approved` while upstream is `draft`; ADR files exempt (always `approved`) |
| Status propagation | info | For every `depends-on` pair where the downstream is `approved` and the upstream's `updated` is later than the downstream's `updated`, report one info row naming both ids: the upstream changed after the downstream was approved, so the downstream may need review. Report it even when every other check passes |
| `laws:` directory exists | error | `${SDD_ROOT}/{element}` is an existing directory |
| `# spec:` matches | error | Leading lines of that directory's `LAWS.bend` carry `# spec: {this spec's id}` |
| `laws-status` matches files | warning | `approved`/`proven` without a well-formed `# approved:` line (`YYYY-MM-DD <approver> sha256:<12 hex>`), or `proven` without `PROOF.bend` |
| Orphan laws (reverse) | error | For each directory under `${SDD_LAWS_PATH}` with a `LAWS.bend`: its `# spec:` id resolves in the registry and that spec's `laws:` lists the directory; a missing `# spec:` line is an orphan |

Scanning: Glob all `.md` under `${SDD_REQUIREMENT_PATH}`, `${SDD_SPECIFICATION_PATH}`, `${SDD_ADR_PATH}` and
`${SDD_TASK_PATH}` — **`${SDD_ADR_PATH}` must be included**, or duplicate/missing ids in `adr/` are hidden and every
`adr-*` reference looks unresolvable. Grep `id:` lines, build the id → path registry, check `depends-on`, the
supersede pointers (file-level ids only) and duplicates. For laws, Glob `${SDD_LAWS_PATH}/**/LAWS.bend` and read only
the leading comment lines; look the `# spec:` id up in the registry and check that spec's `laws:`.

Scope of laws checks: Read/Glob/Grep only. Never compute the content hash or judge whether an approval line still
matches the law body — that belongs to the proof gate (`run-verification.py proof`, `--print-laws-hash`). Skip every
laws check silently when there is no `${SDD_LAWS_PATH}` directory and no spec declares `laws:`.

Without `--cross-ref`, skip project-wide checks to keep validation fast.

## Output Format

Read `${CLAUDE_PLUGIN_ROOT}/shared/templates/${SDD_LANG:-en}/front_matter_validation_report.md` and use it to format
the report. Include the severity definitions from
`${CLAUDE_PLUGIN_ROOT}/shared/references/validation_severity_levels.md` at the end. Usage example:
`${CLAUDE_PLUGIN_ROOT}/shared/examples/front_matter_reviewer_usage.md`.

## Notes

- Report issues constructively with clear recommendations.
- `impl-status` accuracy is always reported as info (see "`impl-status` reality" above), never as error.
- Confirm with the user (AskUserQuestion) when judgment is required.
