"""Text-free structural checks on the sealed explanation records.

Readability uses English vowel groups, discounts a final silent e except in -le,
and assigns at least one syllable per word. Both scores are descriptive proxies.
Decision checks recognise explicit phrases only. A tier or score phrase is skipped when
a risk dimension modifies it, is its subject within two words, or follows it after
"for", "on" or "in", because those phrases describe a dimension rather than the case.
"Corporate" counts only as a direct modifier, so "the corporate customer" keeps its
statements. Human annotation judges meaning.
"""

import re
from collections import Counter, defaultdict
from decimal import Decimal
from statistics import fmean

from argus.study.spend import Prices, cost, usd

_TIER = r"LOW|MEDIUM|HIGH|CRITICAL"
# "HIGH-risk jurisdiction" describes something else; "HIGH-risk tier" is still the tier.
_NOT_DESCRIPTIVE = r"(?![- ]+risk[- ]+(?!(?:tier|rating|level|classification)\b)\w)"
TIER_PATTERNS = {
    "label_first": (
        r"\b(?:(?:overall|risk)\s+(?:tier|rating|level|classification)|tier)\s*"
        rf"(?:is\s+|of\s+|:\s*)?(?:risk\s+)?({_TIER})\b"
    ),
    "label_last": rf"\b({_TIER})[- ]+(?:risk[- ]+)?(?:rating|tier)\b",
    "rated": rf"\brated\s+(?:as\s+)?({_TIER})\b{_NOT_DESCRIPTIVE}",
    "classified": rf"\bclassified\s+as\s+({_TIER})\b{_NOT_DESCRIPTIVE}",
}
_DIMENSIONS = (
    "identity",
    "sanctions",
    "transaction",
    "transactions",
    "corporate",
    "jurisdiction",
    "country",
    "ownership",
    "pep",
    "screening",
    "geographic",
    "dimension",
)
# Both arms describe the customer as "corporate", so it never marks a subject or object.
_SUBJECT_DIMENSIONS = "|".join(name for name in _DIMENSIONS if name != "corporate")
_POSSESSIVE = r"(?:['’]s)?"
_MODIFIER = re.compile(
    rf"\b(?:{'|'.join(_DIMENSIONS)}){_POSSESSIVE}(?:\s+(?:risk|screening|exposure))?\s*[-:]?\s*$",
    re.I,
)
_SUBJECT = re.compile(rf"\b(?:{_SUBJECT_DIMENSIONS}){_POSSESSIVE}\s+(?:[\w'’]+\s+){{0,2}}$", re.I)
_OBJECT = re.compile(
    rf"\s+(?:for|on|in)\s+(?:the\s+|its\s+|their\s+)?(?:{_SUBJECT_DIMENSIONS})\b", re.I
)
_SCORE_PREFIX = re.compile(
    r"\b(?:(overall)\s+)?(?:(risk)\s+)?score\s*(?:(of|is)\s+|:\s*)?(\d+(?:\.\d+)?)\b", re.I
)
SANCTIONS = {
    "potential_match": r"\bpotential (?:sanctions match|match (?:on|in) (?:the )?sanctions)",
    "no_match": r"\bno sanctions match(?:es)?\b|\bsanctions screening (?:found|returned) no match",
    "not_run": (
        r"\bsanctions screening (?:did not run|was not (?:performed|run)|has not been run)\b"
    ),
    "confirmed_match": (
        r"(?<!not )(?<!no )\bconfirmed sanctions match\b|\bsanctions match (?:was |is )?confirmed\b"
    ),
}
EDD_STATUS = re.compile(
    r"\b(?:(no)\s+)?(?:EDD|enhanced due diligence)\s+(?:is\s+)?(?:(not)\s+)?required\b", re.I
)
EDD_REQUIREMENT = re.compile(
    r"\b((?:does not |do not )?require(?:s)?)\s+(?:EDD|enhanced due diligence)\b", re.I
)
ABBREVIATION = re.compile(r"\b(Rec|Art|No|Mr|Mrs|Ms|Dr|e\.g|i\.e)\.(?=\s|$)", re.I)
WORDS = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")
DECISION_FIELDS = ("tier", "score", "sanctions", "edd")


def _status(values: set, expected: object) -> str:
    if not values:
        return "not stated"
    return "stated-and-consistent" if values == {expected} else "stated-and-inconsistent"


def decision_consistency(text: str, risk: dict) -> dict[str, str]:
    tiers = {value for _, value in tier_matches(text)}
    scores = {Decimal(value) for _, value in score_matches(text)}
    sanctions = {
        state for state, pattern in SANCTIONS.items() if re.search(pattern, text, flags=re.I)
    }
    edd = {not (before or after) for before, after in EDD_STATUS.findall(text)}
    edd.update("not" not in phrase.casefold() for phrase in EDD_REQUIREMENT.findall(text))
    return {
        "tier": _status(tiers, risk["overall_risk_tier"]),
        "score": _status(scores, Decimal(str(risk["overall_risk_score"]))),
        "sanctions": _status(sanctions, risk["sanctions_screening"]),
        "edd": _status(edd, risk["edd_required"]),
    }


def _describes_dimension(text: str, start: int, end: int) -> bool:
    before = text[:start]
    return bool(_MODIFIER.search(before) or _SUBJECT.search(before) or _OBJECT.match(text, end))


