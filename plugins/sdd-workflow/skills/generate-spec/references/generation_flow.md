# Generation Flow

In `--ci` mode, steps 6 and 6a still call the reviewers, but apply no fix and skip the re-check: every
fix proposal is listed in the output as "not applied (CI)".

```
1. Analyze input content
   |
2. Load project principles (Required)
   |- If CONSTITUTION.md exists:
   |   |- Read ${CLAUDE_PROJECT_DIR}/${SDD_ROOT}/CONSTITUTION.md using Read tool
   |   |- Understand principle categories (B-xxx, A-xxx, D-xxx, T-xxx)
   |- If not exists: Skip (note this in output)
   |
3. Vibe Coding risk assessment (skip if --ci)
   |- High: Confirm missing info with user -> Resume after response
   |- Medium: Confirm ambiguous points -> Resume after response
   |- Low: Proceed to next step
   |
4. Check existing documents
   |- If PRD exists: Pre-load and understand requirements
   |- If spec exists: Confirm overwrite (--ci: overwrite only the target file)
   |
5. Generate and save abstract specification (Specify)
   |
6. Spec principle compliance check with spec-reviewer (--ci: report fixes, apply none)
   |- Call spec-reviewer agent (--summary option)
   |- **Target**: {feature-name}_spec.md
   |- Check CONSTITUTION.md compliance (Architecture/Development principles focus)
   |- On violation detection (interactive only): Review fix proposals and apply approved fixes (main agent)
   |- After fix, re-check (interactive only)
   |
6a. Front matter validation with front-matter-reviewer (--ci: report fixes, apply none)
   |- Call front-matter-reviewer agent
   |- **Target**: {feature-name}_spec.md
   |- On issue detection (interactive only): Apply fixes (main agent)
   |
```
