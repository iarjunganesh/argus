"""Generate the new Week 3 cases with the frozen synthetic case design."""

import argparse
import asyncio
import json
from pathlib import Path
from random import Random

from argus.agents.compliance.agent import prepare
from argus.agents.orchestrator.agent import compliance_payload
from argus.data_plane import configured_backend, get_data_plane
from argus.findings import POLICY_VERSION
from argus.study import cases
from argus.study.reference import case_reference

SEED = 20261128
ID_OFFSET = 3


def generate_cases() -> list[cases.StudyCase]:
    rng = Random(SEED)  # noqa: S311 - reproduce the pre-registered synthetic case set
    result = []
    for stratum in cases.STRATA:
        tuning = rng.randrange(3)
        for variant, jurisdiction in enumerate(rng.sample(cases.JURISDICTIONS, 3)):
            case_id = f"{stratum}-{variant + ID_OFFSET + 1:02}"
            entity_type = "individual" if stratum in ("S1", "S2") and variant == 1 else "corporate"
            request = {
                "entity_name": f"ARGUS Synthetic Study {case_id}",
                "entity_type": entity_type,
                "jurisdiction": jurisdiction,
            }
            responses = cases._responses(case_id, stratum, variant, entity_type)
            result.append(
                cases.StudyCase(
                    case_id=case_id,
                    stratum=stratum,
                    split="tuning" if variant == tuning else "held-out",
                    request=request,
                    payload=compliance_payload(request, responses),
                )
            )
    return result


async def build_case_set() -> dict:
    if configured_backend() != "local" or get_data_plane().backend != "local":
        raise RuntimeError("Confirmatory references require the local data plane.")
    rows = []
    for case in generate_cases():
        prepared = await prepare(case.payload, case.case_id)
        rows.append(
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
        "generator_version": cases.GENERATOR_VERSION,
        "policy_version": POLICY_VERSION,
        "design": "confirmatory",
        "id_offset": ID_OFFSET,
        "cases": rows,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args(argv)
    case_set = asyncio.run(build_case_set())
    with args.out.open("x", encoding="utf-8", newline="\n") as output:
        json.dump(case_set, output, ensure_ascii=False, indent=2, sort_keys=True)
        output.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
