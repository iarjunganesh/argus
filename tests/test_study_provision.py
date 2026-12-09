"""Provision is computed from the request's visible facts, away from instruction text."""

from copy import deepcopy

import pytest


def sample(arm, scope="sanctions", uncertainty="potential", summary="Potential sanctions match"):
    fact = {
        "id": "fact-1",
        "kind": "sanctions_match",
        "scope": scope,
        "uncertainty": uncertainty,
        "summary": summary,
    }
    case = {"case_id": "S4-01", "reference": {"required_facts": [fact]}}
    line = (
        summary
        if arm == "A"
        else (
            "- category=screening; kind=sanctions_match; scope=sanctions; value=True; "
            "uncertainty=potential; review_status=pending"
        )
    )
    record = {
        "item": {"case_id": "S4-01", "arm": arm},
        "request": {
            "messages": [
                {
                    "content": (
                        "Entity: customer\nKey findings identified:\n"
                        f"- {line.removeprefix('- ')}\n\n"
                        "Regulatory rules triggered:\n- No triggers\n\n"
                        "Write exactly three sentences. Review pending."
                    )
                }
            ]
        },
        "finding_ids": [] if arm == "A" else ["fact-1"],
        "required_fact_presence": {"fact-1": {"A": True, "B": True}},
        "input_exposure": [],
    }
    return case, record


def test_uncertainty_and_review_are_independent_of_visible_fact():
    from argus.study.provision import input_provision

    case, raw = sample("A")
    _, bounded = sample("B")
    rows = input_provision([case], [raw, bounded, {"item": {"arm": "C"}}])
    assert [row["facts"][0]["fact_provided"] for row in rows] == [True, True]
    assert [row["facts"][0]["uncertainty_provided"] for row in rows] == [True, True]
    assert [row["review_status_provided"] for row in rows] == [False, True]
    assert rows[0]["facts"][0]["uncertainty_rule"] == "displayed potential qualifier"


def test_repeats_must_keep_the_same_provisioned_content():
    from argus.study.provision import input_provision

    case, raw = sample("A")
    changed = deepcopy(raw)
    changed["request"]["messages"][0]["content"] += "changed"
    with pytest.raises(ValueError, match="repeated request"):
        input_provision([case], [raw, changed])


def test_saved_presence_cannot_override_the_actual_display():
    from argus.study.provision import input_provision

    case, raw = sample("A")
    raw["required_fact_presence"]["fact-1"]["A"] = False
    with pytest.raises(ValueError, match="presence"):
        input_provision([case], [raw])


@pytest.mark.parametrize(
    ("shown", "arm", "scope", "uncertainty", "line", "header", "expected"),
    [
        (False, "A", "sanctions", "unknown", "missing evidence", "", None),
        (True, "A", "person", "observed", "", "", None),
        (True, "B", "person", "unknown", "uncertainty=observed", "", None),
        (
            True,
            "A",
            "person",
            "unknown",
            "missing evidence",
            "",
            "displayed missing assessment qualifier",
        ),
        (
            True,
            "A",
            "sanctions",
            "unknown",
            "did not run",
            "",
            "displayed missing assessment qualifier",
        ),
        (True, "A", "person", "unknown", "", "", None),
        (True, "A", "sanctions", "potential", "", "", None),
        (
            True,
            "A",
            "sanctions",
            "potential",
            "",
            "sanctions screening: potential match",
            "explicit sanctions status header",
        ),
        (
            True,
            "A",
            "sanctions",
            "unknown",
            "",
            "sanctions screening: did not run",
            "explicit sanctions status header",
        ),
    ],
)
def test_only_visible_qualifiers_count(shown, arm, scope, uncertainty, line, header, expected):
    from argus.study.provision import _qualifier

    assert (
        _qualifier({"scope": scope, "uncertainty": uncertainty}, shown, arm, line, header)
        == expected
    )


def test_configurations_normalise_exact_strings_without_merging_other_content():
    from argus.study.provision import configurations

    cases, requests = [], []
    for case_id, split, arm, jurisdiction, entity in (
        ("S1-01", "held-out", "A", "NL", "first customer"),
        ("S1-02", "held-out", "A", "SE", "second customer"),
        ("S1-01", "held-out", "B", "NL", "bounded customer"),
        ("S1-03", "tuning", "A", "SE", "tuning customer"),
    ):
        case, row = sample(arm)
        case.update(case_id=case_id, split=split, payload={"jurisdiction": jurisdiction})
        row["item"]["case_id"] = case_id
        row["request"]["messages"] = [
            {"content": f"Entity: {entity} (jurisdiction: {jurisdiction})"}
        ]
        row["input_exposure"] = [
            {"exact": True, "text": entity},
            {"exact": False, "text": "Entity"},
        ]
        cases.append(case)
        requests.append(row)

    groups = configurations(cases, [*requests, requests[0]])
    assert list(groups["A"].values()) == [["S1-01", "S1-02"]]
    assert list(groups["B"].values()) == [["S1-01"]]
    assert groups["A"].keys() == groups["B"].keys()
