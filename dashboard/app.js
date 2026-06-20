/**
 * OrbitSense Dashboard — Interactive Dependency Graph & Risk Visualization
 * 
 * Built with D3.js v7 for force-directed graph layout.
 * Displays blast radius analysis results with interactive exploration.
 */

// ═══════════════════════════════════════════════════════════════
// Sample Data — Simulates Orbit Knowledge Graph Results
// ═══════════════════════════════════════════════════════════════

const SAMPLE_DATA = {
  analysis: {
    risk_level: "HIGH",
    weighted_score: 0.750,
    mr_title: "Refactor authentication flow",
    mr_iid: 4217,
    project: "acme-corp/auth-service",
    analyzed_at: new Date().toISOString(),
    duration_ms: 4200,
  },

  changed_entities: [
    { id: "ce1", name: "authenticate()", type: "function", file_path: "src/auth/handler.py", domain: "security", is_changed: true },
    { id: "ce2", name: "refresh_token()", type: "function", file_path: "src/auth/tokens.py", domain: "security", is_changed: true },
    { id: "ce3", name: "SessionManager", type: "class", file_path: "src/session/manager.py", domain: "security", is_changed: true },
  ],

  dependency_graph: {
    nodes: [
      // Changed nodes (depth 0)
      { id: "ce1", name: "authenticate()", type: "function", file_path: "src/auth/handler.py", project: "auth-service", depth: 0, domain: "security", is_changed: true },
      { id: "ce2", name: "refresh_token()", type: "function", file_path: "src/auth/tokens.py", project: "auth-service", depth: 0, domain: "security", is_changed: true },
      { id: "ce3", name: "SessionManager", type: "class", file_path: "src/session/manager.py", project: "auth-service", depth: 0, domain: "security", is_changed: true },
      
      // Direct dependents (depth 1)
      { id: "d1", name: "login_handler()", type: "function", file_path: "src/api/login.py", project: "auth-service", depth: 1, domain: "api", is_changed: false },
      { id: "d2", name: "verify_request()", type: "function", file_path: "src/middleware/auth.py", project: "api-gateway", depth: 1, domain: "security", is_changed: false },
      { id: "d3", name: "oauth_callback()", type: "function", file_path: "src/oauth/callback.py", project: "auth-service", depth: 1, domain: "security", is_changed: false },
      { id: "d4", name: "create_session()", type: "function", file_path: "src/session/factory.py", project: "auth-service", depth: 1, domain: "security", is_changed: false },
      
      // Transitive dependents (depth 2)
      { id: "t1", name: "UserController", type: "class", file_path: "src/controllers/user.py", project: "web-app", depth: 2, domain: "api", is_changed: false },
      { id: "t2", name: "AdminPanel", type: "class", file_path: "src/admin/panel.py", project: "admin-service", depth: 2, domain: "api", is_changed: false },
      { id: "t3", name: "MobileAuth", type: "class", file_path: "src/mobile/auth.py", project: "mobile-api", depth: 2, domain: "api", is_changed: false },
      { id: "t4", name: "WebhookVerifier", type: "class", file_path: "src/webhooks/verify.py", project: "webhook-service", depth: 2, domain: "api", is_changed: false },
      { id: "t5", name: "GraphQLAuth", type: "class", file_path: "src/graphql/auth.py", project: "graphql-api", depth: 2, domain: "api", is_changed: false },
      
      // Test nodes
      { id: "ts1", name: "test_authenticate", type: "test", file_path: "tests/auth/test_handler.py", project: "auth-service", depth: 1, domain: "test", is_changed: false },
      { id: "ts2", name: "test_session", type: "test", file_path: "tests/session/test_manager.py", project: "auth-service", depth: 1, domain: "test", is_changed: false },
    ],

    edges: [
      // Direct calls
      { source: "d1", target: "ce1", relationship: "CALLS" },
      { source: "d2", target: "ce1", relationship: "CALLS" },
      { source: "d3", target: "ce1", relationship: "CALLS" },
      { source: "d3", target: "ce2", relationship: "CALLS" },
      { source: "d4", target: "ce3", relationship: "CALLS" },
      { source: "d1", target: "ce3", relationship: "CALLS" },
      
      // Transitive calls
      { source: "t1", target: "d2", relationship: "CALLS" },
      { source: "t2", target: "d2", relationship: "CALLS" },
      { source: "t3", target: "d2", relationship: "CALLS" },
      { source: "t4", target: "d2", relationship: "CALLS" },
      { source: "t5", target: "d2", relationship: "CALLS" },
      { source: "t1", target: "d1", relationship: "CALLS" },
      
      // Test relationships
      { source: "ts1", target: "ce1", relationship: "TESTS" },
      { source: "ts2", target: "ce3", relationship: "TESTS" },
    ],
  },

  impact: {
    risk_level: "HIGH",
    weighted_score: 0.750,
    factors: [
      { name: "Downstream Dependents", score: 0.5, weight: 0.30, detail: "7 downstream dependents", icon: "🔗" },
      { name: "Security Sensitivity", score: 1.0, weight: 0.25, detail: "Auth handler modified", icon: "🔒" },
      { name: "Test Coverage", score: 1.0, weight: 0.20, detail: "33% coverage", icon: "🧪" },
      { name: "Cross-Service Impact", score: 1.0, weight: 0.15, detail: "5 services affected", icon: "🏗️" },
      { name: "Change Complexity", score: 0.0, weight: 0.10, detail: "42 lines changed", icon: "📏" },
    ],
    findings: [
      { severity: "high", title: "Security-sensitive code modified", description: "Authentication handler and token refresh logic modified — 7 downstream consumers affected", icon: "🔒" },
      { severity: "high", title: "Low test coverage (33%)", description: "refresh_token() has no test coverage in the Orbit knowledge graph", icon: "🧪" },
      { severity: "medium", title: "5 services affected", description: "api-gateway, web-app, admin-service, mobile-api, webhook-service", icon: "🏗️" },
      { severity: "medium", title: "Cross-project dependency", description: "api-gateway middleware directly calls authenticate()", icon: "🔗" },
    ],
    recommendations: [
      { priority: 1, action: "Request security team review for src/auth/handler.py", reason: "Authentication logic modified with 7 downstream dependents" },
      { priority: 1, action: "Add unit tests for refresh_token()", reason: "No test coverage found in Orbit knowledge graph" },
      { priority: 2, action: "Notify api-gateway team about middleware impact", reason: "verify_request() directly calls authenticate()" },
      { priority: 2, action: "Consider phased rollout with feature flags", reason: "5 services depend on the changed authentication flow" },
      { priority: 3, action: "Add integration tests for auth → api-gateway path", reason: "Cross-service dependency lacks integration coverage" },
    ],
  },

  services: [
    { name: "auth-service", entities: 6, domain: "security" },
    { name: "api-gateway", entities: 2, domain: "api" },
    { name: "web-app", entities: 1, domain: "api" },
    { name: "admin-service", entities: 1, domain: "api" },
    { name: "mobile-api", entities: 1, domain: "api" },
  ],

  test_coverage: {
    covered: ["authenticate()", "SessionManager"],
    uncovered: ["refresh_token()"],
    ratio: 0.33,
  },
};


