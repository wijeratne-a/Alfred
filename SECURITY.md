# Security & Data Posture

Alfred's most valuable asset is your private knowledge graph. Every design
decision here flows from a single principle:

> **Proprietary data does not leave the device by default. Ever.**

This document defines what "local-first" means in practice, what data is
allowed to cross which boundary, and how the approval gate works.

---

## Trust Zones

Alfred operates across three trust zones with strict, asymmetric permeability.

### Zone A — Local Private Core

- The private structured knowledge graph (personal life, projects, finances).
- The integrated memory stream.
- The persistent background agents.
- The Neo4j context graphs used by the wealth swarm.

Zone A lives entirely on local silicon. It is encrypted at rest. It is never
synced to a third party. It is never used as direct input to a cloud API.

### Zone B — Local Public Cache

- Raw and normalized telemetry pulled from public sources (OSINT, maritime,
  academic, filings).
- License and provenance metadata.

Zone B is local but not personal. It may be regenerated from public sources.
Compromise here is recoverable; compromise of Zone A is not.

### Zone C — Cloud Synthesis

- The cloud LLM endpoints that the hybrid cognitive router may call for
  hard-synthesis steps.

Zone C sees only what the redaction contract permits. It never sees Zone A.

---

## The Redaction Contract

Before any payload is sent to Zone C, it passes through a redaction layer that
enforces the following invariants:

1. **No identifiers.** Names, account numbers, employer, location, and any
   other operator-identifying tokens are stripped or hashed.
2. **No graph leaks.** Node IDs, edge IDs, and any structural pointers into
   the private graph are forbidden in the payload.
3. **No constraint disclosure.** Your capital, time budget, risk tolerance,
   and project priorities are *never* sent. The router may ask the cloud to
   reason in the abstract; it never tells the cloud whose abstraction it is.
4. **Diff visibility.** Every cloud call records the exact redacted payload,
   the response, and a hash chain so post-hoc audit is possible.

If a step *requires* unredacted personal context to be answered, it is not
eligible for cloud escalation. Period.

---

## Hybrid Cognitive Router Rules

| Task class | Default destination | Escalation allowed? |
| --- | --- | --- |
| Anomaly detection on integrated stream | Local | No |
| Cross-disciplinary mining | Local | No |
| Constraint watching | Local | No |
| Memory gardening | Local | No |
| Thesis structuring (generic) | Local | Yes (redacted) |
| Quantitative reasoning | Local | Yes (redacted) |
| Adversarial red-team synthesis | Local | Yes (redacted) |
| Execution code drafting | Local | Yes (redacted) |
| Briefing compilation | Local | No |

"Yes (redacted)" means the router may escalate only after the redaction
contract has been satisfied.

---

## The Approval Gate

No real-world action — financial trade, outbound communication, deployment,
data exfiltration, anything externally observable — fires autonomously. Every
candidate action lands in the approval gate, which presents:

- The thesis and its premises.
- The quant case with sizing and scenarios.
- The red-team's strongest objections and the mitigations.
- The drafted execution code.
- A structured **world-diff**: an explicit list of what would change outside
  the device if you said yes (orders placed, messages sent, files written,
  funds moved).

The operator must authorize. Default is *deny*. Timeouts are *deny*. Ambiguity
is *deny*.

---

## Threat Model (Initial)

Alfred is designed against:

- **Cloud-side prompt logging.** Mitigated by the redaction contract and by
  defaulting personal-data-touching tasks to local-only.
- **Connector compromise.** A poisoned telemetry source must not be able to
  silently mutate the private graph. Ingestion is append-only into Zone B;
  Zone A is only updated by audited internal operations.
- **Agent prompt injection.** Background agents treat telemetry content as
  untrusted. Tool-use is constrained; agents cannot exfiltrate Zone A even
  if their reasoning chain is hijacked.
- **Operator coercion of the model.** Even with valid operator credentials,
  destructive or irreversible real-world actions require a second explicit
  approval and a cooldown.

Out of scope for the initial threat model:

- Hardware-level compromise of the local device.
- Side-channel attacks on local silicon.
- Compromise of upstream public data sources beyond ordinary deduplication
  and provenance tracking.

---

## Cryptographic & Storage Notes

- Zone A at rest: full-disk encryption is assumed; an additional
  application-layer envelope encrypts the private graph and the integrated
  memory stream.
- Neo4j context graphs for theses are stored within Zone A and inherit its
  encryption.
- Cloud-call audit logs are stored in Zone A so they cannot be tampered with
  by the cloud provider.

---

## Operator Responsibilities

Alfred can only enforce what it controls. You are responsible for:

- Physical custody of the device.
- The strength of your disk encryption passphrase.
- Reviewing the world-diff at the approval gate before authorizing anything.
- Periodically auditing the cloud-call log to verify the redaction contract is
  doing what it claims.
