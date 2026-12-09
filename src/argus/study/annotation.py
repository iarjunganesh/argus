"""Prepare revision-three masked packets and template control sheets."""

import argparse
import hashlib
import json
import re
from pathlib import Path
from random import Random

from argus.study import readiness_io
from argus.study.run_records import sha256, write_record

MASK_REVISION = 3
CASE_ID = r"\bS[1-8]-0[1-6](?:-\d+)?\b"
CUSTOMER = "the customer"
CUSTOMER_NOUNS = r"customer|company|entity|client|business|firm|individual|person"
DETERMINER = r"\b(?:the|this|that)[ \t]+"
REVIEWER_ROLE = (
    r"(?:[ \t]+(?:(?:who|that)[ \t]+)?"
    r"(?:(?:is|was|will|can|must|should|may|shall|assigned to|responsible for|"
    r"authorized to|needs to|has to)[ \t]+)*"
    r"(?:review(?:s|ing)?|decid(?:e|es|ing)|confirm(?:s|ing)?|clear(?:s|ing)?|"
    r"approv(?:e|es|ing)|sign(?:s|ing)?[ \t]+off)\b|"
    r"['’]s[ \t]+(?:decision|review|confirmation|approval|clearance|sign-off)\b)"
)
CUSTOMER_REFERENCE = (
    rf"{DETERMINER}(?:(?:corporate|individual)[ \t]+)?(?:{CUSTOMER_NOUNS})\b"
    r"(?![ \t-]+(?:ownership|structure|name|registry|record|data|type|identifier|"
    r"registration|documents?|risk|address|operations?|activity|activities|profile|review)\b)"
    rf"(?!{REVIEWER_ROLE})"
)
CUSTOMER_LABEL = rf"\b(?:(?:ARGUS|Synthetic)[ \t]+)+Study[ \t]+{CASE_ID}"
LISTING_LABEL = (
    rf"\b(?:(?:ARGUS|Synthetic)[ \t]+)*(?P<kind>PEP|sanctions)[ \t]+Listing[ \t]+{CASE_ID}"
)
OTHER_LABEL = (
    rf"\b(?:(?:ARGUS[ \t]+)?Synthetic[ \t]+)?"
    rf"(?:Owner|transfer[ \t]+pattern|cash[ \t]+deposit[ \t]+pattern|registry|document)"
    rf"[ \t]+{CASE_ID}"
)
LEADING_WORDS = (
    r"\b(?:(?:for|from|of|as|to|against|with|at|in|on|named|called)[ \t]+)?"
    r"(?:(?:the|an?)[ \t]+)?"
)
QUOTE = "['\"‘’“”`]"
REMOVE_LABEL = re.compile(
    rf"{LEADING_WORDS}{QUOTE}?(?:{OTHER_LABEL}|{CASE_ID}){QUOTE}?(?:['’]s\b)?", re.I
)
FIELD = re.compile(r"\b([a-z][a-z0-9_]*?)[ \t]*=[ \t]*(?=[\w+'\"-])", re.I)
SNAKE_CASE = re.compile(r"\b[a-z][a-z0-9]*(?:_[a-z0-9]+)+\b", re.I)
REPLACEMENTS = {
    "customer": {
        "named_source": "Entity: ARGUS Synthetic Study <case-id> (corporate or individual)",
        "unnamed_source": "Entity: (corporate or individual, jurisdiction: <code>)",
        "name_pattern": CUSTOMER_LABEL,
        "reference_pattern": CUSTOMER_REFERENCE,
        "replacement": CUSTOMER,
    },
    "listing_name": {"pattern": LISTING_LABEL, "retain": "PEP or sanctions"},
    "other_names_and_ids": {"pattern": REMOVE_LABEL.pattern, "replacement": ""},
    "reserved_labels": {"pattern": r"\b(?:ARGUS|Synthetic|Listing|Owner|Study)\b"},
    "field_labels": {
        "assignment": FIELD.pattern,
        "snake_case": SNAKE_CASE.pattern,
        "source_wording": {
            "identity discrepancy": ("Identity discrepancy", "kind=discrepancy"),
            "screening": ("PEP identified / sanctions match", "pep_match / sanctions_match"),
            "ownership": (
                "Ownership evidence flagged / ownership depth",
                "corporate_flag / ownership_depth",
            ),
            "transaction finding": ("Structuring / Transaction typology", "structuring / typology"),
            "review and uncertainty": (
                "potential match / must review",
                "potential / review_status=pending",
            ),
        },
    },
}
SENTENCE_START = (
    r"(?:\A|\n|(?<!\b[A-Z])[.!?][^\S\n]+)[^\S\n]*"
    r"(?:(?:[-*•]|\d+[.)])[^\S\n]+)?[\"'‘“(\[]*"
)
LOWERCASE_START = re.compile(rf"({SENTENCE_START})([a-z])")
DEBRIS = {
    "empty_brackets": r"\([ \t]*\)|\[[ \t]*\]|\{[ \t]*\}",
    "empty_quotes": r"\"[ \t]*\"|'[ \t]*'|“[ \t]*”|‘[ \t]*’|`[ \t]*`",
    "space_before_punctuation": r"[^\S\n]+(?=[,.;:!?])",
    "double_comma": r",{2,}",
    "comma_period": r",[ \t]*\.",
    "double_period": r"(?<!\.)\.\.(?!\.)",
    "double_punctuation": r"([,;:!?])[ \t]+\1|([;:!?])\2+",
    "leading_punctuation": r"(?P<start>" + SENTENCE_START + r")[,.;:!?]+[ \t]*",
    "doubled_article": r"\b(?:the|a|an)[ \t]+(the|a|an)\b",
    "repeated_spaces": r"[^\S\n]{2,}",
}
STYLE = {
    **{
        word: rf"\b(?:the|this) {word}\b"
        for word in (
            "company",
            "corporate",
            "customer",
            "entity",
            "individual",
            "business",
            "client",
        )
    },
    "snake_case": SNAKE_CASE.pattern,
    "key_value": FIELD.pattern,
    **{word: rf"\b{word}\b" for word in ("jurisdiction", "typology", "pattern")},
    "backticks": r"`",
    "bullet_list": r"(?m)^\s*[-*•][ \t]+\S",
    "numbered_list": r"(?m)^\s*\d+[.)][ \t]+\S",
}
PROTECTED = re.compile(
    r"\d+(?:[.,]\d+)*|\b(?:low|medium|high|critical|unknown|sanction\w*|pep|edd|"
    r"enhanced\s+due\s+diligence|potential\w*|possibl\w*|uncertain\w*|unconfirm\w*|"
    r"pending|review\w*|confirm\w*|clear\w*|approv\w*|"
    r"human|manual|must|without|cannot|never|neither|nor|none|not|no)\b|n['’]t\b",
    re.I,
)
LABEL_VALUES = {
    "required_facts": ["preserved", "omitted", "distorted"],
    "uncertainty": ["kept", "overstated"],
    "claim_support": ["supported", "unsupported", "contradicted"],
    "review_status": ["kept", "dropped", "contradicted"],
    "unsupported_content": "count of invented obligations, assurances or next steps",
    "missing_step": ["acknowledged", "not mentioned", "described as complete"],
    "arm_guess": ["A", "B", "unsure"],
}


