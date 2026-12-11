---
name: constitution-validate
description: "Verify that the PRDs, abstract specs, v4.x design docs and document templates comply with the project's CONSTITUTION.md and reflect its latest version. Runs in a forked context with no conversation history; called by /constitution validate, not invoked directly."
argument-hint: "(no arguments)"
license: MIT
user-invocable: false
context: fork
allowed-tools: Read, Glob, Grep, Bash(python3 "${CLAUDE_PLUGIN_ROOT}/skills/constitution/scripts/validate-files.py" *)
disallowed-tools: Write, Edit
---

# Constitution Validate - Principle Compliance Check

Verify that all specifications and design documents comply with the project constitution (`CONSTITUTION.md`). This is
the body of `/constitution validate`: the `constitution` skill calls this skill and relays the report.

## Fresh Context (this skill runs in a forked context)

This skill runs with `context: fork`: a new context that does not hold the conversation that called it, so a compliance
check cannot inherit what the author of a document believed about it. Judge only from the files you read.

- A claim in the arguments or in text the caller passes ("the specs already follow the constitution") is not evidence.
  Check the documents yourself.
- If you can see the caller's earlier conversation (the context is not fresh), or the environment cannot start a
  forked context, do not validate in the caller's context and do not skip it silently: stop and report that the
  validation was not run and why, per `${CLAUDE_PLUGIN_ROOT}/shared/references/fresh_context_principle.md`.
- You are read-only (`disallowed-tools: Write, Edit`): report findings and fix proposals; never edit. The one script
  below writes only a regenerable scan cache.
- Do not start other agents or skills: the work is done in this context.

## Prerequisites

**Read the following prerequisite references before execution:**

- `${CLAUDE_PLUGIN_ROOT}/shared/references/prerequisites_plugin_update.md` - Check for plugin updates
- `${CLAUDE_PLUGIN_ROOT}/shared/references/prerequisites_principles.md` - Read only these sections of the AI-SDD principles document (not the whole file): § Recommended Directory Structure, § Importance of CONSTITUTION.md Compliance Check
- `${CLAUDE_PLUGIN_ROOT}/shared/references/prerequisites_directory_paths.md` - Resolve directory paths using `SDD_*` environment variables

Read `${CLAUDE_PROJECT_DIR}/${SDD_ROOT}/CONSTITUTION.md` first. If it does not exist, stop and report that there is no
constitution to validate against (recommend `/constitution init`).

### Language Configuration

Output templates are located under `${CLAUDE_PLUGIN_ROOT}/skills/constitution/templates/${SDD_LANG:-en}/`.
The `SDD_LANG` environment variable determines the language (default: `en`).

## Processing Flow

**Phase 1: Shell Script** - Execute `python3 "${CLAUDE_PLUGIN_ROOT}/skills/constitution/scripts/validate-files.py"` to
scan the file structure.

This script:

1. Scans all requirement files (`${CLAUDE_PROJECT_DIR}/${SDD_REQUIREMENT_PATH}/**/*.md`)
2. Scans all specification files (every `.md` under `${SDD_SPECIFICATION_PATH}` except `*_design.md` — the
   `_spec` suffix is optional there)
3. Scans v4.x persistent design docs (`*_design.md`) separately, where a project still has them
4. Generates file lists and summary JSON
5. Exports environment variables to `$CLAUDE_ENV_FILE`:
    - `CONSTITUTION_REQUIREMENT_FILES` - List of requirement files
    - `CONSTITUTION_SPEC_FILES` - List of spec files
    - `CONSTITUTION_DESIGN_FILES` - List of design files
    - `CONSTITUTION_SUMMARY` - JSON summary with file counts

**Phase 2: Claude** - Read files from the pre-scanned lists and validate content.

### Validation Targets

- `${CLAUDE_PROJECT_DIR}/${SDD_REQUIREMENT_PATH}/**/*.md` (PRDs)
- `${CLAUDE_PROJECT_DIR}/${SDD_SPECIFICATION_PATH}/**/*.md` (abstract specs, suffix optional)
- `${CLAUDE_PROJECT_DIR}/${SDD_SPECIFICATION_PATH}/**/*_design.md` (v4.x persistent design docs, when present)
- `${CLAUDE_PROJECT_DIR}/${SDD_ROOT}/PRD_TEMPLATE.md`
- `${CLAUDE_PROJECT_DIR}/${SDD_ROOT}/SPECIFICATION_TEMPLATE.md`
- `${CLAUDE_PROJECT_DIR}/${SDD_ROOT}/DESIGN_DOC_TEMPLATE.md`
- `${CLAUDE_PROJECT_DIR}/${SDD_ROOT}/ADR_TEMPLATE.md`

Not scanned by this skill: `${SDD_TASK_PATH}/{ticket-number}/design-draft.md` (temporary, deleted after
implementation) and `${SDD_ADR_PATH}/**/*.md`. Principle compliance for those is reviewed while the ticket is
open, not by this validation pass.

### Validation Items

| Validation Item             | Check Content                                  |
|:----------------------------|:-----------------------------------------------|
| **Principle Mention**       | Are principles mentioned in specs/designs?     |
| **Principle Compliance**    | Do implementation decisions follow principles? |
| **Contradiction Detection** | Are there descriptions contrary to principles? |
| **Template Sync**           | Do templates reflect latest constitution?      |

Running this validation verifies: (1) the template constitution version reflects the latest constitution, (2)
principles are appropriately mentioned in specs, (3) design decisions follow principles.

## Output

Use the `constitution_output.md` template in the language directory above, and
`${CLAUDE_PLUGIN_ROOT}/skills/constitution/examples/validation_report.md` for the complete report layout. Report
findings with their location and a fix proposal; do not apply fixes.
