# Mermaid Notation Rules - Class and Sequence Diagrams

Mermaid class and sequence diagram syntax for AI-SDD specifications and design drafts.

## Dark Theme Configuration

All diagrams should use dark theme for consistency. Add this directive at the beginning of each diagram:

```
%%{init: {'theme': 'dark'}}%%
```


---

## 1. Class Diagram Syntax

Class diagrams describe the structure of a system by showing classes, their attributes, operations (methods), and
relationships.

### Basic Structure

```mermaid
%%{init: {'theme': 'dark'}}%%
classDiagram
    class BankAccount {
        +String owner
        +BigDecimal balance
        +deposit(amount) bool
        +withdrawal(amount) int
    }
```

### Defining a Class

Two ways to define a class:

1. **Using `class` keyword:**

```
class Animal
```

2. **Via a relationship:**

```
Vehicle <|-- Car
```

### Class Labels

Provide a label for a class:

```mermaid
%%{init: {'theme': 'dark'}}%%
classDiagram
    class Animal["Animal with a label"]
    class Car["Car with *! symbols"]
    Animal --> Car
```

### Defining Members

**Using colon syntax:**

```
BankAccount : +String owner
BankAccount : +deposit(amount)
```

**Using curly braces:**

```
class BankAccount{
    +String owner
    +deposit(amount)
}
```

### Return Type

Specify return type after the method definition:

```mermaid
%%{init: {'theme': 'dark'}}%%
classDiagram
    class BankAccount {
        +String owner
        +BigDecimal balance
        +deposit(amount) bool
        +withdrawal(amount) int
    }
```

### Generic Types

Use tilde `~` to denote generics:

```mermaid
%%{init: {'theme': 'dark'}}%%
classDiagram
    class Square~Shape~ {
        int id
        List~int~ position
        setPoints(List~int~ points)
        getPoints() List~int~
    }
```

### Visibility

| Symbol | Meaning          |
|:-------|:-----------------|
| `+`    | Public           |
| `-`    | Private          |
| `#`    | Protected        |
| `~`    | Package/Internal |

Additional classifiers:

- `*` Abstract (e.g., `someAbstractMethod()*`)
- `$` Static (e.g., `someStaticMethod()$`)

### Relationships

| Type    | Description   |
|:--------|:--------------|
| `<\|--` | Inheritance   |
| `*--`   | Composition   |
| `o--`   | Aggregation   |
| `-->`   | Association   |
| `--`    | Link (Solid)  |
| `..>`   | Dependency    |
| `..\|>` | Realization   |
| `..`    | Link (Dashed) |

```mermaid
%%{init: {'theme': 'dark'}}%%
classDiagram
    classA <|-- classB: Inheritance
    classC *-- classD: Composition
    classE o-- classF: Aggregation
    classG --> classH: Association
    classI -- classJ: Link
    classK ..> classL: Dependency
    classM ..|> classN: Realization
```

### Labels on Relations

```mermaid
%%{init: {'theme': 'dark'}}%%
classDiagram
    classA <|-- classB: implements
    classC *-- classD: composition
    classE o-- classF: aggregation
```

### Cardinality / Multiplicity

| Notation | Meaning       |
|:---------|:--------------|
| `1`      | Only 1        |
| `0..1`   | Zero or One   |
| `1..*`   | One or more   |
| `*`      | Many          |
| `n`      | n (where n>1) |
| `0..n`   | zero to n     |
| `1..n`   | one to n      |

```mermaid
%%{init: {'theme': 'dark'}}%%
classDiagram
    Customer "1" --> "*" Ticket
    Student "1" --> "1..*" Course
    Galaxy --> "many" Star: Contains
```

### Annotations on Classes

| Annotation        | Description     |
|:------------------|:----------------|
| `<<Interface>>`   | Interface class |
| `<<Abstract>>`    | Abstract class  |
| `<<Service>>`     | Service class   |
| `<<Enumeration>>` | Enum            |

```mermaid
%%{init: {'theme': 'dark'}}%%
classDiagram
    class Shape {
        <<interface>>
        noOfVertices
        draw()
    }
    class Color {
        <<enumeration>>
        RED
        BLUE
        GREEN
    }
```

### Namespace

Group classes using namespace:

```mermaid
%%{init: {'theme': 'dark'}}%%
classDiagram
    namespace BaseShapes {
        class Triangle
        class Rectangle {
            double width
            double height
        }
    }
```

### Direction

Use `direction` statement to set a diagram direction:

```mermaid
%%{init: {'theme': 'dark'}}%%
classDiagram
    direction RL
    class Student {
        -idCard: IdCard
    }
    class IdCard {
        -id: int
        -name: string
    }
    Student "1" --o "1" IdCard: carries
```

