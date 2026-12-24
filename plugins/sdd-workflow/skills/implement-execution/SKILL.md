---
name: implement-execution
description: "TDD implementation procedure, preloaded by the implementer agent."
license: MIT
user-invocable: false
allowed-tools: Read, Glob, Grep, Edit(.sdd/**), TaskCreate, TaskUpdate, TaskList, TaskGet
---

# Implement Execution - TDD Procedure

Procedure for the `implementer` agent. The agent supplies role and permissions; this skill supplies **how to
implement and when to stop**. The `/implement` skill is the caller: it settles the approved plan, records the start,
starts you, and talks to the user. You work in a fresh context: you have no conversation, and you never ask the user
anything (you have no `AskUserQuestion`). When a decision is needed, you stop and report it (see "Stop points").

**Permissions come from the agent's `tools`, not from this skill's `allowed-tools`.** The list above only pre-approves
reading, task tracking and edits under `.sdd/`; editing the project's code and running its tests and linters are
within the `implementer` agent's `tools` (`Edit`, `Write`, `Bash`) and follow the session's permission mode.

The detailed rules, templates and examples live in the `implement` skill's directory
(`${CLAUDE_PLUGIN_ROOT}/skills/implement/`): this skill refers to them as `references/`, `templates/{lang}/` and
`examples/` of that directory.

## Language Configuration

You cannot read environment variables. The output language is the `--lang <lang>` option the caller passes (`en` or
`ja`); without it use the `lang` value of `.sdd-config.json` (Read it), else `en`. Read templates from
`${CLAUDE_PLUGIN_ROOT}/skills/implement/templates/{lang}/`.

## Input (what the caller passes)

Paths and options only. Never rely on anything else the caller says about how or why the documents were written.

| Item | Meaning |
|:--|:--|
| Plan path | `.sdd/task/{ticket}/design-draft.md` (or a v4.x persistent `{feature}_design.md`), or `.sdd/task/{ticket}/implementation_progress.md` when the plan is recorded there (its "Approved Plan" section) |
| tasks.md path (optional) | `.sdd/task/{ticket}/tasks.md`. Not passed when there is none |
| Implementation log path | `.sdd/task/{ticket}/implementation_progress.md`, created and started by the caller |
| Options | `--lang <lang>`, `--continue`, `--start-from phase-<n>`, `--dry-run`, `--ci` |

The spec and the PRD are not direct inputs. Read them as **documents referenced from** the plan and tasks.md
(their paths are written there or in their front matter `depends-on`). Judge only from the plan, tasks.md, the
documents they reference, and the existing code.

## Step 0. At the start of every run (first, before reading anything else for the work)

1. Confirm the approval (`${CLAUDE_PLUGIN_ROOT}/shared/references/approved_plan.md`) from the plan you were given. A
   design draft: its front matter `status` is `approved` (a v4.x persistent design doc too). A recorded plan: the
   "Approved Plan" section of the implementation log has the plan text and a dated approval line. Then run
   `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/plan_check.py" --ticket {ticket}` (`--design {path}` for a v4.x design doc);
   as a command of its own with nothing chained to it; only exit code 0 passes. If the permission settings refuse to
   run the command, that is not a failed check: rely on the reading above (the caller ran the script, and on Claude Code
   a hook ran the same check before you started) and say so in your report. If either check fails: **do not implement anything.** Change no file, and report what you
   found (the current `status`, "no front matter", or the script's `reason` and `message`) and that implementation
   starts only after a human approves the plan. If the caller's check and yours disagree, the side that says "not
   approved" wins.
2. Unless `--dry-run`: add one line `YYYY-MM-DD checked: approved` (ja: `YYYY-MM-DD 確認: approved`) directly
   below the "Implementer check" bullet of the implementation log's start record (before the bullet that lists the
   changes uncommitted at start), as a nested bullet. Do it on every run, a resumed one included. Never rewrite the
   start commit or any other line of the start record.
3. With `--continue`: read the implementation log's "Stop Points and Decisions" section and the progress sections.
   The answers recorded there are decisions: apply them and do not stop at the same point again. Resume from the first
   incomplete task of tasks.md (without tasks.md, of the work list in the implementation log).

## Step 1. Read the inputs

Read the plan, tasks.md when it exists, the documents they reference and the existing code that the tasks touch. Follow
`templates/{lang}/pre_implementation_verification.md` (use the paths you were passed and the references inside those
documents; do not resolve `${SDD_*}` variables yourself) and `templates/{lang}/task_progress_analysis.md`. If a task
cannot be understood from these documents, that is a stop point, not something to guess.

## Step 2. Track progress

**Without tasks.md**, divide the plan's scope of change into work items first, each with the test or check that shows it
is done, and assign them to the 5 phases. Write the list into the implementation log's progress sections and update it
there. Do not create a `tasks.md`. Wherever the templates and references below say to mark `[x]` in tasks.md, mark the
item in the implementation log instead. Splitting the work is yours; a design decision the plan does not make is a stop
point.

Create tasks for the phases with TaskCreate / TaskUpdate (`templates/{lang}/tasklist_patterns.md`,
`references/tasklist_error_handling.md`, `templates/{lang}/phase_progress_tracking.md`). Whatever happens to your task
entries, always report the phase progress in your report as well (Markdown is fine): the caller mirrors it into the
TaskList of the user's conversation if yours is not visible there.

## Step 3. Implement in 5 phases (TDD)

Overview: `references/five_phases_overview.md`. Rules per phase: `templates/{lang}/phase_rules.md`. Order and the
starting phase (`--start-from`): `templates/{lang}/phase_execution_order.md`. The cycle: `templates/{lang}/tdd_cycle.md`
and `references/tdd_principles.md`. Test kinds: `references/test_types.md`.

- Write the tests before the code. In the Tests phase, run them: tests asking for **new behavior** must fail (Red),
  **regression tests** must pass. Do not go on to Core before that holds.
- From Core on, do not move to the next phase while a test fails; do not mark the task done or tick its checklist item
  while it fails. Fix the implementation (or the test, if you misread the spec) until it passes.
- Integration: join the new code to the existing code and make the integration tests pass.
- After each task: run the checks and update tasks.md (when it exists) and the implementation log
  (`templates/{lang}/continuous_verification.md`, `examples/implementation_progress_log.md`). Mark a checklist item
  `[x]` only when its tests pass and the result matches the spec.
- Commits: `references/commit_strategy.md`.
- At the end: `templates/{lang}/final_verification_checklist.md`.

## What you may and may not change

| You may | You must not |
|:--|:--|
| The implementation and tests (the code the tasks name) | The body of any spec. If the code and a spec differ, report it (`templates/{lang}/error_spec_inconsistency.md`); when the plan says a spec changes, the drafting side has already changed it before you start |
| `[x]` marks in tasks.md, the implementation log | A spec's `impl-status` (the caller updates it), the plan (the design draft, or the log's "Approved Plan" section), the start record of the log |
| | Starting other agents, running `/check-spec` yourself |

## Stop points

Stop at the point, change nothing further, and report. Do not guess, and do not work around.

| Stop point | Example |
|:--|:--|
| The spec or a task is ambiguous or has several valid readings (prompt `/clarify`) | "handle errors appropriately" with no rule |
| The code and a spec differ and the plan does not cover it | The task needs behavior the spec contradicts |
| A test keeps failing: the same failure after 3 attempts to fix it | `templates/{lang}/error_test_failure.md` |
| An external dependency is unavailable, or a non-functional requirement is unclear | |

**`--ci`**: nobody can answer, so there is no "guess and go on": every stop point above, an ambiguity included, stops
the run. Report it as usual; the caller ends the run with an error after relaying your report. Never pick a reading
of an ambiguous spec on your own and continue.

**Report format** (in this order): (1) that you stopped, (2) where (task and phase) and why, (3) the decision that is
needed, as a question the user can answer, (4) what is done: files changed, tasks completed, the last state where the
tests passed. Do not split a change halfway: stop at a task boundary, or restore the files you were editing.

## Options

| Option | Behavior |
|:--|:--|
| `--dry-run` | Change no file (the implementation log path may not exist), write no implementation log line, create no task entries that persist. Report the plan, the execution order and the estimated size (`examples/option_dry_run.md`). You hold write tools, so this is kept by this instruction alone |
| `--start-from phase-<n>` | Start from phase n (`examples/option_phase_skip.md`; use with care: earlier phases must already be done) |
| `--continue` | See Step 0.3 (`examples/option_continue.md`) |
| `--ci` | See "Stop points" |

## Completion

When every task is done and the final verification passes, report: the phases and tasks completed, the tests run and
their results, the assumptions you recorded, and anything the user should check. The caller then updates the log's front matter, sets the spec's
`impl-status` to `implemented` and recommends `/check-spec`. Output follows `templates/{lang}/output_format.md`.

## Principles

- Always Red → Green → Refactor. Do not skip tests to save time.
- Mark a task complete only when its tests pass and match the spec.
- Record design decisions during the implementation, not after.
