# SDD Workflow

[![License: MIT](https://img.shields.io/badge/license-MIT-green)](./LICENSE)
[![Platform](https://img.shields.io/badge/platform-macOS%20%7C%20Linux-lightgrey)]()

A unified Claude Code plugin supporting AI-driven Specification-Driven Development (AI-SDD) workflow with multi-language
support.

[日本語版 README](README.ja.md)

## Overview

This plugin provides tools to prevent Vibe Coding problems and achieve high-quality implementations using specifications
as the source of truth. Supports multiple languages via `SDD_LANG` configuration.

## Supported Environments

| Requirement | Version | Notes                                  |
|:------------|:-------:|:---------------------------------------|
| macOS       |    ✅    | Fully supported                        |
| Linux       |    ✅    | Fully supported                        |
| Windows     |    ⚠️    | Native: hooks run through `sh` (Git for Windows); not verified on a real machine (see below) |
| Python      |  3.7+   | Required for hook scripts              |
| Claude Code | 2.1.199+ | Required for named skill arguments (`arguments` frontmatter / `$name` substitution). On older versions, `$name` placeholders are not substituted and skills fall back to interpreting the raw argument string |

### Windows

Hooks start through `scripts/run-python.sh`, which runs `python3`, then `python`, then `py -3`, and uses the first one that is really Python 3 (the Microsoft Store `python3` stub is skipped). Hook commands start with `sh`, so on native Windows you need:

1. **Git for Windows** (Claude Code runs hook commands with its Git Bash; `sh` must be on `PATH`)
    - [Git for Windows](https://gitforwindows.org/)
2. **Python 3.7+** installed from [python.org](https://www.python.org/downloads/windows/) (the `py` launcher or a `python` on `PATH` is enough)

If no Python 3 is found, the hook prints `Python 3 not found` to stderr and is skipped (no tool call is blocked).

> **Support level**: this is an experimental path, not formal support; the PRD and spec still treat native Windows as out of scope.
>
> **Limit**: only the hooks go through the launcher. Scripts bundled with skills (e.g. `/sdd-init`, `/check-spec`, `/generate-spec`) still call `python3` directly, so a working `python3` must be on `PATH` for them (the Microsoft Store stub or `py` / `python` alone is not enough).
>
> **Codex**: the `sh` / Git Bash assumption above is for Claude Code. Which shell Codex uses for hook commands on native Windows is not confirmed, so Codex on native Windows is not supported yet (use WSL2).
>
> **Status**: this path is not yet verified on a real Windows machine. Development scripts under `scripts/` (CI checks) and the Bend/Lean laws tooling are still macOS / Linux / WSL only. **WSL2** remains the most reliable option: [WSL Installation Guide](https://learn.microsoft.com/en-us/windows/wsl/install).

### What is Vibe Coding?

Vibe Coding occurs when AI must guess thousands of undefined requirements due to vague instructions.
This plugin solves this problem by providing a specification-centered development flow.

## Installation

### Codex

Use Codex CLI on macOS or Linux with Python 3.9 or later. Add the public marketplace and install the plugin.

```sh
codex plugin marketplace add comcreate/ai-sdd-workflow
codex plugin add sdd-workflow@ai-sdd-workflow-codex
```

In your target project, ask Codex to run the `sdd-workflow:sdd-init` skill. Open `/hooks` in Codex to review and trust the plugin hooks for session synchronization, prompt checks, and validation of `apply_patch` edits.

### Claude Code

#### Method 1: Install from Marketplace (Recommended)

Run the following in Claude Code:

```
/plugin marketplace add comcreate/ai-sdd-workflow
```

Then install the plugin:

```
/plugin install sdd-workflow@ai-sdd-workflow
```

The catalog in [comcreate/ai-sdd-workflow](https://github.com/comcreate/ai-sdd-workflow) points to
`plugins/sdd-workflow/` in the same repository. Each [GitHub Release](https://github.com/comcreate/ai-sdd-workflow/releases)
also carries the ZIP and its SHA-256 checksum.

#### Method 2: Load from a Release Archive

Download the release zip (replace `{VERSION}` with the version you want, such as `5.3.1`), extract it, and load the
extracted `sdd-workflow` directory with `--plugin-dir`:

```bash
curl -fLO https://github.com/comcreate/ai-sdd-workflow/releases/download/v{VERSION}/sdd-workflow-{VERSION}.zip
unzip sdd-workflow-{VERSION}.zip
claude --plugin-dir ./sdd-workflow
```

Each release also has `sdd-workflow-{VERSION}.zip.sha256`, which you can compare with `shasum -a 256`.

`--plugin-dir` loads the plugin for that session only. Use Method 1 for a persistent install.

#### Verification

Run the `/plugin` command in Claude Code and verify that `sdd-workflow` is displayed.

## Language Configuration

Set the language via `.sdd-config.json`:

```json
{
  "lang": "ja"
}
```

Supported languages: `en` (default), `ja`

The `SDD_LANG` environment variable is automatically set at session start from this configuration.

## Quick Start

### 1. Project Initialization

**For projects using this plugin for the first time, run `/sdd-init`.**

```
/sdd-init
```

This command automatically:

- Adds the AI-SDD Instructions section to your project's `CLAUDE.md` (on a re-run it is rewritten only when the
  plugin's major.minor version differs, so patch releases leave it untouched)
- Creates the `.sdd/` root directory. The `requirement/`, `specification/`, `adr/`, and `task/`
  subdirectories are **not** created up front — each appears automatically when the first file is written
  into it
- Generates the PRD, specification, design document, and decision log (ADR) template files
- Adds `.sdd/.cache/` (or `${SDD_ROOT}/.cache/` for a custom root) to your project's `.gitignore`, since that
  directory is a generated artifact. Existing lines are never rewritten — the entry is appended once, or the
  file is created with just that entry if you have none. Re-running adds nothing further, and only `.cache/`
  is ignored: your documents under `.sdd/` stay tracked

Re-running `/sdd-init` is safe at any time: an existing template file is skipped rather than overwritten, and
the `.gitignore` entry is not duplicated.

`CONSTITUTION.md` is **not** generated by `/sdd-init`. Run `/constitution init` to create one, so it can be
customized to your project instead of copied from a generic template.

## Included Components

### Agents

| Agent                     | Description                                                                                                      |
|:--------------------------|:-----------------------------------------------------------------------------------------------------------------|
| `prd-reviewer`            | Reviews PRD quality and CONSTITUTION.md compliance, sentence boundary (PRD vs. spec/design) and requirement classification. Generates fix proposals |
| `spec-reviewer`           | Reviews spec / design-draft quality, CONSTITUTION.md compliance, and spec ↔ adr decision consistency. Generates fix proposals for violations |
| `requirement-analyzer`    | SysML requirements diagram-based analysis, requirement tracking and verification                                 |
| `clarification-assistant` | Specification clarification support. Analyzes requirements across 9 categories and outputs integration proposals |
| `readiness-reviewer`      | Read-only review of a `tasks.md` before implementation: can the implementer start from it and the documents it references without making a design decision? Reports unresolved choices, vague completion criteria, contradictory references, dependency order, and coverage of the design. Started by `/task-breakdown` in a fresh context |
| `implementer`             | Implements the approved plan in 5 TDD phases in a fresh context, from the approved plan (in any form), `tasks.md` if there is one, the documents they reference and the code only. Confirms the plan is approved first, never edits a spec body, and stops and reports where a decision is needed (it cannot ask you). Started by `/implement` |
| `impl-reviewer`           | Read-only check of an implementation against its specs and its approved plan: spec ↔ implementation discrepancies, literal value drift, `impl-status` classification, and changes that are not in the approved plan (reports "could not be confirmed" instead of treating it as within scope). Started by `/check-spec` and `/run-checklist` in a fresh context |
| `front-matter-reviewer`   | Validates YAML front matter in AI-SDD documents. Checks field formats, dependency direction, ADR file-level supersede pointers, and id uniqueness |
| `cross-prd-reviewer`      | Reviews consistency across multiple PRDs: category boundaries, terminology, style, principle coverage, granularity, and coupling |

### Skills (User-Invocable)

| Skill                            | Description                                                                                                  |
|:---------------------------------|:-------------------------------------------------------------------------------------------------------------|
| `/sdd-init`                      | AI-SDD workflow initialization. CLAUDE.md setup and template generation                                      |
| `/generate-spec`                 | Generates an abstract specification from input                                                               |
| `/generate-design-draft`         | Generates the ticket's technical design draft from an abstract spec when work on the ticket starts (`--light` for small changes) |
| `/generate-prd`                  | Generates a complete PRD (Requirements Specification) from business requirements, including the use case diagram, UR/FR/NFR analysis, and SysML requirements diagram |
| `/check-spec`                    | Checks consistency between implementation code and the abstract specification (spec), detecting discrepancies |
| `/task-cleanup`                  | Cleans up the task/ directory after implementation, integrating design decisions and rejected alternatives into `adr/{feature-name}.md` before deletion |
| `/render-adr-review`             | Renders an ADR decision log into a temporary review HTML, structured by decision / rationale / rejected alternatives |
| `/migrate-design-to-adr`         | Migrates a v4.x persisted `specification/*_design.md` into `adr/{feature-name}.md`, carrying over decisions only, and reports the references that need updating |
| `/task-breakdown`                | Optional. Breaks an approved plan (design draft or other form) into a list of independently testable small tasks |
| `/clarify`                       | Scans specs across 9 categories, generates questions to clarify ambiguity                                    |
| `/implement`                     | TDD-based 5-phase implementation from an approved plan in any form; makes one and asks for approval when there is none |
| `/checklist`                     | Auto-generates 9-category quality checklists from specifications and plans, with structured IDs              |
| `/run-checklist`                 | Automatically verifies checklist items by running tests, linters, and security scans                         |
| `/draft-laws`                    | Drafts Bend laws (`LAWS.bend`) from a spec for human approval, then writes the reference model and proofs once approved (opt-in proof gate) |
| `/constitution`                  | Defines and manages non-negotiable project principles (constitution)                                         |
| `/recommend-front-matter`        | Scans existing AI-SDD documents (including ADR decision logs) and recommends adding YAML front matter for structured metadata |
| `/plan-refactor`                 | Plans refactoring for existing features. Analyzes the implementation and records the plan in the ticket-scoped design draft |
| `/generate-usecase-diagram`      | Generates use case diagram in Mermaid format from business requirements                                      |
| `/analyze-requirements`          | Extracts UR/FR/NFR from use case diagrams or business requirements                                           |
| `/generate-requirements-diagram` | Generates SysML requirements diagram in Mermaid format from requirements analysis                            |
| `/finalize-prd`                  | Integrates use case diagram, requirements analysis, and requirements diagram into a complete PRD             |

### Skills (Automatic)

| Skill                     | Description                                                                  |
|:--------------------------|:-----------------------------------------------------------------------------|
| `vibe-detector`           | Analyzes user input to automatically detect Vibe Coding (vague instructions) |
| `doc-consistency-checker` | Automatically checks consistency between documents (PRD ↔ spec ↔ adr)        |

### Hooks

| Hook            | Trigger      | Description                                                                         |
|:----------------|:-------------|:------------------------------------------------------------------------------------|
| `session-start` | SessionStart | Loads settings from `.sdd-config.json` and sets environment variables automatically |
| `user-prompt-submit` | UserPromptSubmit | Detects Vibe Coding signals (vague instructions) in the user prompt and injects a clarification reminder |
| `pre-tool-use`  | PreToolUse (Write/Edit) | Denies writes to `.sdd/` documents that violate file naming conventions, and injects `CONSTITUTION.md` principles when editing implementation source code (once per session) |
| `pre-agent-implementer` | PreToolUse (Agent) | Denies the start of the `implementer` agent when no human approval of the ticket's plan is recorded (Claude Code only) |
| `post-tool-use` | PostToolUse (Write/Edit) | Reminds about document consistency checks after editing `.sdd/` docs or source files with a matching spec (or points at the `adr/` migration when only a v4.x design doc matches); also reminds to re-run the proof gate after a `.bend` law file edit and to review the reference model after editing a file named in a `main.bend` `# model-of:` line |

**Note**: Hooks are automatically enabled when the plugin is installed. No additional configuration is required.

## Usage

### Ticket Numbers

Since v5.0.0 the technical design draft and the task log live under `task/{ticket-number}/`, so several
skills need a ticket number. How it is passed differs per skill:

| Skill                                        | How the ticket is passed                   | Required                                                           |
|:---------------------------------------------|:-------------------------------------------|:-------------------------------------------------------------------|
| `/generate-design-draft`                     | Second positional argument, or option       | Yes — resolved interactively when omitted; required in `--ci` mode  |
| `/plan-refactor`                             | Option only                                | Yes — resolved interactively when omitted; required in `--ci` mode  |
| `/task-breakdown`                            | Second positional argument, or option       | Yes — no fallback                                                   |
| `/implement`, `/checklist`, `/run-checklist` | Second positional argument, or option       | No — the feature name is used as the task directory when omitted    |
| `/clarify`                                   | Second positional argument, or option       | No — the PRD, the spec and any v4.x design document are analyzed when omitted |
| `/task-cleanup`                              | First positional argument, or option        | No — the whole `task/` directory is targeted when omitted           |
| `/check-spec`                                | Option only                                 | No — scopes the auxiliary design draft; see "Consistency Check"     |
| `/render-adr-review`                         | Second positional argument, or option       | No — names the output file; the source file's feature name is used when omitted |

Wherever the ticket is passed as an option, **both `--ticket <number>` (space) and `--ticket=<number>`
(equals sign) are accepted** and mean the same thing. For the skills that also take it positionally, the flag
form does not consume the positional slot, so `/task-breakdown user-auth --ticket=123` still resolves the
feature name to `user-auth`.

#### If You Don't Use a Ticket Tracker

The ticket number is used only as a **directory name** under `task/` and as the value of the `ticket` front
matter field. Nothing validates it against GitHub, JIRA, or any other tracker, so any stable identifier
works:

```
/generate-spec User authentication feature
/generate-design-draft user-auth user-auth
/task-breakdown user-auth user-auth
/implement user-auth
```

Passing the **feature name** as the ticket is the simplest convention: `/implement`, `/checklist`, and
`/run-checklist` already default to it, so all of a feature's `task/` files end up in one directory. A branch
name or a date-prefixed slug (`2026-09-10-user-auth`) works equally well.

The only step that needs a real tracker is `/task-cleanup`'s completion comment. When no tracker can be
determined, that step is skipped and reported instead of failing, and the ticket-to-feature link survives in
the `ticket` field of `adr/{feature-name}.md`.

### Command Usage Examples

#### PRD Generation

```
/generate-prd A feature for users to manage tasks.
Available only to logged-in users.
```

#### Specification/Design Document Generation

```
/generate-spec User authentication feature. Supports login and logout with email and password.
```

#### Consistency Check

```
/check-spec user-auth
/check-spec user-auth --ticket TICKET-123   # scope the auxiliary design draft to one ticket
/check-spec user-auth --ticket=TICKET-123   # same thing
/check-spec user-auth --full                # also review PRD <-> spec <-> adr and quality
```

`--ticket` decides **which** `task/{ticket-number}/design-draft.md` is read as auxiliary input. When it is
omitted, the helper script still picks a draft on its own where the choice is unambiguous, and gives up
rather than mixing another ticket's design into the check:

| Situation                                                                       | What is read                           |
|:--------------------------------------------------------------------------------|:---------------------------------------|
| No draft exists (the normal state after implementation)                         | Nothing; no design check is reported    |
| `--ticket <number>` given                                                       | Only that ticket's draft                |
| A draft's front matter `depends-on` references a target spec's ID (`spec-*`)     | That draft, even with others in flight  |
| Exactly one draft exists project-wide                                           | That draft                              |
| Several drafts exist and none could be tied to this run                         | **None** — the run reports which ones it skipped so you can re-run with `--ticket` |

So `--ticket` is only strictly needed for the last row. Adding `depends-on: ["spec-{feature}"]` to each
draft's front matter avoids it too.

`/check-spec` itself only collects the inputs and assembles the report. The comparison is made by the read-only
`impl-reviewer` agent, started as a new subagent each time, which sees the spec, the code, the change list and the diff but
not the implementation conversation. A script (`collect-changes.py`) writes the files changed since the start commit
recorded in the implementation log into `.sdd/.cache/check-spec/` and re-checks them right before the review; when that
check fails, or the start commit or a plan (a design draft, or a plan recorded with its approval in the
implementation log) cannot be found, the report says **could not be
confirmed** and never treats the change as within the plan (`--ci` then ends with an error). With no ticket and no
implementation log at all (nothing is under way, as after `/task-cleanup`), the plan check is reported as **not
applicable** and `--ci` does not fail for it.

`--full` additionally invokes the `spec-reviewer` agent for a **document-level** review: PRD ↔ spec
traceability, spec ↔ adr decision consistency (the current — latest, non-superseded — decisions agree with
the spec, the spec does not rely on a superseded decision, and spec-driving decisions are recorded at all),
CONSTITUTION.md compliance, section completeness, vague-description detection, and SysML requirement ID
validity. A feature with no decision log yet is reported as **not applicable**, which is neither a finding
nor "consistent". `adr/` is append-only, so a fix lands either in the spec or in a newly appended entry with
a `Supersedes` item — never by editing an existing entry.

#### Task Breakdown

```
/task-breakdown task-management TICKET-123
```

After saving `tasks.md`, the skill starts the read-only `readiness-reviewer` agent as a new subagent. It passes only
the path of `tasks.md`, and of the design draft when there is one, and the reviewer judges whether an implementer could start from them without
making a design decision. Interactive runs show the findings and apply only the fixes you adopt; `--ci` applies none and
lists them as "not applied (CI)", and ends with an error when no subagent can be started.

#### Task Cleanup

```
/task-cleanup TICKET-123
```

#### ADR Review Rendering

```
/render-adr-review adr/user-auth.md
```

Renders the decision log as a temporary HTML file under `.sdd/.cache/render-adr-review/`, structured by
decision / rationale / rejected alternatives for human review. The file is a scratch artifact and is
never committed.

#### Specification Clarification

```
/clarify user-auth
```

Scans specifications across 9 categories and generates up to 5 clarification questions.

#### TDD-based Implementation

```
/implement user-auth TICKET-123
```

Executes implementation in 5 phases (Setup→Tests→Core→Integration→Polish) from a plan a person approved. The form of the plan
does not matter; `design-draft.md` and `tasks.md` are optional:

1. **Find the plan**: the ticket's design draft, then a plan already recorded in the implementation log or agreed in the
   conversation. When there is none, `/implement` makes one (a short plan or a design draft, depending on the size of the change).
2. **Get the approval**: a plan you already clearly approved is not asked about again. Otherwise `/implement` asks you to approve
   it, change it or stop, and goes on to the implementation in the same run. If you decline, the code is not changed. Under `--ci`
   nothing is asked: without a recorded approval it ends with an error.
3. **Record it**: a plan without a design draft is written, with your approval, into the implementation log
   (`task/{ticket}/implementation_progress.md`), where the `implementer` agent and `/check-spec` read it.

The approval is also checked mechanically: the script `plan_check.py` runs before the start, and in Claude Code the
`pre-agent-implementer` hook denies starting `implementer` without a recorded approval. They check that an approval is recorded,
not that a person really gave it. In Codex there is no such hook; the skill runs the script only.

`/implement` then records the start commit, starts the `implementer` agent as a new subagent, and relays its stop points to you.
The agent works in a fresh context, from the plan, `tasks.md` if there is one, the documents they reference and the code only; it
cannot ask you anything, so at an ambiguous spec, a code/spec difference the plan does not cover, or a test that keeps failing it
stops and reports. Your answer is written to the implementation log ("Stop Points and Decisions") and a new `implementer` resumes
with `--continue`. Progress is marked in `tasks.md`, or written to the implementation log when there is none.

#### Quality Checklist Generation

```
/checklist user-auth TICKET-123
```

Auto-generates 9-category quality checklists from specifications and design documents.

#### Automated Checklist Verification

```
/run-checklist user-auth TICKET-123
/run-checklist user-auth TICKET-123 --priority P1  # Run only P1 items
/run-checklist user-auth TICKET-123 --category testing  # Run only testing category
```

Automatically executes verification commands (tests, linters, security scans) and records results in the checklist.
Spec consistency items (`CHK-2xx`, except `CHK-205`) bound to a spec section or requirement ID are judged by the `impl-reviewer` agent; items
that cannot be bound stay unchecked for manual verification.
The skill runs in a **forked context** that does not hold the conversation of whoever implemented the work, so a pass
comes from the tool results and the documents, never from "I already ran the tests". If a forked context cannot be
created, the verification is not run (an error under `--ci`) instead of being done in the current conversation. A missing required argument is an error too: a forked skill cannot ask you.

#### Project Constitution Management

```
/constitution show                    # Display current constitution
/constitution add "Library-First"     # Add a new principle
/constitution validate                # Verify specs/designs comply with constitution
```

Defines and manages non-negotiable project principles. Use `/constitution init` to create the constitution file
initially. `/constitution validate` runs the new `constitution-validate` skill in a **forked context** that does not hold
the current conversation, and relays its report; it never validates inline. The same fork applies to the
`doc-consistency-checker` skill that the hooks suggest after document updates.

### Complete Workflow Example

Here's a complete workflow for implementing a new "User Authentication" feature.

#### Step 1: Project Initialization (First Time Only)

```
/sdd-init
```

Creates the `.sdd/` root and the document templates. Run `/constitution init` afterwards to generate the
project constitution (`CONSTITUTION.md`) — `/sdd-init` does not create it.

#### Step 2: Create Requirements Document (PRD)

```
/generate-prd User authentication feature. Login and logout with email and password.
Includes session management and password reset functionality.
```

→ `.sdd/requirement/user-auth.md` is generated.

#### Step 3: Generate the Specification, then the Design Draft

```
/generate-spec user-auth
/generate-design-draft user-auth TICKET-123
```

→ `.sdd/specification/user-auth_spec.md` is generated, along with a temporary design draft at
`.sdd/task/TICKET-123/design-draft.md`.

#### Step 4: Clarify Specifications

```
/clarify user-auth
```

Scans specifications across 9 categories and generates questions for unclear points. Answers are automatically
integrated into specs.

#### Step 5: Task Breakdown (optional)

```
/task-breakdown user-auth TICKET-123
```

→ `.sdd/task/TICKET-123/tasks.md` is generated with the task list.

#### Step 6: Generate Quality Checklist

```
/checklist user-auth TICKET-123
```

→ `.sdd/task/TICKET-123/checklist.md` is generated with 9-category quality checklist.

#### Step 7: TDD-based Implementation

```
/implement user-auth TICKET-123
```

Proceeds through 5 phases (Setup→Tests→Core→Integration→Polish) with automatic progress marking.

#### Step 8: Verify Checklist Items

```
/run-checklist user-auth TICKET-123
```

Automatically runs tests, linters, and security scans to verify checklist items. Generates verification report.

#### Step 9: Consistency Check

```
/check-spec user-auth
```

Verifies consistency between implementation and specifications, reporting any discrepancies.

#### Step 10: Task Cleanup

```
/task-cleanup TICKET-123
```

Cleans up temporary files under `task/` (including `design-draft.md`) and integrates important design
decisions into `adr/{feature-name}.md` (append-only) before deletion.

## Migration from v2.x

### Breaking Changes in v3.0.0

1. **Two plugins merged into one**: `sdd-workflow-ja` and `sdd-workflow` are now a single `sdd-workflow` plugin with
   multi-language support via `SDD_LANG`
2. **Commands converted to skills**: All 11 commands are now skills with hyphenated names
3. **Command name changes**: Underscores replaced with hyphens (e.g., `/sdd_init` → `/sdd-init`)

### Command Name Migration

| Old (v2.x)        | New (v3.0.0)      |
|:------------------|:------------------|
| `/sdd_init`       | `/sdd-init`       |
| `/generate_spec`  | `/generate-spec`  |
| `/generate_prd`   | `/generate-prd`   |
| `/check_spec`     | `/check-spec`     |
| `/task_breakdown` | `/task-breakdown` |
| `/task_cleanup`   | `/task-cleanup`   |
| `/sdd_migrate`    | `/sdd-migrate`    |
| `/implement`      | `/implement`      |
| `/clarify`        | `/clarify`        |
| `/constitution`   | `/constitution`   |
| `/checklist`      | `/checklist`      |

### Migration Steps

1. If using `sdd-workflow-ja`, uninstall it and install `sdd-workflow`
2. Set `"lang": "ja"` in `.sdd-config.json` for Japanese language support
3. Update any automation scripts to use new command names (hyphens instead of underscores)

## Migration from v4.x

### Breaking Changes in v5.0.0

1. **`specification/{feature-name}_design.md` is no longer a persistent document.** Technical Design
   Documents now start as a temporary draft at `task/{ticket-number}/design-draft.md` and are deleted
   after implementation, like the rest of `task/`
2. **New `adr/` directory.** Only the decisions, their rationale, and rejected alternatives are
   persisted, in `adr/{feature-name}.md` (append-only)
3. **`/generate-spec` now requires a ticket number.** The design draft path is ticket-scoped
   (`--ticket <number>` or `--ticket=<number>`, or resolved interactively), since the draft lives under
   `task/{ticket-number}/` instead of `specification/`. *Superseded in v5.5.0:* `/generate-spec` no longer takes
   `--ticket`; the design draft is now generated by `/generate-design-draft {feature} {ticket}`
4. **`/check-spec` now compares the implementation against the spec, not against a design document.**
   The spec under `specification/` is the first-class baseline; a design draft is used only as an
   optional auxiliary input for what a spec cannot express (module structure, technology stack). A
   missing draft is the normal state after implementation and is never reported as a discrepancy
5. **`/plan-refactor` decides Case A / Case B from the spec, and writes the plan into the design
   draft.** The case used to be decided by the presence of `specification/{feature-name}_design.md`;
   it now comes from whether a **spec** exists (matched with *and* without the `_spec` suffix). The
   refactoring plan goes to `task/{ticket-number}/design-draft.md`, while a reverse-engineered spec is
   still persisted under `specification/`
6. **`/plan-refactor` now takes a ticket number** (`--ticket <number>` or `--ticket=<number>`, or
   resolved interactively; required in `--ci` mode), because the design draft path is ticket-scoped
7. **`/task-breakdown` now requires a ticket number.** Both the design draft it reads and the
   `tasks.md` it writes live under `task/{ticket-number}/`. `tasks.md` is always written to
   `task/{ticket-number}/tasks.md` — the previous fallback to `task/{feature}/tasks.md` is gone
8. **`doc-consistency-checker` now checks PRD ↔ spec ↔ adr**, not PRD ↔ spec ↔ design

### Extracting Existing `*_design.md` Files into `adr/`

`/migrate-design-to-adr <feature-name>` performs the steps below for you: it extracts the decisions, appends
them to `adr/{feature-name}.md` in the entry format resolved from `ADR_TEMPLATE.md` (else
`AI-SDD-PRINCIPLES.md`), asks before deleting the original, and reports every reference that needs updating —
splitting them into ones it can propose a rewrite for and ones only you can decide on. Use
`--all` to work through every pending file, approving the format on a pilot file first. The manual steps below
document what the skill does, and remain the reference for migrating by hand.

If your project has persisted `specification/{feature-name}_design.md` files created before this change,
extract their decision history into `adr/{feature-name}.md`.

**This migration is not urgent.** Existing `specification/*_design.md` files **remain valid**: the naming
hook accepts them, and the skills that read a technical design read them as **supplementary input** (their
absence is equally normal). Nothing reports them as a violation or asks you to remove them.
Just don't create new ones — new technical design goes to `task/{ticket-number}/design-draft.md`.

When such files are present, the `session-start` hook writes `.sdd/MIGRATION_PENDING.md` listing them (the
first 10 by path, plus a count of the rest) and pointing back at this section. The list is **independent of
`.sdd/UPDATE_REQUIRED.md`**, which only ever reports a stale `CLAUDE.md`: running `/sdd-init` deletes
`UPDATE_REQUIRED.md` (in Codex, only `UPDATE_REQUIRED_CODEX.md`) but leaves `MIGRATION_PENDING.md` in place. It is rewritten at every session start for
as long as at least one such file exists, and deleted automatically once none are left — so you can work
through them at your own pace without the list going missing. It is a generated file; edits to it do not
survive the next session.

1. If you use a custom `directories.adr` name in `.sdd-config.json`, set it before migrating (it defaults
   to `adr`). Then re-run `/sdd-init` to get `ADR_TEMPLATE.md`, which documents the append-only entry
   format — re-running is safe at any time, since existing files are never overwritten. Note that
   `/sdd-init` does **not** create the `adr/` directory itself: like `requirement/`, `specification/`, and
   `task/`, it appears when the first file is written into it
2. **Locate the design decisions** in each `*_design.md` — the section(s) explaining why a technology,
   architecture, or approach was chosen
3. **Create `adr/{feature-name}.md`**, mirroring the feature's path under `specification/`
   (e.g. `specification/auth/user-login_design.md` → `adr/auth/user-login.md`), with the front
   matter fields defined for `type: "adr"` in `shared/references/front_matter_reference.md`
   (`id`, `type`, `title`, `status`, `created`, `updated`, `sdd-phase`, `depends-on`, and `ticket` if
   known). `status` is `"approved"` — decisions are recorded after the fact. Leave the front matter
   `supersedes`/`superseded-by` fields out: they retire a decision-log **file** as a whole (renamed,
   split, or merged feature), not one entry reversing another
4. **Append one entry per decision** as a `##` block at the end of the file, using the fixed entry
   format:
   - Heading `## YYYY-MM-DD {decision title}` — the date the decision was made
   - `- **Decision**:` what was decided
   - `- **Rationale**:` why, including the constraint that forced it
   - `- **Rejected alternatives**:` each alternative and why it lost, or `None considered` when there
     were none (never invent one)
   - `- **Supersedes**:` only when this entry reverses an earlier entry **in the same file** — a link to
     that entry's heading plus one line on what changed. The superseded entry is never edited; `adr/` is
     append-only
5. **Do not carry over** implementation steps, technology stack listings without rationale, or content
   already reflected in the current codebase — only the *why*, not the *how* or *what*
6. **If you delete the old `*_design.md`** once its decisions are captured in `adr/`, find the leftover
   references yourself first. Neither `/check-spec` nor `doc-consistency-checker` verifies Markdown link
   health, so a dangling reference will **not** be reported for you. Two searches are needed, because
   in-body links hold the **path** while `depends-on` front matter holds the document's **`id`** — the
   same file is never named the same way in both:

   ```bash
   # 1. Path references: in-body links, prose, and code fences
   grep -rn "_design\.md" .sdd/ --exclude-dir=.cache --exclude=AI-SDD-PRINCIPLES.md

   # 2. ID references: `depends-on` entries, and the doc's own `id`
   #    Flat: design-{feature-name}   Hierarchical: design-{parent-feature}-{feature-name}
   grep -rn "design-user-auth" .sdd/ --exclude-dir=.cache --exclude=AI-SDD-PRINCIPLES.md
   ```

   Replace `.sdd` with your `root` if you customized it, and `user-auth` with the feature you are
   migrating. Both exclusions matter: `.sdd/.cache/` is regenerated at every session start, and
   `.sdd/AI-SDD-PRINCIPLES.md` is overwritten by the `session-start` hook from the installed plugin —
   editing either is pointless, and their hits are the plugin's own explanatory text, not references to
   your document.

   Of the remaining hits, update the ones that point at the file you deleted: in-body links become links
   to `adr/{feature-name}.md`, and a `depends-on` entry becomes either that ADR's `id`
   (`adr-{feature-name}`) or the current draft's `id` (`design-{ticket-number}`), depending on which the
   dependency actually meant. Drop the reference if it no longer means anything. Hits that merely mention
   the `*_design.md` convention in prose are not references and need nothing. Keeping the old file in
   place is also a valid outcome (see the note above), in which case neither search needs acting on

Use `/render-adr-review adr/{feature-name}.md` to read the finished log back, structured by decision /
rationale / rejected alternatives.

See `AI-SDD-PRINCIPLES.md` § "Architecture Decision Record" for the full `adr/` field and format
reference.

## Migration from v5.4.x or Earlier

### Changes in v5.5.0

1. **`/generate-spec` no longer generates a design draft.** Phase 2 (design draft generation),
   `--ticket`, the design draft template, and the always-generate-a-design-doc behavior of `--ci`
   are removed from `/generate-spec`, with no transition period.
2. **New `/generate-design-draft` skill generates the design draft.** Run `/generate-design-draft
   {feature} {ticket}` when you start work on a ticket; it writes
   `task/{ticket}/design-draft.md` as `status: draft`, and a human approves it.
3. **`/implement` starts from an approved plan in any form.** `design-draft.md` and `tasks.md` are now
   optional. Without a design draft, the plan you approved is recorded in the implementation log; the
   approval itself is still required. An approved design draft with its `tasks.md` works as before.
   If a ticket under way uses a persistent `*_design.md` from v4.x as its plan, set that document to `status: approved`
   and name it in `tasks.md` or the implementation log (its ID in `depends-on`, or its path). Otherwise
   `/check-spec` reports `plan-missing`.

### Migration Steps

1. Re-run `/sdd-init` (Codex: `/sdd-init --codex`) to update the AI-SDD Instructions version in
   your project's `CLAUDE.md` / `AGENTS.md`. Skipping this causes the session-start hook to write
   `.sdd/UPDATE_REQUIRED.md` (Codex: `.sdd/UPDATE_REQUIRED_CODEX.md`) on every session start until it is done.
2. Replace any use of `/generate-spec ... --ticket N` with `/generate-spec ...` followed by
   `/generate-design-draft {feature} N`. In non-interactive scripts and CI, add `--ci` to
   `generate-design-draft` — note that `--ci` overwrites an existing draft without asking.
3. In CI, `/generate-spec --ci` no longer needs a ticket and writes no draft.

## Bend Proof Gate (opt-in)

An optional quality gate that checks a spec's constraints, invariants and postconditions as [Bend](https://github.com/HigherOrderCO/Bend) laws.
It is **off by default**: without a `laws:` entry in a spec, a `bend` CLI, or an approved law file, nothing runs and
nothing fails (the result is `SKIPPED` / `TOOL_NOT_FOUND`). Your project's CI does not need `bend` installed
(this plugin's own repository runs the gate in an optional CI job, but that is not required of users).

Specs whose implementation is prose (a `SKILL.md` or an agent definition) are not turned into laws. Their
decision-table rows are checked instead by the plugin's eval suite under `evals/` (one case per row, run with
`claude plugin eval ./plugins/sdd-workflow`); see `.claude/skill-evals/README.md` in the repository for how it
relates to the skill-quality evals.

### What PASS means

> **PASS guarantees that the reference model (`main.bend`) satisfies the approved laws. It does not prove that the
> project's implementation is correct.** The model is a small Bend rewrite of the implementation; a mismatch between
> the two cannot be detected by a proof. After editing a file named in `# model-of:`, the hook reminds you to review
> the model and the laws.

### Layout

```
.sdd/laws/{feature}/        # hierarchical specs mirror the spec hierarchy, e.g. laws/auth/user-login/
├── LAWS.bend               # law declarations. Leading comments: `# spec:` and `# approved:`
├── PROOF.bend              # proofs; must import LAWS
└── main.bend               # reference model (optional). Leading comments: `# spec:` and `# model-of:`
```

The spec points to the directory in its front matter (a pointer, not a dependency; never put it in `depends-on`):

```yaml
laws: ["laws/auth/user-login"]   # relative to ${SDD_ROOT}
laws-status: "approved"          # none | drafted | approved | proven
```

`LAWS.bend` must start with `# spec: <the spec's id>`. A law directory whose `# spec:` is missing, does not resolve
to a spec, or is not listed in that spec's `laws:` is an **orphan** and fails the gate (and `front-matter-reviewer --cross-ref`).

### Approval (a human step)

A law counts only after a person reviews it and appends an approval line that binds to the current law text:

```
# approved: 2026-10-17 @reviewer sha256:3f9a1c0b7d2e
```

Get the hash with `python3 "${CLAUDE_PLUGIN_ROOT}/skills/run-checklist/scripts/run-verification.py" proof --print-laws-hash --laws-dir .sdd/laws/auth/user-login`.
The hash covers everything after the leading comment block, so adding the approval line does not expire it, but any
change to the law text (even spacing inside a line) does, and the gate then reports `SKIPPED` with the new hash. AI never writes
this line; review it in the PR. Moving `laws-status` to `approved` / `proven` is also a human step.

### Drafting laws with `/draft-laws`

Instead of writing `LAWS.bend` by hand, `/draft-laws` drafts it from the spec in two stages. It never calls `bend` and never writes an approval line.

1. `/draft-laws draft {feature}` extracts laws from structured spec sections (decision tables, aggregation rules, constraints, numeric NFR targets; at most `laws.max_laws`, default 10) and writes `LAWS.bend`. Each law carries `# source: <spec id> §<section> sha256:<section hash>`, and the model functions the laws rely on are listed in `# model-api:` lines. If an unapproved `LAWS.bend` already exists, or an approved one does, the new proposal goes to `LAWS.draft.bend` (adopt or delete it yourself; `--overwrite` replaces only an unapproved `LAWS.bend`). A report (`task/{ticket}/laws-draft-report.md` with `--ticket`) lists adopted laws, the model API, rejected candidates and the static-check result. Adding `laws:` / `laws-status: drafted` to the spec is only proposed.
2. Review the laws, then approve them yourself (see Approval).
3. `/draft-laws model {feature}` is refused unless `LAWS.bend` has a valid approval line; otherwise it writes `main.bend` and `PROOF.bend` from the `# model-api:` lines. It does not modify `LAWS.bend`.

### Running it

`/run-checklist {feature} {ticket}` verifies `CHK-205` (generated only for specs with `laws:`); `--category proof` verifies just that item.
It calls `run-verification.py proof --laws-dir ...` once for all directories and records the worst status
(FAIL > TIMEOUT > TOOL_NOT_FOUND > SKIPPED > PASS). `bend` always runs with `BEND_NO_TELEMETRY=1`, and only
`import Base` and aliased relative imports of `.bend` files inside the laws directory (`import ./main.bend as Model`, the form Bend requires) are allowed; anything else, including a local import without `as <Name>`, fails before `bend` starts.
Approved directories can carry a non-blocking `warnings` array (`source_drift` / `source_invalid`) when a law's `# source:` section hash no longer matches the spec; it is shown on `CHK-205` and never changes the status. The `post-tool-use` hook also suggests re-drafting when a law no longer matches the spec after you edit a spec that has `laws:`.
Options: `--verdict` (extra Lean re-check, falls back with `verdict: "unavailable"`), `--timeout`; `.sdd-config.json` keys: `directories.laws`, `proof.timeout_seconds`, `proof.verdict`.
macOS / Linux only (Windows via WSL). Verified against Bend v2.0.37; the Lean re-check needs Lean v4.34.0.

### Writing the model

- Keep the model small: only constraints, invariants and postconditions. IO, external boundaries and performance are out of scope
- Bend requires every local import to carry an alias (`import ./LAWS.bend as Laws`); a law `X` is then proven by `def Laws.X` in `PROOF.bend`. The model's functions must not call a law, and a proof must not reach itself through the law it proves; keep function names and law names distinct (function `sort`, law `sort_preserves_length`)
- Revising a law means re-approving it

## Known Limitations

- **`adr/` drift against the implementation is not detected automatically.** `/check-spec` compares the
  implementation with the abstract spec, and `--full` adds document-level `PRD ↔ spec ↔ adr` review — no
  check reads an `adr/` entry and verifies the code still matches it. Review the decision log by hand
  (`/render-adr-review adr/{feature-name}.md` helps) when an implementation changes a recorded decision, and
  record the reversal as a **new** entry with a `Supersedes` item rather than editing the old one.
- **Markdown link health is not verified.** Neither `/check-spec` nor `doc-consistency-checker` reports
  dangling links, so after deleting or renaming a document, find the leftover references yourself (see the
  `grep` in "Extracting Existing `*_design.md` Files into `adr/`").

## About Hooks

This plugin automatically loads `.sdd-config.json` and sets environment variables at session start.
**Hooks are automatically enabled when the plugin is installed. No additional configuration is required.**

### Hook Behavior

| Hook            | Trigger      | Description                                                           |
|:----------------|:-------------|:----------------------------------------------------------------------|
| `session-start` | SessionStart | Loads settings from `.sdd-config.json` and sets environment variables |
| `user-prompt-submit` | UserPromptSubmit | Detects Vibe Coding signals (vague instructions) in the user prompt and injects a clarification reminder |
| `pre-tool-use`  | PreToolUse (Write/Edit) | Denies writes to `.sdd/` documents that violate file naming conventions, and injects `CONSTITUTION.md` principles when editing implementation source code (once per session) |
| `pre-agent-implementer` | PreToolUse (Agent) | Denies the start of the `implementer` agent when no human approval of the ticket's plan is recorded (Claude Code only) |
| `post-tool-use` | PostToolUse (Write/Edit) | Reminds about document consistency checks after editing `.sdd/` docs or source files with a matching spec (or points at the `adr/` migration when only a v4.x design doc matches); also reminds to re-run the proof gate after a `.bend` law file edit and to review the reference model after editing a file named in a `main.bend` `# model-of:` line |

### Environment Variables Set

The following environment variables are automatically set at session start:

| Environment Variable     | Default              | Description                             |
|:-------------------------|:---------------------|:----------------------------------------|
| `SDD_ROOT`               | `.sdd`               | Root directory                          |
| `SDD_LANG`               | `en`                 | Language setting                        |
| `SDD_REQUIREMENT_DIR`    | `requirement`        | Requirements specification directory    |
| `SDD_SPECIFICATION_DIR`  | `specification`      | Specification document directory        |
| `SDD_ADR_DIR`            | `adr`                | Decision log (ADR) directory            |
| `SDD_TASK_DIR`           | `task`               | Task log directory                      |
| `SDD_REQUIREMENT_PATH`   | `.sdd/requirement`   | Requirements specification full path    |
| `SDD_SPECIFICATION_PATH` | `.sdd/specification` | Specification document full path        |
| `SDD_ADR_PATH`           | `.sdd/adr`           | Decision log (ADR) full path            |
| `SDD_TASK_PATH`          | `.sdd/task`          | Task log full path                      |
| `SDD_LAWS_DIR`           | `laws`               | Bend law directory (opt-in proof gate)  |
| `SDD_LAWS_PATH`          | `.sdd/laws`          | Bend law directory full path            |
| `SDD_INDEX`              | `on`                 | Set to `on` while the document index is enabled (`index: true`, the default). Left unset when `index` is `false`, which is how skills detect that the index fast path is unavailable |

### Hook Debugging

To check hook registration status:

```bash
claude --debug
```

## Tool Permissions

Every skill in this plugin declares `allowed-tools` in its front matter. That field is a **pre-approval of tool
permissions** — the tool calls a skill may make without asking you. It is *not* a restriction: every tool stays
callable, and anything that is not pre-approved simply falls back to the normal confirmation prompt.

This plugin keeps that pre-approval deliberately narrow: no skill pre-approves bare `Bash`, so none of them can run an
arbitrary shell command without asking, and writes are pre-approved only inside your documents and a fixed set of setup
files.

| Operation                                                               | Pre-approved scope                                                          | Behavior                        |
|:------------------------------------------------------------------------|:----------------------------------------------------------------------------|:--------------------------------|
| AI-SDD document writes                                                  | `Edit(.sdd/**)`                                                             | Applied without a prompt        |
| Setup files for `/sdd-init`, `/constitution`, `/recommend-front-matter` | `Edit(CLAUDE.md)`, `Edit(.sdd-config.json)`, `Edit(.claude/rules/**)`       | Applied without a prompt        |
| Bundled helper scripts (one fixed path per script, see the caveat below) | `Bash(python3 "${CLAUDE_PLUGIN_ROOT}/skills/<name>/scripts/<script>.py" *)` | Applied without a prompt        |
| Everything else                                                         | Not pre-approved                                                            | Claude Code asks you to confirm |

"Everything else" covers writes outside the paths above, arbitrary shell commands, the delete commands `git rm` / `rm`,
and any test or linter invoked directly. `/task-cleanup` pre-approves only its two bundled scripts (`delete-plan.py`, which never deletes, and
`verify-adr.py`), so you are still asked before each `git rm` / `rm` deletion. `/implement` pre-approves only the bundled read-only
script `plan_check.py` (is an approved plan recorded?) and the two read-only commands `git rev-parse` and `git status` (to record the start
commit and the changes already uncommitted); the commands the
`implementer` agent runs for tests and linters are not pre-approved by the skill.
Before any of those deletions, `/task-cleanup` checks that the target is a single ticket directory strictly under the
task root and shows the resolved path in the confirmation.

### A Pre-Approved Script That Runs Your Project's Commands

`/run-checklist` also pre-approves the `Agent` tool, only to start the read-only `impl-reviewer` (read-only tools only; it cannot edit files or run commands) for the spec consistency check.

The "bundled helper scripts" row deserves a closer look, because one of those scripts is not self-contained.
`/run-checklist` pre-approves

```
Bash(python3 "${CLAUDE_PLUGIN_ROOT}/skills/run-checklist/scripts/run-verification.py" *)
```

and that script executes **your project's own test, lint, type-check, and audit commands** itself via `subprocess`,
without a further prompt. It detects the project type from a manifest file (`package.json`, `pyproject.toml`,
`Cargo.toml`, `go.mod`, `setup.py`, `requirements.txt`, `Gemfile`, or — with no manifest at all — a `tests/` or
`test/` directory containing `test_*.py` / `*_test.py`) and then runs the first available command from a fixed table:

| Project type | Commands it may run                                                                      |
|:-------------|:-----------------------------------------------------------------------------------------|
| Node         | `npm test`, `npx eslint .` / `eslint .`, `npx tsc --noEmit` / `tsc --noEmit`, `npm audit` |
| Python       | `pytest`, `ruff check .`, `mypy .`, `pip-audit` / `safety check`                          |
| Rust         | `cargo test`, `cargo clippy`, `cargo audit`                                               |
| Go           | `go test ./...`, `golangci-lint run`, `govulncheck ./...`                                 |
| Ruby         | `bundle exec rspec`, `bundle exec rubocop`, `bundle exec bundler-audit`                   |

Approving the wrapper once therefore lets those commands run for that invocation. Two limits keep it bounded: the table
above is the *only* source of commands — a verification command written inside a `checklist.md` item is never executed,
only recorded as a manual instruction, because `allowed-tools` grants the script and not bare `Bash` — and each command
is killed after 300 seconds.

If you would rather confirm each command, don't run `/run-checklist` — run your test, lint, and audit commands yourself
and tick the items in `task/{ticket-number}/checklist.md` by hand.

Of the bundled helper scripts, `run-verification.py` is the only one that runs your project's commands. The only other
process the rest start is `git`, to read the repository state.

### Reducing Confirmation Prompts

If you would rather not be asked, grant the permissions yourself in your project's `.claude/settings.json` (or your user
`~/.claude/settings.json`):

```json
{
  "permissions": {
    "allow": [
      "Edit(.sdd/**)",
      "Bash(npm test:*)",
      "Bash(git rm:*)",
      "Bash(rm:*)"
    ]
  }
}
```

The last two cover `/task-cleanup`'s step 9, which deletes with `git rm`
(tracked paths) or `rm` (untracked ones). `Bash(rm:*)` allows *any* `rm`, so add it only if that is acceptable to you.

**Use `Edit(<path>)`, not `Write(<path>)`.** `Write(<path>)` is not matched by file permission checks; an
`Edit(<path>)` rule covers *all* file-editing tools, including Write.

### Custom SDD Root

If `.sdd-config.json` sets `root` to something other than `.sdd`, the plugin's `Edit(.sdd/**)` pre-approval no longer
matches your documents, so document writes fall back to a confirmation prompt. `allowed-tools` cannot reference
`${SDD_ROOT}` (only `${CLAUDE_PLUGIN_ROOT}`, `${CLAUDE_SKILL_DIR}`, and `${CLAUDE_PROJECT_DIR}` are expanded there), so
add a rule for your own root to `.claude/settings.json`:

```json
{
  "permissions": {
    "allow": [
      "Edit(docs/sdd/**)"
    ]
  }
}
```

## Serena MCP Integration (Optional)

Configure [Serena](https://github.com/oraios/serena) MCP to enable enhanced functionality through semantic code
analysis.

### What is Serena?

Serena is a semantic code analysis tool based on LSP (Language Server Protocol) that supports 30+ programming languages.
It enables symbol-level code search and analysis.

### Configuration

Add the following to your project's `.mcp.json`:

```json
{
  "mcpServers": {
    "serena": {
      "type": "stdio",
      "command": "uvx",
      "args": [
        "--from",
        "git+https://github.com/oraios/serena",
        "serena",
        "start-mcp-server",
        "--context",
        "ide-assistant",
        "--project",
        ".",
        "--enable-web-dashboard",
        "false"
      ]
    }
  }
}
```

### Enhanced Features

| Skill             | Enhancement with Serena                                                                       |
|:------------------|:----------------------------------------------------------------------------------------------|
| `/generate-spec`  | References existing code API/type definitions for consistent specification generation         |
| `/check-spec`     | Provides high-precision API implementation and signature verification via symbol-based search (read-only lookups by the `impl-reviewer` agent; the Serena server must be named `serena`) |
| `/task-breakdown` | Analyzes change impact scope for accurate task dependency mapping                             |

### Without Serena

All features work without Serena. Text-based search (Grep/Glob) is used for analysis and works language-agnostically.

## AI-SDD Development Flow

```
Specify → Plan → Tasks → Implement & Review
```

### Recommended Directory Structure

Both flat and hierarchical structures are supported.

#### Flat Structure (for small to medium projects)

```
.sdd/
├── CONSTITUTION.md               # Project constitution (highest level)
├── PRD_TEMPLATE.md               # PRD template (optional)
├── SPECIFICATION_TEMPLATE.md     # Abstract specification template (optional)
├── DESIGN_DOC_TEMPLATE.md        # Technical design document template (optional)
├── ADR_TEMPLATE.md               # Decision log (ADR) template (optional)
├── requirement/                  # PRD (Requirements Specification)
│   └── {feature-name}.md
├── specification/                # Persistent knowledge assets
│   └── {feature-name}_spec.md    # Abstract specification
├── adr/                          # Persistent decision log
│   └── {feature-name}.md         # Decisions and rationale (append-only)
└── task/                         # Temporary task logs (deleted after implementation)
    └── {ticket-number}/
        └── design-draft.md       # Technical design draft, deleted after implementation
```

#### Hierarchical Structure (for medium to large projects)

```
.sdd/
├── CONSTITUTION.md               # Project constitution (highest level)
├── PRD_TEMPLATE.md               # PRD template (optional)
├── SPECIFICATION_TEMPLATE.md     # Abstract specification template (optional)
├── DESIGN_DOC_TEMPLATE.md        # Technical design document template (optional)
├── ADR_TEMPLATE.md               # Decision log (ADR) template (optional)
├── requirement/                  # PRD (Requirements Specification)
│   ├── {feature-name}.md         # Top-level feature (backward compatible with flat structure)
│   └── {parent-feature}/         # Parent feature directory
│       ├── index.md              # Parent feature overview and requirements list
│       └── {child-feature}.md    # Child feature requirements
├── specification/                # Persistent knowledge assets
│   ├── {feature-name}_spec.md    # Top-level feature (backward compatible with flat structure)
│   └── {parent-feature}/         # Parent feature directory
│       ├── index_spec.md         # Parent feature abstract specification
│       └── {child-feature}_spec.md   # Child feature abstract specification
├── adr/                          # Persistent decision log
│   ├── {feature-name}.md         # Top-level feature (backward compatible with flat structure)
│   └── {parent-feature}/         # Parent feature directory
│       ├── index.md              # Parent feature decision log
│       └── {child-feature}.md    # Child feature decision log
└── task/                         # Temporary task logs (deleted after implementation)
    └── {ticket-number}/
        └── design-draft.md       # Technical design draft, deleted after implementation
```

#### Document Dependencies

```
CONSTITUTION.md → requirement/ → *_spec.md → task/{ticket-number}/design-draft.md → Implementation
```

`adr/{feature-name}.md` persists the decisions, rationale, and rejected alternatives extracted
from `design-draft.md` before it is deleted (append-only; see [Migration from v4.x](#migration-from-v4x)
if you have existing persisted `*_design.md` files to convert).

All documents are created following `CONSTITUTION.md` project principles.

**Hierarchical structure usage examples**:

```
/generate-prd auth/user-login   # Generate user-login PRD under auth domain
/generate-spec auth/user-login  # Generate specification under auth domain
/check-spec auth                # Check consistency for entire auth domain
```

### Project Configuration File

Place a `.sdd-config.json` file in your project root to customize directory names and language.

```json
{
  "root": ".sdd",
  "lang": "en",
  "directories": {
    "requirement": "requirement",
    "specification": "specification",
    "adr": "adr",
    "task": "task"
  },
  "index": true,
  "naming": {
    "ignore_patterns": ["*_test.md"]
  }
}
```

| Setting                     | Default         | Description                                                                                       |
|:----------------------------|:----------------|:--------------------------------------------------------------------------------------------------|
| `root`                      | `.sdd`          | Root directory                                                                                    |
| `lang`                      | `en`            | Language (`en` or `ja`)                                                                           |
| `directories.requirement`   | `requirement`   | PRD (Requirements Specification) directory                                                        |
| `directories.specification` | `specification` | Specification/design document directory                                                           |
| `directories.adr`           | `adr`           | Architecture Decision Record (decision log) directory                                             |
| `directories.task`          | `task`          | Temporary task logs directory                                                                     |
| `directories.laws`          | `laws`          | Bend law directory for the opt-in proof gate                                                      |
| `proof.timeout_seconds`     | `300`           | Proof gate time limit per laws directory (positive integer)                                       |
| `proof.verdict`             | `false`         | Also re-check with the Lean kernel (`--verdict`)                                                  |
| `index`                     | `true`          | Boolean. Build a compressed `.sdd` document index (SQLite → `index.md`) at session start for token reduction. Set to `false` to disable. |
| `naming.ignore_patterns`    | `[]`            | Glob patterns (`fnmatch` syntax) matched against a file's basename. Matching files skip the `requirement`/`specification` naming check (e.g. `*_test.md` for test fixtures). |

**Notes**:

- If the configuration file doesn't exist, default values are used
- Partial configuration is supported (unspecified items use defaults)

## Plugin Structure

```
sdd-workflow/
├── .claude-plugin/
│   └── plugin.json                # Plugin manifest
├── agents/
│   ├── prd-reviewer.md            # PRD review and CONSTITUTION compliance agent
│   ├── spec-reviewer.md           # Specification review agent
│   ├── requirement-analyzer.md    # Requirement analysis agent
│   ├── clarification-assistant.md # Specification clarification assistant
│   ├── front-matter-reviewer.md   # YAML front matter validation agent
│   ├── implementer.md             # Implementation agent (fresh context, started by implement)
│   ├── impl-reviewer.md           # Implementation review agent (read-only, started by check-spec and run-checklist)
│   ├── readiness-reviewer.md      # Task readiness review agent (read-only, started by task-breakdown)
│   └── cross-prd-reviewer.md      # Cross-PRD consistency review agent
├── shared/                        # Support files shared by skills and agents
│   ├── references/                # Centralized reference documentation
│   │   ├── document_dependencies.md           # Document dependency chain
│   │   ├── front_matter_*.md                  # YAML front matter references
│   │   └── prerequisites_*.md                 # Prerequisite references
│   ├── examples/                  # Agent usage examples
│   └── templates/{en,ja}/         # Agent output templates (language-specific)
├── skills/
│   ├── sdd-init/                  # AI-SDD workflow initialization
│   ├── constitution/              # Project constitution management
│   ├── constitution-validate/     # Constitution compliance check (forked context; called by /constitution validate)
│   ├── generate-spec/             # Specification generation
│   ├── generate-design-draft/     # Ticket design draft generation
│   ├── generate-prd/              # PRD generation
│   ├── check-spec/                # Consistency check
│   ├── task-breakdown/            # Task breakdown
│   ├── implement/                 # TDD-based implementation (caller: approval check, start record, relays stop points)
│   ├── implement-execution/       # TDD procedure for implementer (loaded by the agent)
│   ├── clarify/                   # Specification clarification
│   ├── task-cleanup/              # Task cleanup
│   ├── render-adr-review/         # ADR-axis review HTML rendering
│   ├── checklist/                 # Quality checklist generation
│   ├── run-checklist/             # Automated checklist verification
│   ├── recommend-front-matter/    # YAML front matter recommendation
│   ├── plan-refactor/             # Refactoring planning
│   ├── draft-laws/                # Bend law drafting and approval flow
│   ├── migrate-design-to-adr/     # v4.x design doc → adr/ migration
│   ├── generate-usecase-diagram/  # Use case diagram generation (sub-skill)
│   ├── analyze-requirements/      # Requirements analysis (sub-skill)
│   ├── generate-requirements-diagram/ # Requirements diagram generation (sub-skill)
│   ├── finalize-prd/              # PRD finalization (sub-skill)
│   ├── vibe-detector/             # Vibe Coding detection skill
│   ├── doc-consistency-checker/   # Document consistency checker
│   ├── spec-review/               # Review criteria for spec-reviewer (loaded by the agent)
│   ├── impl-review/               # Review criteria for impl-reviewer (loaded by the agent)
│   ├── readiness-review/          # Review criteria for readiness-reviewer (loaded by the agent)
│   ├── prd-review/                # Review criteria for prd-reviewer (loaded by the agent)
│   ├── requirement-analysis/      # Procedures for requirement-analyzer (loaded by the agent)
│   ├── clarification-analysis/    # Procedures for clarification-assistant (loaded by the agent)
│   ├── front-matter-review/       # Checklists for front-matter-reviewer (loaded by the agent)
│   └── cross-prd-review/          # Review criteria for cross-prd-reviewer (loaded by the agent)
│   # Each skill contains:
│   # ├── SKILL.md                 # Skill definition
│   # ├── templates/{en,ja}/       # Language-specific templates
│   # ├── references/              # Skill-specific references (shared ones are read from shared/ directly)
│   # └── examples/                # Usage examples (optional)
├── hooks/
│   └── hooks.json                 # Hooks configuration
├── scripts/
│   ├── run-python.sh              # Hook launcher (finds Python 3)
│   ├── session-start.py           # Session start initialization script
│   ├── user-prompt-submit.py      # Vibe Coding signal detection
│   ├── pre-tool-use.py            # .sdd/ file naming validation, CONSTITUTION injection
│   ├── pre-agent-implementer.py   # Denies starting implementer without an approved plan
│   ├── post-tool-use.py           # Document update omission detection
│   ├── sdd_index.py               # Structured index generation for .sdd/ documents
│   ├── hook_common.py             # Shared: stdin/stdout, path resolution, .sdd-config loading
│   ├── fm_parser.py               # Shared: front matter detection and parsing
│   ├── plan_check.py              # Shared: is an approved plan recorded for the ticket?
│   ├── laws_header.py             # Shared: Bend law-file conventions (proof gate)
│   ├── naming.py                  # Shared: naming convention validation, document type detection
│   ├── doc_walker.py              # Shared: target document traversal, design doc lookup
│   └── env_export.py              # Shared: export writing to CLAUDE_ENV_FILE
├── AI-SDD-PRINCIPLES.source.md
├── LICENSE
├── README.md
├── README.ja.md
├── CHANGELOG.md
└── CHANGELOG.ja.md
```

## License

MIT License