// ═══════════════════════════════════════════════════════════════
// Color & Style Constants
// ═══════════════════════════════════════════════════════════════

const NODE_COLORS = {
  changed:    "#ff6b6b",
  security:   "#e74c3c",
  direct:     "#ffd93d",
  transitive: "#74b9ff",
  test:       "#00b894",
  core:       "#636e72",
};

const DOMAIN_ICONS = {
  security: "🔒",
  payment:  "💳",
  data:     "🗄️",
  api:      "🌐",
  test:     "🧪",
  core:     "⚙️",
};

function getNodeColor(node) {
  if (node.is_changed) return NODE_COLORS.changed;
  if (node.domain === "test") return NODE_COLORS.test;
  if (node.domain === "security") return NODE_COLORS.security;
  if (node.depth === 1) return NODE_COLORS.direct;
  if (node.depth >= 2) return NODE_COLORS.transitive;
  return NODE_COLORS.core;
}

function getNodeRadius(node) {
  if (node.is_changed) return 18;
  if (node.depth === 1) return 14;
  if (node.domain === "test") return 10;
  return 12;
}


// ═══════════════════════════════════════════════════════════════
// D3.js Force-Directed Graph
// ═══════════════════════════════════════════════════════════════

class DependencyGraph {
  constructor(containerId) {
    this.containerId = containerId;
    this.container = document.getElementById(containerId);
    this.width = this.container.clientWidth;
    this.height = 480;
    this.simulation = null;
    this.svg = null;
    this.g = null;
    this.zoom = null;
    this.tooltip = document.getElementById("graph-tooltip");
    this.tooltipTitle = document.getElementById("tooltip-title");
    this.tooltipMeta = document.getElementById("tooltip-meta");

    this._initSVG();
    this._initZoom();
    this._bindControls();
  }

