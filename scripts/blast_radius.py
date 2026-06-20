#!/usr/bin/env python3
"""
OrbitSense — Blast Radius Calculation Engine

Implements the risk scoring algorithm that transforms raw Orbit knowledge graph
traversal results into a structured impact assessment.

Usage:
    from blast_radius import BlastRadiusAnalyzer

    analyzer = BlastRadiusAnalyzer()
    result = analyzer.analyze(changed_entities, dependency_graph, test_coverage)
"""

import json
from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Optional


class RiskLevel(Enum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"

    @property
    def emoji(self) -> str:
        return {"HIGH": "🔴", "MEDIUM": "🟡", "LOW": "🟢"}[self.value]

    @property
    def label(self) -> str:
        return f"{self.emoji} {self.value}"


@dataclass
class RiskFactor:
    """Individual risk factor score."""
    name: str
    score: float  # 0.0 to 1.0
    weight: float
    detail: str
    raw_value: float = 0.0

    @property
    def weighted_score(self) -> float:
        return self.score * self.weight


@dataclass
class Finding:
    """A specific finding from the blast radius analysis."""
    severity: str  # high, medium, low
    category: str  # security, coverage, dependency, complexity
    title: str
    description: str
    affected_entities: list = field(default_factory=list)
    file_paths: list = field(default_factory=list)


@dataclass
class Recommendation:
    """An actionable recommendation for the developer."""
    priority: int  # 1 = highest
    action: str
    reason: str
    category: str = ""


@dataclass
class ImpactReport:
    """Complete impact analysis report."""
    risk_level: RiskLevel
    weighted_score: float
    factors: list = field(default_factory=list)
    findings: list = field(default_factory=list)
    recommendations: list = field(default_factory=list)
    summary: str = ""

    def to_dict(self) -> dict:
        return {
            "risk_level": self.risk_level.value,
            "risk_label": self.risk_level.label,
            "weighted_score": round(self.weighted_score, 3),
            "factor_scores": {
                f.name: {
                    "score": f.score,
                    "weight": f.weight,
                    "weighted": round(f.weighted_score, 3),
                    "detail": f.detail,
                }
                for f in self.factors
            },
            "findings": [asdict(f) for f in self.findings],
            "recommendations": [asdict(r) for r in self.recommendations],
            "summary": self.summary,
        }


# ─────────────────────────────────────────────────
# Scoring Functions
# ─────────────────────────────────────────────────

def score_downstream_dependents(count: int) -> tuple:
    """Score based on number of downstream dependents."""
    if count >= 10:
        return 1.0, f"{count} downstream dependents (HIGH threshold: ≥10)"
    elif count >= 3:
        return 0.5, f"{count} downstream dependents (MEDIUM threshold: 3-9)"
    else:
        return 0.0, f"{count} downstream dependents (LOW threshold: ≤2)"


def score_security_sensitivity(has_security: bool, has_payment: bool, has_data: bool) -> tuple:
    """Score based on security sensitivity of affected paths."""
    if has_security or has_payment:
        domains = []
        if has_security:
            domains.append("security")
        if has_payment:
            domains.append("payment")
        return 1.0, f"Critical domain affected: {', '.join(domains)}"
    elif has_data:
        return 0.5, "Data-layer changes detected"
    else:
        return 0.0, "No security-sensitive paths affected"


def score_test_coverage(coverage_ratio: float) -> tuple:
    """Score based on test coverage ratio."""
    pct = round(coverage_ratio * 100, 1)
    if coverage_ratio >= 0.8:
        return 0.0, f"Good test coverage: {pct}%"
    elif coverage_ratio >= 0.5:
        return 0.5, f"Moderate test coverage: {pct}%"
    else:
        return 1.0, f"Low test coverage: {pct}%"


def score_cross_service(service_count: int) -> tuple:
    """Score based on number of affected services."""
    if service_count >= 4:
        return 1.0, f"{service_count} services affected (HIGH threshold: ≥4)"
    elif service_count >= 2:
        return 0.5, f"{service_count} services affected (MEDIUM threshold: 2-3)"
    else:
        return 0.0, f"{service_count} service affected (LOW threshold: ≤1)"


def score_change_complexity(lines_changed: int) -> tuple:
    """Score based on total lines changed."""
    if lines_changed >= 200:
        return 1.0, f"{lines_changed} lines changed (HIGH threshold: ≥200)"
    elif lines_changed >= 50:
        return 0.5, f"{lines_changed} lines changed (MEDIUM threshold: 50-199)"
    else:
        return 0.0, f"{lines_changed} lines changed (LOW threshold: <50)"


# ─────────────────────────────────────────────────
# Blast Radius Analyzer
# ─────────────────────────────────────────────────

class BlastRadiusAnalyzer:
    """
    Analyzes blast radius data and produces a structured impact report.

    The analyzer uses a weighted scoring algorithm across 5 dimensions:
    - Downstream dependents (30%)
    - Security sensitivity (25%)
    - Test coverage (20%)
    - Cross-service impact (15%)
    - Change complexity (10%)
    """

    # Scoring weights
    WEIGHTS = {
        "downstream_dependents": 0.30,
        "security_sensitivity": 0.25,
        "test_coverage": 0.20,
        "cross_service_impact": 0.15,
        "change_complexity": 0.10,
    }

    # Risk thresholds
    HIGH_THRESHOLD = 0.7
    MEDIUM_THRESHOLD = 0.4

    def analyze(
        self,
        changed_entities: list,
        dependency_graph: dict,
        test_coverage: dict,
        affected_services: Optional[list] = None,
    ) -> ImpactReport:
        """
        Run the complete blast radius analysis.

        Args:
            changed_entities: List of changed code entities from diff parsing
            dependency_graph: Dependency graph from Orbit traversals
            test_coverage: Test coverage mapping
            affected_services: List of affected downstream services

        Returns:
            ImpactReport with risk level, scores, findings, and recommendations
        """
        # Extract metrics
        dependents_count = len(dependency_graph.get("nodes", []))
        services = affected_services or []
        service_count = len(services)
        coverage_ratio = test_coverage.get("coverage_ratio", 0.0)
        lines_changed = sum(
            e.get("lines", {}).get("end", 0) - e.get("lines", {}).get("start", 0)
            for e in changed_entities
        )

        # Determine domain sensitivity
        has_security = any(
            e.get("security_sensitive", False) or
            any(tag in ["authentication", "authorization", "cryptography"]
                for tag in e.get("security_tags", []))
            for e in changed_entities
        )
        has_payment = any(
            "payment" in (e.get("domain", "") or "").lower()
            for e in changed_entities
        )
        has_data = any(
            "data" in (e.get("domain", "") or "").lower() or
            "migration" in (e.get("file_path", "") or "").lower()
            for e in changed_entities
        )

        # Calculate factor scores
        factors = []

        score, detail = score_downstream_dependents(dependents_count)
        factors.append(RiskFactor(
            "downstream_dependents", score, self.WEIGHTS["downstream_dependents"],
            detail, dependents_count,
        ))

        score, detail = score_security_sensitivity(has_security, has_payment, has_data)
        factors.append(RiskFactor(
            "security_sensitivity", score, self.WEIGHTS["security_sensitivity"],
            detail, float(has_security),
        ))

        score, detail = score_test_coverage(coverage_ratio)
        factors.append(RiskFactor(
            "test_coverage", score, self.WEIGHTS["test_coverage"],
            detail, coverage_ratio,
        ))

        score, detail = score_cross_service(service_count)
        factors.append(RiskFactor(
            "cross_service_impact", score, self.WEIGHTS["cross_service_impact"],
            detail, service_count,
        ))

        score, detail = score_change_complexity(lines_changed)
        factors.append(RiskFactor(
            "change_complexity", score, self.WEIGHTS["change_complexity"],
            detail, lines_changed,
        ))

        # Compute weighted total
        weighted_score = sum(f.weighted_score for f in factors)

        # Determine risk level (security is a hard override)
        if weighted_score >= self.HIGH_THRESHOLD or (has_security and dependents_count >= 3):
            risk_level = RiskLevel.HIGH
        elif weighted_score >= self.MEDIUM_THRESHOLD:
            risk_level = RiskLevel.MEDIUM
        else:
            risk_level = RiskLevel.LOW

        # Generate findings
        findings = self._generate_findings(
            changed_entities, dependency_graph, test_coverage,
            services, has_security, has_payment,
        )

        # Generate recommendations
        recommendations = self._generate_recommendations(
            findings, changed_entities, test_coverage,
            services, risk_level,
        )

        # Build summary
        summary = self._build_summary(
            risk_level, dependents_count, service_count,
            coverage_ratio, lines_changed, has_security,
        )

        return ImpactReport(
            risk_level=risk_level,
            weighted_score=weighted_score,
            factors=factors,
            findings=findings,
            recommendations=recommendations,
            summary=summary,
        )

    def _generate_findings(
        self, entities, graph, coverage, services, has_security, has_payment,
    ) -> list:
        """Generate categorized findings from the analysis data."""
        findings = []

        # Security findings
        if has_security:
            sec_entities = [e for e in entities if e.get("security_sensitive")]
            findings.append(Finding(
                severity="high",
                category="security",
                title="Security-sensitive code modified",
                description=(
                    f"{len(sec_entities)} security-sensitive entities modified. "
                    "Changes to authentication, authorization, or cryptographic code "
                    "require careful review."
                ),
                affected_entities=[e["name"] for e in sec_entities],
                file_paths=[e["file_path"] for e in sec_entities],
            ))

        if has_payment:
            findings.append(Finding(
                severity="high",
                category="security",
                title="Payment-related code modified",
                description="Changes affect payment processing paths. Verify PCI compliance.",
                affected_entities=[e["name"] for e in entities if "payment" in e.get("domain", "")],
            ))

        # Coverage findings
        uncovered = coverage.get("uncovered", [])
        if uncovered:
            findings.append(Finding(
                severity="medium" if len(uncovered) <= 2 else "high",
                category="coverage",
                title=f"{len(uncovered)} entities lack test coverage",
                description=(
                    "The following modified entities have no associated test files "
                    "in the Orbit knowledge graph."
                ),
                affected_entities=[u.get("entity", "") for u in uncovered],
            ))

        # Dependency findings
        nodes = graph.get("nodes", [])
        if len(nodes) >= 10:
            findings.append(Finding(
                severity="high",
                category="dependency",
                title=f"High blast radius: {len(nodes)} downstream dependents",
                description=(
                    "This change affects a large number of downstream consumers. "
                    "Consider a phased rollout strategy."
                ),
            ))
        elif len(nodes) >= 3:
            findings.append(Finding(
                severity="medium",
                category="dependency",
                title=f"Moderate blast radius: {len(nodes)} downstream dependents",
                description="Multiple downstream consumers will be affected by this change.",
            ))

        # Cross-service findings
        if len(services) >= 2:
            findings.append(Finding(
                severity="medium" if len(services) <= 3 else "high",
                category="cross_service",
                title=f"{len(services)} services affected",
                description=f"Changes impact multiple services: {', '.join(s.get('name', '') for s in services[:5])}",
            ))

        return findings

    def _generate_recommendations(
        self, findings, entities, coverage, services, risk_level,
    ) -> list:
        """Generate actionable recommendations based on findings."""
        recommendations = []
        priority = 1

        for finding in findings:
            if finding.category == "security":
                recommendations.append(Recommendation(
                    priority=priority,
                    action=f"Request security team review for: {', '.join(finding.file_paths[:3])}",
                    reason=finding.title,
                    category="security",
                ))
                priority += 1

            elif finding.category == "coverage":
                for entity in finding.affected_entities[:3]:
                    recommendations.append(Recommendation(
                        priority=priority,
                        action=f"Add unit tests for `{entity}`",
                        reason="No test coverage found in the Orbit knowledge graph",
                        category="testing",
                    ))
                    priority += 1

            elif finding.category == "dependency" and finding.severity == "high":
                recommendations.append(Recommendation(
                    priority=priority,
                    action="Consider a phased rollout using feature flags",
                    reason=finding.title,
                    category="deployment",
                ))
                priority += 1

            elif finding.category == "cross_service":
                recommendations.append(Recommendation(
                    priority=priority,
                    action=f"Notify service owners and add integration tests",
                    reason=finding.title,
                    category="coordination",
                ))
                priority += 1

        if risk_level == RiskLevel.HIGH:
            recommendations.append(Recommendation(
                priority=priority,
                action="Schedule a dedicated review session before merging",
                reason="Overall risk level is HIGH — this MR needs careful attention",
                category="process",
            ))

        return recommendations

    def _build_summary(
        self, risk_level, dependents, services, coverage, lines, has_security,
    ) -> str:
        """Build a one-line summary of the analysis."""
        parts = []
        parts.append(f"{risk_level.label} risk")
        parts.append(f"{dependents} downstream dependents")
        parts.append(f"{services} services affected")
        parts.append(f"{round(coverage * 100)}% test coverage")
        parts.append(f"{lines} lines changed")
        if has_security:
            parts.append("⚠️ security-sensitive paths")
        return " | ".join(parts)


# ─────────────────────────────────────────────────
# CLI Entry Point
# ─────────────────────────────────────────────────

def main():
    """CLI entry point for testing the blast radius analyzer."""
    # Example usage with sample data
    sample_entities = [
        {
            "name": "UserService.authenticate",
            "type": "method",
            "file_path": "app/services/user_service.rb",
            "change_type": "modified",
            "lines": {"start": 45, "end": 72},
            "language": "ruby",
            "security_sensitive": True,
            "security_tags": ["authentication"],
        },
        {
            "name": "SessionController.create",
            "type": "method",
            "file_path": "app/controllers/session_controller.rb",
            "change_type": "modified",
            "lines": {"start": 10, "end": 35},
            "language": "ruby",
            "security_sensitive": True,
            "security_tags": ["authentication"],
        },
        {
            "name": "TokenHelper.generate",
            "type": "function",
            "file_path": "lib/helpers/token_helper.rb",
            "change_type": "modified",
            "lines": {"start": 5, "end": 20},
            "language": "ruby",
            "security_sensitive": False,
            "security_tags": [],
        },
    ]

    sample_graph = {
        "nodes": [
            {"id": "1", "name": "ApiGateway.verify", "type": "method", "project": "api-gateway"},
            {"id": "2", "name": "AdminPanel.login", "type": "method", "project": "admin-panel"},
            {"id": "3", "name": "MobileAPI.auth", "type": "method", "project": "mobile-api"},
            {"id": "4", "name": "WebApp.session", "type": "method", "project": "web-app"},
            {"id": "5", "name": "Worker.validate", "type": "method", "project": "background-worker"},
            {"id": "6", "name": "Webhook.verify", "type": "method", "project": "webhook-service"},
            {"id": "7", "name": "CLI.login", "type": "method", "project": "cli-tool"},
        ],
    }

    sample_coverage = {
        "covered": [
            {"entity": "UserService.authenticate", "test_file": "spec/services/user_service_spec.rb"},
        ],
        "uncovered": [
            {"entity": "SessionController.create", "reason": "No test files found"},
            {"entity": "TokenHelper.generate", "reason": "No test files found"},
        ],
        "coverage_ratio": 0.33,
    }

    sample_services = [
        {"name": "api-gateway", "project": "group/api-gateway"},
        {"name": "admin-panel", "project": "group/admin-panel"},
        {"name": "mobile-api", "project": "group/mobile-api"},
        {"name": "web-app", "project": "group/web-app"},
    ]

    analyzer = BlastRadiusAnalyzer()
    report = analyzer.analyze(
        sample_entities, sample_graph, sample_coverage, sample_services,
    )

    print(json.dumps(report.to_dict(), indent=2))


if __name__ == "__main__":
    main()
