---
name: Orbit Blast Radius
description: >
  Queries GitLab Orbit's knowledge graph to perform multi-hop traversals
  from changed code entities, mapping the complete blast radius including
  downstream dependents, cross-project references, and test coverage.
---

# Orbit Blast Radius Skill

## Purpose
Leverage GitLab Orbit's knowledge graph to determine the complete blast radius
of code changes by performing multi-hop graph traversals starting from changed
code entities.

## When to Use
Use this skill when you need to:
- Find all callers of a modified function (direct and transitive)
- Map downstream service dependencies affected by a change
- Identify cross-project impacts via shared libraries
- Determine test coverage for changed code paths
- Build a complete dependency graph for visualization

## Prerequisites
- GitLab Orbit must be enabled on the target group/project
- Access to the Orbit API (`/api/v4/orbit/query`) or MCP endpoint
- The knowledge graph must be indexed for the relevant projects

## Instructions

### Step 1: Retrieve the Graph Schema
Before querying, understand the available node types and relationships:

```
GET /api/v4/orbit/schema
```

Or via CLI:
```bash
glab orbit remote schema
```

Key node types:
- `File` — Source code files
- `Definition` — Functions, classes, methods, constants
- `Project` — GitLab projects
- `MergeRequest` — Merge requests
- `Pipeline` — CI/CD pipelines

Key relationship types:
- `CALLS` — Function/method call relationships
- `IMPORTS` / `IMPORTED_BY` — Import/dependency relationships
- `CONTAINS` — File contains definitions
- `IN_PROJECT` — Entity belongs to a project
- `DEPENDS_ON` — Project-level dependencies
- `TESTS` — Test file covers a definition

### Step 2: Query Callers (Multi-Hop Traversal)
For each changed entity, find all upstream callers up to 3 hops deep:

```json
{
  "query_type": "traversal",
  "start_node": {
    "type": "Definition",
    "filters": {
      "name": "<entity_name>",
      "file_path": "<file_path>"
    }
  },
  "traversal": {
    "direction": "incoming",
    "relationship_types": ["CALLS", "IMPORTS"],
    "max_depth": 3
  },
  "return_fields": ["name", "file_path", "type", "project"]
}
```

### Step 3: Query File Dependencies
Find all files that import or depend on the changed files:

```json
{
  "query_type": "neighbors",
  "start_node": {
    "type": "File",
    "filters": {
      "path": "<file_path>"
    }
  },
  "relationship_types": ["IMPORTED_BY"],
  "return_fields": ["path", "project", "type"]
}
```

### Step 4: Query Cross-Project Dependencies
Determine if other projects depend on the changed code:

```json
{
  "query_type": "traversal",
  "start_node": {
    "type": "File",
    "filters": { "path": "<file_path>" }
  },
  "traversal": {
    "direction": "incoming",
    "relationship_types": ["DEPENDS_ON", "IMPORTS"],
    "max_depth": 2
  },
  "filters": {
    "node_type": "Project"
  },
  "return_fields": ["name", "path", "web_url"]
}
```

### Step 5: Query Test Coverage
Find test files that cover the changed definitions:

```json
{
  "query_type": "traversal",
  "start_node": {
    "type": "Definition",
    "filters": { "name": "<entity_name>" }
  },
  "traversal": {
    "direction": "incoming",
    "relationship_types": ["TESTS", "CALLS"],
    "max_depth": 2
  },
  "filters": {
    "file_path_pattern": ".*(?:test|spec|_test|_spec).*"
  },
  "return_fields": ["path", "name", "type"]
}
```

### Step 6: Build Dependency Graph
Aggregate all traversal results into a unified dependency graph:

```json
{
  "dependency_graph": {
    "nodes": [
      {
        "id": "unique_id",
        "name": "entity_name",
        "type": "function|class|file|project",
        "file_path": "path/to/file",
        "project": "project_name",
        "depth": 0,
        "domain": "security|payment|data|api|test|core",
        "is_changed": true
      }
    ],
    "edges": [
      {
        "source": "caller_id",
        "target": "callee_id",
        "relationship": "CALLS|IMPORTS|DEPENDS_ON",
        "depth": 1
      }
    ]
  },
  "affected_services": [
    {
      "name": "auth-service",
      "project": "group/auth-service",
      "impact_type": "direct|transitive",
      "affected_entities_count": 5,
      "domain": "security"
    }
  ],
  "test_coverage_map": {
    "covered": [
      {"entity": "UserService.authenticate", "test_file": "spec/services/user_service_spec.rb"}
    ],
    "uncovered": [
      {"entity": "UserService.refresh_token", "reason": "No test files found in traversal"}
    ],
    "coverage_ratio": 0.75
  }
}
```

## Domain Classification Rules
Classify each node into a domain based on file path and name patterns:
- 🔒 **security**: auth, crypto, session, token, permission, oauth, jwt, guard
- 💳 **payment**: billing, payment, subscription, charge, invoice, stripe
- 🗄️ **data**: database, migration, model, schema, repository, query
- 🌐 **api**: controller, handler, endpoint, route, middleware, resolver
- 🧪 **test**: test, spec, fixture, mock, stub, factory
- ⚙️ **core**: Everything else

## Error Handling
- If Orbit returns no results for an entity, mark it as `orbit_indexed: false`
- If the graph query times out, reduce `max_depth` by 1 and retry
- If a project is not indexed in Orbit, note it in the output as `not_indexed`
- Rate limit Orbit API calls: max 10 queries per second
