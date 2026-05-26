# Roadmap

A phased plan to build Alfred from a static specification into a persistent
cognitive engine. Each phase is independently useful; later phases assume the
earlier ones are in place.

---

## Phase 0 — Foundations

**Goal:** Establish the local substrate and the data contracts.

- Stand up the **local inference layer** per
  [`LOCAL_INFERENCE.md`](./LOCAL_INFERENCE.md): Ollama with the bifurcated
  Tier A / Tier B model split, persistent VRAM residency, parallel request
  streams, and JSON-mode enforcement as a hard contract.
- Stand up the OpenJarvis runtime on local silicon on top of that layer.
- Provision the encrypted Zone A store for the private knowledge graph.
- Define the canonical event schema for the integrated memory stream.
- Define the Neo4j node and edge taxonomy used by the wealth swarm
  (`Thesis`, `Premise`, `Catalyst`, `Instrument`, `Scenario`, `FailureMode`,
  `Rebuttal`, `CodeArtifact`, `Briefing`).
- Implement the redaction contract as a standalone, testable module.
- **Do not fine-tune any models at this phase** — see
  [`LOCAL_INFERENCE.md`](./LOCAL_INFERENCE.md) §6 for the rationale.

**Exit criteria:** The five inference-layer acceptance checks in
[`LOCAL_INFERENCE.md`](./LOCAL_INFERENCE.md) §7 pass; a local agent can
read/write Zone A, emit events into the stream; and a unit-tested redactor
refuses to leak personal identifiers.

---

## Phase 1 — Telemetry Ingestion

**Goal:** Begin filling Zone B with normalized world signal.

- Build connectors for an initial spine of sources:
  - Geopolitical OSINT (curated news + government bulletins).
  - Maritime tracking (AIS + port-call data).
  - Academic literature (arXiv + SSRN at minimum).
- Implement deduplication, provenance, and license tagging.
- Land all events into the integrated memory stream with stable IDs.

**Exit criteria:** At least three connectors run on schedule, with measurable
freshness SLAs and zero personal data crossing into their payloads.

---

## Phase 2 — Private Knowledge Graph

**Goal:** Build the personal context lens.

- Schema the private graph: people, projects, capital, time, skills,
  obligations, risk tolerance.
- Seed it manually with the operator's initial state.
- Implement audited mutation primitives — no silent writes to Zone A.
- Wire the integrated memory stream so telemetry events can be contextually
  layered over the private graph at query time.

**Exit criteria:** A query like *"events from the last 7 days whose subjects
intersect my active projects"* returns correctly and never leaves the device.

---

## Phase 3 — Persistent Background Agents

**Goal:** Make Alfred *notice things on its own*.

- Implement the four background agents:
  - Anomaly Sentinel
  - Cross-Disciplinary Scout
  - Constraint Watcher
  - Memory Gardener
- Run them continuously against the integrated stream and the personal graph.
- Define the ticket schema for promoted opportunities.

**Exit criteria:** Over a multi-week soak, the background agents emit a
non-trivial, manually verifiable set of candidate tickets and produce zero
false positives that reach the operator without filtering.

---

## Phase 4 — Hybrid Cognitive Router

**Goal:** Selectively augment local cognition with cloud synthesis without
violating the security posture.

- Implement the router with the per-task escalation table from
  [`SECURITY.md`](./SECURITY.md).
- Integrate at least one cloud LLM endpoint behind the redaction contract.
- Log every cloud call to the Zone A audit chain.

**Exit criteria:** Cloud calls happen only for whitelisted task classes, with
fully redacted payloads, and the audit log is reproducible end-to-end.

---

## Phase 5 — Wealth Swarm

**Goal:** Turn promoted tickets into reviewed, decision-ready briefings.

- Implement the swarm members:
  - Thesis Architect
  - Quant Analyst
  - Adversarial Red-Team
  - Execution Coder
  - Briefing Agent
- Provision per-thesis Neo4j subgraphs with typed nodes/edges and
  authored-by metadata.
- Make red-teaming non-skippable.

**Exit criteria:** Given a promoted ticket, the swarm produces a complete
briefing — thesis, quant case, red-team rebuttal, drafted execution code,
world-diff — without firing anything.

---

## Phase 6 — Approval Gate

**Goal:** Give the operator a clean, irreversible-by-default control surface.

- Build the approval UI showing the full briefing and the world-diff.
- Default to *deny*; require explicit authorization.
- Add a cooldown and a second-confirmation step for irreversible actions.
- Wire the gate as the *only* path from drafted code to executed code.

**Exit criteria:** No code path exists by which an agent can effect a
real-world change without the gate having been satisfied.

---

## Phase 7 — Continuous Operation

**Goal:** Run Alfred as a persistent, observable, self-maintaining system.

- Add health and freshness dashboards for connectors and agents.
- Add automated post-mortems for theses that played out (or didn't).
- Feed thesis outcomes back into the personal graph so future red-teams are
  sharper.

**Exit criteria:** Alfred runs indefinitely without supervision, surfaces a
steady stream of vetted opportunities, and visibly improves over time.

---

## Stretch Goals

- Replace early manual connectors with adaptive scrapers under the same
  provenance contract.
- Expand the swarm with domain specialists (legal, regulatory, supply-chain).
- Add a "silent mode" that suppresses briefings entirely during operator
  focus windows but continues background cognition.
- Federate multiple operators' Alfreds without leaking either operator's
  Zone A — research-grade, not roadmap-committed.

---

## Explicit Non-Goals

- A hosted SaaS version of Alfred.
- Fully autonomous execution of any real-world action.
- Any feature that requires shipping Zone A data to a third party.
