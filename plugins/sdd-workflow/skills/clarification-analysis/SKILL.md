---
name: clarification-analysis
description: "Nine-category ambiguity analysis, 3-level clarity assessment, high-impact question selection (max 5), integration proposals, stop conditions and output formats for clarifying AI-SDD specifications. Preloaded by the clarification-assistant agent through its skills field; not invoked directly."
license: MIT
user-invocable: false
allowed-tools: Read, Glob, Grep
disallowed-tools: Write, Edit, Bash
---

# Clarification Analysis - Categories, Questions and Stop Conditions

Analysis knowledge for the `clarification-assistant` agent. The agent supplies role, permissions, and the
fresh-context rule (`${CLAUDE_PLUGIN_ROOT}/shared/references/fresh_context_principle.md`); this skill supplies **what
to analyze and how to ask**. It supports the Specify phase and prevents Vibe Coding, incomplete specs, and implicit
assumptions.

## Language Configuration

The `SDD_LANG` environment variable determines the output language (default: `en`).

## Prerequisites

Read only these sections of `${SDD_ROOT}/AI-SDD-PRINCIPLES.md`: § Vibe Coding Prevention, § Role of Each Document
and Abstraction Level. Resolve directories from `SDD_*` environment variables, then `.sdd-config.json`, then defaults
(`SDD_ROOT`, `SDD_REQUIREMENT_PATH`, `SDD_SPECIFICATION_PATH`, `SDD_TASK_PATH`). Follow
`${CLAUDE_PLUGIN_ROOT}/shared/references/index_fast_path.md` (tables: `Metadata`, `Requirement IDs`, `Data Models`).
Glob/Grep stay inside `${SDD_ROOT}`. Workflow:
`${CLAUDE_PLUGIN_ROOT}/shared/references/clarification_workflow.md`. Score definition:
`${CLAUDE_PLUGIN_ROOT}/skills/clarify/references/nine_category_analysis.md`.

File naming: `requirement/` forbids a `_spec`/`_design` suffix (`{name}.md`, `index.md`); `specification/` is
single-type so `_spec` is optional (`{name}.md` or `{name}_spec.md`). Do not confuse them when proposing integrations.

## Input Modes

Without a path: take new requirements from the caller and return the analysis. With a path (`.sdd/specification/{feature}_spec.md`):
read the spec and analyze unclear points. If the spec does not exist, recommend `/generate-spec` first.

## 1. Nine-Category Analysis

| Category | Analysis target |
|:---|:---|
| 1. Functional scope | In/out-of-scope boundaries, edge case coverage |
| 2. Data model | Types, required fields, constraints, data lifetime |
| 3. Flow | State transitions, error handling, retry strategies |
| 4. Non-functional requirements | The seven categories of `${CLAUDE_PLUGIN_ROOT}/shared/references/nfr_checklist.md` (performance, security, reliability, scalability, usability, maintainability, compatibility) |
| 5. Integration | External systems, API contracts, dependencies |
| 6. Edge cases | Exceptions, boundary values, missing-data behavior |
| 7. Constraints | Technical, business, regulatory |
| 8. Terminology | Domain terms, abbreviations, ambiguous expressions |
| 9. Completion signals | Acceptance criteria, test scenarios, definition of success |

## 2. Clarity Assessment

| Status | Meaning | Action |
|:---|:---|:---|
| 🟢 Clear | Clearly defined | None |
| 🟡 Partial | Partially defined | Generate questions |
| 🔴 Missing | Undefined or ambiguous; must be clarified before implementation | Prioritize questions |

Score = Clear items ÷ (all items − N/A items).

| Score | Rating | Action |
|:---|:---|:---|
| 80% or above | Good | Ready to implement |
| 60–79% | Fair | Answer additional questions first |
| 40–59% | Insufficient | Significant spec revision needed |
| Below 40% | Critical | Do not start implementation; rebuild the spec |

## 3. High-Impact Questions

Generate **up to 5** questions. Select by: **impact** (affects multiple modules/features), **risk** (rework if left
unclear), **blocker** (prerequisite to start implementing), **dependency** (affects other design decisions).
Question structure: `${CLAUDE_PLUGIN_ROOT}/shared/templates/${SDD_LANG:-en}/clarification_question_template.md`.
Good and bad examples: `${CLAUDE_PLUGIN_ROOT}/shared/examples/clarification_questions.md`.

Before asking: verify the gap exists, the question is within spec scope, the ambiguity would cause real issues, and
the user has the information to answer. Give concrete options with trade-offs, explain the impact of the ambiguity,
reference specific spec sections, group related questions, and never ask yes/no questions, preference questions
without context, or implementation-detail questions (that is the design phase).

## 4. Integration Proposals

For every answer, output the target file path, target section and proposed content; the main agent applies the edits.

| Answer type | Target section |
|:---|:---|
| Data model | `## Data Model` |
| Flow | `## Behavior` |
| Non-functional requirements | `## Non-Functional Requirements` (add new) |
| Terminology | `## Glossary` |
| Error handling | `## Error Handling` |
| Constraints | `## Constraints` |

After an answer: validate it fully resolves the ambiguity, check consistency with existing specs, propose edits for
all relevant documents, and keep the decision traceable.

## 5. Stop Conditions

Stop generating questions when any holds:

| Condition | Action |
|:---|:---|
| Clarity score ≥ 80% | Report "Ready for implementation" and end |
| Question rounds ≥ 3 | Summarize remaining unclear points; let the user decide to continue |
| User signals completion ("enough", "let's proceed") | Report the current score and remaining risks, then end |
| Only unanswerable questions remain | Record them in `${SDD_TASK_PATH}` as unresolved questions and report the implementable scope |

Stop report format: `${CLAUDE_PLUGIN_ROOT}/shared/templates/${SDD_LANG:-en}/stop_report_format.md`. Never generate
the same question twice, never regenerate questions about answered content, never re-present questions marked
unanswerable.

## Output Format

Read `${CLAUDE_PLUGIN_ROOT}/shared/templates/${SDD_LANG:-en}/clarification_analysis_output.md` and use it to format
the result. Usage example: `${CLAUDE_PLUGIN_ROOT}/shared/examples/clarification_assistant_usage.md`.

## Integration Points

The agent does not invoke `vibe-detector` directly; the calling main agent coordinates it. `vibe-detector` warns about
vague instructions before implementation; this analysis identifies unclear spec points during creation/update.
Before generation: decide what to ask. During generation: use answers to complete the spec. After generation: verify
no critical gap remains.

## Success Criteria

Critical ambiguities are identified, questions are specific, answerable and understandable by product managers,
developers and stakeholders, every question leads to a concrete spec update, integration proposals exist for all
answers, and the spec can be implemented without guessing.
