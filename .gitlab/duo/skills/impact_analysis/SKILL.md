---
name: Impact Analysis
description: >
  Synthesizes blast radius data into a structured risk assessment with severity
  scoring, categorized findings, and actionable recommendations.
---

# Impact Analysis Skill

## Purpose
Take raw blast radius and dependency graph data from Orbit and transform it into
an actionable risk assessment with clear severity ratings and developer-friendly
recommendations.

## When to Use
Use this skill when you need to:
- Calculate a composite risk score for code changes
- Categorize findings by severity and domain
- Generate actionable recommendations for developers
- Determine if changes require additional review or testing

## Instructions

### Step 1: Calculate Risk Factors

Evaluate each of the five risk dimensions on a 0.0–1.0 scale:

#### Factor 1: Downstream Dependents (Weight: 30%)
```
dependents_count = total unique downstream callers/importers
score = 0.0 if dependents ≤ 2
score = 0.5 if 3 ≤ dependents ≤ 9
score = 1.0 if dependents ≥ 10
```

#### Factor 2: Security Sensitivity (Weight: 25%)
```
score = 1.0 if ANY affected path is in security/payment domain
score = 0.5 if affected path is in data domain
score = 0.0 otherwise
```

#### Factor 3: Test Coverage (Weight: 20%)
```
coverage = test_coverage_map.coverage_ratio
score = 0.0 if coverage ≥ 0.8
score = 0.5 if 0.5 ≤ coverage < 0.8
score = 1.0 if coverage < 0.5
```

#### Factor 4: Cross-Service Impact (Weight: 15%)
```
services_count = unique affected services
score = 0.0 if services ≤ 1
score = 0.5 if 2 ≤ services ≤ 3
score = 1.0 if services ≥ 4
```

#### Factor 5: Change Complexity (Weight: 10%)
```
lines = total lines changed
score = 0.0 if lines < 50
score = 0.5 if 50 ≤ lines < 200
score = 1.0 if lines ≥ 200
```

### Step 2: Compute Weighted Score

```
weighted_score = (
  dependents_score × 0.30 +
  security_score × 0.25 +
  coverage_score × 0.20 +
  cross_service_score × 0.15 +
  complexity_score × 0.10
)
```

### Step 3: Determine Risk Level

- 🔴 **HIGH**: `weighted_score ≥ 0.7` OR any security-critical path is directly affected
- 🟡 **MEDIUM**: `0.4 ≤ weighted_score < 0.7`
- 🟢 **LOW**: `weighted_score < 0.4`

### Step 4: Generate Recommendations

Based on findings, generate specific, actionable recommendations:

| Finding | Recommendation |
|---------|---------------|
| Uncovered entity | "Add unit tests for `{entity}` in `{suggested_test_path}`" |
| Security path affected | "Request security team review for changes to `{path}`" |
| High dependent count | "Consider a phased rollout with feature flags for `{entity}`" |
| Cross-service impact | "Notify owners of `{service}` about potential impact" |
| Missing integration tests | "Add integration tests covering the `{service_a}` → `{service_b}` path" |
| Database changes | "Verify migration safety: ensure backward compatibility" |

### Step 5: Output Format

```json
{
  "risk_level": "HIGH",
  "weighted_score": 0.73,
  "factor_scores": {
    "downstream_dependents": { "score": 0.5, "weight": 0.30, "detail": "7 downstream dependents found" },
    "security_sensitivity": { "score": 1.0, "weight": 0.25, "detail": "Authentication handler modified" },
    "test_coverage": { "score": 0.5, "weight": 0.20, "detail": "65% coverage (2 of 3 entities covered)" },
    "cross_service_impact": { "score": 0.5, "weight": 0.15, "detail": "2 services affected: auth-service, api-gateway" },
    "change_complexity": { "score": 0.0, "weight": 0.10, "detail": "32 lines changed" }
  },
  "findings": [
    {
      "severity": "high",
      "category": "security",
      "title": "Authentication handler modified",
      "description": "Changes to authenticate() affect 7 downstream callers including the API gateway",
      "affected_entities": ["UserService.authenticate", "ApiGateway.verify_token"]
    }
  ],
  "recommendations": [
    {
      "priority": 1,
      "action": "Request security team review for changes to src/auth/handler.py",
      "reason": "Authentication logic modified with 7 downstream dependents"
    },
    {
      "priority": 2,
      "action": "Add unit tests for UserService.refresh_token",
      "reason": "No test coverage found for this modified method"
    }
  ]
}
```

## Calibration Notes
- The scoring algorithm is intentionally conservative — it's better to over-flag than under-flag
- Security sensitivity is a hard override: ANY security path → minimum MEDIUM risk
- Empty Orbit results should NOT lower the score — treat missing data as a yellow flag
