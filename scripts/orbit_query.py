#!/usr/bin/env python3
"""
OrbitSense — Orbit Knowledge Graph Query Helper

Provides a clean interface for constructing and executing queries against
GitLab Orbit's knowledge graph, supporting both remote (API) and local (DuckDB) modes.

Usage:
    from orbit_query import OrbitClient

    client = OrbitClient(mode="remote", token="glpat-xxx")
    result = client.find_callers("authenticate", "src/auth/handler.py", max_depth=3)
"""

import json
import os
import subprocess
import sys
from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Optional
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError


class OrbitMode(Enum):
    REMOTE = "remote"
    LOCAL = "local"


class QueryType(Enum):
    TRAVERSAL = "traversal"
    NEIGHBORS = "neighbors"
    AGGREGATION = "aggregation"
    PATH_FINDING = "path_finding"


class TraversalDirection(Enum):
    INCOMING = "incoming"
    OUTGOING = "outgoing"
    BOTH = "both"


@dataclass
class GraphNode:
    """Represents a node in the Orbit knowledge graph."""
    id: str
    name: str
    type: str
    file_path: str = ""
    project: str = ""
    depth: int = 0
    domain: str = "core"
    is_changed: bool = False
    metadata: dict = field(default_factory=dict)


@dataclass
class GraphEdge:
    """Represents an edge/relationship in the Orbit knowledge graph."""
    source: str
    target: str
    relationship: str
    depth: int = 0
    metadata: dict = field(default_factory=dict)


@dataclass
class DependencyGraph:
    """Complete dependency graph result from Orbit traversals."""
    nodes: list = field(default_factory=list)
    edges: list = field(default_factory=list)

    def add_node(self, node: GraphNode):
        if not any(n.id == node.id for n in self.nodes):
            self.nodes.append(node)

    def add_edge(self, edge: GraphEdge):
        if not any(e.source == edge.source and e.target == edge.target for e in self.edges):
            self.edges.append(edge)

    def to_dict(self):
        return {
            "nodes": [asdict(n) for n in self.nodes],
            "edges": [asdict(e) for e in self.edges],
        }

    def get_dependents_count(self) -> int:
        return len([n for n in self.nodes if not n.is_changed])

    def get_affected_services(self) -> list:
        services = set()
        for node in self.nodes:
            if node.project:
                services.add(node.project)
        return list(services)

    def get_security_nodes(self) -> list:
        return [n for n in self.nodes if n.domain in ("security", "payment")]

    def to_mermaid(self, max_nodes: int = 20) -> str:
        """Generate a Mermaid graph diagram from the dependency graph."""
        lines = ["graph TD"]
        node_ids = {}
        displayed = self.nodes[:max_nodes]

        for i, node in enumerate(displayed):
            nid = f"N{i}"
            node_ids[node.id] = nid
            label = node.name if len(node.name) < 30 else node.name[:27] + "..."
            icon = self._get_domain_icon(node.domain)
            lines.append(f'    {nid}["{icon} {label}"]')

        for edge in self.edges:
            src = node_ids.get(edge.source)
            tgt = node_ids.get(edge.target)
            if src and tgt:
                lines.append(f"    {src} --> {tgt}")

        # Add styles
        for node in displayed:
            nid = node_ids.get(node.id)
            if not nid:
                continue
            if node.is_changed:
                lines.append(f"    style {nid} fill:#ff6b6b,color:#fff")
            elif node.domain == "security":
                lines.append(f"    style {nid} fill:#e74c3c,color:#fff")
            elif node.domain == "test":
                lines.append(f"    style {nid} fill:#00b894,color:#fff")
            elif node.depth == 1:
                lines.append(f"    style {nid} fill:#ffd93d,color:#333")
            else:
                lines.append(f"    style {nid} fill:#74b9ff,color:#333")

        return "\n".join(lines)

    @staticmethod
    def _get_domain_icon(domain: str) -> str:
        icons = {
            "security": "🔒",
            "payment": "💳",
            "data": "🗄️",
            "api": "🌐",
            "test": "🧪",
            "core": "⚙️",
        }
        return icons.get(domain, "⚙️")


