# Local Inference Layer

Alfred's architectural commitments — strict privacy, localized data boundaries,
adversarial multi-agent reasoning over a shared Neo4j graph — all collapse if
the local inference engine is unstable. Agent latency, context handling, and
structural compliance with downstream parsers are determined by this layer.
A flaky or non-deterministic local model server will crash any upstream
orchestration loop the moment it is asked to do real work.

For that reason, the very first executable milestone in
[`ROADMAP.md`](./ROADMAP.md) Phase 0 is **standing up a reliable, predictable
local model server**. This document specifies how.

---

## 1. Why Ollama First

Setting up Ollama is the foundational step because every subsequent layer —
agent orchestration, cryptographic validation, knowledge graph integration —
sits downstream of it. The baseline behavior of the local server (latency,
VRAM footprint, response determinism) defines the achievable behavior of the
whole runtime engine.

The non-negotiable Phase-0 properties of the inference layer:

- **Deterministic-enough output** for downstream parsers to trust.
- **Bounded VRAM** so the swarm can keep multiple models resident concurrently.
- **Persistent residency** so cold-start penalties do not dominate latency.
- **Parallel request streams** so swarm members do not serialize behind one
  another.

If any of those four properties is missing, the orchestration layer cannot be
built reliably on top.

---

## 2. Bifurcated Model Deployment

Reasoning capacity and hardware budgets pull in opposite directions. Alfred
resolves this with a deliberate **two-tier model allocation**.

### Tier A — Heavy Reasoning Models

Used for high-level synthesis, narrative reconstruction, and adversarial
red-teaming. These tasks require long-context coherence and the ability to
hold multi-agent prompt constraints in mind simultaneously without dropping
into repetitive logic loops.

Recommended at Phase 0:

- **Llama 3 8B Instruct** at Q8 quantization, or
- **Mistral 7B Instruct** at a comparable quantization.

These power the wealth swarm's Thesis Architect, Quant Analyst, Adversarial
Red-Team, and Briefing Agent.

### Tier B — Lightweight ETL Models

Used for background infrastructure tasks: extracting entities from raw
maritime telemetry, normalizing OSINT payloads, running the regex-like
redaction contract before any cloud escalation. These workloads do **not**
need deep semantic reasoning; they need throughput.

Recommended at Phase 0:

- **Gemma 2 2B Instruct**, or any comparable small instruct model.

These power the background agents' ingestion paths and the redaction layer
described in [`SECURITY.md`](./SECURITY.md).

### Why the Split Matters

- Putting ETL on a 7B/8B model wastes VRAM and starves the reasoning swarm.
- Putting red-team synthesis on a 2B model invites missed constraints and
  shallow rebuttals — which directly degrades the approval gate's value.
- Keeping the tiers explicit makes it cheap to swap one side later without
  destabilizing the other.

---

## 3. Persistent Cognitive Workspace

Standard local LLM runners are optimized for single-user chat: requests are
queued sequentially, and weights are evicted from VRAM aggressively to preserve
system resources. That default behavior is hostile to a multi-agent swarm in
which several analytical entities pass messages back and forth and concurrently
read from a shared database.

Two Ollama behaviors must be overridden:

### 3.1 Keep Models Resident

Force the relevant models to stay loaded in VRAM for extended windows, so
swarm members do not pay a cold-start penalty on every handoff. Concretely,
configure Ollama's keep-alive behavior to retain Tier A and Tier B models
indefinitely (or for a window far longer than the typical swarm session).

### 3.2 Allow Parallel Requests

Enable concurrent request streams so the Thesis Architect, Quant Analyst, and
Adversarial Red-Team can interleave their calls without serializing behind a
single in-flight request.

### 3.3 Hardware Budget

This works **only** if the local device's unified memory or VRAM can
comfortably accommodate the overlapping context windows of the resident
models. Before enabling persistent residency, measure:

- Peak resident memory with both Tier A and Tier B models loaded.
- Worst-case context-window inflation under a full swarm convening.
- Headroom for Neo4j, the integrated memory stream, and OS overhead.

If the budget does not fit, scale back Tier A first (smaller quantization or a
single shared reasoner) rather than collapsing the tier split.

---

## 4. Structured Output as a First-Class Contract

The point of these local model calls is **not** human-readable conversational
text. It is the extraction of clean, structured data payloads that can
programmatically update the Neo4j knowledge graph used by both the integrated
memory stream and the per-thesis wealth-swarm subgraphs.

Two failure modes are common with open-source models:

