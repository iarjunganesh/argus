"""The arm B prompt and its saved fact mapping (protocol section 5)."""

from dataclasses import dataclass

from argus.agents.compliance.agent import Prepared
from argus.agents.compliance.tools.explain_decision import MAX_DISPLAY_FINDINGS, analyst_prompt
from argus.findings import Finding
from argus.study.reference import required_findings


@dataclass(frozen=True)
class MinimisedRequest:
    prompt: str
    # Metadata for the saved request. Only the prompt goes to the model.
    finding_ids: tuple[str, ...]
    required_fact_presence: dict[str, dict[str, bool]]


def _line(finding: Finding) -> str:
    return (
        f"- category={finding.category}; kind={finding.kind}; scope={finding.scope}; "
        f"value={finding.value}; uncertainty={finding.uncertainty}; "
        f"review_status={finding.review_status}"
    )


def minimised_request(prepared: Prepared) -> MinimisedRequest:
    """Reuse the analyst template with one bounded line per finding, including assessments."""
    rows = sorted((_line(finding), finding.id) for finding in prepared.records.findings)
    entity_label = f"({prepared.entity['type']}, jurisdiction: {prepared.entity['jurisdiction']})"
    prompt = analyst_prompt(
        entity_label,
        prepared.decision.risk_summary,
        prepared.decision.dimension_scores,
        "\n".join(line for line, _ in rows),
        prepared.triggers,
    )
    raw_summaries = set(prepared.display_findings[:MAX_DISPLAY_FINDINGS])
    presence = {
        finding.id: {"A": finding.summary in raw_summaries, "B": True}
        for finding in required_findings(prepared)
    }
    return MinimisedRequest(prompt, tuple(finding_id for _, finding_id in rows), presence)
