# Alfred

> A highly secure, local-first cognitive engine that fuses global telemetry with
> a private knowledge graph to autonomously surface — and rigorously vet —
> cross-disciplinary market opportunities.

Alfred is built on the **OpenJarvis** framework, running natively on local
silicon. It continuously ingests unstructured world signal (geopolitical OSINT,
maritime tracking, academic literature, and more) and contextually layers that
stream over a private, structured knowledge graph that captures your personal
life, active projects, and financial constraints. Persistent background agents
mine the integrated memory stream for statistical anomalies and
cross-disciplinary opportunities — without ever exposing your proprietary data
to third parties.

When a signal clears the noise floor, a specialized multi-agent **wealth swarm**
collaborates over a shared **Neo4j** context graph to model the financial
thesis, adversarially red-team the risks, and draft deployable execution code.
A hybrid cognitive router keeps foundational workflows local and escalates only
the most complex synthesis tasks to cloud APIs. Nothing touches the real world
without your explicit approval.

---

## Core Principles

1. **Local-first.** Personal data, project graphs, and proprietary theses never
   leave the device by default. Cloud calls are opt-in, scoped, and redacted.
2. **Context over content.** Raw documents are cheap; the value lives in the
   typed edges that connect them to your life, capital, and constraints.
3. **Persistent cognition.** Background agents run continuously, not on demand,
   so opportunities are found *before* you would have thought to look.
4. **Adversarial by construction.** Every thesis is red-teamed by a dedicated
   agent before it is presented to you. No bull case ships without a bear case.
5. **Human-in-the-loop execution.** Alfred drafts; you authorize. No real-world
   action — financial, communicative, or otherwise — fires autonomously.

---

## What Alfred Does

- **Aggregates** unstructured global telemetry from OSINT, maritime tracking,
  filings, preprints, and other open sources.
- **Contextualizes** that telemetry over a private knowledge graph of your life,
  projects, capital, time, and risk tolerance.
- **Monitors** the integrated memory stream for statistical anomalies and
  cross-disciplinary opportunities.
- **Synthesizes** financial theses through a multi-agent wealth swarm operating
  on a shared Neo4j context graph.
- **Red-teams** every thesis adversarially before it surfaces.
- **Drafts** deployable execution code for approved opportunities.
- **Escalates** only the hardest synthesis tasks to cloud LLM APIs via a hybrid
  cognitive router.
- **Defers** every real-world action to your explicit approval.

---

## Documentation Map

| Document | Purpose |
| --- | --- |
| [`ARCHITECTURE.md`](./ARCHITECTURE.md) | System layers, data flow, and the hybrid cognitive router. |
| [`AGENTS.md`](./AGENTS.md) | Background agents and the wealth swarm topology. |
| [`LOCAL_INFERENCE.md`](./LOCAL_INFERENCE.md) | Ollama setup, bifurcated model tiers, JSON-mode contracts, and the fine-tuning posture. |
| [`SECURITY.md`](./SECURITY.md) | Local-first posture, data boundaries, and approval gates. |
| [`ROADMAP.md`](./ROADMAP.md) | Phased delivery plan from ingestion to autonomous synthesis. |

---

## Status

Alfred is in early design. This repository currently hosts the specification,
architectural intent, and the first executable scaffolding. Implementation
follows the phases laid out in [`ROADMAP.md`](./ROADMAP.md).

## Phase-0 Scaffolding

The first runnable artifact is a minimal orchestration script that proves the
Thesis Architect -> Adversarial Red-Team handoff over Ollama with JSON-mode
output. It does **not** yet touch Neo4j, the private knowledge graph, or any
cloud endpoint.

### Prerequisites

- Python `>= 3.11`.
- A running [Ollama](https://ollama.com) instance with a Tier-A model pulled.
  See [`LOCAL_INFERENCE.md`](./LOCAL_INFERENCE.md) for the recommended models
  and the persistent-residency configuration.

On macOS, install Ollama with Homebrew if `ollama` is not already on your
`PATH`:

```bash
brew install ollama
brew services start ollama
```

### Install

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -e .
```

If you previously created `.venv` with an older `python` shim and see
`requires a different Python: 3.9.13 not in '>=3.11'`, recreate the virtualenv
with `python3.11` before running `pip install -e .`.

### Pull the default model

```bash
ollama pull llama3:8b-instruct-q8_0
```

Override the model by setting `ALFRED_REASONER_MODEL` (e.g. `mistral:7b-instruct`).

### Run

```bash
python scripts/orchestrate.py "Maritime AIS data shows an unusual cluster of \
dark-fleet tanker activity off a sanctioned port over the last 96 hours."
```

The script prints a single JSON object on stdout containing the
`ThesisDraft` and the corresponding `RedTeamReport`. Logs go to stderr.

The default Q8 8B model is intentionally heavy. The first run may spend several
minutes loading and generating while the model becomes resident. For a faster
smoke test, pull a smaller local model and override `ALFRED_REASONER_MODEL`.

### Environment variables

| Variable | Purpose | Default |
| --- | --- | --- |
| `ALFRED_REASONER_MODEL` | Ollama model tag used for both agents. | `llama3:8b-instruct-q8_0` |
| `ALFRED_KEEP_ALIVE` | Ollama keep-alive duration (persistent residency). | `24h` |
| `ALFRED_OLLAMA_HOST` | Optional Ollama host override. | unset |

---

## License

To be determined. All design documents in this repository are © the author and
are not yet released under an open-source license.