  _initSVG() {
    this.svg = d3.select(`#${this.containerId}`)
      .append("svg")
      .attr("width", this.width)
      .attr("height", this.height)
      .attr("viewBox", `0 0 ${this.width} ${this.height}`);

    // Defs for glow effect
    const defs = this.svg.append("defs");

    const glow = defs.append("filter")
      .attr("id", "glow")
      .attr("x", "-50%").attr("y", "-50%")
      .attr("width", "200%").attr("height", "200%");
    glow.append("feGaussianBlur").attr("stdDeviation", "3").attr("result", "blur");
    glow.append("feMerge")
      .selectAll("feMergeNode")
      .data(["blur", "SourceGraphic"])
      .join("feMergeNode")
      .attr("in", d => d);

    // Arrow markers
    defs.append("marker")
      .attr("id", "arrowhead")
      .attr("viewBox", "-0 -5 10 10")
      .attr("refX", 20)
      .attr("refY", 0)
      .attr("orient", "auto")
      .attr("markerWidth", 6)
      .attr("markerHeight", 6)
      .append("path")
      .attr("d", "M 0,-5 L 10,0 L 0,5")
      .attr("fill", "rgba(255,255,255,0.15)");

    this.g = this.svg.append("g");
  }

  _initZoom() {
    this.zoom = d3.zoom()
      .scaleExtent([0.3, 4])
      .on("zoom", (event) => {
        this.g.attr("transform", event.transform);
      });
    this.svg.call(this.zoom);
  }

  _bindControls() {
    document.getElementById("btn-zoom-in")?.addEventListener("click", () => {
      this.svg.transition().duration(300).call(this.zoom.scaleBy, 1.3);
    });
    document.getElementById("btn-zoom-out")?.addEventListener("click", () => {
      this.svg.transition().duration(300).call(this.zoom.scaleBy, 0.7);
    });
    document.getElementById("btn-zoom-reset")?.addEventListener("click", () => {
      this.svg.transition().duration(500).call(this.zoom.transform, d3.zoomIdentity);
    });
  }

  render(graphData) {
    const nodes = graphData.nodes.map(d => ({ ...d }));
    const edges = graphData.edges.map(d => ({ ...d }));

    // Clear previous
    this.g.selectAll("*").remove();

    // Simulation
    this.simulation = d3.forceSimulation(nodes)
      .force("link", d3.forceLink(edges)
        .id(d => d.id)
        .distance(d => {
          const src = nodes.find(n => n.id === (typeof d.source === "string" ? d.source : d.source.id));
          return src?.is_changed ? 100 : 120;
        })
        .strength(0.6)
      )
      .force("charge", d3.forceManyBody().strength(-300))
      .force("center", d3.forceCenter(this.width / 2, this.height / 2))
      .force("collision", d3.forceCollide().radius(d => getNodeRadius(d) + 8))
      .force("x", d3.forceX(this.width / 2).strength(0.05))
      .force("y", d3.forceY(this.height / 2).strength(0.05));

    // Links
    const link = this.g.append("g")
      .selectAll("line")
      .data(edges)
      .join("line")
      .attr("class", "link-line")
      .attr("marker-end", "url(#arrowhead)");

    // Node groups
    const node = this.g.append("g")
      .selectAll("g")
      .data(nodes)
      .join("g")
      .attr("class", "node-group")
      .call(this._drag(this.simulation))
      .on("mouseenter", (event, d) => this._showTooltip(event, d))
      .on("mouseleave", () => this._hideTooltip())
      .on("click", (event, d) => this._highlightConnections(d, link, node));

    // Node circles with glow
    node.append("circle")
      .attr("class", "node-circle")
      .attr("r", 0)
      .attr("fill", d => getNodeColor(d))
      .attr("stroke", d => d.is_changed ? "#fff" : "transparent")
      .attr("stroke-width", d => d.is_changed ? 2 : 0)
      .attr("filter", d => d.is_changed ? "url(#glow)" : null)
      .transition()
      .duration(800)
      .delay((d, i) => i * 50)
      .attr("r", d => getNodeRadius(d));

    // Node labels
    node.append("text")
      .attr("class", "node-label")
      .attr("dy", d => getNodeRadius(d) + 14)
      .attr("text-anchor", "middle")
      .text(d => d.name.length > 18 ? d.name.substring(0, 16) + "…" : d.name)
      .style("opacity", 0)
      .transition()
      .duration(600)
      .delay((d, i) => 400 + i * 30)
      .style("opacity", 1);

    // Domain icon
    node.append("text")
      .attr("text-anchor", "middle")
      .attr("dy", 5)
      .attr("font-size", d => d.is_changed ? "14px" : "10px")
      .text(d => DOMAIN_ICONS[d.domain] || "⚙️")
      .style("pointer-events", "none");

    // Tick
    this.simulation.on("tick", () => {
      link
        .attr("x1", d => d.source.x)
        .attr("y1", d => d.source.y)
        .attr("x2", d => d.target.x)
        .attr("y2", d => d.target.y);

      node.attr("transform", d => `translate(${d.x},${d.y})`);
    });
  }

