# Checklist Item ↔ Spec Mapping (spec consistency check of `/run-checklist`)

How `/run-checklist` turns the report of the `impl-reviewer` subagent into the `[x]` / `[ ]` of checklist items.
`/run-checklist` starts `impl-reviewer` as a new subagent (fresh context) and passes the spec path only. It never
judges consistency itself.

## Which items are judged automatically

Only an item that is **bound to a section or requirement ID of the spec** is judged. Everything else stays
`[ ]` (manual verification required) with the reason.

| Item | Automatic judgment |
|:--|:--|
| `CHK-2xx` (except `CHK-205`) bound to a spec section / requirement ID | Yes |
| `CHK-1xx` (requirements) | **No.** A requirement is a promise to the user, not a spec section; do not bind it. Always `[ ]` manual |
| `CHK-205` | No. Handled by the `proof` gate |
| `CHK-3xx` and above | No. Handled by the other categories |
| A `CHK-2xx` item with no binding | No. `[ ]` manual, reason: "not bound to a spec section" |

**Binding**: an item is bound when its text, `Reference` or `Basis` line names a spec section (`§3.1`, `4.1.1`) or a
requirement / spec ID (`FR_004_01`, `SPEC_FR_004_01`, `FR-001`) that exists in the target spec. A bare category word
("Public API") is not a binding. Do not guess a binding from similar wording.

## Reading the report

`impl-reviewer` reports findings with the spec section (`§`) and requirement ID, and lists every compared section / ID in its "Checked sections" table. Match both to bound items:

| Report | Item result |
|:--|:--|
| A 🔴 Critical or 🟡 Warning finding names the item's bound section / ID | `[ ]` ❌ failed: title of the finding and spec/implementation locations |
| A 🔵 Info finding (`impl-status` `not-implemented` / `in-progress` downgrade) names it | `[ ]` ⚠️ manual: the spec is deliberately ahead of the implementation |
| The "Checked sections" table lists the bound section / ID as 🟢 Consistent, and no finding names it | `[x]` ✅ verified |
| The table does not list the bound section / ID, or lists it as ⚪ Not compared | `[ ]` ⚠️ manual: "not confirmed by impl-reviewer". Absence of a finding is not a pass |

Never pass an item on the implementer's say-so, and never mark a `[ ]` item `[x]` without the report naming it.

## When the reviewer cannot run

If `impl-reviewer` cannot be started, or reports that it could not judge (no spec path, resumed run), do not judge
inline. Record every bound item as `[ ]` ⚠️ manual with the reason, state in the report that the spec consistency
check was not run, and in `--ci` end the run with an error. The plan-scope check is not part of this skill: pass
`--skip-shared-checks`.
