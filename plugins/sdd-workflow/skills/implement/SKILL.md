---
name: implement
description: "Execute TDD-based implementation from an approved plan (design draft, or any plan a person approved), tracking progress in tasks.md when it exists"
argument-hint: "<feature-name> [ticket-number] [--continue] [--start-from phase-<n>] [--dry-run] [--ci]"
arguments: [feature-name, ticket-number]
license: MIT
user-invocable: true
allowed-tools: Read, Glob, Grep, AskUserQuestion, Agent, Edit(.sdd/**), Bash(git rev-parse *), Bash(git status *), Bash(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/plan_check.py" *), Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/plan_check.py *), TaskCreate, TaskUpdate, TaskList, TaskGet
---

# Implement - TDD-Based Implementation Execution

Execute implementation following TDD (Test-Driven Development) approach from a plan a person
approved. The plan's form does not matter; `design-draft.md` and `tasks.md` are optional.

**This skill is the caller.** It checks the prerequisites and the human's approval, records the start, starts the
`implementer` agent in a **fresh context** (a new subagent that does not see the conversation in which the plan was
drafted), and relays what the agent reports to the user: progress, and the questions the agent cannot ask itself. The
TDD procedure itself lives in the `implement-execution` skill, which the `implementer` agent preloads. The agent works
only from the approved plan, `tasks.md` when it exists, the documents they reference, and the existing code.

## Prerequisites

**Read the following prerequisite references before execution:**

- `${CLAUDE_PLUGIN_ROOT}/shared/references/prerequisites_plugin_update.md` - Check for plugin updates
- `${CLAUDE_PLUGIN_ROOT}/shared/references/prerequisites_principles.md` - Read only these sections of the AI-SDD principles document (not the whole file): § Role of Each Document and Abstraction Level → 2. Abstract Specification, § Role of Each Document and Abstraction Level → 3. Technical Design Document, § Role of Each Document and Abstraction Level → 4. Task Logs, § Task Type Determination, § Breaking Change Handling, § Document Update Triggers
- `${CLAUDE_PLUGIN_ROOT}/shared/references/approved_plan.md` - What the plan is, when it is approved, how it is recorded
- `${CLAUDE_PLUGIN_ROOT}/shared/references/prerequisites_directory_paths.md` - Resolve directory paths using `SDD_*` environment variables

### Documents

| Document             | Needed                                          | Location                     |
|:---------------------|:------------------------------------------------|:-----------------------------|
| **Abstract Spec**    | Yes. Missing: name `/generate-spec {description}` and end the run, writing nothing | `${CLAUDE_PROJECT_DIR}/${SDD_SPECIFICATION_PATH}/{feature}.md` **or** `{feature}_spec.md` |
| **Approved plan**    | Yes. Missing: made in step 2 (an error under `--ci`) | The design draft, or the "Approved Plan" section of the implementation log. Order: `approved_plan.md` |
| **Technical Design** | No. When it exists, it is the plan | `${CLAUDE_PROJECT_DIR}/${SDD_TASK_PATH}/{ticket}/design-draft.md` — **or**, in a project carried over from v4.x, `${CLAUDE_PROJECT_DIR}/${SDD_SPECIFICATION_PATH}/[{path}/]{feature}_design.md` |
| **Task Breakdown**   | No. When it exists, its tasks are implemented and its checklist is updated | `${CLAUDE_PROJECT_DIR}/${SDD_TASK_PATH}/{ticket}/tasks.md` |

* The design draft is **ticket-scoped with a fixed filename**, so its path does not vary with the spec's
  flat/hierarchical structure.
* **v4.x persistent design docs (`specification/*_design.md`)**: a project that started on AI-SDD v4.x may
  still contain these. They **remain valid** — read them as **supplementary input, and treat their absence as
  normal**. Do not create new ones (new technical design goes to `task/{ticket-number}/design-draft.md`), and
  never report an existing one as a naming violation or propose deleting it; it may stay until its decisions
  have been migrated to `adr/{feature}.md`. When `design-draft.md` is absent but such a file exists, it
  is the design draft of this run (unless a plan is already recorded in the implementation log) — read it instead of
  asking for a fresh draft.
* The `_spec` suffix is optional under `specification/`, so either `{feature}.md` or `{feature}_spec.md`
  satisfies the Abstract Spec requirement.
* For hierarchical structure: Add `[{path}/]` prefix to the spec path (e.g., `auth/user-login_spec.md`).
* For parent features, use `index.md` or `index_spec.md`

## Input

- `feature-name`: $feature-name
- `ticket-number`: $ticket-number

Full argument string: $ARGUMENTS

> **Fallback**: If a value above is empty, remains a literal `$` placeholder, or starts with `--`
> (a flag captured positionally), treat that argument as omitted and interpret the full argument
> string instead. Ask the user interactively when a required argument is missing.

**When `feature-name` is missing**:

- **Interactive**: ask for it with `AskUserQuestion` before loading any document
- **`--ci` mode**: do not ask. Abort with an error naming the missing argument and the fix
  (`/implement {feature-name} {ticket-number}`), and write no files

| Argument | Required | Description |
|:--|:--|:--|
| `feature-name` | Yes | Target feature name or path (e.g., `user-auth`, `auth/user-login`) |
| `ticket-number` | - | Task directory name, holding the implementation log and, when they exist, `design-draft.md` and `tasks.md`. Uses feature-name if omitted |
| `--continue` | - | Resume after a stop point (a new `implementer` run reads the answers in the implementation log) |
| `--start-from phase-<n>` | - | Start from phase n (use with caution) |
| `--dry-run` | - | Simulate: no file change, no implementation log entry, no `impl-status` change |
| `--ci` | - | CI/non-interactive mode. See "`--ci` Mode" below |

`ticket-number` may be passed positionally (`/implement {feature-name} {ticket-number}`) or as a flag; both
flag spellings — `--ticket {number}` and `--ticket={number}` — are accepted and mean the same thing.

**When `ticket-number` is omitted**, `feature-name` becomes the task directory name: this skill works in
`${CLAUDE_PROJECT_DIR}/${SDD_TASK_PATH}/{feature-name}/`, **not** `task/{ticket-number}/`. State the resolved task
directory in the output before loading from it, so the user can see which one was used. If that directory holds no
document, say so before going on, and name the omitted `ticket-number` as a possible cause
(`/implement {feature-name} {ticket-number}`). Never silently search other task directories.

Read `examples/input_format.md` for input format and usage examples.

## Front Matter Generation Rules

Generated implementation log files must include YAML front matter at the top of the file.

See `${CLAUDE_PLUGIN_ROOT}/shared/references/front_matter_impl.md` for full schema definition, dependency direction rules, and validation checklist.

### Implementation Log-Specific Field Rules

| Field | Rule |
|:------|:-----|
| `id` | `"impl-{feature-name}"`. For hierarchical: `"impl-{parent}-{feature-name}"` |
| `status` | `"in-progress"` when implementation starts |
| `depends-on` | Design draft ID, which is ticket-scoped (e.g., `["design-TICKET-123"]`). With a v4.x `_design.md` as the plan, that document's ID. Without either, the spec ID (e.g., `["spec-user-auth"]`) |
| `ticket` | Ticket number from input argument (if provided) |
| `tags` | Inherit from task/design draft, else from the spec |
| `completed` | Empty string when starting. Set to `"YYYY-MM-DD"` when implementation completes |
| `implementer` | Name of the implementer (if known) |

### Updating Front Matter

When resuming implementation (continue mode), update the `updated` field to the current date (the caller does it;
the start record is never rewritten).
When implementation completes, set `status` to `"completed"` and `completed` to the completion date.

### Updating the Spec's `impl-status`

The implementation log tracks this implementation run; the spec's own `impl-status` field tracks whether the
spec's described behavior is reflected in the codebase, independent of `status` (the spec's approval lifecycle).
Update it on the corresponding spec (found via the Abstract Spec path) alongside the implementation
log:

| Timing                          | `impl-status` | `updated`             |
|:---------------------------------|:---------------|:-----------------------|
| Implementation starts (step 3 of the caller flow; not with `--dry-run` or `--continue`) | `"in-progress"` (unless already `"implemented"` from a prior increment) | Current date |
| Implementation completes (the `implementer` reports that Completion Verification passed; not with `--dry-run`) | `"implemented"` | Current date |

If the spec has no front matter, skip this update (see Missing Front Matter Policy in `${CLAUDE_PLUGIN_ROOT}/shared/references/front_matter_impl.md`).

## Processing Flow (caller)

### 1. Resolve the input

Resolve `feature-name` and `ticket-number` (see Input), and check that the abstract spec exists (see Documents). If it is
missing, say so and name the command that generates it; start nothing.

### 2. Settle the plan and the human's approval

Follow `approved_plan.md`. This step ends with an approved plan on file, or with the run ended. It never ends by asking
the user to run `/implement` again. Making the plan, the approval and the implementation happen in this same run.

**2a. A design draft exists** (or the v4.x persistent `_design.md` used in its place). It is the plan. Read its front
matter `status`:

- `approved`: go on without asking.
- `draft` or `review`:
  - **`--ci` mode: do not ask.** End the run with an error: report the current value, and that implementation starts
    only after a human approves the design draft (`status: approved`). A plan recorded in the log does not replace it.
  - **`--dry-run`: do not ask and do not write** (a dry run changes no file). Report the current value, say that a real
    run would ask whether to approve it, and end the run without starting the agent.
  - **Interactive**: if the person clearly approved this design draft in the conversation, treat it as "Implement"
    below without asking. Otherwise ask with AskUserQuestion, putting its title, its `updated` date and its current
    `status` in the question, so the answer is a deliberate one.
    - **Implement**: set the front matter `status` to `approved` and `updated` to today's date (nothing else in the
      file changes), and go on. Do this only on the person's approval, never on your own judgment or on a silence.
      Step 3 records it.
    - **Revise**: ask what to change, revise the design draft, and ask again. After the approval, bring `tasks.md` (when
      it exists) in line with it.
    - **Stop** (or no answer): change nothing and end the run.
- Any other value (for example `deprecated`), or no front matter: **do not start the implementation** and do not
  offer to approve. Report the current value (or "no front matter") and that implementation starts only after a human
  approves the design draft (`status: approved`; adding `status` to a v4.x design doc makes it pass). In `--ci` mode
  end the run with an error.

**2b. No design draft.**

- **`--ci` mode**: make no plan and ask nothing. Only a plan recorded in the implementation log with its approval is
  accepted; 2c decides.
- **`--dry-run`**: write nothing and ask nothing. If no approved plan is recorded, report what a real run would do (make
  a plan, or ask for the approval) and end the run without starting the agent.
- **Interactive**: take the plan in the order of `approved_plan.md`. If none exists, make one: read the spec and the
  code it concerns, choose a plan or a design draft by the size of the change, and say which you chose and why; the
  person may change the form when answering. A design draft made here uses the template of `/generate-design-draft`
  (`${CLAUDE_PROJECT_DIR}/${SDD_ROOT}/DESIGN_DOC_TEMPLATE.md` when present, else
  `${CLAUDE_PLUGIN_ROOT}/skills/generate-design-draft/templates/${SDD_LANG:-en}/design_template.md`), is written with
  `status: draft`, and then follows 2a.
  - Recorded with its approval: go on without asking.
  - Clearly approved in the conversation, complete, and unchanged since: go on without asking.
  - Otherwise show the text and ask with AskUserQuestion: **Implement / Revise / Stop**. Revise: ask what to change,
    revise, and ask again. Stop (or no answer): write nothing to the log and end the run.

  Once approved, write the plan's text and the approval line into the **Approved Plan** section of
  `${CLAUDE_PROJECT_DIR}/${SDD_TASK_PATH}/{ticket}/implementation_progress.md` (created from
  `templates/${SDD_LANG:-en}/implementation_log_template.md` when absent), in the template's shape.

**2c. Check it with the script** (every run, `--continue` and `--dry-run` included; nothing is written), as a command of
its own with nothing chained to it, so that the pre-approval applies:
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/plan_check.py" --ticket {ticket}`, with `--design {path}` when the plan is a v4.x
design doc. Go on only on exit code 0. Do not start because you believe the plan is approved while the script says it is
not.

- `tasks-mismatch`: interactive: show the difference, rewrite `tasks.md` from the approved plan (from the design draft
  when there is one, then without a "Source Plan" section), and run the script again. `--ci`: end the run with an
  error. `--dry-run`: report it and end the run.
- Any other reason: interactive: go back to 2a or 2b. `--ci`: end the run with an error that gives the `message`.
- Another exit code: the check itself failed. Report it and end the run (an error under `--ci`).

Approval is the human's decision: write `status: approved` or an approval line only as the result of the person's own
words, and quote or name them.

### 3. Record the start (not with `--dry-run`, and only the first time)

Skip this step with `--dry-run` (no log entry, no `impl-status` change), and with `--continue` (the start record and
`impl-status` stay as they are; set the log's front matter `updated` to today's date). Two cases need care:

- `--continue` but no implementation log exists: there is nothing to resume. Report it and end the run (an error under
  `--ci`) without starting the agent.
- An implementation log with a start record (a real commit hash; the unfilled section of the template, as in a log just
  created in step 2b, is no record: fill it in below) already exists but `--continue` was not given: **do not overwrite the
  record** (it is the starting point of the later change check). Tell the user to run `/implement ... --continue`
  (or to start over deliberately by moving the log away) and end the run (an error under `--ci`).

1. Run `git rev-parse HEAD` and `git status --porcelain` (read-only; these two are the only git commands this skill
   runs). If there are changes that were already uncommitted, **tell the user** the list: they will appear in the
   change check as "uncommitted at start", not as the implementation's changes. Committing or stashing them first
   avoids that.
2. Create `${CLAUDE_PROJECT_DIR}/${SDD_TASK_PATH}/{ticket}/implementation_progress.md` from
   `templates/${SDD_LANG:-en}/implementation_log_template.md` (front matter rules above) if it does not exist, leaving the Approved Plan section out when the
   plan is a design draft, and write
   the **Start Record** section exactly in the template's shape: the start commit, the design draft's `status` and
   `updated` (when the person approved it in step 2, say so on the `status` line: "approved by the person's answer at the
   start, was `{draft|review}`"; without a design draft, "none" and that the plan is the one recorded in this log; with a v4.x `_design.md`, its path on the same line), "checked by: `/implement`", and the uncommitted list (`none` when empty). `/check-spec` reads this
   section with a script, so keep the labels and the shape.
3. Set the spec's `impl-status` to `in-progress` (unless it already is `implemented` from a prior increment): see
   "Updating the Spec's `impl-status`".

### 4. Start `implementer`

Start the `implementer` agent as a **new subagent every time**, never resuming an earlier run
(`${CLAUDE_PLUGIN_ROOT}/shared/references/fresh_context_principle.md` § Caller Rules). Pass **paths and options only**:

- the plan path: the design draft, or the implementation log when the plan is recorded there
- the `tasks.md` path, when it exists
- the implementation log path (with `--dry-run` too, even when the file does not exist)
- `--lang <lang>` with the resolved `SDD_LANG` (the agent cannot read environment variables)
- the options you were given: `--continue`, `--start-from phase-<n>`, `--dry-run`, `--ci`

Never pass the drafting conversation, your own summary or opinion of the plan, or an explanation of why a document
says what it says. With `--dry-run` the agent changes no file (it holds write tools, so that is kept by its
instructions; this skill also skips step 3).

On Claude Code a hook runs the check of step 2c again and stops the start when it does not pass. If it does, do not work
around it: handle the reason it gives as in step 2c.

If a subagent cannot be started, **do not implement inline and do not skip the step**: stop and report that the
implementation was not started and why; tell the user to run `/implement` where subagents can be started. In `--ci`
mode end the run with an error.

### 5. When the agent stops at the start

The agent confirms the approval again as its very first action. If it stops there, tell the user the
reason and the value it found, and in `--ci` mode end the run with an error. If your check and the agent's disagree,
the "not approved" side wins.

### 6. Relay progress and stop points

Mirror the phase progress the agent reports in the TaskList (TaskCreate / TaskUpdate), so it stays visible in the
user's conversation (`/tasks`, `Ctrl+T`); where TaskList is unavailable, show it in Markdown. When the agent reports a
**stop point** (an ambiguous spec, a code/spec difference the plan does not cover, a test that keeps failing, an
unavailable dependency), tell the user what it reported and ask the question with `AskUserQuestion`. In `--ci` mode
end the run with an error after reporting.

### 7. Record the answer and resume

When the user answers:

1. Append the stop point, the question, the answer and the date to the implementation log's **Stop Points and
   Decisions** section (template shape). The agent that resumes has no conversation: it reads the answer there.
2. If the answer changes a spec, the plan or `tasks.md`, the **drafting side updates that document first**
   (never leave the answer only in the log), and you list its path under "Reflected files". Whoever rewrites the design draft (the drafting side)
   sets its `status` back to `review`: the human approves again, and `--continue` does not proceed until then (the
   checks in steps 2, 4 and 5 stop it). A **recorded plan** has no `status`: show the person the changed text and ask in this same
   run; only on approval, replace the text in the Approved Plan section, add one approval line (keep the earlier ones),
   and bring `tasks.md` in line. Only the plan is subject to approval: changing a spec or `tasks.md` does not need a new
   one.
3. Start a **new** `implementer` with `--continue` (step 4). Never reuse the run that stopped.

### 8. Completion

When the agent reports completion (not with `--dry-run`): set the implementation log's front matter `status` to
`completed` and `completed` to today's date, and set the spec's `impl-status` to `implemented`. Report the result and
recommend `/check-spec {feature-name} --ticket {ticket}`. `/check-spec` is started by you or the user after the agent's
report (a completion or a stop point): the agent runs in one go to the next stop or the end and cannot start agents.

## Implementation Options

Pass these to the agent unchanged (the agent's behavior is in the `implement-execution` skill).

### Continue Mode

Resume interrupted implementation after a stop point. Read `examples/option_continue.md` for continue mode usage.

### Phase Skip Mode

Skip to specific phase (use with caution). Read `examples/option_phase_skip.md` for phase skip mode usage.

### Dry Run Mode

Simulate implementation without changes. Read `examples/option_dry_run.md` for dry run mode usage. Steps 3 and 8
do nothing under `--dry-run`.

### `--ci` Mode

Non-interactive. No question is asked: a missing `feature-name` is an error; no approved plan (a design draft
that is not `approved` or cannot be confirmed; without one, no recorded plan with its approval), a `tasks.md` made from
another plan, an agent that cannot be started, and **every stop point of the agent** (an
ambiguous spec included) end the run with an error after the agent's report is printed. The agent never picks a reading
of an ambiguous spec on its own to go on: it stops and prompts `/clarify`.

## Output Format

Read `templates/${SDD_LANG:-en}/output_format.md` for output format reference table.

## Notes

- The implementation is done by the `implementer` agent in a fresh context, from the approved plan, `tasks.md` when it
  exists, the documents they reference and the code. A spec is a referenced document, not a direct input
- Do not change a spec's body from here either: the implementation stage reports a code/spec difference, and the
  drafting side decides
- Run `/check-spec` after the agent's report (a completion, or a stop point) to detect drift early. The agent cannot
  start it
- The TDD rules, phases, error templates and best practices are in the `implement-execution` skill and in this
  directory's `references/` and `templates/`
