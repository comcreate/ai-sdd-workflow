## Implementation Review Result (impl-reviewer)

### Targets

- Spec (first-class baseline): `${SDD_SPECIFICATION_PATH}/[{parent}/]{feature}[_spec].md`
- Design draft (auxiliary input, only when passed): `${SDD_TASK_PATH}/{ticket-number}/design-draft.md`
- Cache directory read: `${SDD_ROOT}/.cache/check-spec/` (start commit: `{base}`, verified: {true|false})

※ Omit the design draft line when none was passed. A missing draft is the normal state and never a finding.
※ With no target spec, write "No target" here and stop; this is not an error.

### Summary

| Check target | Result | Count |
|:--|:--|:--|
| spec ↔ implementation | 🟢 Consistent / 🔴 Inconsistent | {n} |
| Literal values | 🟢 Consistent / 🟡 Drift | {n} |
| Change within the plan | 🟢 Within / 🟡 Outside the plan / ⚪ Could not be confirmed / ➖ Not applicable | {n} |
| adr ↔ implementation | ⚪ Not checked | - |

※ Add "Module structure / technology stack" only when a design draft was read.
※ Always emit the adr row: adr staleness is not detected automatically, so the report must not read as "adr verified".

#### Checked sections (always emitted)

| Spec section / requirement ID | Result |
|:--|:--|
| §{section} ({requirement ID}) | 🟢 Consistent / 🔴 Finding / 🔵 Info (ahead of the implementation) / ⚪ Not compared |

※ List every spec section and requirement ID you compared, including the consistent ones. `/run-checklist` passes an item only when its section / ID is listed here as 🟢 Consistent.

#### Downgrade summary (always emitted, zero included)

| Downgrade | Count | Specs |
|:--|:--|:--|
| Critical → 🟡 Warning (`impl-status` absent) | {n} | `{spec_paths}` |
| Critical → 🔵 Info (`not-implemented` / `in-progress`) | {n} | `{spec_paths}` |

※ These {total} findings are **not resolved**: they are undecidable or deliberately ahead of the implementation, and
are excluded from the Critical count.

### 🔴 Critical

#### 1. {Title of the discrepancy}

**Spec**: `{spec file}` §{section} ({requirement ID})

```
doSomething(arg: string): Result
```

**Implementation**: `{file}:{line}`

```
doSomething(arg: number): Result   // argument type differs
```

**Proposed action** (for the caller and a human to decide):

- [ ] Update the spec (when the implementation is right)
- [ ] Fix the implementation (when the spec is right)

### 🟡 Warning

#### 1. {Title of the discrepancy}

**Detail**: {what differs}

**Proposed action**: {how to resolve it}

#### 2. Value drift

```
[WARN] Value drift detected: {value name}
  spec: {value} ({section}, {requirement ID})
  {implementation file}: {value} ← drift
```

※ Add a `design draft:` line only when a draft was read.

### 🟢 Info

- {item}

### Unimplemented functions

Documented in the spec, no implementation found. Classified by the spec's `impl-status`:

| Function | Where in the spec | `impl-status` | Classification |
|:--|:--|:--|:--|
| {name} | §{section} ({requirement ID}) | `implemented` | 🔴 Critical (regression) |
| {name} | §{section} ({requirement ID}) | `not-implemented` / `in-progress` | 🔵 Info (deliberately ahead) |
| {name} | §{section} ({requirement ID}) | absent | 🟡 Warning (undecidable; recommend adding `impl-status` by hand) |

### Implementation not documented in specs

| Implementation | File | Proposed action |
|:--|:--|:--|
| {function / class} | `{path}` | Add to the spec / delete if unneeded |

### Does the change stay within the plan?

**Status**: ✅ Confirmed / ➖ Not applicable (no ticket and no implementation log: nothing is under way; not checked, not a failure) / ⚪ Could not be confirmed (reason: `{base-missing | plan-missing | head-changed | worktree-changed | script-failure | meta.json missing}`)

※ When it could not be confirmed, say so and do not describe the change as within the plan. For `base-missing` write
"the start commit's record was not found"; for `plan-missing` write "no approved plan was found (a design draft, or a plan recorded in the implementation log with its approval)"; for `script-failure` write "the script that writes the change list failed, so the change could not be checked".

**Documents not counted as the plan**: {paths and reasons from `plan_excluded`, or "None"}

**Outside the plan** (changes with no counterpart in the approved plan):

| File | Change | Why it has no counterpart |
|:--|:--|:--|
| `{path}` | {summary} | {what the plan does not name} |

**Plan documents / implementation log updates** (not outside the plan):

- `{path}`

**Uncommitted at start** (neither outside the plan nor within it; a human decides):

- `{path}`

**Could not be confirmed** (diff truncated):

- `{path or range}`

### Post-implementation checklist (only with a checklist)

| Item | Verdict | Evidence |
|:--|:--|:--|
| {item} | ✅ / ❌ / ⚪ | `{file}:{line}` |

Items that need running something are not judged here: {list}. Run `/run-checklist`.

### Serena symbol analysis (only when Serena was used)

| Symbol | In the spec | Implementation status | References |
|:--|:--|:--|:--|
| `{symbol}` | Yes / No | Implemented / Not implemented | {n} |

※ Omit this section when Serena was not configured. Its absence is never a finding.

### Not covered

- adr ↔ implementation drift is not detected. Read the latest entries of `${SDD_ADR_PATH}/{feature}.md` and confirm
  the implementation still follows them; when a decision no longer holds, append a new entry with a `Supersedes` item
  (`adr/` is append-only).
