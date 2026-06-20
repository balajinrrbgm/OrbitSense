---
name: Report Generator
description: >
  Formats blast radius analysis results into a rich, visually appealing
  Markdown report with Mermaid dependency diagrams and posts it as an MR comment.
---

# Report Generator Skill

## Purpose
Transform structured impact analysis data into a polished Markdown report
with interactive Mermaid diagrams and post it as a comment on the Merge Request.

## When to Use
Use this skill when you need to:
- Format blast radius analysis results for human consumption
- Generate Mermaid dependency graph diagrams
- Post formatted reports as MR comments via the GitLab API
- Create a visual summary of code change impact

## Instructions

### Step 1: Build the Report Header

Select the appropriate header based on risk level:

- 🔴 HIGH: `## 🎯 OrbitSense — Blast Radius Analysis\n\n### ⚠️ Risk Level: 🔴 HIGH RISK`
- 🟡 MEDIUM: `## 🎯 OrbitSense — Blast Radius Analysis\n\n### ⚡ Risk Level: 🟡 MEDIUM RISK`
- 🟢 LOW: `## 🎯 OrbitSense — Blast Radius Analysis\n\n### ✅ Risk Level: 🟢 LOW RISK`

### Step 2: Generate Impact Metrics Table

```markdown
### 📊 Impact Metrics

| Metric | Value | Status |
|--------|-------|--------|
| 📁 Files Changed | {count} | — |
| 🔗 Downstream Dependents | {count} | {🔴/🟡/🟢} |
| 🏗️ Affected Services | {count} | {🔴/🟡/🟢} |
| 🧪 Test Coverage | {ratio}% | {🔴/🟡/🟢} |
| 🔒 Security Paths | {yes/no} | {🔴/🟢} |
| 📏 Lines Changed | {count} | — |
```

### Step 3: Generate Mermaid Dependency Graph

Build a Mermaid `graph TD` diagram from the dependency graph data:

Rules:
- Changed entities: `style X fill:#ff6b6b,color:#fff` (red)
- Security-sensitive nodes: `style X fill:#e74c3c,color:#fff` (dark red)
- Direct dependents: `style X fill:#ffd93d,color:#333` (yellow)
- Transitive dependents: `style X fill:#74b9ff,color:#333` (blue)
- Test nodes: `style X fill:#00b894,color:#fff` (green)
- Max 20 nodes in diagram (summarize if more)
- Use short labels (basename only, not full paths)
- Group by service/project when possible

Example:
```markdown
### 🗺️ Dependency Map

```mermaid
graph TD
    A["🔧 authenticate()"] --> B["verify_token()"]
    A --> C["refresh_session()"]
    B --> D["🏗️ API Gateway"]
    B --> E["🏗️ Auth Service"]
    C --> F["🧪 session_spec.rb"]
    
    style A fill:#ff6b6b,color:#fff
    style D fill:#ffd93d,color:#333
    style E fill:#ffd93d,color:#333
    style F fill:#00b894,color:#fff
```
```

### Step 4: List Detailed Findings

Group findings by severity:

```markdown
### 🔍 Detailed Findings

<details>
<summary>🔴 High Severity (N findings)</summary>

- **{title}**: {description}
  - Affected: `{entities}`
  - Path: `{file_path}`

</details>

<details>
<summary>🟡 Medium Severity (N findings)</summary>

- **{title}**: {description}

</details>

<details>
<summary>🟢 Low Severity (N findings)</summary>

- **{title}**: {description}

</details>
```

### Step 5: List Recommendations

```markdown
### 💡 Recommendations

| Priority | Action | Reason |
|----------|--------|--------|
| 🔴 P1 | {action} | {reason} |
| 🟡 P2 | {action} | {reason} |
| 🟢 P3 | {action} | {reason} |
```

### Step 6: Add Footer

```markdown
---

<sub>🎯 Powered by **OrbitSense** — Intelligent blast radius analysis using [GitLab Orbit](https://gitlab.com/gitlab-org/orbit/knowledge-graph) | 
Risk Score: {score}/1.0 | Analysis completed in {duration}s</sub>
```

### Step 7: Post to MR

Use the GitLab API to post the report as a comment:

```
POST /api/v4/projects/:project_id/merge_requests/:mr_iid/notes
Content-Type: application/json

{
  "body": "<full markdown report>"
}
```

## Formatting Rules
- Keep the total report under 10,000 characters (GitLab comment limit is 1MB but readability matters)
- Use collapsible `<details>` sections for verbose content
- Always include the Mermaid diagram — it's the visual hook
- Use emoji consistently for quick scanning
- Escape any special Markdown characters in entity names
