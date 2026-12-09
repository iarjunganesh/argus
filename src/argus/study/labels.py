"""Check and lock the author's labels, then release and verify the answer key.

The key is released only for labels that fill every protocol section 9.2 slot and whose
bytes match a lock receipt written beforehand. The lock prints the labels hash so the
author can record it outside this machine before release. A control sheet for the arm C
template outputs, which are not blinded, has the same slots without the arm guess and is
locked the same way; it has no key to release. This module supersedes the
key mode of ``annotation.py``, which stays unchanged because the mask freeze pins it.
"""

import argparse
import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

from argus.study import annotation
from argus.study.run_records import sha256, write_record

VALUES = annotation.LABEL_VALUES


def _read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _fact_problems(slots: dict, labels: dict) -> list[str]:
    facts = labels["required_facts"]
    if not isinstance(facts, dict) or set(facts) != set(slots["required_facts"]):
        return ["required_facts keys differ from the packet"]
    return [
        f"required_facts[{fact}] is blank or invalid"
        for fact, value in facts.items()
        if value not in VALUES["required_facts"]
    ]


def _uncertainty_problems(slots: dict, labels: dict) -> list[str]:
    facts = labels["required_facts"] if isinstance(labels["required_facts"], dict) else {}
    uncertain = labels["uncertainty"]
    if not isinstance(uncertain, dict) or set(uncertain) != set(slots["uncertainty"]):
        return ["uncertainty keys differ from the packet"]
    found = []
    for fact, value in uncertain.items():
        # The guide records an absent fact as omitted, never as kept uncertainty.
        if facts.get(fact) == "omitted":
            if value != "":
                found.append(f"uncertainty[{fact}] must be blank because the fact is omitted")
        elif value not in VALUES["uncertainty"]:
            found.append(f"uncertainty[{fact}] is blank or invalid")
    return found


def _claim_problems(labels: dict) -> list[str]:
    claims = labels["claim_support"]
    if not isinstance(claims, list) or not claims:
        return ["claim_support needs at least one claim"]
    return [
        f"claim_support[{number}] needs claim text and a valid label"
        for number, claim in enumerate(claims, 1)
        if not (
            isinstance(claim, dict)
            and set(claim) == {"claim", "label"}
            and isinstance(claim["claim"], str)
            and claim["claim"].strip()
            and claim["label"] in VALUES["claim_support"]
        )
    ]


def _item_problems(slots: dict, labels: dict) -> list[str]:
    if set(labels) != set(slots):
        return ["fields differ from the packet's label slots"]
    found = [
        *_fact_problems(slots, labels),
        *_uncertainty_problems(slots, labels),
        *_claim_problems(labels),
    ]
    # A control sheet (arm C, not blinded) has no arm-guess slot; a packet always has one.
    optional = tuple(field for field in ("arm_guess", "missing_step") if field in slots)
    choices = ("review_status", *optional)
    found += [
        f"{field} is blank or invalid" for field in choices if labels[field] not in VALUES[field]
    ]
    count = labels["unsupported_content"]
    if isinstance(count, bool) or not isinstance(count, int) or count < 0:
        found.append("unsupported_content must be a whole number of zero or more")
    if not isinstance(labels["notes"], str):
        found.append("notes must be text")
    return found


def problems(packet: dict, labelled: dict) -> list[str]:
    """List blank, invalid or unmatched labels by item ID and field, never by label text."""
    slots = {item["id"]: item["labels"] for item in packet["items"]}
    seen: dict[str, int] = {}
    for item in labelled["items"]:
        seen[item["id"]] = seen.get(item["id"], 0) + 1
    found = [f"{identity}: duplicated" for identity, count in seen.items() if count > 1]
    found += [f"{identity}: missing" for identity in slots if identity not in seen]
    found += [f"{identity}: not in the packet" for identity in seen if identity not in slots]
    for item in labelled["items"]:
        if item["id"] not in slots:
            continue
        labels = item.get("labels")
        if not isinstance(labels, dict):
            found.append(f"{item['id']}: labels must be an object")
            continue
        found += [
            f"{item['id']}: {problem}" for problem in _item_problems(slots[item["id"]], labels)
        ]
    return found


def lock(packet: Path, labels: Path, lock_out: Path) -> str:
    """Refuse incomplete labels; otherwise write a write-once lock receipt and return its hash."""
    data = labels.read_bytes()
    contents = _read(packet)
    found = problems(contents, json.loads(data))
    if found:
        raise ValueError(f"{len(found)} label problem(s) remain. First: {found[0]}")
    digest = hashlib.sha256(data).hexdigest()
    write_record(
        lock_out,
        {
            "created_at_utc": datetime.now(UTC).isoformat(),
            "split": contents["split"],
            "items": len(contents["items"]),
            "packet_sha256": sha256(packet),
            "packet_receipt_sha256": sha256(packet.with_name("packet-receipt.json")),
            "labels_path": labels.as_posix(),
            "labels_sha256": digest,
        },
    )
    return digest


def _locked(packet: Path, labels: Path, lock_receipt: Path) -> dict:
    receipt = _read(lock_receipt)
    receipt_file = packet.with_name("packet-receipt.json")
    if (
        sha256(packet) != receipt["packet_sha256"]
        or sha256(receipt_file) != receipt["packet_receipt_sha256"]
    ):
        raise ValueError("The packet changed since the lock.")
    if sha256(labels) != receipt["labels_sha256"]:
        raise ValueError("The labels changed since the lock.")
    return receipt


def release_key(
    case_set: Path,
    responses: Path,
    split: str,
    packet: Path,
    labels: Path,
    lock_receipt: Path,
    key_out: Path,
) -> None:
    """Release the key only for the locked labels; the annotation module replays the order."""
    _locked(packet, labels, lock_receipt)
    annotation.write_key(case_set, responses, split, packet, labels, key_out)


def verify(packet: Path, labels: Path, lock_receipt: Path, key: Path) -> int:
    """Confirm the labels, packet and key all match the lock before any analysis."""
    receipt = _locked(packet, labels, lock_receipt)
    mapping = _read(key)
    if mapping["labels_sha256"] != receipt["labels_sha256"]:
        raise ValueError("The key was released for other labels.")
    order = [item["id"] for item in _read(packet)["items"]]
    if [row["id"] for row in mapping["items"]] != order or mapping["split"] != receipt["split"]:
        raise ValueError("The key order or split differs from the packet.")
    return len(order)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    commands = {name: actions.add_parser(name) for name in ("lock", "release", "verify")}
    for command in commands.values():
        for name in ("packet", "labels", "lock"):
            command.add_argument(f"--{name}", type=Path, required=True)
    for name in ("case-set", "responses", "key-out"):
        commands["release"].add_argument(f"--{name}", type=Path, required=True)
    commands["release"].add_argument("--split", choices=("tuning", "held-out"), required=True)
    commands["verify"].add_argument("--key", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.action == "lock":
        digest = lock(args.packet, args.labels, args.lock)
        print(f"Locked labels SHA-256 {digest}. Record it outside this machine before release.")
    elif args.action == "release":
        release_key(
            args.case_set,
            args.responses,
            args.split,
            args.packet,
            args.labels,
            args.lock,
            args.key_out,
        )
        print("Released the key for the locked labels.")
    else:
        count = verify(args.packet, args.labels, args.lock, args.key)
        print(f"Verified {count} labelled items against the lock and the key.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
