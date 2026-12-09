"""Arm B shares the analyst instructions and limits its case input to bounded facts."""

from dataclasses import replace

from argus.agents.compliance.agent import prepare
from argus.study.cases import generate_cases


async def test_minimised_prompt_changes_only_the_entity_label_and_case_findings():
    from argus.study.minimised import minimised_request

    for case in generate_cases():
        if case.split != "tuning":
            continue
        prepared = await prepare(case.payload, case.case_id)
        raw = prepared.analyst_request().prompt
        minimal = minimised_request(prepared)
        assert case.request["entity_name"] not in minimal.prompt
        prefix, body = minimal.prompt.split("\nKey findings identified:\n", 1)
        rows, suffix = body.split("\nRegulatory rules triggered:\n", 1)
        assert suffix == raw.split("\nRegulatory rules triggered:\n", 1)[1]
        assert prefix == raw.split("\nKey findings identified:\n", 1)[0].replace(
            f"{case.request['entity_name']} ", ""
        )
        by_id = {finding.id: finding for finding in prepared.records.findings}
        assert set(minimal.finding_ids) == set(by_id)
        assert all(finding_id not in minimal.prompt for finding_id in by_id)
        assert all(evidence_id not in minimal.prompt for evidence_id in prepared.records.evidence)
        for row, finding_id in zip(rows.splitlines(), minimal.finding_ids, strict=True):
            finding = by_id[finding_id]
            assert row == (
                f"- category={finding.category}; kind={finding.kind}; scope={finding.scope}; "
                f"value={finding.value}; uncertainty={finding.uncertainty}; "
                f"review_status={finding.review_status}"
            )
        assert "ARGUS Synthetic PEP Listing" not in minimal.prompt
        assert "ARGUS Synthetic Owner" not in minimal.prompt
        assert "study_fixture" not in minimal.prompt


async def test_minimised_order_is_stable_and_presence_exposes_the_raw_cap():
    from argus.study.minimised import minimised_request

    case = next(
        case for case in generate_cases() if case.stratum == "S8" and case.split == "tuning"
    )
    prepared = await prepare(case.payload, case.case_id)
    original = minimised_request(prepared)
    records = prepared.records.model_copy(update={"findings": prepared.records.findings[::-1]})
    assert minimised_request(replace(prepared, records=records)) == original
    assert len(original.required_fact_presence) == 7
    assert sum(presence["A"] for presence in original.required_fact_presence.values()) == 5
    assert all(presence["B"] for presence in original.required_fact_presence.values())
