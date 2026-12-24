# Input Format Reference

`finalize-prd` receives structured text blocks from previous skills, in the following shape:

```
/finalize-prd task-management

## Use Case Diagram
{usecase diagram from generate-usecase-diagram}

## Requirements Analysis
{analysis from analyze-requirements}

## Requirements Diagram
{diagram from generate-requirements-diagram}
```

## Business Context and Parent PRD

`analysis-text` may start with a `Business Context` block; it is the source of Background and Purpose. For a child PRD the
caller also passes the parent PRD text (`index.md`) and which parent requirements each child requirement refines.
