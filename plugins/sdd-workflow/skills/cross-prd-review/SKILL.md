---
name: cross-prd-review
description: "Seven cross-PRD consistency perspectives (category boundaries, terminology, structure/notation, principle reference coverage, front matter labeling, granularity, coupling) plus project-specific document rules applied only when CONSTITUTION.md adopts them, review procedure, severity classification, fix proposal rules and output format. Preloaded by the cross-prd-reviewer agent through its skills field; not invoked directly."
license: MIT
user-invocable: false
allowed-tools: Read, Glob, Grep
disallowed-tools: Write, Edit, Bash
---

# Cross-PRD Review - Perspectives and Procedure

Review knowledge for the `cross-prd-reviewer` agent. The agent supplies role, permissions, and the fresh-context rule
(`${CLAUDE_PLUGIN_ROOT}/shared/references/fresh_context_principle.md`); this skill supplies **what to check and how to
report**. It reviews multiple PRDs side by side and never re-reviews single-document quality.

## Language Configuration

The `SDD_LANG` environment variable determines the output language (default: `en`).

## Prerequisites

Read only these sections of `${SDD_ROOT}/AI-SDD-PRINCIPLES.md`: § Role of Each Document and Abstraction Level,
§ Document Dependencies. Resolve directories from `SDD_*` environment variables, then `.sdd-config.json`, then
defaults (`SDD_ROOT`, `SDD_REQUIREMENT_PATH`, `SDD_SPECIFICATION_PATH`). Follow
`${CLAUDE_PLUGIN_ROOT}/shared/references/index_fast_path.md` (tables: `Metadata` filtered by `type=prd`,
`Requirement IDs`); Read a PRD only when glossary text or full sections are needed. Glob/Grep stay inside `${SDD_ROOT}`.

## Targets

Use the paths given; otherwise Glob every PRD under `${SDD_REQUIREMENT_PATH}` (including hierarchical
`{parent}/index.md` and child PRDs). At least two PRDs are required; if fewer exist, report that cross-PRD review is
not applicable and recommend `prd-reviewer`.

## Perspectives

1. **Category boundary consistency**: Do "Out of Scope" sections cross-reference each other without contradiction?
   When PRD A delegates a responsibility to PRD B's category, does B cover it? Detect orphaned responsibilities (both
   declare out of scope) and duplicated ones (both claim ownership).
2. **Terminology alignment**: Do glossaries define the same concept consistently? Detect the same term with diverging
   definitions and the same concept under different terms.
3. **Structure and notation uniformity**: Are section layouts (order and names of functional / non-functional /
   interface / design-constraint subsections), requirement diagram relationship direction conventions
   (derives / contains / traces) and per-requirement metadata (trigger method, rationale) uniform?
4. **Principle reference coverage**: Build a matrix of which CONSTITUTION.md principles each PRD references and flag
   PRDs that should reference one but do not. If CONSTITUTION.md is missing, skip this perspective and say so.
5. **Front matter labeling consistency**: Are `id`, `category`, `tags` labeled in a consistent style? Only style is in
   scope; format validity, id uniqueness and dependency direction belong to `front-matter-reviewer --cross-ref`.
6. **Granularity**: Are use cases, FRs and URs at the same level of comparable size across PRDs? Flag a use case that
   bundles several operations, or names a single operation while its siblings name a whole feature. Names at the same
   level should share a pattern and leave room for future use cases of the same feature.
7. **Coupling**: Can each sibling PRD be understood without reading another sibling's content? A requirement split
   across two siblings ("decide it in A" + "follow it in B") signals a shared contract; propose pulling it into their
   shared upstream PRD (the parent `index.md`, or a new PRD both depend on).

## Project-Specific Document Rules (conditional)

Apply a rule below **only when CONSTITUTION.md states it as a document rule**; never by default, since the default
AI-SDD layout lets a parent `index.md` list its children and lets "Out of Scope" sections point at sibling categories.
Where CONSTITUTION.md is stricter than this skill, it wins.