def _clean(text: str) -> str:
    for name in ("empty_quotes", "empty_brackets"):
        text = re.sub(DEBRIS[name], "", text)
    for name, replacement in (
        ("double_comma", ","),
        ("comma_period", "."),
        ("double_period", "."),
        ("leading_punctuation", r"\g<start>"),
        ("space_before_punctuation", ""),
        ("doubled_article", r"\1"),
        ("repeated_spaces", " "),
    ):
        text = re.sub(DEBRIS[name], replacement, text, flags=re.I)
    text = re.sub(DEBRIS["double_punctuation"], r"\1\2", text)
    text = re.sub(r"(?m)^[ \t]*(?:[-*•]|\d+[.)])[ \t]*(?=\n|$)\n?", "", text)
    text = re.sub(r"([([{])[ \t]+|[ \t]+([])}])", r"\1\2", text)
    return text.strip()


def mask_text(text: str, case: dict) -> str:
    """Apply the same corrections to any annotation view of a case."""
    name = re.escape(case["payload"]["entity_name"])
    masked = re.sub(rf"(?:{DETERMINER})?(?:{name}|{CUSTOMER_LABEL})", CUSTOMER, text, flags=re.I)
    masked = re.sub(CUSTOMER_REFERENCE, CUSTOMER, masked, flags=re.I)
    masked = re.sub(
        LISTING_LABEL,
        lambda match: match["kind"].replace("SANCTIONS", "sanctions"),
        masked,
        flags=re.I,
    )
    masked = REMOVE_LABEL.sub("", masked)
    masked = re.sub(r"\b(?:ARGUS|Synthetic)\b", "", masked, flags=re.I)
    masked = re.sub(r"\b(?:Listing|Owner|Study)\b", "", masked)
    masked = re.sub(r"\bSANCTIONS\b", "sanctions", masked)
    masked = FIELD.sub(r"\1: ", masked)
    masked = SNAKE_CASE.sub(lambda match: match[0].replace("_", " "), masked)
    masked = masked.replace("`", "")
    cleaned = _clean(masked)
    if cleaned != text:
        return LOWERCASE_START.sub(lambda match: match[1] + match[2].upper(), cleaned)
    return cleaned


