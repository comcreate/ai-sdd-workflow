# Ambiguity Detection Patterns

## Expressions to Avoid

| Pattern                      | Issue                     | Improvement Example               |
|:-----------------------------|:--------------------------|:----------------------------------|
| "appropriately," "as needed" | Criteria unclear          | Describe specific conditions      |
| "if necessary"               | Decision criteria unclear | Specify when necessary            |
| "etc.," "and so on"          | Scope ambiguous           | List specifically                 |
| "fast," "efficient"          | No numeric criteria       | Describe specific numeric targets (e.g., "response within 2 seconds", "memory usage under 100MB") |
| "flexible," "scalable"       | Definition vague          | Specify concrete extension points (e.g., "supports 10,000 concurrent users", "handles 1M records") |

## Undefined Numbers, Units, and Conditions

Count each occurrence below as one **undefined item** in the requirement it appears in. A requirement with one or more undefined items is at most △ in `ambiguity_criteria.md` Section 1; it is × when the requirement consists only of such wording.

| Check | Undefined when | Example (undefined → defined) |
|:------|:---------------|:------------------------------|
| Number | A quality or quantity word has no value | "many users" → "10,000 concurrent users" |
| Unit | A number has no unit or no base | "within 5" → "within 5 seconds (p95)" |
| Condition | "if", "when", "in some cases" without the trigger | "when needed" → "when the queue exceeds 100 items" |
| Boundary | A range states only one end, or no inclusive/exclusive | "up to 10" → "1 to 10 inclusive" |
| Subject | An actor, system, or target is replaced by a pronoun or "it" / "the system" with several candidates | "it sends" → "the notifier sends" |
| Standard | A standard is named without edition or level | "WCAG compliant" → "WCAG 2.2 Level AA" |

Vague quantity words to detect (English / 日本語): "many", "few", "some", "fast", "slow", "large", "small", "soon" / 「多数」「少し」「いくつか」「高速」「大量」「すぐ」「適切に」「必要に応じて」「など」「等」「十分」「柔軟」.

For non-functional requirements, do not apply the count above: follow `ambiguity_criteria.md` Section 3 (levels of `nfr_checklist.md` mapped to marks, and the lowest mark among affected categories).

## Commonly Missing Information

- Error case handling
- Boundary conditions (maximum, minimum values)
- Non-functional requirement numeric targets
- External system integration specifications
- Data persistence and consistency

## Related

- NFR quantification levels and per-category guidance: `${CLAUDE_PLUGIN_ROOT}/shared/references/nfr_checklist.md`
- Criteria for judging ambiguity (○/△/× per requirement, risk-level viewpoints, NFR aggregation): `${CLAUDE_PLUGIN_ROOT}/shared/references/ambiguity_criteria.md`
