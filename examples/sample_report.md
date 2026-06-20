## 🎯 OrbitSense — Blast Radius Analysis

### ⚠️ Risk Level: 🔴 HIGH RISK

> **Summary**: 🔴 HIGH risk | 7 downstream dependents | 4 services affected | 33% test coverage | 52 lines changed | ⚠️ security-sensitive paths

---

### 📊 Impact Metrics

| Metric | Value | Status |
|--------|-------|--------|
| 📁 Files Changed | 3 | — |
| 🔗 Downstream Dependents | 7 | 🟡 |
| 🏗️ Affected Services | 4 | 🔴 |
| 🧪 Test Coverage | 33% | 🔴 |
| 🔒 Security Paths | Yes | 🔴 |
| 📏 Lines Changed | 52 | 🟢 |

---

### 🗺️ Dependency Map

```mermaid
graph TD
    N0["🔒 UserService.authenticate"]
    N1["🔒 SessionController.create"]
    N2["⚙️ TokenHelper.generate"]
    N3["🌐 ApiGateway.verify"]
    N4["🌐 AdminPanel.login"]
    N5["🌐 MobileAPI.auth"]
    N6["🌐 WebApp.session"]
    N7["⚙️ Worker.validate"]
    N8["⚙️ Webhook.verify"]
    N9["⚙️ CLI.login"]
    N3 --> N0
    N4 --> N0
    N5 --> N0
    N6 --> N1
    N7 --> N2
    N8 --> N0
    N9 --> N1
    style N0 fill:#ff6b6b,color:#fff
    style N1 fill:#ff6b6b,color:#fff
    style N2 fill:#ff6b6b,color:#fff
    style N3 fill:#ffd93d,color:#333
    style N4 fill:#ffd93d,color:#333
    style N5 fill:#ffd93d,color:#333
    style N6 fill:#ffd93d,color:#333
    style N7 fill:#74b9ff,color:#333
    style N8 fill:#74b9ff,color:#333
    style N9 fill:#74b9ff,color:#333
```

---

### 🔍 Detailed Findings

<details>
<summary>🔴 High Severity (2 findings)</summary>

- **Security-sensitive code modified**: 2 security-sensitive entities modified. Changes to authentication, authorization, or cryptographic code require careful review.
  - Affected: `UserService.authenticate`, `SessionController.create`
  - Files: `app/services/user_service.rb`, `app/controllers/session_controller.rb`

- **2 entities lack test coverage**: The following modified entities have no associated test files in the Orbit knowledge graph.
  - Affected: `SessionController.create`, `TokenHelper.generate`

</details>

<details>
<summary>🟡 Medium Severity (2 findings)</summary>

- **Moderate blast radius: 7 downstream dependents**: Multiple downstream consumers will be affected by this change.

- **4 services affected**: Changes impact multiple services: api-gateway, admin-panel, mobile-api, web-app

</details>

---

### 💡 Recommendations

| Priority | Action | Reason |
|----------|--------|--------|
| 🔴 P1 | Request security team review for: `app/services/user_service.rb`, `app/controllers/session_controller.rb` | Security-sensitive code modified |
| 🔴 P2 | Add unit tests for `SessionController.create` | No test coverage found in the Orbit knowledge graph |
| 🟡 P3 | Add unit tests for `TokenHelper.generate` | No test coverage found in the Orbit knowledge graph |
| 🟡 P4 | Notify service owners and add integration tests | 4 services affected |
| 🔴 P5 | Schedule a dedicated review session before merging | Overall risk level is HIGH — this MR needs careful attention |

---

### 📈 Risk Score Breakdown

| Factor | Score | Weight | Weighted | Detail |
|--------|-------|--------|----------|--------|
| Downstream Dependents | 0.5 | 30% | 0.150 | 7 downstream dependents (MEDIUM threshold: 3-9) |
| Security Sensitivity | 1.0 | 25% | 0.250 | Critical domain affected: security |
| Test Coverage | 1.0 | 20% | 0.200 | Low test coverage: 33% |
| Cross-Service Impact | 1.0 | 15% | 0.150 | 4 services affected (HIGH threshold: ≥4) |
| Change Complexity | 0.0 | 10% | 0.000 | 52 lines changed (LOW threshold: <50) |
| **Total** | — | — | **0.750** | **🔴 HIGH RISK** |

---

<sub>🎯 Powered by **OrbitSense** — Intelligent blast radius analysis using [GitLab Orbit](https://gitlab.com/gitlab-org/orbit/knowledge-graph) | Risk Score: 0.750/1.0 | Analysis completed in 4.2s</sub>
