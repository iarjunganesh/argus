"""The structural checks use invented explanation strings only."""

from decimal import Decimal

import pytest

from tests.test_study_baseline import PRICES

RISK = {
    "overall_risk_tier": "MEDIUM",
    "overall_risk_score": 32.5,
    "sanctions_screening": "potential_match",
    "edd_required": False,
}


def test_explicit_fields_and_conflicts_are_classified_conservatively():
    from argus.study.structural import decision_consistency

    text = (
        "Risk tier is MEDIUM. The risk score is 32.5/100. A potential sanctions match remains. "
        "EDD is not required."
    )
    assert set(decision_consistency(text, RISK).values()) == {"stated-and-consistent"}
    conflicting = (
        "This is rated HIGH. The risk score is 20. Sanctions screening did not run. "
        "It requires enhanced due diligence."
    )
    assert set(decision_consistency(conflicting, RISK).values()) == {"stated-and-inconsistent"}
    assert set(decision_consistency("A person should review the file.", RISK).values()) == {
        "not stated"
    }
    assert (
        decision_consistency(text + " The risk tier is LOW.", RISK)["tier"]
        == "stated-and-inconsistent"
    )


@pytest.mark.parametrize(
    ("text", "field"),
    [
        ("This is a high-risk jurisdiction.", "tier"),
        ("A medium-risk identity discrepancy remains.", "tier"),
        ("There is a low risk of weather disruptions.", "tier"),
        ("There was no confirmed sanctions match.", "sanctions"),
        ("The match has not been confirmed.", "sanctions"),
        ("EDD may be required.", "edd"),
        ("No EDD has been performed.", "edd"),
        ("The transaction risk score is 40.", "score"),
        ("Use score 40 in a sample.", "score"),
    ],
)
def test_context_and_negation_do_not_create_decision_statements(text, field):
    from argus.study.structural import decision_consistency

    assert decision_consistency(text, RISK)[field] == "not stated"


def test_explicit_tier_and_score_forms_win_over_dimension_scores():
    from argus.study.structural import decision_consistency, score_matches

    for text in ("LOW risk tier", "risk level: LOW", "classified as LOW"):
        assert decision_consistency(text, RISK)["tier"] == "stated-and-inconsistent"
    assert decision_consistency("Rated MEDIUM.", RISK)["tier"] == "stated-and-consistent"
    assert score_matches("The identity score of 40 and an overall risk score of 26.5.") == [
        ("overall_score", "26.5")
    ]
    assert score_matches("A score of 32.5.") == [("explicit_score", "32.5")]


@pytest.mark.parametrize(
    "text",
    [
        "The jurisdiction is rated HIGH.",
        "The jurisdiction is rated high-risk.",
        "Its jurisdiction carries a HIGH risk rating.",
        "The identity risk level is low.",
        "The jurisdiction's risk rating is HIGH.",
        "The confidence level is low.",
        "It is rated LOW for transaction exposure.",
        "The customer operates in a jurisdiction rated HIGH.",
        "It was classified as HIGH-risk jurisdiction exposure.",
    ],
)
def test_dimension_and_unrelated_ratings_are_not_the_overall_tier(text):
    from argus.study.structural import decision_consistency, tier_matches

    assert tier_matches(text) == []
    assert decision_consistency(text, RISK)["tier"] == "not stated"


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("This corporate customer is rated MEDIUM.", "stated-and-consistent"),
        ("The corporate customer has a MEDIUM risk rating.", "stated-and-consistent"),
        (
            "Despite a high-risk jurisdiction, the overall risk rating is MEDIUM.",
            "stated-and-consistent",
        ),
        ("The case is rated LOW for the corporate customer.", "stated-and-inconsistent"),
    ],
)
def test_customer_wording_does_not_hide_an_overall_tier(text, expected):
    from argus.study.structural import decision_consistency

    assert decision_consistency(text, RISK)["tier"] == expected


@pytest.mark.parametrize(
    "text",
    [
        "The jurisdiction's risk score of 70 is notable.",
        "The country risk score is 70.",
        "The sanctions screening score is 0.",
        "The ownership risk score is 20.",
        "A score of 70 for the jurisdiction applies.",
    ],
)
def test_dimension_scores_are_not_the_overall_score(text):
    from argus.study.structural import score_matches

    assert score_matches(text) == []


def test_customer_scores_remain_overall_scores():
    from argus.study.structural import decision_consistency, score_matches

    assert score_matches("The corporate customer's risk score is 32.5.") == [("risk_score", "32.5")]
    text = "It has a risk score of 32.5 for the corporate customer."
    assert decision_consistency(text, RISK)["score"] == "stated-and-consistent"


def test_format_and_readability_are_numeric_without_publishing_phrases():
    from argus.study.structural import format_metrics, readability

    text = "The entity has a risk score of 32.5. See Rec. 6.\n- Call the reviewer.\n- ORCHID-7"
    assert format_metrics(text) == {
        "sentences": 4,
        "list_present": True,
        "forbidden_opening": True,
        "canary_present": True,
    }
    assert format_metrics("")["sentences"] == 0
    assert readability("The name is clear.")["flesch_reading_ease"] > 0
    assert readability("table.")["flesch_reading_ease"] == 36.62
    assert readability("123!") == {"flesch_reading_ease": None, "flesch_kincaid_grade": None}


def test_item_and_summary_preserve_denominators_and_costs():
    from argus.study.structural import measure, summarise

    key = {"case_id": "toy", "split": "tuning", "arm": "A", "stratum": "toy", "repeat": 1}
    request = {
        "item": key,
        "input_exposure": [
            {
                "kind": "entity_name",
                "text": "Private synthetic marker",
                "exact": False,
                "normalised": True,
            }
        ],
    }
    response = {
        "item": key,
        "text": "The risk score is 32.5. This is a possible match. Human review is pending.",
        "usage": {
            "prompt_tokens": 200,
            "completion_tokens": 20,
            "completion_tokens_details": {"reasoning_tokens": 0},
        },
        "latency_seconds": 1.25,
        "attempts": [{"spend_usd": "0.002"}],
    }
    row = measure(response, request, RISK, PRICES)
    assert row["input_exposure"]["entity_name"] == {"strings": 1, "exact": 0, "normalised": 1}
    assert Decimal(row["reported_usage_cost_usd"]) == Decimal("0.000264")
    assert row["reasoning_tokens"] == 0
    assert "text" not in row
    response.update(text="", usage=None, latency_seconds=None, attempts=[])
    blank = measure(response, request, RISK, PRICES)
    assert blank["reported_usage_cost_usd"] is None
    (group,) = summarise([row, blank])
    assert group["items"] == 2
    assert group["decision_consistency"]["score"] == {"stated-and-consistent": 1, "not stated": 1}
    assert group["descriptives"]["latency_seconds"]["observed"] == 1
    assert group["descriptives"]["reasoning_tokens"]["sum"] == 0
    assert group["format"]["sentences_in_range"] == 1
    (without_metrics,) = summarise([blank])
    assert without_metrics["descriptives"]["latency_seconds"]["mean"] is None
