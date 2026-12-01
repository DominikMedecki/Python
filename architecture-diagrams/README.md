# Project Architecture Diagrams

[Back to portfolio](../README.md)

These diagrams describe the structure and execution flow of the current command-line projects. The command-line simulations and inventory utilities operate locally on fictional or previously recorded data. The Streamlit password checker has an optional external breach lookup.

## Personal Finance Calculator

[Project README](../01-python-fundamentals/projects/01-personal-finance-calculator/README.md)

```mermaid
flowchart TD
    A["Income and expenses"] --> B["Validate numeric inputs"]
    B --> C["Calculate remaining balance"]
    C --> D["Budget feedback"]
    C --> E["Savings goal comparison"]
    D --> F["Console report"]
    E --> F
```

## Password Security Auditor

[Project README](../01-python-fundamentals/projects/02-password-security-auditor/README.md)

```mermaid
flowchart TD
    A["Sample password"] --> B["Read local input"]
    B --> C["Educational complexity checks"]
    C --> D["Calculate score"]
    D --> E["Display rating and feedback"]
```

## Network Device Inventory

[Project README](../02-python-logic-and-data-structures/projects/01-network-device-inventory/README.md)

```mermaid
flowchart TD
    A["Interactive menu"] --> B{"Record operation"}
    B --> C["Validate device fields"]
    B --> D["Search or update records"]
    C --> E["In-memory inventory"]
    D --> E
    E --> F["Display records and summary"]
    F --> A
```

## Network Log Analyser

[Project README](../02-python-logic-and-data-structures/projects/02-network-log-analyser/README.md)

```mermaid
flowchart TD
    A["Sample log file"] --> B["Load records"]
    B --> C["Validate fields"]
    C --> D["Count valid events"]
    C --> E["Count malformed entries"]
    D --> F["Summarise activity"]
    E --> F
    F --> G["Console report"]
```

## Firewall Simulation

[Project README](../03-python-functions-and-modules/projects/01-firewall-simulation/README.md)

```mermaid
flowchart TD
    A["Main menu"] --> B["Collect and validate fictional record"]
    B --> C["Simulated policy decision"]
    C --> D["Record activity"]
    D --> E["In-memory history"]
    E --> F["Display logs and session summary"]
    F --> A
```

## Port Inventory Analyser

[Project README](../04-python-file-handling-and-networking/projects/01-port-scanner/README.md)

```mermaid
flowchart TD
    A["Local CSV file"] --> B["Read and validate rows"]
    B --> C["Valid inventory records"]
    B --> D["Invalid record count"]
    C --> E["Aggregate by status and protocol"]
    E --> F["Inventory report"]
    D --> F
```

## Password Strength Checker

[Project README](../04-python-file-handling-and-networking/projects/02-password-strength-checker/README.md)

```mermaid
flowchart TD
    A["Streamlit interface"] --> B["Sample password assessment"]
    A --> C["Password generation"]
    B --> D["Strength estimate and feedback"]
    C --> E["Generated password display"]
```

## Design principles

- Validate inputs before processing records.
- Separate reusable logic from display and input collection where functions are introduced.
- Keep sample data and application logic accessible within each project.
- Document limitations and reproduce example results.
