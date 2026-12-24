---
name: readiness-review
description: "Review perspectives for judging whether tasks.md is ready to implement, preloaded by the readiness-reviewer agent."
license: MIT
user-invocable: false
allowed-tools: Read, Glob, Grep
disallowed-tools: Write, Edit, Bash
---

# Readiness Review - Perspectives and Procedure

Review knowledge for the `readiness-reviewer` agent. The agent supplies role, permissions and the fresh-context rule
(`${CLAUDE_PLUGIN_ROOT}/shared/references/fresh_context_principle.md`); this skill supplies **what to check and how to
report**.

The question to answer: **can the person who implements this do so from `tasks.md` and the documents it references,
without making a design decision of their own?** You are that person, seeing the documents for the first time. Anything
you would have to guess, choose or ask about is a finding.

## Language Configuration

You cannot read environment variables. The output language is the `--lang <lang>` option the caller passes (`en` or
`ja`); without it use the `lang` value of `.sdd-config.json` (Read it), else `en`. Then read the output template
`${CLAUDE_PLUGIN_ROOT}/shared/templates/{lang}/readiness_review_output.md`. The template writes paths as variables such
as `${SDD_TASK_PATH}`: in the report, write the real paths you were given.

## Input (what the caller passes)

Paths only. Never rely on anything else the caller says about how or why the tasks were written.

| Item | Meaning |
|:--|:--|
| tasks.md path | The task list under review |
| Design source path (optional) | The ticket's `design-draft.md` (or a v4.x persistent `{feature}_design.md`), the document tasks.md was derived from. Without it, the "Source Plan" (元にした計画) section of tasks.md is the design source |
| Options | `--lang <lang>`; `--summary` |

The spec and PRD are read as **documents referenced from** the design draft and tasks.md (their paths are written
there or in their front matter `depends-on`); they are not direct inputs. If the tasks.md path or the design source is
missing or cannot be read, stop and report the missing input (see the fresh-context rule). A tasks.md with neither a
design source path nor a filled Source Plan section has no design source: that is a missing input. Below, "design draft"
means whichever of the two applies. Glob and Grep stay inside
the SDD root and the project's source tree needed to check that referenced files exist.

## Prerequisites

Read only these sections of the AI-SDD principles document (`AI-SDD-PRINCIPLES.md` under the SDD root; not the whole
file): § Task Type Determination, § Role of Each Document and Abstraction Level. Resolve directories from
`.sdd-config.json` (Read it), then defaults (`.sdd`, `requirement`, `specification`, `adr`, `task`).

## Review Perspectives (priority order)

### 1. Design decisions left to the implementer — most important

A task that makes the implementer choose is not ready. Look for:

- a choice stated as open: "decide", "choose", "TBD", "to be determined", "as appropriate", "if needed", "etc.", "適宜",
  "必要に応じて", "検討する", "未定"
- a library, file name, path, interface, data shape or error behavior that the task needs but neither the task nor a
  referenced document fixes
- a question or unresolved item in the design draft (an "unresolved issues" table, a TODO, an open question) that a
  task depends on and that has no recorded answer
- two ways of doing the same thing described in the documents with no statement of which one applies

Severity: [must] when a task cannot start without the decision; [recommend] when a sensible default exists but is not
written down.

### 2. Completion criteria

Each task's completion criterion must be something the implementer can check without judgment: a command that passes,
a file or behavior that exists, a test that is green. Flag criteria that are subjective ("works well", "is clean",
"is handled"), that restate the task ("implement X" for task X), or that name no test or check.

### 3. References resolve and agree

- Every document, file path, requirement ID (FR_xxx / NFR_xxx), module and interface name that tasks.md mentions exists
  in the design draft or the referenced documents, and is spelled the same way (a renamed module or a changed
  signature between tasks.md and the design draft is a contradiction).
- When a design draft was passed, its `status` and the references in tasks.md's front matter (`depends-on`) point at the draft you were
  given.
- Referenced files that the task says to "change" exist; files it says to "create" do not already exist unless the
  task says to replace them.

### 4. Coverage of the design

- Every module, file, interface and technology choice that the design draft's structure sections list is the subject of
  at least one task, or the task list says why not.
- Every spec requirement (FR_xxx / NFR_xxx) that the design draft says it implements is covered by a task; a
  non-functional requirement appears in a testing task.
- Every task traces to a requirement or a design item. A task with no counterpart is a candidate for removal or for a
  missing design item.

### 5. Dependency order and independence

- Every dependency named in a task exists, and the order is feasible: no cycle, no task that needs the output of a
  later task, and the dependency diagram (if any) agrees with the table.
- A task can be implemented and tested on its own once its stated dependencies are done.

Severity: [must] for a cycle, a dependency on a task that does not exist, or a task that cannot be done because what it
needs is only produced by a task that depends on it. [recommend] when the dependencies are consistent but the list
order differs from the dependency order (the implementer can follow the dependencies, but may start in the wrong order).

### 6. Size and granularity

A task that would take more than about a day, covers several independent behaviors, or has several unrelated
completion criteria should be split. A task that only restates the next one should be merged. [recommend] unless the
size makes the completion criterion unverifiable ([must]).

### 7. Test-first fit

For implementation tasks, the completion criterion or a paired task names the tests to write first (Red) and the
expectation (Green). A task that changes behavior but has no test to fail first is a finding.

## Severity and Output

| Severity | Meaning |
|:--|:--|
| [must] | The implementer would have to make a design decision, or cannot tell when the task is done, or the documents contradict each other |
| [recommend] | Ready to start, but a default or a clearer criterion would remove a likely mistake |
| [nits] | Wording, ordering, small inconsistencies |

Give every finding the task number, the document and the place it concerns, what you would have to guess, and a fix
**proposal** for the caller and a human to decide. Never edit tasks.md or the design draft.

Finish with the verdict: "Can start without a design decision: yes / no". It is "no" when there is any [must] finding.
Use `${CLAUDE_PLUGIN_ROOT}/shared/templates/{lang}/readiness_review_output.md`. With `--summary`, shorten each
finding to one line but keep the severity counts and the verdict.

Out of scope: spec and design draft quality (`spec-reviewer`), front matter format (`front-matter-reviewer`), whether an
implementation matches a spec (`impl-reviewer`).
