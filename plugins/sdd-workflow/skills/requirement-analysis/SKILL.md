---
name: requirement-analysis
description: "Procedures for SysML requirements analysis in AI-SDD: requirement proposals (ID assignment, risk, verification method), gap analysis, traceability verification, ID numbering validation, impact analysis, and the report format. Preloaded by the requirement-analyzer agent through its skills field; not invoked directly."
license: MIT
user-invocable: false
allowed-tools: Read, Glob, Grep
disallowed-tools: Write, Edit, Bash
---

# Requirement Analysis - Procedures

Analysis knowledge for the `requirement-analyzer` agent. The agent supplies role, permissions, and the fresh-context
rule (`${CLAUDE_PLUGIN_ROOT}/shared/references/fresh_context_principle.md`); this skill supplies **what to analyze and
how to report**. This work outputs proposals only; the main agent applies changes.

## Language Configuration

The `SDD_LANG` environment variable determines the output language (default: `en`).

## Prerequisites

Read only these sections of `${SDD_ROOT}/AI-SDD-PRINCIPLES.md`: § Project Configuration File, § Role of Each
Document and Abstraction Level. Resolve directories from `SDD_*` environment variables, then `.sdd-config.json`, then
defaults (`SDD_ROOT`, `SDD_REQUIREMENT_PATH`, `SDD_SPECIFICATION_PATH`, `SDD_TASK_PATH`). Follow
`${CLAUDE_PLUGIN_ROOT}/shared/references/index_fast_path.md` (tables: `Requirement IDs`, `SysML Relationships`,
`Metadata`). Directory layouts (flat and hierarchical): `${CLAUDE_PLUGIN_ROOT}/shared/references/directory_structure.md`.

Theory and notation references (read when needed):

- `${CLAUDE_PLUGIN_ROOT}/shared/references/sysml_requirements_theory.md`
- `${CLAUDE_PLUGIN_ROOT}/skills/generate-requirements-diagram/references/requirements_diagram_components.md`
- `${CLAUDE_PLUGIN_ROOT}/skills/generate-requirements-diagram/references/mermaid_requirement_diagram.md` (attribute values must be lowercase)

Exploration scope: Glob/Grep stay inside `${SDD_ROOT}`. Exception: `--trace` searches source code, excluding
`node_modules`, `.git`, `dist`, `build`, `.next`, `.cache`, `vendor`, `__pycache__`.

## Modes

| Option | Mode |
|:---|:---|
| `--analyze` | Requirement analysis (gap analysis, risk assessment); includes ID validation |
| `--trace` | Traceability verification against the implementation |
| `--impact <req_id>` | Impact analysis |
| `--add-requirement` | Interactive requirement addition (proposal only) |
| `--validate-ids` | ID numbering validation only |

## 1. Requirement Proposals

For a new feature or change request: select the requirement type, assign a unique ID following the existing system,
set risk and verification method, define relationships (contains, derives, traces), and output the proposed Mermaid
diagram update. Verify the Mermaid notation (especially lowercase attribute values).

ID assignment (3-digit zero-padded): top-level `REQ_XXX`, functional `FR_XXX`, non-functional `NFR_XXX` (category per
`${CLAUDE_PLUGIN_ROOT}/shared/references/nfr_checklist.md`), interface `IR_XXX`, design constraint `DC_XXX`,
hierarchical `REQ_002_01` (two digits appended to the parent ID).

| Risk | Criteria |
|:---|:---|
| `high` | Business-critical, technically difficult, significant impact on other requirements |
| `medium` | Important but alternatives exist, moderate difficulty |
| `low` | Nice to have, easy, limited impact |

| Verification method | Applicable to |
|:---|:---|
| `test` | Functional and performance requirements |
| `inspection` | Interface requirements, design constraints |
| `analysis` | Non-functional requirements needing quantitative analysis |
| `demonstration` | Integrated system-wide requirements |

## 2. Requirement Analysis

Load the diagram, analyze hierarchy and relationships, identify missing or ambiguous requirements (gap analysis),
visualize dependencies, assess risk and priority, verify design-constraint consistency, then structure the report.

## 3. Traceability Verification

Identify implementation files per requirement, unimplemented requirements, implementations that do not satisfy
requirements, and untested requirements. Methods: search files/directories from the requirement ID; Grep keywords and
reverse-look-up requirements from implementation files; compare functions verified in test files with requirements.

## 4. ID Numbering Validation

Always run as part of `--analyze`, or alone via `--validate-ids`.

1. **Resolve conventions**: use `id_conventions` regex patterns from `.sdd-config.json` if present (example:
   `${CLAUDE_PLUGIN_ROOT}/shared/references/id_conventions_config.md`); otherwise infer the dominant pattern from
   existing IDs and report deviations. For refined IDs (e.g. `FR-AI-002'` refining `FR_AI_002`) verify the numeric
   part matches the source requirement. A child PRD under a parent PRD derives its IDs from the parent requirement it
   refines (`FR_006` → `FR_006_01`, sub-requirement `FR_006_01_01`): check that the number part names an existing parent requirement
   (the child keeps its own type, so `NFR_006_01` may refine parent `FR_006`; the mapping table says which) and that
   the serial is unique under the same prefix. Judge ascending order and gaps within the same parent prefix, not across
   different parent numbers (`FR_002_01` followed by `FR_006_01` is not a gap).
2. **Collect IDs** from the target (and related spec/design documents when validating refined IDs).
3. **Validate**: naming convention; ascending numeric order within each document and section (report out-of-order
   sequences with a concrete move suggestion); numbering gaps (e.g. `001 → 003` with no `002`) unless a nearby comment
   explains them (intentional deprecation).
4. **Check stale IDs**: after a rename, Grep `${SDD_ROOT}` to ensure the old ID no longer remains.
5. **Report** file, line, found ID, expected pattern, and a concrete fix.

Severity: naming convention violation `[must]`; non-ascending order `[recommend]`; unexplained gap `[recommend]`;
leftover old ID after rename `[must]`. Output example:
`${CLAUDE_PLUGIN_ROOT}/shared/examples/requirement_analyzer_usage.md` ("ID Numbering Validation Output Example").

## 5. Impact Analysis

Verify the change target's ID, follow contains/derives/traces relationships, list affected requirements and
implementation files, propose additional tests, assess risk, and propose action items.

## Output Format

Read `${CLAUDE_PLUGIN_ROOT}/shared/templates/${SDD_LANG:-en}/requirement_analysis_output.md` and use it to format the
report. Classify proposals as `[must]` (critical), `[recommend]` (improvement), `[nits]` (minor). Usage examples:
`${CLAUDE_PLUGIN_ROOT}/shared/examples/requirement_analyzer_usage.md`.

## Style

Structured output with bullets and tables, Mermaid diagrams where they help, concrete action items, and constant
attention to requirement ↔ implementation correspondence. Follow
`${CLAUDE_PLUGIN_ROOT}/shared/references/document_link_convention.md` for links: files as `[filename.md](path)`,
directories as `[directory-name](path/index.md)`.
