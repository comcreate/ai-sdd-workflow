# Fresh Context Principle

Review, check and implementation work starts in a **fresh context**. A reviewer, checker or implementer that shares the
author's conversation history inherits the author's assumptions and tends to confirm them instead of checking them.

A fresh context is made in one of two ways: a **new subagent** started by the caller, or a **forked skill**
(`context: fork`) that does not carry the caller's conversation. Opening a new session by hand is a fallback guidance
for the user, never the default.

## Rules

1. **Start fresh**: An agent or forked skill decides only from its explicit input (`$ARGUMENTS`), the files it reads
   itself, and the skills preloaded through `skills:`. It never relies on the caller's earlier conversation, nor on
   the author's claims ("the tests already pass", "the spec follows the PRD").
2. **Stop when a fresh context cannot be established**: If it detects that it cannot judge independently, it MUST NOT
   continue silently. It stops, reports why, and tells the caller (or the user, for a forked skill) how to retry.
3. **Never degrade silently**: A review, check or implementation produced after ignoring this stop condition is
   invalid. Do not produce a partial report that looks complete.

## Targets

| Target | How the fresh context is made | Started by |
|:--|:--|:--|
| `spec-reviewer`, `prd-reviewer`, `cross-prd-reviewer`, `front-matter-reviewer`, `requirement-analyzer`, `clarification-assistant` | New subagent (read-only) | generate-spec, generate-prd, check-spec (`front-matter-reviewer` always, `spec-reviewer` with `--full`), clarify and others |
| `readiness-reviewer` | New subagent (read-only) | task-breakdown |
| `impl-reviewer` | New subagent (read-only) | check-spec |
| `implementer` | New subagent (can write: edit, shell) | implement |
| `doc-consistency-checker` | Forked skill (`context: fork`) | the hook hint after a document update |
| `run-checklist` | Forked skill (`context: fork`) | the user (`/run-checklist`) |
| `constitution-validate` | Forked skill (`context: fork`) | `/constitution validate` |

## Stop Conditions

| Condition                                                                   | Action                                         |
|:----------------------------------------------------------------------------|:-----------------------------------------------|
| The target (file path or feature) is missing or cannot be resolved           | Stop and report the missing input              |
| The input carries the author's rationale or conversation excerpts as evidence | Stop and ask the caller to pass only paths      |
| The agent was resumed on top of a previous run of itself for the same target | Stop and ask the caller to start a new run (`implementer` is the one exception: `--continue` starts a **new** run that reads the recorded answers) |
| The caller cannot start a new agent context or a forked skill                | Stop and report that the work was not run       |
| `implementer` only: the design draft's `status` is not `approved` (or it has no front matter) | Change nothing and report the value found |

## Stop Report

State in this order: (1) that the work was stopped, (2) which condition above applied, (3) what the caller must do
(start a new subagent with the target path only, or run where subagents can be started), (4) that no findings or
changes were produced.

## Caller Rules

These rules bind every skill that starts one of the targets above (`generate-spec`, `generate-prd`, `check-spec`,
`task-breakdown`, `implement`, `clarify`, `constitution`, and any calling agent).

1. **New run every time**: Start a new subagent (or forked skill) for each review, check or implementation. Never
   resume a previous run. A resumed implementation (`--continue`) is a new `implementer` run that reads the answers
   recorded in the implementation log.
2. **Paths only**: Pass the target path(s), the reference source path(s), and options. Never pass the author's
   rationale, a summary of the drafting or implementation conversation, or excerpts of it.
3. **No fresh context, no work**: If a fresh context cannot be made, do not do the review, check or implementation in the
   current conversation and do not skip it silently. Stop and state in the output that it was not run and why (see
   the table below). In `--ci` mode, end the run with an error.
4. **`--ci` still reviews**: `--ci` removes questions, not reviews or checks. Run the reviewer as usual, apply no fix
   automatically, and list every fix proposal in the output as "not applied (CI)" for a human to decide.

## When a Fresh Context Cannot Be Made

| Target | Interactive | `--ci` |
|:--|:--|:--|
| The 6 review agents | Stop; report that the review was not run | End with an error |
| `readiness-reviewer`, `impl-reviewer` | Same | End with an error |
| `doc-consistency-checker`, `run-checklist`, `constitution-validate` (forked skills) | Same | End with an error (`/constitution` has no `--ci`: the report "validation was not run" is the signal, and a non-interactive caller treats it as a failure) |
| `implementer` | Do not start the implementation; stop and report (advice: run `/implement` where subagents can be started) | End with an error |
| `check-spec` starts `impl-reviewer` with `verified: false`, except `not-applicable` (a rewrite did not fix it, or the start record or the plan is missing, or the script failed): the reviewer reports "could not be confirmed" | Print the report and tell the user | Print the report, then end with an error: a check that could not be made must not look like a pass |
| `check-spec` finds no ticket and no implementation log (`not-applicable`: nothing is under way, e.g. after `/task-cleanup`) | Report the plan check as "not applicable (not checked)"; this is not a failure | Do not end with an error (there is nothing to check, so no check was skipped) |
| A runtime that cannot start subagents or forks at all (for example Codex) | Do not substitute; stop and ask the user how to run it | End with an error |

This table does not apply to **`task-cleanup`'s proposal to set a spec's `status` to `approved`**: that is not a check
but a proposal to a human. In `--ci` mode it is recorded as pending, not an error.

Doing the work in the calling conversation is never allowed, because that brings the drafting or implementation
assumptions along: it would be a check by the same context, not a check in a fresh one.

## Relationship to Other Rules

- The agent stays thin: role, permissions, and execution context. Review perspectives, detection patterns, and
  output formats live in the preloaded skill (agent = OS, skill = application).
- Questions to the user belong to the caller: a subagent cannot ask (the `implementer` has no `AskUserQuestion`), so
  it stops and reports, and the caller asks and starts a new run.
- Approval is the human's: the drafting side drafts, a fresh context reviews and implements, and a human approves.
- Agents never start other agents (the depth stays at one level).