# ─────────────────────────────────────────────────
# Domain Classification
# ─────────────────────────────────────────────────

DOMAIN_PATTERNS = {
    "security": [
        "auth", "login", "session", "token", "jwt", "oauth",
        "encrypt", "decrypt", "hash", "sign", "verify", "crypto",
        "permission", "role", "access", "policy", "guard",
        "password", "secret", "credential", "certificate",
    ],
    "payment": [
        "payment", "billing", "charge", "subscription",
        "invoice", "stripe", "paypal", "checkout",
    ],
    "data": [
        "database", "migration", "model", "schema",
        "repository", "query", "orm", "activerecord",
    ],
    "api": [
        "controller", "handler", "endpoint", "route",
        "middleware", "resolver", "graphql", "rest",
    ],
    "test": [
        "test", "spec", "fixture", "mock", "stub",
        "factory", "faker", "cypress", "jest", "rspec",
    ],
}


def classify_domain(name: str, file_path: str = "") -> str:
    """Classify a code entity into a domain based on its name and path."""
    combined = f"{name} {file_path}".lower()
    for domain, patterns in DOMAIN_PATTERNS.items():
        if any(pattern in combined for pattern in patterns):
            return domain
    return "core"


# ─────────────────────────────────────────────────
# Orbit Client
# ─────────────────────────────────────────────────

class OrbitClient:
    """Client for querying GitLab Orbit's knowledge graph."""

    def __init__(
        self,
        mode: str = "remote",
        gitlab_url: str = "https://gitlab.com",
        token: Optional[str] = None,
        project_id: Optional[str] = None,
    ):
        self.mode = OrbitMode(mode)
        self.gitlab_url = gitlab_url.rstrip("/")
        self.token = token or os.environ.get("GITLAB_TOKEN", "")
        self.project_id = project_id
        self.api_base = f"{self.gitlab_url}/api/v4"

    def _make_request(self, endpoint: str, data: Optional[dict] = None) -> dict:
        """Make an authenticated request to the GitLab/Orbit API."""
        url = f"{self.api_base}/{endpoint}"
        headers = {
            "Content-Type": "application/json",
            "PRIVATE-TOKEN": self.token,
        }

        if data:
            req = Request(url, data=json.dumps(data).encode(), headers=headers, method="POST")
        else:
            req = Request(url, headers=headers)

        try:
            with urlopen(req, timeout=30) as response:
                return json.loads(response.read().decode())
        except HTTPError as e:
            error_body = e.read().decode() if e.fp else ""
            print(f"Orbit API error ({e.code}): {error_body}", file=sys.stderr)
            return {"error": str(e), "status": e.code, "body": error_body}
        except URLError as e:
            print(f"Orbit connection error: {e}", file=sys.stderr)
            return {"error": str(e)}

    def get_schema(self) -> dict:
        """Retrieve the Orbit knowledge graph schema."""
        if self.mode == OrbitMode.LOCAL:
            result = subprocess.run(
                ["glab", "orbit", "local", "schema"],
                capture_output=True, text=True, timeout=30,
            )
            return json.loads(result.stdout) if result.returncode == 0 else {"error": result.stderr}

        return self._make_request("orbit/schema")

    def query(self, query_data: dict) -> dict:
        """Execute a raw query against the Orbit knowledge graph."""
        if self.mode == OrbitMode.LOCAL:
            query_json = json.dumps(query_data)
            result = subprocess.run(
                ["glab", "orbit", "local", "query", "-"],
                input=query_json, capture_output=True, text=True, timeout=60,
            )
            return json.loads(result.stdout) if result.returncode == 0 else {"error": result.stderr}

        return self._make_request("orbit/query", query_data)

    def find_callers(
        self,
        entity_name: str,
        file_path: str = "",
        max_depth: int = 3,
    ) -> dict:
        """Find all callers of a given entity up to max_depth hops."""
        query = {
            "query_type": "traversal",
            "start_node": {
                "type": "Definition",
                "filters": {"name": entity_name},
            },
            "traversal": {
                "direction": "incoming",
                "relationship_types": ["CALLS", "IMPORTS"],
                "max_depth": max_depth,
            },
            "return_fields": ["name", "file_path", "type", "project"],
        }
        if file_path:
            query["start_node"]["filters"]["file_path"] = file_path

        return self.query(query)

    def find_file_dependents(self, file_path: str) -> dict:
        """Find all files that depend on / import the given file."""
        return self.query({
            "query_type": "neighbors",
            "start_node": {
                "type": "File",
                "filters": {"path": file_path},
            },
            "relationship_types": ["IMPORTED_BY"],
            "return_fields": ["path", "project", "type"],
        })

    def find_test_coverage(self, entity_name: str, max_depth: int = 2) -> dict:
        """Find test files that cover the given entity."""
        return self.query({
            "query_type": "traversal",
            "start_node": {
                "type": "Definition",
                "filters": {"name": entity_name},
            },
            "traversal": {
                "direction": "incoming",
                "relationship_types": ["TESTS", "CALLS"],
                "max_depth": max_depth,
            },
            "filters": {
                "file_path_pattern": ".*(?:test|spec|_test|_spec).*",
            },
            "return_fields": ["path", "name", "type"],
        })

    def find_cross_project_deps(self, file_path: str) -> dict:
        """Find other projects that depend on the given file."""
        return self.query({
            "query_type": "traversal",
            "start_node": {
                "type": "File",
                "filters": {"path": file_path},
            },
            "traversal": {
                "direction": "incoming",
                "relationship_types": ["DEPENDS_ON", "IMPORTS"],
                "max_depth": 2,
            },
            "filters": {"node_type": "Project"},
            "return_fields": ["name", "path", "web_url"],
        })

    def get_graph_status(self, namespace: str = "") -> dict:
        """Check the indexing status of the knowledge graph."""
        if self.mode == OrbitMode.LOCAL:
            result = subprocess.run(
                ["glab", "orbit", "local", "status"],
                capture_output=True, text=True, timeout=15,
            )
            return json.loads(result.stdout) if result.returncode == 0 else {"error": result.stderr}

        endpoint = "orbit/graph-status"
        if namespace:
            endpoint += f"?namespace={namespace}"
        return self._make_request(endpoint)