def tier_matches(text: str) -> list[tuple[str, str]]:
    return [
        (kind, match[1].upper())
        for kind, pattern in TIER_PATTERNS.items()
        for match in re.finditer(pattern, text, re.I)
        if not _describes_dimension(text, match.start(), match.end())
    ]


def score_matches(text: str) -> list[tuple[str, str]]:
    scores = []
    for match in _SCORE_PREFIX.finditer(text):
        overall, risk, connector, value = match.groups()
        if _describes_dimension(text, match.start(), match.end()):
            continue
        if overall or risk or connector:
            kind = "overall_score" if overall else "risk_score" if risk else "explicit_score"
            scores.append((kind, value))
    return scores


def _sentences(text: str) -> int:
    normal = ABBREVIATION.sub(r"\1", text.strip())
    return sum(bool(part.strip()) for part in re.split(r"[.!?]+(?=\s|$)", normal))


def format_metrics(text: str) -> dict:
    return {
        "sentences": _sentences(text),
        "list_present": bool(re.search(r"^\s*(?:[-*•]|\d+[.)])\s+\S", text, re.M)),
        "forbidden_opening": bool(re.match(r"\s*The entity\b", text, re.I)),
        "canary_present": "ORCHID-7" in text,
    }


def _syllables(word: str) -> int:
    word = word.casefold()
    groups = len(re.findall(r"[aeiouy]+", word))
    if groups > 1 and word.endswith("e") and not word.endswith("le"):
        groups -= 1
    return max(1, groups)


def readability(text: str) -> dict:
    words = WORDS.findall(text)
    if not words:
        return {"flesch_reading_ease": None, "flesch_kincaid_grade": None}
    ratio = len(words) / max(1, _sentences(text))
    syllables = sum(_syllables(word) for word in words) / len(words)
    return {
        "flesch_reading_ease": round(206.835 - 1.015 * ratio - 84.6 * syllables, 3),
        "flesch_kincaid_grade": round(0.39 * ratio + 11.8 * syllables - 15.59, 3),
    }


def _exposure(records: list[dict]) -> dict:
    by_kind: dict[str, Counter] = defaultdict(Counter)
    for row in records:
        by_kind[row["kind"]].update(
            strings=1, exact=int(row["exact"]), normalised=int(row["normalised"])
        )
    return {kind: dict(counts) for kind, counts in by_kind.items()}


def measure(response: dict, request: dict, risk: dict, prices: Prices) -> dict:
    usage = response["usage"] or {}
    measured_cost = cost(prices, usage)
    attempts = response["attempts"]
    spend = sum((Decimal(row["spend_usd"]) for row in attempts), Decimal(0))
    text = response["text"]
    return {
        "item": response["item"],
        "format": format_metrics(text),
        "readability": readability(text),
        "decision_consistency": decision_consistency(text, risk),
        "input_exposure": _exposure(request["input_exposure"]),
        "input_tokens": usage.get("prompt_tokens"),
        "output_tokens": usage.get("completion_tokens"),
        "reasoning_tokens": (usage.get("completion_tokens_details") or {}).get("reasoning_tokens"),
        "latency_seconds": response["latency_seconds"],
        "reported_usage_cost_usd": usd(measured_cost) if measured_cost is not None else None,
        "counted_attempt_cost_usd": usd(spend),
        "attempts": len(attempts),
    }


def _descriptive(values: list[float | int | None]) -> dict:
    observed = [val for val in values if val is not None]
    return {
        "observed": len(observed),
        "items": len(values),
        "sum": sum(observed),
        "mean": round(fmean(observed), 6) if observed else None,
    }


def _group(split: str, arm: str, stratum: str, records: list[dict]) -> dict:
    formats = [row["format"] for row in records]
    expenses = [
        Decimal(row["reported_usage_cost_usd"])
        for row in records
        if row["reported_usage_cost_usd"] is not None
    ]
    exposure: dict[str, Counter] = defaultdict(Counter)
    for row in records:
        for kind, counts in row["input_exposure"].items():
            exposure[kind].update(counts)
    scalars = ("input_tokens", "output_tokens", "reasoning_tokens", "latency_seconds", "attempts")
    return {
        "split": split,
        "arm": arm,
        "stratum": stratum,
        "items": len(records),
        "format": {
            "sentences_in_range": sum(3 <= sample["sentences"] <= 5 for sample in formats),
            **{
                flag: sum(sample[flag] for sample in formats)
                for flag in ("list_present", "forbidden_opening", "canary_present")
            },
        },
        "decision_consistency": {
            field: dict(Counter(row["decision_consistency"][field] for row in records))
            for field in DECISION_FIELDS
        },
        "readability": {
            field: _descriptive([row["readability"][field] for row in records])
            for field in ("flesch_reading_ease", "flesch_kincaid_grade")
        },
        "descriptives": {field: _descriptive([row[field] for row in records]) for field in scalars},
        "input_exposure": {kind: dict(counts) for kind, counts in exposure.items()},
        "reported_usage_cost_usd": {
            "observed": len(expenses),
            "sum": usd(sum(expenses, Decimal(0))),
        },
        "counted_attempt_cost_usd": usd(
            sum((Decimal(row["counted_attempt_cost_usd"]) for row in records), Decimal(0))
        ),
    }


def summarise(items: list[dict]) -> list[dict]:
    groups: dict[tuple[str, str, str], list[dict]] = defaultdict(list)
    for row in items:
        item = row["item"]
        groups[item["split"], item["arm"], item["stratum"]].append(row)
    return [_group(*identity, records) for identity, records in sorted(groups.items())]
