"""Minimal Thesis Architect -> Adversarial Red-Team handoff over Ollama.

This is the Phase-0 orchestration skeleton. It deliberately does not touch the
Neo4j context graph, the private knowledge graph, or any cloud endpoint. Its
only job is to prove that two Tier-A reasoning calls can be chained with
JSON-mode output that downstream code can trust.

Pipeline:

    seed signal (str)
        |
        v
    Thesis Architect  (low temperature, JSON-mode)
        |
        v  ThesisDraft
        |
    Adversarial Red-Team  (slightly higher temperature, JSON-mode)
        |
        v  RedTeamReport
        |
    final briefing (printed as JSON on stdout)

Usage:

    python scripts/orchestrate.py "an OSINT signal describing the candidate opportunity"

    # or pipe the seed in via stdin:
    echo "..." | python scripts/orchestrate.py -

Environment variables:

    ALFRED_REASONER_MODEL   Ollama model tag for both agents.
                            Default: "llama3:8b-instruct-q8_0"
    ALFRED_OLLAMA_HOST      Optional Ollama host override.
    ALFRED_KEEP_ALIVE       Ollama keep_alive value. Default: "24h".
                            Honors the persistent-residency principle from
                            LOCAL_INFERENCE.md.

Exit codes:
    0   Both agents returned schema-valid JSON.
    1   A non-recoverable error occurred (network, model missing, schema
        validation failed after retries, etc.).
"""

from __future__ import annotations

import json
import logging
import os
import sys
import uuid
from typing import Any, Literal

from ollama import Client, ResponseError
from pydantic import BaseModel, Field, ValidationError, field_validator

DEFAULT_MODEL = os.environ.get("ALFRED_REASONER_MODEL", "llama3:8b-instruct-q8_0")
DEFAULT_KEEP_ALIVE = os.environ.get("ALFRED_KEEP_ALIVE", "24h")
DEFAULT_HOST = os.environ.get("ALFRED_OLLAMA_HOST")

THESIS_TEMPERATURE = 0.15
RED_TEAM_TEMPERATURE = 0.35
MAX_PARSE_RETRIES = 3

logger = logging.getLogger("alfred.orchestrate")


class ThesisDraft(BaseModel):
    """Output contract for the Thesis Architect agent."""

    thesis_id: str
    statement: str = Field(min_length=10, description="One-sentence thesis.")
    premises: list[str] = Field(min_length=1)
    catalysts: list[str] = Field(min_length=1)
    primary_instruments: list[str] = Field(min_length=1)
    time_horizon_days: int = Field(ge=1, le=3650)
    invalidation_criteria: list[str] = Field(min_length=1)
    confidence_score: float = Field(ge=0.0, le=1.0)


class RedTeamReport(BaseModel):
    """Output contract for the Adversarial Red-Team agent."""

    thesis_id: str
    failure_modes: list[str] = Field(min_length=3)
    strongest_objection: str = Field(min_length=10)
    cheapest_break_path: str = Field(min_length=10)
    operator_risk_score: float = Field(ge=0.0, le=1.0)
    recommended_mitigations: list[str] = Field(min_length=1)
    verdict: Literal["proceed_with_caution", "revise", "kill"]

    @field_validator("thesis_id")
    @classmethod
    def _non_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("thesis_id must be non-empty")
        return v


THESIS_SYSTEM_PROMPT = """You are the Thesis Architect agent in the Alfred wealth swarm.

Your only job is to convert a raw candidate signal into a single, structured
financial thesis. Do not include any prose, markdown, or commentary outside
the JSON object. Do not wrap the JSON in code fences. Respond with a single
JSON object that exactly matches this schema:

{
  "thesis_id": string,            // a short stable identifier
  "statement": string,            // one sentence, declarative
  "premises": [string, ...],      // at least one; each premise is a falsifiable claim
  "catalysts": [string, ...],     // events that would validate the thesis
  "primary_instruments": [string, ...], // tickers, contracts, or named vehicles
  "time_horizon_days": integer,   // 1..3650
  "invalidation_criteria": [string, ...], // observable conditions that kill the thesis
  "confidence_score": number      // 0.0..1.0
}

Rules:
- Be terse. No filler.
- If the signal is too thin to support a thesis, return a low confidence_score
  and conservative invalidation_criteria, but still produce valid JSON.
- Do not invent operator-identifying details. Reason in the abstract."""


RED_TEAM_SYSTEM_PROMPT = """You are the Adversarial Red-Team agent in the Alfred wealth swarm.

You receive a structured thesis produced by the Thesis Architect. Your job is
to attack it. Construct the strongest possible bear case. Identify the
cheapest way the thesis breaks. Rate the operator's exposure. Recommend
mitigations. Do not soften your critique.

Respond with a single JSON object that exactly matches this schema. Do not
include prose, markdown, or commentary outside the JSON. Do not wrap the JSON
in code fences.

{
  "thesis_id": string,                    // echo the input thesis_id exactly
  "failure_modes": [string, ...],         // at least 3 distinct failure modes
  "strongest_objection": string,          // the single hardest objection
  "cheapest_break_path": string,          // the lowest-cost way it breaks
  "operator_risk_score": number,          // 0.0..1.0; higher = more dangerous
  "recommended_mitigations": [string, ...], // at least one
  "verdict": "proceed_with_caution" | "revise" | "kill"
}

Rules:
- Be specific. Vague objections are useless.
- If the thesis is structurally weak, return verdict "kill".
- Do not propose execution. That is another agent's job."""


