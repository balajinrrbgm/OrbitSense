# 🎯 OrbitSense — Intelligent Blast Radius & Impact Analysis

> **Know the full impact of every code change before you merge.**

OrbitSense is an intelligent blast radius analysis agent built on the **GitLab Duo Agent Platform** that leverages **GitLab Orbit's knowledge graph** to automatically analyze Merge Requests and determine the downstream impact of code changes.

[![GitLab](https://img.shields.io/badge/GitLab-Orbit-orange?logo=gitlab)](https://gitlab.com/gitlab-org/orbit/knowledge-graph)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Hackathon](https://img.shields.io/badge/GitLab%20Transcend-Hackathon%202026-purple)](https://gitlab-transcend.devpost.com/)

---

## 🎬 Demo

![OrbitSense Dashboard](dashboard/screenshot.png)

*Interactive dependency graph with risk scoring, powered by GitLab Orbit's knowledge graph.*

---

## 🧠 The Problem

> *"I merged a change to a shared utility. Now 3 microservices are down in production."*

Developers routinely make changes without understanding the full blast radius:

- ❓ Which services depend on the modified code?
- ❓ Which tests cover the changed functions?  
- ❓ Are there security-sensitive callers (auth, payments)?
- ❓ What's the overall risk level of this MR?

Today this requires **manually tracing code**, checking dependency trees, and hoping you didn't miss anything. This is especially painful in microservice architectures with hundreds of interconnected services.

## 💡 The Solution

OrbitSense **automates blast radius analysis** using GitLab Orbit's knowledge graph:

1. **🔍 Parse** — Extracts changed entities from the MR diff
2. **🗺️ Traverse** — Queries Orbit's knowledge graph with multi-hop traversals (3+ hops deep)
3. **📊 Analyze** — Computes a weighted risk score across 5 dimensions
4. **📝 Report** — Posts a rich, visual report directly on the MR with Mermaid diagrams

### What Changes for the Developer

| Before OrbitSense | After OrbitSense |
|---|---|
| Manually trace code dependencies | Automated graph traversal via Orbit |
| Hope tests exist for changed code | Instant test coverage mapping |
| Discover production impact after merge | Risk assessment before merge |
| Cross-service impacts are invisible | All affected services listed |
| Security-sensitive changes go unnoticed | Automatic security path flagging |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    OrbitSense Flow                           │
│                                                             │
│  ┌──────────┐    ┌──────────────┐    ┌──────────────────┐  │
│  │ Trigger:  │───▶│ Diff Parser  │───▶│ Orbit Graph      │  │
│  │ MR Assign │    │ Agent        │    │ Traversal Agent  │  │
│  └──────────┘    └──────────────┘    └────────┬─────────┘  │
│                                               │             │
│                  ┌──────────────┐    ┌────────▼─────────┐  │
│                  │ Risk Report  │◀───│ Impact Analysis  │  │
│                  │ Generator    │    │ Agent            │  │
│                  └──────┬───────┘    └──────────────────┘  │
│                         │                                   │
│                  ┌──────▼───────┐                           │
│                  │ MR Comment   │                           │
│                  │ with Report  │                           │
│                  └──────────────┘                           │
└─────────────────────────────────────────────────────────────┘
```

### Components

| Component | Purpose |
|---|---|
| **Diff Parser Agent** | Extracts changed functions, classes, and methods from MR diffs |
| **Orbit Blast Radius Agent** | Multi-hop graph traversals to map all downstream dependents |
| **Impact Analysis Agent** | Weighted risk scoring across 5 dimensions |
| **Report Generator Agent** | Rich MR comment with Mermaid diagrams |

---

## 📊 Risk Scoring Algorithm

OrbitSense uses a **weighted multi-factor scoring model**:

| Factor | Weight | Low (0.0) | Medium (0.5) | High (1.0) |
|---|---|---|---|---|
| Downstream Dependents | 30% | ≤ 2 | 3–9 | ≥ 10 |
| Security Sensitivity | 25% | No sensitive paths | Data layer | Auth/Payment |
| Test Coverage | 20% | ≥ 80% | 50–79% | < 50% |
| Cross-Service Impact | 15% | ≤ 1 service | 2–3 services | ≥ 4 services |
| Change Complexity | 10% | < 50 lines | 50–199 lines | ≥ 200 lines |

**Risk Level**:
- 🔴 **HIGH**: Score ≥ 0.7 OR any security-critical path affected
- 🟡 **MEDIUM**: Score 0.4 – 0.69
- 🟢 **LOW**: Score < 0.4

---

## 🚀 Getting Started

### Prerequisites

- GitLab.com account with a group that has **Orbit enabled**
- GitLab CLI (`glab`) v1.94+
- Python 3.10+ (for scripts)

### Installation

1. **Clone the project**:
   ```bash
   git clone https://gitlab.com/your-namespace/orbit-sense.git
   cd orbit-sense
   ```

2. **Authenticate with GitLab**:
   ```bash
   glab auth login
   ```

3. **Verify Orbit access**:
   ```bash
   glab orbit remote status
   ```

4. **Create the flow** via the AI Catalog in your GitLab group

5. **Enable the trigger**: Assign `@orbitsense-bot` as a reviewer on any MR

### Running the Dashboard Locally

```bash
cd dashboard
python -m http.server 8080
# Open http://localhost:8080
```

### Testing the Query Scripts

```bash
# Check Orbit schema
python scripts/orbit_query.py --mode remote schema

# Find callers of a function
python scripts/orbit_query.py --mode remote callers authenticate --depth 3

# Run blast radius analysis with sample data
python scripts/blast_radius.py
```

---

## 📁 Project Structure

```
orbit-sense/
├── config.yaml                    # Flow definition (GitLab Duo Agent Platform)
├── AGENTS.md                      # Project-level agent instructions
├── .gitlab/
│   └── duo/
│       ├── agent-config.yml       # Agent execution configuration
│       └── skills/
│           ├── parse_mr_diff/     # Skill: Parse MR diffs
│           ├── orbit_blast_radius/# Skill: Query Orbit for blast radius
│           ├── impact_analysis/   # Skill: Risk assessment
│           └── report_generator/  # Skill: Format & post report
├── dashboard/                     # Interactive web visualization
│   ├── index.html                 # Dashboard page
│   ├── index.css                  # Glassmorphism design system
│   └── app.js                     # D3.js force-directed graph
├── scripts/
│   ├── orbit_query.py             # Orbit API query helper
│   └── blast_radius.py            # Blast radius calculation engine
├── examples/
│   ├── sample_report.md           # Example MR comment output
│   └── sample_query.json          # Example Orbit graph query
├── README.md                      # This file
├── LICENSE                        # MIT License
└── CONTRIBUTING.md                # Contribution guide
```

---

## 🔧 How It Uses GitLab Orbit

OrbitSense meaningfully uses GitLab Orbit via its **API** and **skill interface**:

### 1. Graph Schema Discovery
```bash
glab orbit remote schema
# Retrieves available node types (File, Definition, Project, etc.)
# and relationship types (CALLS, IMPORTS, DEPENDS_ON, etc.)
```

### 2. Multi-Hop Caller Traversal
```json
{
  "query_type": "traversal",
  "start_node": { "type": "Definition", "filters": { "name": "authenticate" } },
  "traversal": { "direction": "incoming", "relationship_types": ["CALLS"], "max_depth": 3 },
  "return_fields": ["name", "file_path", "type", "project"]
}
```

### 3. File Dependency Mapping
```json
{
  "query_type": "neighbors",
  "start_node": { "type": "File", "filters": { "path": "src/auth/handler.py" } },
  "relationship_types": ["IMPORTED_BY"],
  "return_fields": ["path", "project"]
}
```

### 4. Test Coverage Discovery
```json
{
  "query_type": "traversal",
  "start_node": { "type": "Definition", "filters": { "name": "authenticate" } },
  "traversal": { "direction": "incoming", "relationship_types": ["TESTS"], "max_depth": 2 },
  "return_fields": ["path", "name"]
}
```

---

## 🎨 Dashboard Preview

The dashboard features:

- **Interactive D3.js Force-Directed Graph** — Drag, zoom, click to explore dependencies
- **Animated Risk Meter** — Real-time risk score visualization with smooth transitions
- **Factor Breakdown Bars** — See which factors contribute most to the risk score
- **Severity-Coded Findings** — High/Medium/Low findings with one-click expansion
- **Prioritized Recommendations** — Actionable next steps sorted by priority
- **Glassmorphism Dark Theme** — Premium visual design with subtle animations

---

## 🛠️ Built With

- **[GitLab Duo Agent Platform](https://docs.gitlab.com/user/duo_agent_platform/)** — Flow orchestration and agent execution
- **[GitLab Orbit](https://gitlab.com/gitlab-org/orbit/knowledge-graph)** — Knowledge graph for codebase context
- **[D3.js v7](https://d3js.org/)** — Interactive graph visualization
- **Python 3.12** — Orbit query utilities and risk scoring engine
- **Vanilla CSS** — Custom glassmorphism design system

---

## 🏆 GitLab Transcend Hackathon 2026

This project was built for the **GitLab Transcend Hackathon** (June 10–24, 2026) — Showcase Track.

**The Story:**

1. **Pain Point**: Developers merge code without understanding its full downstream impact, leading to cascading failures in microservice architectures.

2. **Solution**: OrbitSense uses GitLab Orbit's knowledge graph to automatically map the blast radius of every MR, scoring risk across 5 weighted dimensions and surfacing findings directly in the MR review workflow.

3. **What's Next**: 
   - Integration with GitLab CI/CD pipelines for automated gating
   - Historical trend analysis (risk score over time per repository)
   - Team-level dashboards for engineering managers
   - Custom risk thresholds per project/team

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

<p align="center">
  <strong>🎯 OrbitSense</strong> — Intelligent orchestration, now with context.<br>
  Built with ❤️ for the GitLab Transcend Hackathon 2026
</p>
