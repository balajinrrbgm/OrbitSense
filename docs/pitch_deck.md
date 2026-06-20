# OrbitSense — Pitch Deck Content

This document contains the slides/script for the GitLab Transcend Hackathon pitch.

---

## Slide 1: Title
**OrbitSense**
*Intelligent Blast Radius & Impact Analysis*
**Subtitle:** Know the full impact of every code change before you merge.

---

## Slide 2: The Problem
**"I merged a change to a shared utility. Now 3 microservices are down in production."**
- Developers make changes without understanding the full downstream blast radius.
- Manually tracing code and checking dependency trees is painful, especially in microservices.
- **Key Questions Unanswered:** Which services depend on this? Are tests missing? Is this a security-sensitive path?

---

## Slide 3: The Solution
**Enter OrbitSense**
An automated blast radius analysis agent leveraging GitLab Orbit.
- **Parse:** Extracts changed entities from MRs.
- **Traverse:** Multi-hop queries through Orbit's knowledge graph.
- **Analyze:** Weighted risk scoring across 5 dimensions.
- **Report:** Visual impact reports directly in the MR.

---

## Slide 4: How It Works (The Engine)
**Powered by GitLab Duo Agent Platform + GitLab Orbit**
- Uses specialized AI agents working together in a flow.
- Graph traversals go 3+ hops deep to find non-obvious dependencies that grep would miss.
- Detects security paths (auth, payments) and calculates test coverage gaps automatically.

---

## Slide 5: The Value Proposition
| Before | After (With OrbitSense) |
|---|---|
| Manual code tracing | Automated graph traversal |
| Production failures | Risk assessment before merge |
| Invisible cross-service impact | All affected services flagged |

**Impact:** Faster code reviews, fewer production incidents, more confident developers.

---

## Slide 6: Demo
*(Show the Dashboard / MR Integration)*
- Highlight the interactive dependency graph.
- Show the Risk Score calculation (High/Medium/Low).
- Demonstrate the automated MR comment with Mermaid graphs.

---

## Slide 7: What's Next?
**The Future of OrbitSense**
- Automated CI/CD gating based on risk score.
- Historical trend analysis per project.
- Team-level dashboards for engineering managers.
- Expansion to custom risk thresholds.

---

## Slide 8: Thank You
**Built for the GitLab Transcend Hackathon 2026**
*Code with confidence.*