  _drag(simulation) {
    return d3.drag()
      .on("start", (event, d) => {
        if (!event.active) simulation.alphaTarget(0.3).restart();
        d.fx = d.x;
        d.fy = d.y;
      })
      .on("drag", (event, d) => {
        d.fx = event.x;
        d.fy = event.y;
      })
      .on("end", (event, d) => {
        if (!event.active) simulation.alphaTarget(0);
        d.fx = null;
        d.fy = null;
      });
  }

  _showTooltip(event, d) {
    const icon = DOMAIN_ICONS[d.domain] || "⚙️";
    this.tooltipTitle.textContent = `${icon} ${d.name}`;
    this.tooltipMeta.innerHTML = `
      Type: <span>${d.type}</span> · Domain: <span>${d.domain}</span><br>
      File: <span>${d.file_path}</span><br>
      Project: <span>${d.project}</span> · Depth: <span>${d.depth}</span>
    `;
    this.tooltip.style.left = `${event.pageX + 12}px`;
    this.tooltip.style.top = `${event.pageY - 12}px`;
    this.tooltip.classList.add("visible");
  }

  _hideTooltip() {
    this.tooltip.classList.remove("visible");
  }

  _highlightConnections(clickedNode, links, nodes) {
    const connectedIds = new Set([clickedNode.id]);
    
    links.each(function(d) {
      const srcId = typeof d.source === "string" ? d.source : d.source.id;
      const tgtId = typeof d.target === "string" ? d.target : d.target.id;
      if (srcId === clickedNode.id || tgtId === clickedNode.id) {
        connectedIds.add(srcId);
        connectedIds.add(tgtId);
      }
    });

    nodes.selectAll(".node-circle")
      .transition().duration(300)
      .attr("opacity", d => connectedIds.has(d.id) ? 1 : 0.2);

    nodes.selectAll(".node-label")
      .transition().duration(300)
      .style("opacity", d => connectedIds.has(d.id) ? 1 : 0.15);

    links
      .transition().duration(300)
      .attr("class", d => {
        const srcId = typeof d.source === "string" ? d.source : d.source.id;
        const tgtId = typeof d.target === "string" ? d.target : d.target.id;
        return (srcId === clickedNode.id || tgtId === clickedNode.id)
          ? "link-line highlighted"
          : "link-line";
      })
      .attr("opacity", d => {
        const srcId = typeof d.source === "string" ? d.source : d.source.id;
        const tgtId = typeof d.target === "string" ? d.target : d.target.id;
        return (srcId === clickedNode.id || tgtId === clickedNode.id) ? 1 : 0.1;
      });

    // Reset on second click
    this.svg.on("click.reset", () => {
      nodes.selectAll(".node-circle").transition().duration(300).attr("opacity", 1);
      nodes.selectAll(".node-label").transition().duration(300).style("opacity", 1);
      links.transition().duration(300).attr("class", "link-line").attr("opacity", 1);
      this.svg.on("click.reset", null);
    });
  }
}


