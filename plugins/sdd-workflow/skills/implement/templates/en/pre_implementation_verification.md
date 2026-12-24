# Pre-Implementation Verification

## Load and Verify Documents

```
1. Load the plan: the plan path the caller passed (the design draft, or the "Approved Plan" section of
   `implementation_progress.md`; a v4.x persistent design doc `specification/[{path}/]{feature}_design.md`, if
   that is what was passed)
2. Load tasks.md, only when the caller passed its path
3. Load the documents they reference: the abstract spec (`{feature}.md` or `{feature}_spec.md`) and the PRD (if
   any), at the paths written in the plan and tasks.md or in their front matter `depends-on`
```

The `implementer` agent cannot read environment variables, so it never resolves `${SDD_*}` itself: it uses the paths it
was passed and follows the references from those documents. The spec and the PRD are read as referenced documents,
not as direct inputs.

**v4.x persistent design docs (`specification/*_design.md`)**: a project that started on AI-SDD v4.x may
still contain these. They **remain valid** — read them as **supplementary input, and treat their absence as
normal**. Do not create new ones (a new design draft is `task/{ticket-number}/design-draft.md`), and
never report an existing one as a naming violation or propose deleting it; it may stay until its decisions
have been migrated to `adr/{feature}.md`. When the path passed as the plan is such a
file, implement from it — do not prompt for a regenerated draft.

**Note the difference in naming conventions**:

- **Under requirement**: No suffix (`index.md`, `{feature-name}.md`)
- **Under specification**: `_spec` suffix optional (`index_spec.md`, `{feature-name}_spec.md`, or no suffix) —
  either form is fine for the spec the plan references
- **Under task**: A design draft, when there is one, uses the fixed filename `design-draft.md`, ticket-scoped and independent of
  the spec's flat/hierarchical structure