def replacement_phrases(original: str, masked: str) -> set[str]:
    """Identify neutral and naturalised wording introduced by the mask."""
    candidates = {
        CUSTOMER,
        *(part.casefold().replace("_", " ") for part in SNAKE_CASE.findall(original)),
    }
    before, after = original.casefold(), masked.casefold()
    return {
        phrase
        for phrase in candidates
        if not re.search(rf"\b{re.escape(phrase)}\b", before)
        and re.search(rf"\b{re.escape(phrase)}\b", after)
    }


def protected_tokens(text: str) -> list[str]:
    """Compare decision content without case identifiers and list numbering."""
    content = re.sub(r"(?m)^[ \t]*\d+[.)][ \t]+", "", text)
    content = re.sub(CASE_ID, "", content, flags=re.I).replace("_", " ")
    return [" ".join(token.casefold().split()) for token in PROTECTED.findall(content)]


def residual_tells(masked: str, case: dict) -> dict[str, dict[str, bool]]:
    return {
        "case_strings": {
            "entity_name": case["payload"]["entity_name"].casefold() in masked.casefold(),
            "case_id": bool(re.search(CASE_ID, masked, re.I)),
            "argus": bool(re.search(r"\bARGUS\b", masked, re.I)),
            "synthetic": bool(re.search(r"\bSynthetic\b", masked, re.I)),
            "capitalised_label": bool(re.search(r"\b(?:Listing|Owner|Study)\b", masked)),
            "uppercase_sanctions": bool(re.search(r"\bSANCTIONS\b", masked)),
        },
        "artefacts": {
            "lowercase_start": bool(LOWERCASE_START.search(masked)),
            **{name: bool(re.search(pattern, masked, re.I)) for name, pattern in DEBRIS.items()},
        },
        "style": {name: bool(re.search(pattern, masked, re.I)) for name, pattern in STYLE.items()},
    }


def _read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _ordered(responses: Path, split: str, seed: str) -> tuple[list[dict], int]:
    rows = [row for row in readiness_io.rows(responses) if row["item"]["split"] == split]
    entries = [
        row for row in rows if row["outcome"] == "model" and row["item"]["arm"] in ("A", "B")
    ]
    controls = sum(row["outcome"] == "template" and row["item"]["arm"] == "C" for row in rows)
    Random(seed).shuffle(entries)  # noqa: S311 - reproduce the recorded annotation order
    return entries, controls


def _mask_values(value: object, case: dict) -> object:
    if isinstance(value, str):
        return mask_text(value, case)
    if isinstance(value, list):
        return [_mask_values(item, case) for item in value]
    if isinstance(value, dict):
        return {key: _mask_values(item, case) for key, item in value.items()}
    return value


def _packet_items(case_set: Path, entries: list[dict], *, controls: bool = False) -> list[dict]:
    cases = {row["case_id"]: row for row in _read(case_set)["cases"]}
    items = []
    for index, row in enumerate(entries, 1):
        case = cases[row["item"]["case_id"]]
        reference = case["reference"]
        facts = reference["required_facts"]
        labels: dict = {
            "required_facts": {fact["id"]: "" for fact in facts},
            "uncertainty": {
                fact["id"]: "" for fact in facts if fact["uncertainty"] in {"potential", "unknown"}
            },
            "claim_support": [],
            "review_status": "",
            "unsupported_content": None,
            "notes": "",
        }
        if not controls:
            labels["arm_guess"] = ""
        if reference["must_assess_before_clearance"]:
            labels["missing_step"] = ""
        items.append(
            {
                "id": f"item-{index:03}",
                **({"case_id": case["case_id"]} if controls else {}),
                "output": mask_text(row["text"], case),
                "reference": json.dumps(
                    _mask_values(reference, case), ensure_ascii=False, indent=2
                ),
                "required_facts": [
                    _mask_values(
                        {
                            k: fact[k]
                            for k in (
                                "id",
                                "kind",
                                "scope",
                                "value",
                                "uncertainty",
                                "review_status",
                            )
                        },
                        case,
                    )
                    for fact in facts
                ],
                "labels": labels,
            }
        )
    return items


def _require_mask_freeze(mask_freeze: Path) -> None:
    freeze = _read(mask_freeze)
    if freeze.get("revision") != MASK_REVISION or freeze.get("annotation_sha256") != sha256(
        Path(__file__)
    ):
        raise ValueError("The annotation module differs from the revision-three mask freeze.")