- Conversational fluff appended to or wrapped around the payload.
- Markdown code fences (```` ``` ````) that break naive JSON parsers.

Mitigation, in order of strength:

1. **Use Ollama's native JSON formatting flag.** This constrains the model's
   token sampler to emit only tokens that align with a valid JSON structure.
   This turns the language model into a predictable software component.
2. **Provide a strict schema** in the system prompt and reject any payload
   that fails validation. Re-request on failure; do not "best-effort" parse.
3. **Pin temperature low.** See §5.

With these in place, a Python orchestrator can reliably ingest a telemetry
signal, map it to canonical keys (e.g. `primary_instrument`,
`confidence_score`, `time_horizon`, `failure_modes`), and write the resulting
nodes and edges into the shared graph without bespoke string surgery.

---

## 5. Determinism Levers

Until and unless Alfred has a locked-down orchestration pipeline and a real
fine-tuning corpus (it does not yet — see §6), the deterministic-enough
behavior we need comes from **prompt-side constraints**, not weight-side
ones:

- **Temperature** pinned in the `0.1`–`0.2` range for any agent whose output
  feeds a downstream parser or another agent.
- **System prompts** that enumerate the JSON keys, types, and value ranges
  the agent is allowed to emit.
- **JSON-mode enforcement** at the Ollama level (see §4).
- **Top-p / top-k** tightened where the runner allows it.
- **Stop tokens** configured to terminate generation at the close of the
  structured payload.

The Adversarial Red-Team is the one place where you may want to lift
temperature modestly (e.g. `0.3`–`0.4`) to encourage divergent attack
construction — but the *format* of its output remains JSON-locked.

---

## 6. Strategic Recommendation: Do Not Fine-Tune Yet

> **Keep the off-the-shelf base instruct models as-is. Defer fine-tuning to
> Phase 3 or Phase 4, and even then only as a precision tool.**

### 6.1 Why Fine-Tuning at Phase 0 Is an Anti-Pattern

At Phase 0 you have:

- No locked-down orchestration pipeline.
- No corpus of high-quality, domain-specific training data tailored to
  Alfred's exact workflows.
- No stable baseline against which to measure a fine-tuned variant.

Under those conditions, fine-tuning poisons your debug loop. When an agent
misbehaves you will not be able to cleanly distinguish among:

- A poorly chosen weight adjustment.
- An unstable Python orchestration loop.
- An incomplete or contradictory system prompt.
- A malformed graph retrieval step.

Starting from robust off-the-shelf instruct models gives you a clean baseline
to isolate system-level bugs first.

### 6.2 Why Fine-Tuning Is the Wrong Shape for Alfred's Core Tasks

Fine-tuning bakes information into the weights statically. Alfred's core
workloads — maritime telemetry, macroeconomic shifts, OSINT — are dynamic and
context-dependent by definition. A fine-tuned model would be reasoning over
stale, baked-in facts.

The right pattern is **GraphRAG**: a retrieval-augmented generation pipeline
that pulls fresh, structured context from the local Neo4j instance directly
into the base model's context window at runtime. Agents reason over current
facts, not memorized ones.

### 6.3 When Fine-Tuning *Is* Appropriate (Phase 3+)

At Phase 3 or 4, fine-tuning earns its place as a **precision tool** for
specific architectural bottlenecks where prompt-side constraints have hit
their ceiling. Examples:

- A tiny 2B–8B model fine-tuned to act as a bulletproof **Redaction Contract
  engine** with near-zero false negatives.
- A model fine-tuned to emit flawless **Cypher queries** for the shared graph
  without spending tokens on elaborate system prompts.
- A model fine-tuned on the canonical **briefing schema** so the Briefing
  Agent's output is structurally identical across every thesis.

Each of these is a narrow, well-defined surface where a corpus can actually
be assembled and the win is measurable.

### 6.4 The Phase-0 Discipline

Until then, lean on:

- Strategic prompt engineering.
- Low temperatures (`0.1`–`0.2`).
- Strict JSON schema enforcement.
- GraphRAG for dynamic context.

Treat each base Ollama model as a deterministic software module that has
been *configured*, not *trained*.

---

## 7. Acceptance Criteria for the Inference Layer

Before declaring Phase 0's inference work done:

- Tier A and Tier B models are both pullable and runnable locally under
  Ollama.
- Both tiers stay resident in VRAM under the configured keep-alive policy.
- Parallel requests across both tiers complete without serializing.
- A JSON-mode call against the configured schema parses cleanly on at least
  100 consecutive trial prompts.
- Peak memory under simulated swarm load leaves measurable headroom for
  Neo4j and OS overhead.

When all five hold, the orchestration layer can be built on top with
confidence.
