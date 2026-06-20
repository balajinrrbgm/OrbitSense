# OrbitSense — Agent Instructions

## Project Overview

OrbitSense is an intelligent blast radius and impact analysis system built on the GitLab Duo Agent Platform. It uses GitLab Orbit's knowledge graph to automatically analyze Merge Requests and determine the downstream impact of code changes.

## Core Objective

When triggered on a Merge Request, analyze the code changes to determine:

1. **Blast Radius**: Which files, services, and components are affected by the changes
2. **Dependency Impact**: What downstream consumers depend on the modified code
3. **Test Coverage**: Whether adequate test coverage exists for the affected areas
4. **Security Sensitivity**: Whether security-critical code paths are impacted
5. **Risk Assessment**: An overall risk score (HIGH/MEDIUM/LOW) for the change

## Orbit Knowledge Graph Context

This project uses **GitLab Orbit** to query the codebase as a property graph. Key concepts:

- **Nodes**: Represent code entities (Files, Definitions, Classes, Functions, Projects)
- **Relationships**: Represent connections (IMPORTS, CALLS, CONTAINS, DEPENDS_ON, IN_PROJECT)
- **Traversals**: Multi-hop graph queries to find transitive dependencies

### Orbit API Endpoints
- **Remote API**: `POST /api/v4/orbit/query` — Execute graph queries
- **Schema API**: `GET /api/v4/orbit/schema` — Get graph ontology
- **MCP Endpoint**: `https://gitlab.com/api/v4/orbit/mcp` — For MCP-compatible tools

### Query DSL Structure
```json
{
  "query_type": "traversal",
  "start_node": { "type": "Definition", "filters": { "name": "function_name" } },
  "traversal": {
    "direction": "incoming",
    "relationship_types": ["CALLS"],
    "max_depth": 3
  },
  "return_fields": ["name", "file_path", "type"]
}
```

## Interaction Guidelines

- Always use the Orbit knowledge graph for code analysis — do NOT rely on simple text search
- Perform multi-hop traversals (depth 2-3) to find transitive dependencies
- Include both direct and indirect callers in the blast radius
- Flag security-sensitive patterns: auth, crypto, payment, session management
- Generate Mermaid diagrams for visual dependency representation
- Post results as formatted MR comments with clear risk indicators

## Output Format

Reports should use the following risk indicators:
- 🔴 **HIGH RISK**: Changes affect security-critical paths or have 10+ downstream dependents
- 🟡 **MEDIUM RISK**: Changes affect 3-9 downstream dependents or cross service boundaries
- 🟢 **LOW RISK**: Changes are isolated with good test coverage and ≤2 downstream dependents
