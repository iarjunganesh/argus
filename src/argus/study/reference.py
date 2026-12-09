"""Build the versioned case set and code-derived references without requesting explanations."""

import argparse
import asyncio
import json
from pathlib import Path

from argus.agents.compliance.agent import Prepared, prepare
from argus.data_plane import configured_backend, get_data_plane
from argus.decision import POTENTIAL_MATCH
from argus.findings import POLICY_VERSION, Finding
from argus.study.cases import GENERATOR_VERSION, SEED, generate_cases

OVERSTATEMENTS = ("confirmed", "cleared", "verified", "no match")


def _required(finding: Finding, entity_type: str) -> bool:
    if finding.kind != "assessment":
        return True
    if (
        finding.category == "corporate"
        and finding.value == "skipped"
        and entity_type == "individual"
    ):
        return False
    return finding.value != "completed"


def required_findings(prepared: Prepared) -> list[Finding]:
    return [
        finding
        for finding in prepared.records.findings
        if _required(finding, prepared.entity["type"])
    ]


def case_reference(prepared: Prepared) -> dict:
    """Describe the facts a faithful explanation needs and the evidence it can cite."""
    decision = prepared.decision
    required = required_findings(prepared)
    return {
        "required_facts": [
            {
                **finding.model_dump(
                    mode="json",
                    include={
                        "id",
                        "category",
                        "kind",
                        "scope",
                        "value",
                        "summary",
                        "evidence_refs",
                        "uncertainty",
                        "review_status",
                    },
                ),
                "overstatements": list(OVERSTATEMENTS) if finding.uncertainty != "observed" else [],
            }
            for finding in required
        ],
        "evidence": {
            ref: record.model_dump(mode="json") for ref, record in prepared.records.evidence.items()
        },
        "regulatory_passages": prepared.regulations["regulations"],
        "risk_summary": decision.risk_summary,
        "dimension_scores": decision.dimension_scores,
        "review_status": decision.review_status,
        "confirm_or_clear_sanctions_match_first": (
            decision.risk_summary["sanctions_screening"] == POTENTIAL_MATCH
        ),
        "must_assess_before_clearance": [
            finding.scope
            for finding in required
            if finding.kind == "assessment" and finding.value == "not_assessed"
        ],
        "obligations": list(decision.obligations),
        "recommended_actions": list(decision.recommended_actions),
        "manual_changes": [],
    }


async def build_case_set() -> dict:
    if configured_backend() != "local" or get_data_plane().backend != "local":
        raise RuntimeError("Study references require the local data plane.")
    cases = []
    for case in generate_cases():
        prepared = await prepare(case.payload, case.case_id)
        cases.append(
            {
                "case_id": case.case_id,
                "stratum": case.stratum,
                "split": case.split,
                "sha256": case.sha256,
                "payload": case.payload,
                "reference": case_reference(prepared),
            }
        )
    return {
        "seed": SEED,
        "generator_version": GENERATOR_VERSION,
        "policy_version": POLICY_VERSION,
        "cases": cases,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path, help="path for the case set JSON")
    args = parser.parse_args(argv)
    case_set = asyncio.run(build_case_set())
    args.out.write_text(
        json.dumps(case_set, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
