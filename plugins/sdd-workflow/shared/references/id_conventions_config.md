# id_conventions Configuration Example

Example `.sdd-config.json` `id_conventions` section used by requirement-analyzer's naming convention validation:

```json
{
  "id_conventions": {
    "prd_functional": "^FR_[A-Z]+_\\d{3}$",
    "spec": "^SPEC_(FR|NFR|IR)_[A-Z]+_\\d{3}(_\\d{2})*(_[A-Z])?$"
  }
}
```

## PRD-Level ID Format Resolution

Determine the ID format for UR/FR/NFR/IR/DC before generating or validating any PRD-level requirement ID:

1. From `id_conventions` in `.sdd-config.json` (PRD-level keys below), derive each type's ID format from its regex
   (e.g. `^UR_\d{3}$` → `UR_xxx`).
2. **Fallback**: if `.sdd-config.json` or a specific key is missing, default to the format below. Use the
   resolved format consistently for every ID produced or checked.

| Type                       | `id_conventions` Key | Default Format |
|:---------------------------|:----------------------|:----------------|
| User Requirement           | `prd_user`            | `UR_xxx`        |
| Functional Requirement     | `prd_functional`      | `FR_xxx`        |
| Non-Functional Requirement | `prd_nonfunctional`   | `NFR_xxx`       |
| Interface Requirement      | `prd_interface`       | `IR_xxx`        |
| Design Constraint          | `prd_constraint`      | `DC_xxx`        |

PRD-level IDs use underscores (`FR_001`); never `FR-001`.

## Spec-Level ID Format

A specification ID is derived from the requirement ID it specifies, never numbered independently: `SPEC_` + the
requirement ID (`FR_001` → `SPEC_FR_001`; a child PRD's `FR_006_01` → `SPEC_FR_006_01`). To split one requirement's
specification into several, append an uppercase letter (`SPEC_FR_001_A`, `SPEC_FR_001_B`), never a number (it would be
confused with `SPEC_FR_001_01`, derived from the child requirement `FR_001_01`). The `spec` key holds the regex
(default `^SPEC_[A-Z]{2,3}_\d{3}(_\d{2})*(_[A-Z])?$`); a project whose requirement IDs carry a domain, as in the example above
(`FR_AUTH_001`), uses the matching form (`SPEC_FR_AUTH_001`, `SPEC_NFR_AUTH_001`, `SPEC_IR_AUTH_001`). The document index (`sdd_index.py`) reads only the default
`XX_NNN` form, with or without `SPEC_`; domain-style IDs are not indexed.

**Legacy specs**: a spec that still carries its own hyphenated requirement table (`FR-001` / `NFR-001`, the old
"Requirements Definition" section) and the old `spec_functional` / `spec_nonfunctional` keys is still read.
Reviewers report it as a recommendation to migrate (move the requirement definitions to the PRD, then map each PRD
ID to a `SPEC_` ID), not as an error.