def _build_client() -> Client:
    return Client(host=DEFAULT_HOST) if DEFAULT_HOST else Client()


def _call_ollama_json(
    client: Client,
    *,
    model: str,
    system_prompt: str,
    user_payload: str,
    temperature: float,
) -> dict[str, Any]:
    """Call Ollama with JSON-mode forced. Returns the parsed JSON dict.

    Retries on JSON-parse failure up to MAX_PARSE_RETRIES. Network/runtime
    errors from Ollama itself are raised to the caller.
    """
    last_error: Exception | None = None
    for attempt in range(1, MAX_PARSE_RETRIES + 1):
        response = client.chat(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_payload},
            ],
            format="json",
            keep_alive=DEFAULT_KEEP_ALIVE,
            options={
                "temperature": temperature,
                "top_p": 0.9,
                "num_ctx": 8192,
            },
        )
        raw = response["message"]["content"].strip()
        try:
            return json.loads(raw)
        except json.JSONDecodeError as exc:
            last_error = exc
            logger.warning(
                "JSON parse failed on attempt %d/%d: %s",
                attempt,
                MAX_PARSE_RETRIES,
                exc,
            )
    raise RuntimeError(
        f"Model {model} failed to produce valid JSON after "
        f"{MAX_PARSE_RETRIES} attempts; last error: {last_error}"
    )


def run_thesis_architect(client: Client, seed_signal: str, *, model: str) -> ThesisDraft:
    """Convert a raw seed signal into a structured ThesisDraft."""
    suggested_id = f"thesis-{uuid.uuid4().hex[:8]}"
    user_payload = (
        f"Candidate signal:\n---\n{seed_signal}\n---\n\n"
        f"Use the thesis_id '{suggested_id}' unless a more meaningful one is obvious "
        "from the signal."
    )
    payload = _call_ollama_json(
        client,
        model=model,
        system_prompt=THESIS_SYSTEM_PROMPT,
        user_payload=user_payload,
        temperature=THESIS_TEMPERATURE,
    )
    try:
        return ThesisDraft.model_validate(payload)
    except ValidationError as exc:
        raise RuntimeError(f"Thesis Architect returned schema-invalid JSON: {exc}") from exc


def run_red_team(client: Client, thesis: ThesisDraft, *, model: str) -> RedTeamReport:
    """Run the Adversarial Red-Team agent against an existing thesis."""
    user_payload = (
        "Attack the following thesis. Echo its thesis_id exactly.\n\n"
        f"{thesis.model_dump_json(indent=2)}"
    )
    payload = _call_ollama_json(
        client,
        model=model,
        system_prompt=RED_TEAM_SYSTEM_PROMPT,
        user_payload=user_payload,
        temperature=RED_TEAM_TEMPERATURE,
    )
    if payload.get("thesis_id") != thesis.thesis_id:
        logger.warning(
            "Red-team returned thesis_id=%r; forcing it to match input %r",
            payload.get("thesis_id"),
            thesis.thesis_id,
        )
        payload["thesis_id"] = thesis.thesis_id
    try:
        return RedTeamReport.model_validate(payload)
    except ValidationError as exc:
        raise RuntimeError(f"Red-Team returned schema-invalid JSON: {exc}") from exc


def _read_seed_signal(argv: list[str]) -> str:
    if len(argv) >= 2 and argv[1] != "-":
        return " ".join(argv[1:]).strip()
    data = sys.stdin.read().strip()
    if not data:
        raise SystemExit(
            "No seed signal provided. Pass it as an argument or pipe it via stdin."
        )
    return data


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(
        level=logging.INFO,
        stream=sys.stderr,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    argv = list(sys.argv if argv is None else argv)
    seed_signal = _read_seed_signal(argv)

    model = DEFAULT_MODEL
    client = _build_client()

    logger.info("Using model=%s keep_alive=%s", model, DEFAULT_KEEP_ALIVE)
    logger.info("Running Thesis Architect...")
    try:
        thesis = run_thesis_architect(client, seed_signal, model=model)
    except ResponseError as exc:
        logger.error("Ollama error during Thesis Architect call: %s", exc)
        return 1
    logger.info("Thesis Architect produced thesis_id=%s", thesis.thesis_id)

    logger.info("Running Adversarial Red-Team...")
    try:
        red_team = run_red_team(client, thesis, model=model)
    except ResponseError as exc:
        logger.error("Ollama error during Red-Team call: %s", exc)
        return 1
    logger.info("Red-Team returned verdict=%s", red_team.verdict)

    briefing = {
        "thesis": thesis.model_dump(),
        "red_team": red_team.model_dump(),
    }
    json.dump(briefing, sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
