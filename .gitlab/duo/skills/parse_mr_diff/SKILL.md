---
name: Parse MR Diff
description: >
  Extracts changed code entities (functions, classes, methods, imports) from a
  GitLab Merge Request diff. This is the first step in the OrbitSense blast
  radius analysis pipeline.
---

# Parse MR Diff Skill

## Purpose
Analyze a Merge Request's diff to extract all changed code entities that will
be used as starting points for Orbit knowledge graph traversals.

## When to Use
Use this skill when you need to:
- Extract changed functions, classes, and methods from an MR diff
- Identify new, modified, or deleted code entities
- Map file changes to specific code definitions
- Prepare input for downstream blast radius analysis

## Instructions

### Step 1: Fetch MR Diff
Use the GitLab API to retrieve the Merge Request diff:

```
GET /api/v4/projects/:project_id/merge_requests/:mr_iid/diffs
```

### Step 2: Parse Each Changed File
For every file in the diff, analyze the changes:

1. **Identify the language** from the file extension (.py, .rb, .js, .ts, .go, .java, etc.)
2. **Extract changed hunks** — focus on added and modified lines
3. **Map hunks to definitions** — determine which functions, classes, or methods were changed

### Step 3: Classify Entities
For each changed entity, determine:
- **Name**: The fully qualified name (e.g., `module.ClassName.method_name`)
- **Type**: One of: `function`, `class`, `method`, `module`, `import`, `config`, `constant`
- **File Path**: Relative path within the repository
- **Change Type**: `added`, `modified`, `deleted`, `renamed`
- **Line Range**: Start and end lines of the change
- **Language**: Programming language of the file

### Step 4: Detect Security-Sensitive Patterns
Flag entities that match security-sensitive patterns:
- Authentication: `auth`, `login`, `session`, `token`, `jwt`, `oauth`
- Cryptography: `encrypt`, `decrypt`, `hash`, `sign`, `verify`, `crypto`
- Authorization: `permission`, `role`, `access`, `policy`, `guard`
- Data protection: `password`, `secret`, `credential`, `key`, `certificate`
- Payment: `payment`, `billing`, `charge`, `subscription`, `invoice`

### Step 5: Output Format
Return a structured JSON object:

```json
{
  "changed_entities": [
    {
      "name": "UserService.authenticate",
      "type": "method",
      "file_path": "app/services/user_service.rb",
      "change_type": "modified",
      "lines": { "start": 45, "end": 72 },
      "language": "ruby",
      "security_sensitive": true,
      "security_tags": ["authentication"]
    }
  ],
  "changed_files": [
    {
      "path": "app/services/user_service.rb",
      "status": "modified",
      "additions": 15,
      "deletions": 8
    }
  ],
  "summary": {
    "total_files": 5,
    "total_entities": 12,
    "by_type": { "function": 5, "method": 4, "class": 2, "import": 1 },
    "by_change": { "modified": 8, "added": 3, "deleted": 1 },
    "security_sensitive_count": 2,
    "total_lines_changed": 156
  }
}
```

## Error Handling
- If the MR has no code changes (only docs, configs), report `no_code_changes: true`
- If a file type is unrecognized, include it with `type: "unknown"`
- If the diff is too large (>1000 files), process only the first 100 and note truncation