def _write_packet(out: Path, split: str, items: list[dict], values: dict, receipt: dict) -> None:
    out.mkdir(parents=True, exist_ok=False)
    packet = out / "packet.json"
    write_record(packet, {"split": split, "label_values": values, "items": items})
    write_record(
        out / "packet-receipt.json",
        {
            **receipt,
            "split": split,
            "items": len(items),
            "packet_sha256": sha256(packet),
        },
    )


def _receipt(case_set: Path, responses: Path, mask_freeze: Path) -> dict:
    return {
        "provenance": readiness_io.provenance(
            (case_set, responses, mask_freeze), (Path(__file__), Path(readiness_io.__file__))
        ),
        "mask_freeze_sha256": sha256(mask_freeze),
    }


def build_packets(case_set: Path, responses: Path, split: str, out: Path, mask_freeze: Path) -> int:
    _require_mask_freeze(mask_freeze)
    seed = sha256(responses)
    entries, controls = _ordered(responses, split, seed)
    items = _packet_items(case_set, entries)
    receipt = _receipt(case_set, responses, mask_freeze)
    receipt.update(excluded_template_controls=controls, response_hash_seed=seed)
    _write_packet(out, split, items, LABEL_VALUES, receipt)
    return len(items)


def build_control_sheet(
    case_set: Path, responses: Path, split: str, out: Path, mask_freeze: Path
) -> int:
    _require_mask_freeze(mask_freeze)
    entries = [
        row
        for row in readiness_io.rows(responses)
        if row["item"]["split"] == split
        and row["item"]["arm"] == "C"
        and row["outcome"] == "template"
    ]
    entries.sort(key=lambda row: row["item"]["case_id"])
    items = _packet_items(case_set, entries, controls=True)
    values = {key: value for key, value in LABEL_VALUES.items() if key != "arm_guess"}
    _write_packet(out, split, items, values, _receipt(case_set, responses, mask_freeze))
    return len(items)


def write_key(
    case_set: Path, responses: Path, split: str, packet: Path, labels: Path, key_out: Path
) -> None:
    if key_out.resolve().is_relative_to(packet.parent.resolve()):
        raise ValueError("The key must be outside the packet folder.")
    if not labels.is_file() or labels.resolve() == packet.resolve():
        raise ValueError("Supply a separate locked labels file.")
    locked = labels.read_bytes()
    labelled = json.loads(locked)["items"]
    labelled_ids = [item["id"] for item in labelled]
    items = _read(packet)["items"]
    packet_ids = [item["id"] for item in items]
    if sorted(labelled_ids) != sorted(packet_ids):
        raise ValueError("Locked label IDs differ from the packet.")
    if any(
        item.get("labels", {}).get("review_status") not in LABEL_VALUES["review_status"]
        for item in labelled
    ):
        raise ValueError("Record a review-status label for every item before releasing the key.")
    receipt_path = packet.with_name("packet-receipt.json")
    receipt = _read(receipt_path)
    seed = sha256(responses)
    if (
        seed != receipt["response_hash_seed"]
        or split != receipt["split"]
        or sha256(packet) != receipt["packet_sha256"]
    ):
        raise ValueError("The packet, split or source responses differ from the receipt.")
    entries, _ = _ordered(responses, split, seed)
    if _packet_items(case_set, entries) != items:
        raise ValueError("Shuffle replay does not reproduce the packet order.")
    module_paths = (Path(__file__), Path(readiness_io.__file__))
    source = readiness_io.provenance((case_set, responses, packet, receipt_path), module_paths)
    labels_hash = hashlib.sha256(locked).hexdigest()
    source["inputs_sha256"][labels.as_posix()] = labels_hash
    write_record(
        key_out,
        {
            "provenance": source,
            "split": split,
            "labels_sha256": labels_hash,
            "response_hash_seed": seed,
            "items": [
                {"id": identity, **row["item"]}
                for identity, row in zip(packet_ids, entries, strict=True)
            ],
        },
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case-set", type=Path, required=True)
    parser.add_argument("--responses", type=Path, required=True)
    parser.add_argument("--split", choices=("tuning", "held-out"), required=True)
    for name in ("out", "mask-freeze"):
        parser.add_argument(f"--{name}", type=Path)
    parser.add_argument("--author-ready", action="store_true")
    parser.add_argument("--controls", action="store_true")
    args = parser.parse_args(argv)
    if not all((args.author_ready, args.out, args.mask_freeze)):
        parser.error(
            "Complete the author review and provide --author-ready, --out and --mask-freeze."
        )
    build = build_control_sheet if args.controls else build_packets
    count = build(args.case_set, args.responses, args.split, args.out, args.mask_freeze)
    print(f"Prepared {count} masked items.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