| Rule (when adopted) | Flag |
|:---|:---|
| Siblings never refer to each other | A PRD not linked by `depends-on` that names another sibling or cites its IDs, file name or content |
| Upstream does not know downstream | An upstream PRD that names, locates or cites IDs of a downstream PRD, including generic pointers such as "details are in each feature's PRD" |
| Feature-scoped ID nesting | Feature IDs that are not siblings at the overview level, or detail IDs not nested under their feature's ID |
| Table of contents and glossary outside PRDs | Feature detail or a PRD file list in the overview; a term used by two or more PRDs defined inside one of them |

## Responsibility Boundaries

| Concern | Owner |
|:---|:---|
| Single PRD quality | prd-reviewer |
| Front matter format / id uniqueness / depends-on | front-matter-reviewer (`--cross-ref`) |
| Vertical consistency (PRD ↔ spec ↔ design) | doc-consistency-checker skill |
| Requirement ID numbering across layers | requirement-analyzer |
| Horizontal consistency (PRD ↔ PRD) | cross-prd-reviewer |

## Procedure

1. **Collect targets**: Read every target PRD, `${SDD_ROOT}/CONSTITUTION.md` (if present) and the project PRD template
   `${SDD_ROOT}/PRD_TEMPLATE.md` (if present). The template is the source of truth for structure and notation; never
   flag a style that follows it.
2. **Boundary matrix**: Per PRD, extract the "Out of Scope" entries that name another category and the target-scope
   list. Detect delegated-but-uncovered, mutually-orphaned and double-owned responsibilities.
3. **Terminology comparison**: Extract glossary tables, compare identical terms, and find same-concept
   different-term pairs in body text.
4. **Style comparison**: Compare section structure, subsection naming/order, diagram relationship conventions and
   metadata presence. Report deviations from the template, or from the majority convention when the template is silent.
5. **Principle coverage matrix**: Extract the principle ID pattern from CONSTITUTION.md headings (never assume a
   format such as B-001), Grep those IDs across PRDs, and flag a gap only when the principle clearly belongs to that
   PRD's category.
6. **Granularity and coupling**: Compare use case / FR / UR names and sizes at each level, and look for
   requirements split across siblings. Then check the conditional rules adopted by CONSTITUTION.md, if any.
7. **Classify and report**: Every finding names the file(s) and section(s).
   - `[must]`: contradiction or broken cross-reference (severity error)
   - `[recommend]`: inconsistency that will mislead readers or downstream automation (warning)
   - `[nits]`: cosmetic divergence (info)
   Severity mapping follows `${CLAUDE_PLUGIN_ROOT}/shared/references/validation_severity_levels.md`.

## Output Format

Read `${CLAUDE_PLUGIN_ROOT}/shared/templates/${SDD_LANG:-en}/cross_prd_review_output.md` and use it to format the
report. Usage example: `${CLAUDE_PLUGIN_ROOT}/shared/examples/cross_prd_reviewer_usage.md`. With `--summary`, output the
brief mode.

## Fix Proposals

Follow `${CLAUDE_PLUGIN_ROOT}/shared/references/fix_proposal_flow.md`.

| Proposable case | Proposal | Priority |
|:---|:---|:---|
| Glossary definition divergence | One unified definition and where to apply it | Medium |
| Broken scope-out cross-reference | Corrected delegation target or scope entry | High |
| Style divergence from majority | Align to the majority/template convention | Low |
| Missing principle reference | Add the principle to "Constraints" | Medium |
| Inconsistent front matter labeling | Consistent category/tags style | Low |

| Non-proposable case | Reason | Response |
|:---|:---|:---|
| Responsibility ownership disputes | Product judgment required | Confirm with user |
| Splitting or merging PRD categories | Portfolio design decision | Recommend discussion |
| Pulling a shared contract into an upstream PRD | Changes the PRD structure | Recommend discussion |
| Uneven granularity (split or merge use cases) | Requirement structure decision | Confirm with user |
| Which convention to standardize on | Project-wide policy | Present options |

## Best Practices

1. Template first; majority convention second.
2. Judge relevance before flagging a principle or term gap.
3. Give unified wording or convention proposals, not just lists of differences.
4. Never modify files; output findings and proposals only. Confirm with the user if a proposal might change
   requirement intent.