### Notes

Add notes using `note` keyword:

```mermaid
%%{init: {'theme': 'dark'}}%%
classDiagram
    note "This is a general note"
    note for MyClass "This is a note for a class"
    class MyClass {
    }
```

### Styling

**Direct styling:**

```mermaid
%%{init: {'theme': 'dark'}}%%
classDiagram
    class Animal
    class Mineral
    style Animal fill:#1a237e,stroke:#7986cb,color:#fff
    style Mineral fill:#1b5e20,stroke:#81c784,color:#fff
```

---

## 2. Sequence Diagram Syntax

Sequence diagrams show how processes operate with one another and in what order.

### Basic Syntax

```mermaid
%%{init: {'theme': 'dark'}}%%
sequenceDiagram
    Alice ->> John: Hello John, how are you?
    John -->> Alice: Great!
    Alice -) John: See you later!
```

### Participants

Define participants explicitly:

```mermaid
%%{init: {'theme': 'dark'}}%%
sequenceDiagram
    participant Alice
    participant Bob
    Bob ->> Alice: Hi Alice
    Alice ->> Bob: Hi Bob
```

### Actors

Use actor symbol instead of rectangle:

```mermaid
%%{init: {'theme': 'dark'}}%%
sequenceDiagram
    actor Alice
    actor Bob
    Alice ->> Bob: Hi Bob
    Bob ->> Alice: Hi Alice
```

### Participant Types

> **Note**: Participant types (boundary, control, entity, database, collections, queue) require **Mermaid 11.5+**.
> GitHub and older renderers may not support this syntax.

| Type        | Description                           |
|:------------|:--------------------------------------|
| Boundary    | System boundary / interface component |
| Control     | Controller / business logic component |
| Entity      | Data entity / domain object           |
| Database    | Database / persistent storage         |
| Collections | Collection / aggregate                |
| Queue       | Message queue / async handler         |

**Syntax (Mermaid 11.5+)**:

```
participant Name@{ "type" : "database" }
```

**Standard Alternative** (all versions):

```mermaid
%%{init: {'theme': 'dark'}}%%
sequenceDiagram
    participant DB as Database
    participant App as Application
    App ->> DB: Query
    DB -->> App: Result
```

### Aliases

```mermaid
%%{init: {'theme': 'dark'}}%%
sequenceDiagram
    participant A as Alice
    participant J as John
    A ->> J: Hello John, how are you?
    J ->> A: Great!
```

### Message Arrow Types

| Type     | Description                               |
|:---------|:------------------------------------------|
| `->`     | Solid line without arrow                  |
| `-->`    | Dotted line without arrow                 |
| `->>`    | Solid line with arrowhead                 |
| `-->>`   | Dotted line with arrowhead                |
| `<<->>`  | Solid line with bidirectional arrowheads  |
| `<<-->>` | Dotted line with bidirectional arrowheads |
| `-x`     | Solid line with a cross at the end        |
| `--x`    | Dotted line with a cross at the end       |
| `-)`     | Solid line with an open arrow (async)     |
| `--)`    | Dotted line with an open arrow (async)    |

### Activations

```mermaid
%%{init: {'theme': 'dark'}}%%
sequenceDiagram
    Alice ->> John: Hello John, how are you?
    activate John
    John -->> Alice: Great!
    deactivate John
```

Shortcut notation with `+` / `-`:

```mermaid
%%{init: {'theme': 'dark'}}%%
sequenceDiagram
    Alice ->>+ John: Hello John, how are you?
    John -->>- Alice: Great!
```

Stacked activations:

```mermaid
%%{init: {'theme': 'dark'}}%%
sequenceDiagram
    Alice ->>+ John: Hello John, how are you?
    Alice ->>+ John: John, can you hear me?
    John -->>- Alice: Hi Alice, I can hear you!
    John -->>- Alice: I feel great!
```

### Notes

```mermaid
%%{init: {'theme': 'dark'}}%%
sequenceDiagram
    participant John
    Note right of John: Text in note
```

Notes spanning two participants:

```mermaid
%%{init: {'theme': 'dark'}}%%
sequenceDiagram
    Alice -> John: Hello John, how are you?
    Note over Alice, John: A typical interaction
```

### Line Breaks

Use `<br/>` for line breaks:

```mermaid
%%{init: {'theme': 'dark'}}%%
sequenceDiagram
    Alice -> John: Hello John,<br/>how are you?
    Note over Alice, John: A typical interaction<br/>But now in two lines
```

### Loops

```mermaid
%%{init: {'theme': 'dark'}}%%
sequenceDiagram
    Alice -> John: Hello John, how are you?
    loop Every minute
        John --> Alice: Great!
    end
```

### Alternatives (Alt)

