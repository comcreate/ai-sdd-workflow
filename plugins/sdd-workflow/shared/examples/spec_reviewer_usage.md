# Spec Reviewer Usage Examples

> The agent name below is an internal implementation detail and may be renamed. Users call a skill such as `/check-spec` or `/generate-spec`; these invocations show how a skill calls the agent.

## Standalone Execution (Detailed Report)

sdd-workflow:spec-reviewer .sdd/specification/user-auth_spec.md

## Called from check-spec (Simplified Output)

sdd-workflow:spec-reviewer .sdd/specification/user-auth_spec.md --summary
