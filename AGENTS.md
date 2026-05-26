# Agents

Alfred runs two distinct classes of agents:

1. **Persistent background agents** that continuously monitor the integrated
   memory stream.
2. **The wealth swarm**, a collaborative multi-agent team that is convened
   per-opportunity over a shared Neo4j context graph.

All agents run under the **OpenJarvis** framework on local silicon. Escalation
to cloud APIs is mediated by the hybrid cognitive router and is never the
default.

---

## 1. Persistent Background Agents

These agents are long-running. They do not wait to be asked. They subscribe to
the integrated memory stream (world telemetry contextually layered over your
private knowledge graph) and emit *candidate opportunities* when their
detection criteria fire.

### Anomaly Sentinel

- **Job:** Detect statistical anomalies — regime shifts, dislocations, latent
  correlations — across the integrated stream.
- **Inputs:** Rolling windows of telemetry events plus relevant slices of the
  personal graph.
- **Outputs:** Anomaly tickets with z-score, supporting events, and a pointer
  to the graph context that makes the anomaly *relevant to you*.

### Cross-Disciplinary Scout

- **Job:** Surface non-obvious connections across normally siloed domains
  (e.g. an academic preprint that reframes a maritime signal, which in turn
  intersects an active project on your personal graph).
- **Inputs:** Recent telemetry, citation/entity overlap, your active projects.
- **Outputs:** Connection tickets describing the bridging hypothesis and the
  shortest path through the graph that justifies it.

### Constraint Watcher

- **Job:** Watch *your* graph for changes that unlock or close opportunities —
  freed capital, expired non-competes, completed milestones, new skills,
  changed time budget.
- **Inputs:** The private structured knowledge graph.
- **Outputs:** Constraint-change tickets that may re-activate previously
  shelved theses.

### Memory Gardener

- **Job:** Maintain the integrated memory stream — deduplicate, age out stale
  events, reinforce salient ones, and keep the graph indices healthy.
- **Inputs:** The full stream and graph.
- **Outputs:** Maintenance operations; no external surface.

When any of the first three agents emits a high-confidence ticket, it is
promoted into the **wealth swarm**.

---

## 2. The Wealth Swarm

The wealth swarm is convened per candidate opportunity. Its members collaborate
through a shared **Neo4j context graph** scoped to that specific thesis. Every
agent reads from and writes to the same graph, so reasoning is transparent,
auditable, and free of hidden context.

### Thesis Architect

- **Job:** Formalize the candidate opportunity into a structured financial
  thesis: instrument(s), direction, time horizon, sizing logic, catalyst,
  invalidation criteria.
- **Reads:** The promoted ticket and the relevant slice of the integrated
  memory stream.
- **Writes:** Nodes representing the thesis, its premises, and its catalysts.

### Quant Analyst

- **Job:** Quantify the thesis — pricing, position sizing, scenario analysis,
  and where data permits, back-testing. Stress-test against historical
  analogues.
- **Reads:** Thesis nodes and any market/academic data already in scope.
- **Writes:** Quantitative nodes (estimates, confidence intervals, scenario
  payoff structures).

### Adversarial Red-Team

- **Job:** Attack the thesis. Construct the strongest bear case, surface
  hidden correlations, identify the cheapest way the thesis breaks, and rate
  the operator risk (your time, your capital, your reputation).
- **Reads:** Everything the other agents wrote.
- **Writes:** Failure-mode nodes and rebuttal edges. The red-team output is
  mandatory and non-skippable; nothing reaches the approval gate without it.

### Execution Coder

- **Job:** Draft deployable execution code: data pulls, order-routing
  scaffolds, automation hooks, monitoring jobs. The coder *drafts*; it never
  fires.
- **Reads:** The full thesis subgraph after red-teaming.
- **Writes:** Code artifacts, plus a structured "what would change in the
  world if this ran" diff.

### Briefing Agent

- **Job:** Compile the final operator briefing for the approval gate: the
  thesis, the quantitative case, the red-team's strongest objections, the
  drafted execution code, and the explicit ask.
- **Reads:** The full thesis subgraph.
- **Writes:** The briefing artifact presented to you.

---

## Shared Context Graph

The swarm's coordination substrate is a per-thesis Neo4j subgraph. Conventions:

- **Nodes** are typed: `Thesis`, `Premise`, `Catalyst`, `Instrument`,
  `Scenario`, `FailureMode`, `Rebuttal`, `CodeArtifact`, `Briefing`.
- **Edges** are typed and directional: `SUPPORTS`, `CONTRADICTS`,
  `INVALIDATES`, `DEPENDS_ON`, `MITIGATES`, `EXECUTES`.
- **Authorship is recorded.** Every node and edge carries the agent that wrote
  it, so the briefing is fully auditable.
- **No silent edits.** Agents may only mutate the graph through typed
  operations that are logged.

---

## Routing & Escalation

The hybrid cognitive router decides per agent step whether work stays local or
escalates to a cloud LLM API:

- **Local-only** by default for any step that touches the private knowledge
  graph or your personal data.
- **Eligible for escalation** for pure-synthesis steps on already-redacted
  inputs (e.g. structuring a generic financial thesis without operator
  context).
- **Blocked from escalation** for the Constraint Watcher and Memory Gardener,
  which are inherently personal.

See [`SECURITY.md`](./SECURITY.md) for the redaction contract that governs what
the router is allowed to send.

---

## Lifecycle

1. A background agent emits a ticket.
2. A thesis subgraph is provisioned in Neo4j.
3. The wealth swarm is convened; agents collaborate over the subgraph.
4. The Briefing Agent compiles the final artifact.
5. The approval gate presents the briefing to you.
6. On approval, the Execution Coder's artifact is *released* — not before.
7. The thesis subgraph is archived (with full history) into long-term memory.
