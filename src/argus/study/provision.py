"""Measure provision from the saved prompts, independently of model answers."""

import hashlib
import re
from collections import defaultdict


def distinct_requests(requests: list[dict]) -> dict[tuple[str, str], dict]:
    by_case: dict[tuple[str, str], dict] = {}
    for row in requests:
        item = row["item"]
        if item["arm"] == "C":
            continue
        key = item["case_id"], item["arm"]
        body = {field: value for field, value in row.items() if field != "item"}
        if by_case.setdefault(key, body) != body:
            raise ValueError(f"A repeated request differs for {key}.")
    return by_case


def _qualifier(fact: dict, shown: bool, arm: str, line: str, header: str) -> str | None:
    if not shown or fact["uncertainty"] not in ("potential", "unknown"):
        return None
    if arm == "B":
        return "typed uncertainty field" if f"uncertainty={fact['uncertainty']}" in line else None
    line = line.casefold()
    if "potential" in line:
        return "displayed potential qualifier"
    if "missing evidence" in line or "did not run" in line:
        return "displayed missing assessment qualifier"
    if fact["scope"] == "sanctions" and (
        "sanctions screening: potential match" in header
        or "sanctions screening: did not run" in header
    ):
        return "explicit sanctions status header"
    return None


def input_provision(cases: list[dict], requests: list[dict]) -> list[dict]:
    lookup = {case["case_id"]: case for case in cases}
    result = []
    for (case_id, arm), row in distinct_requests(requests).items():
        prompt = row["request"]["messages"][0]["content"]
        case_data = prompt.split("Entity:", 1)[1].split("\nWrite exactly", 1)[0]
        header, findings = case_data.split("Key findings identified:\n", 1)
        lines = findings.split("\n\nRegulatory rules triggered:", 1)[0].splitlines()
        summaries = {line.removeprefix("- ") for line in lines}
        typed = dict(zip(row["finding_ids"], lines, strict=True)) if arm == "B" else {}
        facts = []
        for fact in lookup[case_id]["reference"]["required_facts"]:
            identifier = fact["id"]
            provided = identifier in typed if arm == "B" else fact["summary"] in summaries
            if provided != row["required_fact_presence"][identifier][arm]:
                raise ValueError(f"Saved presence differs from the prompt for {case_id} {arm}.")
            rule = _qualifier(
                fact, provided, arm, typed.get(identifier, fact["summary"]), header.casefold()
            )
            facts.append(
                {
                    "fact_id": identifier,
                    "kind": fact["kind"],
                    "uncertainty": fact["uncertainty"],
                    "fact_provided": provided,
                    "uncertainty_provided": rule is not None,
                    "uncertainty_rule": rule,
                }
            )
        result.append(
            {
                "case_id": case_id,
                "arm": arm,
                "facts": facts,
                "review_status_provided": bool(
                    re.search(r"\b(?:review|pending)\b", case_data, re.I)
                ),
                "cleared_by_a_person_present": "cleared by a person" in case_data.casefold(),
            }
        )
    return result


def configurations(cases: list[dict], requests: list[dict]) -> dict[str, dict[str, list[str]]]:
    """Group held-out prompts after neutralising jurisdiction and observed case strings."""
    held_out = {case["case_id"]: case for case in cases if case["split"] == "held-out"}
    groups: dict[str, dict[str, list[str]]] = {"A": defaultdict(list), "B": defaultdict(list)}
    for (case_id, arm), row in distinct_requests(requests).items():
        if case_id not in held_out:
            continue
        text = row["request"]["messages"][0]["content"]
        replacements = {
            exposure["text"]: "[case string]"
            for exposure in row["input_exposure"]
            if exposure["exact"]
        }
        # Preserve the rest of the prompt when the jurisdiction code is also an English token.
        jurisdiction = held_out[case_id]["payload"]["jurisdiction"]
        text = text.replace(f"jurisdiction: {jurisdiction})", "jurisdiction: [code])", 1)
        for string in sorted(replacements, key=lambda s: (-len(s), s)):
            text = text.replace(string, replacements[string])
        digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
        groups[arm][digest].append(case_id)
    return groups
