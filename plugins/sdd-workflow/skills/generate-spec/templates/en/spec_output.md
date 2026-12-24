## Specification Generation Complete

### Generated Files

- [x] `${SDD_SPECIFICATION_PATH}/[{parent}/]{feature}_spec.md` (Abstract Specification, persistent)

※ For hierarchical structure, parent features use `index_spec.md`

※ List only the files actually written

### CONSTITUTION.md Compliance Check Results

#### spec Check Results

| Principle Category      | Status       |
|:------------------------|:-------------|
| Business Principles     | 🟢 Compliant |
| Architecture Principles | 🟢 Compliant |
| Development Principles  | 🟢 Compliant |
| Technical Constraints   | 🟢 Compliant |

### Next Steps

1. Review generated specification content
2. Verify clarity with `/clarify` before starting implementation
3. When you start work on a ticket, run `/implement {feature} {ticket-number}`: it uses the plan you approved, or makes one and asks for your approval. To write the design first, create a design draft with `/generate-design-draft {feature} {ticket-number}` (add `--light` for a small change). `/task-breakdown {feature} {ticket-number}` splits an approved plan into tasks when you want a task list

### Recommended Manual Verification

- [ ] Verify generated specification content matches user intent
- [ ] Verify every requirement ID in the Requirement is in the §3 map and each specification ID is derived from its requirement ID
- [ ] Verify each specification has preconditions, behavior, input conditions, errors, boundary values and acceptance criteria
- [ ] Verify no requirement definitions or "how to build it" (types, code, how it is achieved) leaked into the specification

### Verification Commands

```bash
# Consistency check (spec ↔ implementation) — run once implementation exists
/check-spec {feature}

# Comprehensive review (inter-document consistency: PRD ↔ spec ↔ adr, plus quality)
/check-spec {feature} --full

# Specification clarity scan
/clarify {feature}
```
