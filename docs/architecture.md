# OrbitSense Architecture

## High-Level Overview

OrbitSense is built around a suite of specialized AI agents running on the **GitLab Duo Agent Platform**. These agents collaborate to analyze Merge Requests, query the **GitLab Orbit knowledge graph**, compute a risk score, and generate a comprehensive impact report.

```mermaid
graph TD
    A[Merge Request Created/Updated] -->|Trigger| B[GitLab Duo Agent Platform]
    
    subgraph "OrbitSense Agent Workflow"
        B --> C[Diff Parser Agent]
        C -->|Extracts changed functions/classes| D[Orbit Blast Radius Agent]
        
        D <-->|Queries Graph Schema & Traversal| E[(GitLab Orbit Knowledge Graph)]
        
        D -->|Passes Downstream Dependents| F[Impact Analysis Agent]
        
        F -->|Risk Scoring Algorithm| G[Report Generator Agent]
    end
    
    G -->|Posts Comment with Mermaid Diagrams| H[Merge Request Note]
```

## Component Details

### 1. Diff Parser Agent
Responsible for analyzing the MR diff to identify exactly which entities (files, classes, methods, functions) have been changed.

### 2. Orbit Blast Radius Agent
The core traversal engine. It constructs and executes multi-hop graph queries against GitLab Orbit to find:
- Callers and dependents of the modified code
- Downstream services that rely on the affected modules
- Test coverage paths for the modified functions

### 3. Impact Analysis Agent
Evaluates the findings from the Orbit graph traversal against a weighted multi-factor scoring model:
- **Downstream Dependents** (30%)
- **Security Sensitivity** (25%)
- **Test Coverage** (20%)
- **Cross-Service Impact** (15%)
- **Change Complexity** (10%)

### 4. Report Generator Agent
Formats the risk assessment, graph findings, and actionable recommendations into a clean, easy-to-read Markdown comment, complete with Mermaid.js visual dependency graphs.

## Data Flow Example

1. **Input**: A developer modifies `src/auth/handler.py` -> `authenticate()`
2. **Parsing**: The Diff Parser identifies the `authenticate` definition.
3. **Traversal**: The Orbit agent runs an `incoming` traversal for `CALLS` up to depth 3, discovering `PaymentService` and `UserProfileUI` rely on this. It also queries for `TESTS` relationships.
4. **Analysis**: Impact agent calculates a **HIGH (0.85)** risk score because a security path is modified and cross-service impact is high.
5. **Output**: A detailed summary is posted back to the developer within seconds of pushing the code.
