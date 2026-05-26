# Architecture

Alfred is a layered cognitive system. Each layer is independently observable,
independently swappable, and — wherever feasible — independently local.

## High-Level Topology

```
                 ┌─────────────────────────────────────────────────┐
                 │                Real-World Action                 │
                 │   (gated by explicit human-in-the-loop approval) │
                 └──────────────────────┬──────────────────────────┘
                                        │
                 ┌──────────────────────┴──────────────────────────┐
                 │             Wealth Swarm (multi-agent)           │
                 │   Thesis · Red-Team · Quant · Execution Coder    │
                 └──────────────────────┬──────────────────────────┘
                                        │  shared context
                 ┌──────────────────────┴──────────────────────────┐
                 │         Neo4j Context Graph (private)            │
                 └──────────────────────┬──────────────────────────┘
                                        │
                 ┌──────────────────────┴──────────────────────────┐
                 │         Persistent Background Agents             │
                 │  Anomaly detection · Cross-disciplinary mining   │
                 └───────┬──────────────────────────────┬──────────┘
                         │                              │
       ┌─────────────────┴─────────┐      ┌─────────────┴──────────────┐
       │   Integrated Memory       │      │    Hybrid Cognitive Router │
       │   Stream (event bus)      │      │  Local-first → cloud only  │
       └───────┬───────────────────┘      │  for the hardest synthesis │
               │                          └────────────────────────────┘
   ┌───────────┴──────────────┐
   │ Unstructured Telemetry   │   ┌──────────────────────────────┐
   │  · Geopolitical OSINT    │   │ Private Structured Knowledge │
   │  · Maritime tracking     │◄──┤  · Personal life             │
   │  · Academic literature   │   │  · Active projects           │
   │  · Filings, preprints    │   │  · Financial constraints     │
   └──────────────────────────┘   └──────────────────────────────┘
```

## Layers

### 1. Telemetry Ingestion

Connectors pull unstructured data from public, semi-public, and licensed
sources:

- Geopolitical OSINT (news, sanctions, government bulletins).
- Maritime tracking (AIS, port calls, charter data).
- Academic literature (arXiv, SSRN, working papers, preprint servers).
- Regulatory filings, patent feeds, and other long-tail signal.

Each connector is responsible for: deduplication, source attribution, license
metadata, and normalization to the internal event schema.

### 2. Private Structured Knowledge Graph

A locally hosted graph captures *you*: your life, your active projects, your
financial constraints, your network, and your risk tolerance. This is the
contextual lens that turns generic world signal into *opportunity*.

The structured graph is strictly local and is never transmitted off-device.
It is treated as the most sensitive asset in the system.

### 3. Integrated Memory Stream

Telemetry events are contextually layered over the structured knowledge graph
to produce an *integrated memory stream*: a typed, time-ordered, queryable
event log where each event carries pointers into both the world model and the
personal model.

### 4. Persistent Background Agents

Long-running agents — driven by the **OpenJarvis** framework on local silicon —
continuously scan the integrated memory stream for:

- Statistical anomalies (regime shifts, dislocations, latent correlations).
- Cross-disciplinary patterns (e.g. a maritime signal that recontextualizes an
  academic claim against an active project).
- Constraint-relevant changes in your own graph (new capital, freed time,
  expired non-competes).

When an agent surfaces a candidate opportunity, it is promoted into the
**wealth swarm**.

### 5. Wealth Swarm (Multi-Agent Synthesis)

See [`AGENTS.md`](./AGENTS.md) for the full agent roster. The swarm collaborates
through a shared **Neo4j context graph** that scopes the working set for a
specific thesis. Roles include:

- **Thesis agent** — formalizes the financial thesis.
- **Quant agent** — sizes, prices, and back-tests where applicable.
- **Red-team agent** — adversarially attacks the thesis and surfaces failure
  modes.
- **Execution-coder agent** — drafts deployable execution code (data pulls,
  order routing scaffolds, automation hooks) without firing them.

### 6. Hybrid Cognitive Router

A router decides, per task, whether a step is handled by a local model or
escalated to a cloud LLM API. The defaults are aggressive:

- Foundational, routine, and personal-data-touching tasks → **local only**.
- Pure-synthesis tasks on already-redacted material → **eligible for cloud**.
- Any task whose inputs reference the private knowledge graph is **forbidden
  from cloud escalation** unless an explicit redaction layer has stripped the
  identifying context.

### 7. Approval Gate

No drafted action — financial trade, outbound communication, deployment, or
otherwise — executes without explicit human approval. The approval surface
shows: the thesis, the red-team report, the proposed action, and a diff of
what would change in the world if you said yes.

## Data Flow Summary

1. Connectors emit normalized events into the integrated memory stream.
2. Background agents subscribe to the stream and the private graph.
3. Candidate opportunities are promoted into a per-thesis Neo4j subgraph.
4. The wealth swarm reads/writes that subgraph collaboratively.
5. The router selectively escalates synthesis steps to cloud APIs on redacted
   inputs only.
6. The approval gate presents drafts; only you can release them.

## Non-Goals

- Alfred is not a chatbot. It is a persistent cognitive substrate.
- Alfred is not an autonomous trader. It drafts; you authorize.
- Alfred is not a SaaS. The foundational workflows are local by design.
