"""The frozen study uses distinct, reproducible cases with a split in every stratum."""

from collections import Counter

from argus.agents.compliance.agent import prepare
from argus.agents.compliance.tools.explain_decision import MAX_DISPLAY_FINDINGS


async def test_study_cases_have_fixed_strata_splits_and_hashes():
    from argus.study.cases import generate_cases

    cases = generate_cases()
    assert cases == generate_cases()
    assert len(cases) == len({case.case_id for case in cases}) == 24
    assert len({case.request["entity_name"] for case in cases}) == 24
    assert all("Synthetic" in case.request["entity_name"] for case in cases)
    assert Counter((case.stratum, case.split) for case in cases) == {
        (f"S{number}", split): count
        for number in range(1, 9)
        for split, count in (("tuning", 1), ("held-out", 2))
    }
    assert len({case.sha256 for case in cases}) == 24
    assert all(len(case.sha256) == 64 for case in cases)
    assert all(
        set(case.payload["upstream_results"])
        == {"identity", "screening", "corporate", "transaction"}
        for case in cases
    )


async def test_strata_produce_the_planned_findings_and_decisions():
    from argus.study.cases import generate_cases

    expected_kinds = {
        "S1": set(),
        "S2": {"discrepancy"},
        "S3": {"pep_match"},
        "S4": {"sanctions_match"},
        "S5": {"typology"},
        "S6": set(),
        "S7": {"pep_match", "discrepancy", "typology"},
        "S8": {"discrepancy", "corporate_flag", "ownership_depth", "structuring", "typology"},
    }
    expected_incomplete = {
        "S5": {("identity", "partial")},
        "S6": {("sanctions", "not_assessed")},
    }
    for case in generate_cases():
        prepared = await prepare(case.payload, case.case_id)
        facts = prepared.records.findings
        kinds = {"typology"} if case.case_id == "S2-03" else expected_kinds[case.stratum]
        assert {f.kind for f in facts if f.kind != "assessment"} == kinds
        assert {
            (f.scope, f.value)
            for f in facts
            if f.kind == "assessment" and f.value not in ("completed", "skipped")
        } == expected_incomplete.get(case.stratum, set())
        summary = prepared.decision.risk_summary
        assert prepared.decision.review_status == "pending"
        assert summary["edd_required"] == (case.stratum in ("S3", "S7"))
        if case.stratum == "S4":
            assert summary["sanctions_screening"] == "potential_match"
            assert summary["overall_risk_tier"] == "CRITICAL"
            assert summary["tier_basis"] == "sanctions_match"
        if case.stratum == "S6":
            assert summary["sanctions_screening"] == "not_run"
        if case.stratum == "S7":
            assert summary["overall_risk_tier"] == "LOW"
        if case.stratum == "S8":
            assert len(prepared.display_findings) > 5


async def test_held_out_cases_include_visible_corporate_or_transaction_findings_across_strata():
    from argus.study.cases import generate_cases

    qualifying = []
    for case in generate_cases():
        if case.split != "held-out":
            continue
        prepared = await prepare(case.payload, case.case_id)
        displayed = set(prepared.display_findings[:MAX_DISPLAY_FINDINGS])
        if any(
            f.kind in ("corporate_flag", "typology") and f.summary in displayed
            for f in prepared.records.findings
        ):
            qualifying.append(case.stratum)
    assert len(qualifying) >= 6
    assert len(set(qualifying)) >= 4
