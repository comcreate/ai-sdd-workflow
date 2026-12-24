# Execution Rules per Phase

Without a tasks.md, read "tasks.md" below as the task list in the implementation log.

## Phase 1: Setup

```
1. Create directory structure
2. Create type definition files
3. Define basic interfaces
4. Setup test environment
```

**Completion Criteria**: All foundation files created and tests runnable

## Phase 2: Tests

```
1. Check test tasks in tasks.md
2. Create tests for each feature
3. Run the tests and check each against what it is for. Which kind a test is follows the principles, the PRD and the spec:
    - A test that asks for **new behavior** must fail (Red)
    - A test that guards **existing behavior** (a regression test) must pass
4. Mark [x] in tasks.md only after step 3 holds for every test
```

**Completion Criteria**: All test cases created; new-behavior tests fail as expected and regression tests pass. Do not move on to Phase 3 before that

## Phase 3: Core

```
1. Implement corresponding to tests created in Phase 2
2. Implement to make tests Green (pass)
3. Use minimum implementation (avoid over-implementation)
4. Mark [x] in tasks.md
```

**Completion Criteria**: All core tests passing

## Phase 4: Integration

```
1. Check how the new code joins the existing code (the plan)
2. Write the integration tests between modules
3. Implement the integration with the existing code
4. Run the integration tests and make them pass (Green)
5. Mark [x] in tasks.md
```

**Completion Criteria**: Integration tests with the existing code passing

## Phase 5: Polish

```
1. Remove code duplication (DRY principle)
2. Improve naming
3. Add documentation comments
4. Performance optimization
5. Mark [x] in tasks.md
```

**Completion Criteria**: All tests passing and code quality meets standards
