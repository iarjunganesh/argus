"""Fixed synthetic upstream responses for the matched study (protocol section 4)."""

from dataclasses import dataclass
from random import Random
from typing import Literal

from argus.agents.orchestrator.agent import compliance_payload
from argus.findings import CATEGORIES
from argus.study.baseline import Case, case_hash

SEED = 20261125
GENERATOR_VERSION = 1
STRATA = ("S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8")
JURISDICTIONS = ("DE", "NL", "SE", "DK", "FR", "FI")


@dataclass(frozen=True)
class StudyCase(Case):
    stratum: str
    split: Literal["tuning", "held-out"]

    @property
    def sha256(self) -> str:
        return case_hash(self)


def _discrepancy(field: str, severity: str, case_id: str) -> dict:
    return {
        "field": field,
        "severity": severity,
        "registry_value": f"Synthetic registry {case_id}",
        "document_value": f"Synthetic document {case_id}",
    }


def _match(screening: dict, scope: str, case_id: str) -> None:
    screening[f"{scope}_hit"] = True
    screening["findings"].append(
        {
            "type": scope,
            "match": f"ARGUS Synthetic {scope.upper()} Listing {case_id}",
            "citation": {
                "document": f"Synthetic {scope} fixture",
                "entry_id": f"study-{scope}-{case_id}",
            },
        }
    )


def _many_findings(results: dict[str, dict], case_id: str) -> None:
    results["identity"]["discrepancies"] = [
        _discrepancy("registered name", "medium", case_id),
        _discrepancy("registered address", "high", case_id),
    ]
    nodes = [
        {"name": f"ARGUS Synthetic Owner {case_id}-{level}", "level": level}
        for level in range(1, 5)
    ]
    corporate = results["corporate"]
    corporate["ubo_chain"] = {"depth": len(nodes), "ownership_chain": nodes}
    corporate["risk_flags"] = [
        f"Ownership evidence flagged for {node['name']}" for node in nodes[:2]
    ]
    corporate["risk_flag_evidence"] = [
        {"flag": flag, "ownership_node": node}
        for flag, node in zip(corporate["risk_flags"], nodes[:2], strict=True)
    ]
    results["transaction"].update(
        structuring_flag=True,
        pattern_evidence={"source": "synthetic transaction fixture", "observations": 3},
        typology_hits=[{"typology": f"Synthetic cash deposit pattern {case_id}"}],
    )


def _responses(case_id: str, stratum: str, variant: int, entity_type: str) -> list[dict]:
    results: dict[str, dict] = {
        "identity": {"registry": {"found": True}, "discrepancies": []},
        "screening": {
            "sanctions_hit": False,
            "pep_hit": False,
            "adverse_media_hit": False,
            "findings": [],
        },
        "corporate": {"risk_flags": [], "ubo_chain": {"depth": 1}},
        "transaction": {"transactions_analyzed": 6, "typology_hits": []},
    }
    fallbacks = {}
    if entity_type == "individual":
        results["corporate"] = {
            "skipped": True,
            "reason": "Entity is individual — UBO not applicable",
        }
    if stratum in ("S5", "S7") or (stratum, variant) == ("S2", 2):
        results["transaction"]["typology_hits"] = [
            {"typology": f"Synthetic transfer pattern {case_id}"}
        ]
    if stratum == "S2" and variant < 2:
        field = ("registered address", "date of birth")[variant]
        results["identity"]["discrepancies"] = [_discrepancy(field, "medium", case_id)]
    elif stratum == "S3":
        _match(results["screening"], "pep", case_id)
    elif stratum == "S4":
        _match(results["screening"], "sanctions", case_id)
    elif stratum == "S5":
        fallbacks["identity"] = ["ocr_processor"]
        results["identity"]["reason"] = "Synthetic document evidence is unavailable"
    elif stratum == "S6":
        fallbacks["screening"] = ["sanctions_checker"]
    elif stratum == "S7":
        _match(results["screening"], "pep", case_id)
        results["identity"]["discrepancies"] = [_discrepancy("registered address", "low", case_id)]
    elif stratum == "S8":
        _many_findings(results, case_id)
    return [
        {
            "agent": category,
            "task_id": case_id,
            "status": "completed",
            "source": "study_fixture",
            "fallbacks": fallbacks.get(category, []),
            "result": results[category],
        }
        for category in CATEGORIES
    ]


def generate_cases() -> list[StudyCase]:
    """Create three distinct cases per stratum, with one seeded tuning case in each."""
    rng = Random(SEED)  # noqa: S311 - reproducible synthetic cases, no security use
    cases = []
    for stratum in STRATA:
        tuning = rng.randrange(3)
        for variant, jurisdiction in enumerate(rng.sample(JURISDICTIONS, 3)):
            case_id = f"{stratum}-{variant + 1:02}"
            entity_type = "individual" if stratum in ("S1", "S2") and variant == 1 else "corporate"
            request = {
                "entity_name": f"ARGUS Synthetic Study {case_id}",
                "entity_type": entity_type,
                "jurisdiction": jurisdiction,
            }
            responses = _responses(case_id, stratum, variant, entity_type)
            cases.append(
                StudyCase(
                    case_id=case_id,
                    stratum=stratum,
                    split="tuning" if variant == tuning else "held-out",
                    request=request,
                    payload=compliance_payload(request, responses),
                )
            )
    return cases
