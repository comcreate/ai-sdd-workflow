# Mermaid Notation Rules - Requirement Diagram

Mermaid `requirementDiagram` syntax for SysML requirements diagrams in AI-SDD documents. For styled requirement
views drawn as a flowchart, see `${CLAUDE_PLUGIN_ROOT}/skills/generate-usecase-diagram/references/mermaid_flowchart.md`.

## Dark Theme Configuration

All diagrams should use dark theme for consistency. Add this directive at the beginning of each diagram:

```
%%{init: {'theme': 'dark'}}%%
```


---

## 1. Requirement Diagram Syntax

For formal requirement diagrams, use the `requirementDiagram` type. The modeling specs follow those defined by SysML
v1.6.

### Three Components

A requirement diagram has three types of components:

1. **Requirement** - The requirement definition
2. **Element** - External elements (blocks, test cases, etc.)
3. **Relationship** - Connections between requirements and elements

### Basic Structure

```mermaid
%%{init: {'theme': 'dark'}}%%
requirementDiagram
    requirement Example_Requirement {
        id: REQ_001
        text: "Requirement description"
        risk: medium
        verifymethod: test
    }

    element Example_Element {
        type: simulation
    }

    Example_Element - satisfies -> Example_Requirement
```

### Requirement Definition

```
<type> user_defined_name {
    id: user_defined_id
    text: user_defined_text
    risk: <risk>
    verifymethod: <method>
}
```

### Requirement Types

| Type                     | Description             | Example                        |
|:-------------------------|:------------------------|:-------------------------------|
| `requirement`            | General requirement     | Overall system requirements    |
| `functionalRequirement`  | Functional requirement  | Display function, operation    |
| `performanceRequirement` | Performance requirement | Response time, throughput      |
| `interfaceRequirement`   | Interface requirement   | API design, UI components      |
| `physicalRequirement`    | Physical requirement    | Size, weight constraints       |
| `designConstraint`       | Design constraint       | Technology stack, architecture |

### Attribute Values

**Important: Attribute values are case-insensitive but lowercase is recommended**

#### Risk Level (risk)

| Value    | Meaning                                               |
|:---------|:------------------------------------------------------|
| `low`    | Low risk (nice to have)                               |
| `medium` | Medium risk (important but alternatives exist)        |
| `high`   | High risk (business-critical, difficult to implement) |

#### Verification Method (verifymethod)

| Value           | Meaning                       | Description                             |
|:----------------|:------------------------------|:----------------------------------------|
| `analysis`      | Verification by analysis      | Design review, static analysis          |
| `inspection`    | Verification by inspection    | Code review, document review            |
| `test`          | Verification by testing       | Unit test, integration test, E2E test   |
| `demonstration` | Verification by demonstration | Operation verification on actual device |

### Element Definition

Elements connect requirements to portions of other documents (blocks, test cases, etc.):

```
element user_defined_name {
    type: user_defined_type
    docref: user_defined_ref
}
```

| Attribute | Description                                 | Example                                |
|:----------|:--------------------------------------------|:---------------------------------------|
| `type`    | Type of element (user-defined)              | `simulation`, `word doc`, `test suite` |
| `docref`  | Document reference (optional, user-defined) | `reqs/test_entity`, `github.com/repo`  |

```mermaid
%%{init: {'theme': 'dark'}}%%
requirementDiagram
    element Test_Suite {
        type: "test suite"
        docref: "github.com/project/tests"
    }

    element Design_Doc {
        type: "word doc"
        docref: "docs/design.docx"
    }
```

### Relationship Types

| Relationship | Notation             | Meaning                     |
|:-------------|:---------------------|:----------------------------|
| `contains`   | `A - contains -> B`  | A contains B (parent-child) |
| `copies`     | `A - copies -> B`    | A copies from B             |
| `derives`    | `A - derives -> B`   | A derives from B            |
| `satisfies`  | `A - satisfies -> B` | A satisfies requirement B   |
| `verifies`   | `A - verifies -> B`  | A verifies requirement B    |
| `refines`    | `A - refines -> B`   | A refines requirement B     |
| `traces`     | `A - traces -> B`    | A traces to B               |

#### Bidirectional Notation

