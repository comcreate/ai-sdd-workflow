# Cross-PRD Reviewer Usage Examples

> The agent name below is an internal implementation detail and may be renamed. Users call the skill that uses this agent, not the agent; these invocations show how a skill calls the agent.

## Review All PRDs (default)

sdd-workflow:cross-prd-reviewer

## Review Specific PRDs

sdd-workflow:cross-prd-reviewer .sdd/requirement/prd-generation.md .sdd/requirement/quality-guardrails.md

## Summary Mode

sdd-workflow:cross-prd-reviewer --summary