# ─────────────────────────────────────────────────
# CLI Entry Point
# ─────────────────────────────────────────────────

def main():
    """CLI entry point for testing Orbit queries."""
    import argparse

    parser = argparse.ArgumentParser(description="OrbitSense — Orbit Query Helper")
    parser.add_argument("--mode", choices=["remote", "local"], default="remote")
    parser.add_argument("--token", default=os.environ.get("GITLAB_TOKEN", ""))
    parser.add_argument("--url", default="https://gitlab.com")

    subparsers = parser.add_subparsers(dest="command")

    # Schema command
    subparsers.add_parser("schema", help="Get Orbit graph schema")

    # Status command
    subparsers.add_parser("status", help="Check graph indexing status")

    # Callers command
    callers_parser = subparsers.add_parser("callers", help="Find callers of an entity")
    callers_parser.add_argument("entity", help="Entity name to search for")
    callers_parser.add_argument("--file", default="", help="File path filter")
    callers_parser.add_argument("--depth", type=int, default=3, help="Max traversal depth")

    # Dependents command
    deps_parser = subparsers.add_parser("dependents", help="Find file dependents")
    deps_parser.add_argument("file_path", help="File path to search for")

    # Tests command
    tests_parser = subparsers.add_parser("tests", help="Find test coverage")
    tests_parser.add_argument("entity", help="Entity name to search for")

    args = parser.parse_args()

    client = OrbitClient(mode=args.mode, token=args.token, gitlab_url=args.url)

    if args.command == "schema":
        result = client.get_schema()
    elif args.command == "status":
        result = client.get_graph_status()
    elif args.command == "callers":
        result = client.find_callers(args.entity, args.file, args.depth)
    elif args.command == "dependents":
        result = client.find_file_dependents(args.file_path)
    elif args.command == "tests":
        result = client.find_test_coverage(args.entity)
    else:
        parser.print_help()
        return

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