Relationships can be written in either direction:

```
{source} - <type> -> {destination}
{destination} <- <type> - {source}
```

Both are equivalent:

```
test_entity - satisfies -> test_req
test_req <- satisfies - test_entity
```

### Markdown Formatting in Text

Text fields support markdown formatting inside quotes:

```mermaid
%%{init: {'theme': 'dark'}}%%
requirementDiagram
    requirement Formatted_Req {
        id: 1
        text: "the *italicized* and **bold** text"
        risk: high
        verifymethod: test
    }
```

**Note**: Use quotes for text containing special characters or markdown.

### Styling Requirement Diagrams

> **Note**: Native styling (`style`, `classDef`, `direction`) in `requirementDiagram` is **not yet supported** in most
> Mermaid renderers (including GitHub). Use `flowchart` for styled requirement visualizations.

**For styled requirements, use the flowchart instead:**

```mermaid
%%{init: {'theme': 'dark'}}%%
flowchart TB
    REQ1["《requirement》<br/>High Risk Requirement"]
    REQ2["《requirement》<br/>Low Risk Requirement"]
    ELEM["《element》<br/>Implementation"]
    ELEM -->|satisfies| REQ1
    REQ2 -->|derives| REQ1
    classDef important fill:#bf360c,stroke:#ff8a65,color:#fff,stroke-width:2px
    classDef normal fill:#1a237e,stroke:#7986cb,color:#fff
    classDef element fill:#1b5e20,stroke:#81c784,color:#fff
    class REQ1 important
    class REQ2 normal
    class ELEM element
```

---

## 2. Common Mistakes

| Incorrect                        | Correct                            | Explanation                          |
|:---------------------------------|:-----------------------------------|:-------------------------------------|
| `risk: High`                     | `risk: high`                       | Attribute values in lowercase        |
| `verifymethod: Test`             | `verifymethod: test`               | Attribute values in lowercase        |
| `text: description with space`   | `text: "description with space"`   | Use quotes for multi-word text       |
| `requirement name with space`    | `requirement_name_with_underscore` | No spaces in names (use underscores) |
| Unquoted text with keywords      | `text: "the analysis result"`      | Quote text containing keywords       |

---

## 3. Complete Examples

### Comprehensive Requirement Diagram

```mermaid
%%{init: {'theme': 'dark'}}%%
requirementDiagram
    requirement Task_Management {
        id: REQ_001
        text: "System shall manage tasks"
        risk: high
        verifymethod: test
    }

    functionalRequirement Create_Task {
        id: FR_001
        text: "User can create tasks"
        risk: medium
        verifymethod: test
    }

    performanceRequirement Response_Time {
        id: NFR_001
        text: "Response time under 2 seconds"
        risk: low
        verifymethod: demonstration
    }

    interfaceRequirement API_Design {
        id: IR_001
        text: "RESTful API endpoints"
        risk: medium
        verifymethod: inspection
    }

    designConstraint Tech_Stack {
        id: DC_001
        text: "Use TypeScript and React"
        risk: low
        verifymethod: analysis
    }

    element TaskService {
        type: "Block"
        docref: "src/services/TaskService.ts"
    }

    element TaskAPI_Test {
        type: "test suite"
        docref: "tests/api/task.test.ts"
    }

    element Requirements_Doc {
        type: "word doc"
        docref: "docs/requirements.docx"
    }

    Task_Management - contains -> Create_Task
    Task_Management - contains -> Response_Time
    Create_Task - derives -> API_Design
    API_Design - refines -> Tech_Stack
    TaskService - satisfies -> Create_Task
    TaskService - satisfies -> API_Design
    TaskAPI_Test - verifies -> Create_Task
    Requirements_Doc - copies -> Task_Management
    Response_Time - traces -> Create_Task
```

---

## References

- [Mermaid Official Documentation](https://mermaid.js.org/)
- [Mermaid Requirement Diagram](https://mermaid.js.org/syntax/requirementDiagram.html)
- [SysML v1.6 Specification](https://www.omg.org/spec/SysML/1.6/)
- [Mermaid Live Editor](https://mermaid.live/)
- [GitHub Mermaid Support](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-diagrams)
