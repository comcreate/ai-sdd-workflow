# Continue Mode Example

```
/implement user-auth TICKET-123 --continue
```

Behavior:

- Load progress from tasks.md (or, without one, the implementation log) and the answers in the implementation log's "Stop Points and Decisions"
- Resume from first incomplete task
- Preserve implementation log
