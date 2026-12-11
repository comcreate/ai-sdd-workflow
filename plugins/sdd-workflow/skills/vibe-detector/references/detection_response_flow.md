# Detection Response Flow

1. Identify ambiguous points
2. Determine risk level
3. Request user confirmation/clarification
   - Clarified → Report that implementation can be started; the human decides whether to start
   - Declined → Go to 4
4. Propose specification creation/update
   - Accepted → After the spec is created, report that implementation can be started; the human decides whether to start
   - Declined → Go to 5
5. Explicitly warn of risks
6. Record inferred specs in task/
7. If the human decides to proceed, implement with verification points set