// ═══════════════════════════════════════════════════════════════
// Dashboard Controller
// ═══════════════════════════════════════════════════════════════

class OrbitSenseDashboard {
  constructor() {
    this.graph = null;
    this.data = null;
  }

  init() {
    this.graph = new DependencyGraph("graph-canvas");
    this._bindEvents();
    // Auto-load sample data after a brief animation delay
    setTimeout(() => this.loadData(SAMPLE_DATA), 800);
  }

  _bindEvents() {
    document.getElementById("btn-refresh")?.addEventListener("click", () => {
      this.loadData(SAMPLE_DATA);
    });

    document.getElementById("btn-analyze")?.addEventListener("click", () => {
      this._simulateAnalysis();
    });
  }

  loadData(data) {
    this.data = data;
    this._updateStats();
    this._updateRiskMeter();
    this._updateFactors();
    this._updateFindings();
    this._updateRecommendations();
    this.graph.render(data.dependency_graph);
  }

  _updateStats() {
    const d = this.data;
    const nodes = d.dependency_graph.nodes;
    const dependents = nodes.filter(n => !n.is_changed && n.domain !== "test").length;
    const services = new Set(nodes.map(n => n.project)).size;
    const securityNodes = nodes.filter(n => n.domain === "security" && !n.is_changed).length;
    const coveragePct = Math.round(d.test_coverage.ratio * 100);

    this._animateValue("stat-risk-value", d.impact.risk_level);
    this._animateNumber("stat-dependents-value", dependents);
    this._animateNumber("stat-services-value", services);
    document.getElementById("stat-coverage-value").textContent = `${coveragePct}%`;
    this._animateNumber("stat-security-value", securityNodes);
    document.getElementById("stat-score-value").textContent = d.impact.weighted_score.toFixed(2);

    // Update risk badge in stat card
    const riskBadge = document.getElementById("stat-risk-badge");
    const riskClass = d.impact.risk_level.toLowerCase();
    riskBadge.className = `stat-change ${riskClass === "high" ? "negative" : riskClass === "medium" ? "neutral" : "positive"}`;
    riskBadge.textContent = `Score: ${d.impact.weighted_score.toFixed(3)}`;

    // Update coverage stat change indicator
    const coverageCard = document.getElementById("stat-coverage");
    if (coverageCard) {
      const indicator = coverageCard.querySelector(".stat-change");
      if (indicator) {
        indicator.className = `stat-change ${coveragePct >= 80 ? "positive" : coveragePct >= 50 ? "neutral" : "negative"}`;
        indicator.textContent = coveragePct >= 80 ? "✓ Good" : coveragePct >= 50 ? "⚠ Moderate" : "✗ Low";
      }
    }
  }

  _updateRiskMeter() {
    const { weighted_score, risk_level } = this.data.impact;
    const riskClass = risk_level.toLowerCase();

    // Update arc
    const arc = document.getElementById("risk-meter-arc");
    const circumference = 2 * Math.PI * 65; // r=65
    const offset = circumference * (1 - weighted_score);
    arc.style.strokeDashoffset = offset;
    arc.className.baseVal = `risk-meter-fill ${riskClass}`;

    // Update value
    const valueEl = document.getElementById("risk-meter-value");
    this._countUp(valueEl, weighted_score, 1500);

    // Update badge
    const badge = document.getElementById("risk-badge-main");
    badge.className = `risk-badge ${riskClass}`;
    badge.textContent = `${riskClass === "high" ? "🔴" : riskClass === "medium" ? "🟡" : "🟢"} ${risk_level}`;
  }

  _updateFactors() {
    const container = document.getElementById("factor-list");
    container.innerHTML = "";

    this.data.impact.factors.forEach((factor, i) => {
      const weighted = (factor.score * factor.weight * 100).toFixed(0);
      const pct = (factor.score * 100).toFixed(0);
      const level = factor.score >= 0.7 ? "high" : factor.score >= 0.4 ? "medium" : "low";

      const el = document.createElement("div");
      el.className = "factor-item";
      el.innerHTML = `
        <div class="factor-header">
          <span class="factor-name">${factor.icon} ${factor.name} (${(factor.weight * 100).toFixed(0)}%)</span>
          <span class="factor-score" style="color: var(--risk-${level})">${factor.score.toFixed(1)}</span>
        </div>
        <div class="factor-bar">
          <div class="factor-bar-fill ${level}" style="width: 0%"></div>
        </div>
      `;
      container.appendChild(el);

      // Animate bar
      setTimeout(() => {
        el.querySelector(".factor-bar-fill").style.width = `${pct}%`;
      }, 300 + i * 150);
    });
  }