```mermaid
%%{init: {'theme': 'dark'}}%%
sequenceDiagram
    Alice ->> Bob: Hello Bob, how are you?
    alt is sick
        Bob ->> Alice: Not so good :(
    else is well
        Bob ->> Alice: Feeling fresh like a daisy
    end
    opt Extra response
        Bob ->> Alice: Thanks for asking
    end
```

### Parallel

```mermaid
%%{init: {'theme': 'dark'}}%%
sequenceDiagram
    par Alice to Bob
        Alice ->> Bob: Hello guys!
    and Alice to John
        Alice ->> John: Hello guys!
    end
    Bob -->> Alice: Hi Alice!
    John -->> Alice: Hi Alice!
```

### Critical Region

```mermaid
%%{init: {'theme': 'dark'}}%%
sequenceDiagram
    critical Establish a connection to the DB
        Service --> DB: connect
    option Network timeout
        Service --> Service: Log error
    option Credentials rejected
        Service --> Service: Log different error
    end
```

### Break

```mermaid
%%{init: {'theme': 'dark'}}%%
sequenceDiagram
    Consumer --> API: Book something
    API --> BookingService: Start booking process
    break when the booking process fails
        API --> Consumer: show failure
    end
    API --> BillingService: Start billing process
```

### Background Highlighting

```mermaid
%%{init: {'theme': 'dark'}}%%
sequenceDiagram
    participant Alice
    participant John
    rect rgb(50, 50, 100)
        note right of Alice: Alice calls John.
        Alice ->>+ John: Hello John, how are you?
        rect rgb(80, 50, 100)
            Alice ->>+ John: John, can you hear me?
            John -->>- Alice: Hi Alice, I can hear you!
        end
        John -->>- Alice: I feel great!
    end
    Alice ->>+ John: Did you want to go to the game tonight?
    John -->>- Alice: Yeah! See you there.
```

### Grouping / Box

```mermaid
%%{init: {'theme': 'dark'}}%%
sequenceDiagram
    box rgb(50, 50, 100) Alice & John
        participant A
        participant J
    end
    box rgb(80, 50, 100) Another Group
        participant B
        participant C
    end
    A ->> J: Hello John, how are you?
    J ->> A: Great!
    A ->> B: Hello Bob, how is Charley?
    B ->> C: Hello Charley, how are you?
```

### Sequence Numbers

```mermaid
%%{init: {'theme': 'dark'}}%%
sequenceDiagram
    autonumber
    Alice ->> John: Hello John, how are you?
    loop HealthCheck
        John ->> John: Fight against hypochondria
    end
    Note right of John: Rational thoughts!
    John -->> Alice: Great!
    John ->> Bob: How about you?
    Bob -->> John: Jolly good!
```

### Actor Creation and Destruction

```mermaid
%%{init: {'theme': 'dark'}}%%
sequenceDiagram
    Alice ->> Bob: Hello Bob, how are you ?
    Bob ->> Alice: Fine, thank you. And you?
    create participant Carl
    Alice ->> Carl: Hi Carl!
    create actor D as Donald
    Carl ->> D: Hi!
    destroy Carl
    Alice -x Carl: We are too many
    destroy Bob
    Bob ->> Alice: I agree
```

---

## 3. Complete Examples

### Class Diagram Example

```mermaid
%%{init: {'theme': 'dark'}}%%
classDiagram
    note "Animal Kingdom Example"
    Animal <|-- Duck
    note for Duck "can fly\ncan swim\ncan dive"
    Animal <|-- Fish
    Animal <|-- Zebra
    Animal: +int age
    Animal: +String gender
    Animal: +isMammal()
    Animal: +mate()
    class Duck {
        +String beakColor
        +swim()
        +quack()
    }
    class Fish {
        -int sizeInFeet
        -canEat()
    }
    class Zebra {
        +bool is_wild
        +run()
    }
```

### Sequence Diagram Example

```mermaid
%%{init: {'theme': 'dark'}}%%
sequenceDiagram
    autonumber
    participant C as Client
    participant S as Server
    participant D as Database
    C ->>+ S: HTTP Request
    S ->>+ D: Query
    D -->>- S: Result
    S -->>- C: HTTP Response
    Note over C, D: Typical request-response flow

    alt Success
        C ->> S: Process data
    else Failure
        C ->> S: Retry request
    end
```

---

## References

- [Mermaid Official Documentation](https://mermaid.js.org/)
- [Mermaid Class Diagram](https://mermaid.js.org/syntax/classDiagram.html)
- [Mermaid Sequence Diagram](https://mermaid.js.org/syntax/sequenceDiagram.html)
- [Mermaid Live Editor](https://mermaid.live/)
- [GitHub Mermaid Support](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-diagrams)
