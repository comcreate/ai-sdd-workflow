# Approved Plan

What counts as the plan an implementation starts from, how a person's approval is confirmed, and where both are
recorded. `/implement`, `implementer`, `/task-breakdown`, `/check-spec` and `/task-cleanup` follow this file.

The prerequisites of an implementation are the abstract spec and **a plan a person approved**. The plan's form does not
matter: a design draft, a plan made in plan mode, or a plan agreed in the conversation all qualify. `design-draft.md`
and `tasks.md` are optional. Behavior never depends on the mode or the tool the plan was made with.

## What the Plan Contains

| Item | Content |
|:--|:--|
| Target | The spec or requirement IDs, and the feature |
| Scope of change | What is changed: files, modules, behavior |
| How to verify | The tests or checks that show it works |
| Design decisions | The choices made and why; "none" when there are none |

**Bug fix that only brings the code back to an existing spec**: Target and How to verify are enough. Say in the question
that the plan is treated as such a bug fix; the person decides.

When an item is missing, write a proposal for it, mark what you added, show the whole text and ask. An approval given
before the addition does not cover it.

## Which Plan Is Used (first match wins)

1. The ticket's `design-draft.md`
2. The "Approved Plan" section of the ticket's `implementation_progress.md`
3. In a project carried over from v4.x, the feature's persistent `*_design.md`. Name it in the ticket's documents (its
   ID in `depends-on` of the log and `tasks.md`, its path in the log's start record): `/check-spec` finds it only there
4. The "Source Plan" section of the ticket's `tasks.md`. It is not an approval record
5. The plan in the conversation, or a file the person points to
6. None of these: make one in the form that fits the change. A plan for a small change; a design draft for a large
   change or one with many decisions worth keeping. This is a guide, not a rule to compute. Never with `--ci`

Never combine two plans. When a design draft exists and another plan is offered, say that the design draft is the plan;
to use the other one, the person puts the design draft away first. When the conversation holds a plan that differs from
the recorded one (2), treat it as a change of the plan (below); `/task-breakdown` uses the recorded one and says so. When it differs from the Source Plan of `tasks.md` (4),
show the difference and ask which one to use.

## When It Is Approved

- **Design draft**: front matter `status: approved`.
- **Any other plan**: the approval record in the implementation log (below).

Without either, confirm the approval before starting:

- **Clearly approved in the conversation**: the person agreed to go ahead with this plan, and its text has not changed
  since. Do not ask again; record it. Running `/implement`, a question or a comment about the plan, and anything the AI
  said are not an approval. When in doubt, ask.
- **Otherwise ask** with `AskUserQuestion`, showing the text: implement it, revise it, or stop.

The AI never approves a plan itself and never decides to go without one.

## How It Is Recorded

A plan other than a design draft is copied, unchanged, into the "Approved Plan" section of
`task/{ticket}/implementation_progress.md` (shape: the implementation log template of `/implement`):

- one line per approval, before the text: `- YYYY-MM-DD approved: {basis}` (ja: `- YYYY-MM-DD 承認: {根拠}`), where the
  basis is the answer to the question, or a quotation of the words taken as the approval
- the plan text between a line `<!-- plan:start -->` and a line `<!-- plan:end -->`

From then on that text is the plan; the conversation and the original file are no longer referred to. Only the caller
(`/implement`) writes the section. `tasks.md` made from such a plan keeps the same text in its "Source Plan" section,
between the same markers. A `tasks.md` made from a design draft has no such section.

## When the Plan Changes

- **Design draft**: set `status` back to `review`, and have it approved again.
- **Recorded plan**: show the changed text and ask. Only on approval, replace the text and add one approval line; keep
  the earlier lines.

Then bring `tasks.md` (when it exists) in line with the changed plan, its Source Plan section included, before the work
starts or resumes. The changed part is not implemented until it is approved.

## The Mechanical Check

`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/plan_check.py" --ticket {ticket}` decides from the files whether the
implementation may start (`--design {path}` names a v4.x design doc). Exit code 0: it may. 3: it may not, and `reason`
in the JSON output says why:

| `reason` | Meaning |
|:--|:--|
| `no-plan` | No design draft and no recorded plan |
| `not-approved` | The design document's `status` is not `approved` |
| `no-approval-record` | A plan is recorded, but no approval line |
| `broken-plan-record` | An approval line exists, but the plan text is missing |
| `tasks-mismatch` | `tasks.md` was made from a different plan, or does not say from which |

Any other exit code means the check failed: do not start. Run it as a command of its own; the caller needs its result,
while `implementer`, whose start was already checked, goes on by reading the record when permissions refuse the command. On Claude Code a hook runs the same check whenever
`implementer` is started and stops the start when it does not pass. The check confirms that an approval is **recorded**;
it cannot tell whether a person really gave it, so the rules above still apply. Codex has no such hook: there the command
is the only check.