  _updateFindings() {
    const container = document.getElementById("findings-list");
    container.innerHTML = "";

    this.data.impact.findings.forEach((finding) => {
      const severityEmoji = finding.severity === "high" ? "🔴" : finding.severity === "medium" ? "🟡" : "🟢";
      const el = document.createElement("div");
      el.className = `finding-item ${finding.severity}`;
      el.innerHTML = `
        <span class="finding-severity">${severityEmoji}</span>
        <div class="finding-content">
          <div class="finding-title">${finding.title}</div>
          <div class="finding-desc">${finding.description}</div>
        </div>
      `;
      container.appendChild(el);
    });
  }

  _updateRecommendations() {
    const container = document.getElementById("recommendation-list");
    container.innerHTML = "";

    this.data.impact.recommendations.forEach((rec) => {
      const pClass = rec.priority === 1 ? "p1" : rec.priority === 2 ? "p2" : "p3";
      const el = document.createElement("div");
      el.className = "recommendation-item";
      el.innerHTML = `
        <span class="recommendation-priority ${pClass}">P${rec.priority}</span>
        <div>
          <div class="recommendation-text">${rec.action}</div>
          <div class="recommendation-reason">${rec.reason}</div>
        </div>
      `;
      container.appendChild(el);
    });
  }

  _simulateAnalysis() {
    const btn = document.getElementById("btn-analyze");
    const originalText = btn.textContent;
    btn.textContent = "⏳ Analyzing...";
    btn.disabled = true;

    // Simulate Orbit query delay
    setTimeout(() => {
      // Randomize the risk score slightly
      const newScore = 0.4 + Math.random() * 0.5;
      const newLevel = newScore >= 0.7 ? "HIGH" : newScore >= 0.4 ? "MEDIUM" : "LOW";
      
      const newData = JSON.parse(JSON.stringify(SAMPLE_DATA));
      newData.impact.weighted_score = parseFloat(newScore.toFixed(3));
      newData.impact.risk_level = newLevel;
      newData.analysis.risk_level = newLevel;
      newData.analysis.analyzed_at = new Date().toISOString();

      this.loadData(newData);

      btn.textContent = originalText;
      btn.disabled = false;
    }, 2000);
  }

  _animateValue(elementId, value) {
    const el = document.getElementById(elementId);
    if (el) {
      el.style.opacity = "0";
      el.style.transform = "translateY(10px)";
      setTimeout(() => {
        el.textContent = value;
        el.style.transition = "all 0.4s ease-out";
        el.style.opacity = "1";
        el.style.transform = "translateY(0)";
      }, 100);
    }
  }

  _animateNumber(elementId, target) {
    const el = document.getElementById(elementId);
    if (!el) return;
    const duration = 1000;
    const start = parseInt(el.textContent) || 0;
    const startTime = performance.now();

    const update = (currentTime) => {
      const elapsed = currentTime - startTime;
      const progress = Math.min(elapsed / duration, 1);
      const eased = 1 - Math.pow(1 - progress, 3); // ease-out cubic
      el.textContent = Math.round(start + (target - start) * eased);
      if (progress < 1) requestAnimationFrame(update);
    };
    requestAnimationFrame(update);
  }

  _countUp(el, target, duration) {
    const startTime = performance.now();
    const update = (currentTime) => {
      const elapsed = currentTime - startTime;
      const progress = Math.min(elapsed / duration, 1);
      const eased = 1 - Math.pow(1 - progress, 3);
      el.textContent = (target * eased).toFixed(2);
      if (progress < 1) requestAnimationFrame(update);
    };
    requestAnimationFrame(update);
  }
}


// ═══════════════════════════════════════════════════════════════
// Initialize
// ═══════════════════════════════════════════════════════════════

document.addEventListener("DOMContentLoaded", () => {
  const dashboard = new OrbitSenseDashboard();
  dashboard.init();
});
