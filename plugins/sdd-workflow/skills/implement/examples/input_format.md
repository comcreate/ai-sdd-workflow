# Input Format

## Command Format

```
/implement {feature-name} {ticket-number}
/implement {feature-name} --ticket {ticket-number}
/implement {feature-name} --ticket={ticket-number}
/implement {feature-name}  # ticket-number omitted: uses task/{feature-name}/
```

The ticket number can be given positionally or as a flag; `--ticket <number>` and `--ticket=<number>` are
accepted and mean the same thing. When it is omitted, `{feature-name}` is used as the task directory name, so
the plan and the implementation log are under `${SDD_TASK_PATH}/{feature-name}/`. State the resolved path in the
output. When neither a design draft nor a recorded plan is there, `/implement` looks for a plan in the
conversation and otherwise makes one; say then that the ticket number was omitted, in case another ticket was meant.

## Input Examples

```
/implement user-auth TICKET-123
/implement task-management FEAT-456
/implement auth/user-login TICKET-789  # For hierarchical structure
/implement user-auth --ticket TICKET-123
/implement user-auth --ticket=TICKET-123
```
