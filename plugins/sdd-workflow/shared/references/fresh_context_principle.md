# Fresh Context Principle (EGM)

Review and implementation work starts in a **fresh context**. A reviewer that shares the author's conversation
history inherits the author's assumptions and tends to confirm them instead of checking them.

## Rules

1. **Start fresh**: A review/analysis agent decides only from its explicit input (`$ARGUMENTS`), the files it reads
   itself, and the skills preloaded through `skills:`. It never relies on the caller's earlier conversation.
2. **Stop when a fresh context cannot be established**: If the agent detects that it cannot judge independently,
   it MUST NOT continue the review silently. It stops, reports why, and tells the caller how to retry.
3. **Never degrade silently**: A review produced after ignoring this stop condition is invalid. Do not produce a
   partial report that looks complete.

## Stop Conditions

| Condition                                                                   | Action                                         |
|:----------------------------------------------------------------------------|:-----------------------------------------------|
| The target (file path or feature) is missing or cannot be resolved           | Stop and report the missing input              |
| The input carries the author's rationale or conversation excerpts as evidence | Stop and ask the caller to pass only paths      |
| The agent was resumed on top of a previous run of itself for the same target | Stop and ask the caller to start a new run      |
| The caller cannot start a new agent context (no subagent facility)           | Stop and report that the review was not run     |

## Stop Report

State in this order: (1) that the review was stopped, (2) which condition above applied, (3) what the caller must do
(start a new subagent with the target path only), (4) that no findings were produced.

## Relationship to Other Rules

- The agent stays thin: role, permissions, and execution context. Review perspectives, detection patterns, and
  output formats live in the preloaded skill (agent = OS, skill = application).
- This principle covers the review/analysis agents only; it does not change how main-agent skills such as
  `/implement` run.
