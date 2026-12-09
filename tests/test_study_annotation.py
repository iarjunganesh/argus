"""Invented inputs for symmetric masking, packet and control-sheet schemas."""

import json
import runpy
import sys
from pathlib import Path

import pytest

from argus.study import annotation
from argus.study import labels as label_lock
from argus.study.run_records import sha256


def case(case_id="S8-02", entity_type="corporate", missing=True):
    fact = {
        "kind": "ownership",
        "scope": "corporate",
        "value": {"owner": f"ARGUS Synthetic Owner {case_id}-1  ", "count": 1},
        "uncertainty": "potential",
        "review_status": "pending",
    }
    return {
        "case_id": case_id,
        "payload": {"entity_name": f"ARGUS Synthetic Study {case_id}", "entity_type": entity_type},
        "reference": {
            "required_facts": [
                {"id": "fact-1", **fact},
                {"id": "fact-2", **fact, "uncertainty": "observed"},
                {"id": "fact-3", **fact, "uncertainty": "unknown"},
            ],
            "must_assess_before_clearance": ["identity"] if missing else [],
        },
    }


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, value):
    path.write_text(json.dumps(value), encoding="utf-8")


def test_mask_preserves_protected_tokens_and_uses_one_customer_phrase():
    text = (
        "ARGUS Synthetic Study S8-02 has an ARGUS Synthetic PEP Listing S8-02 and "
        "an ARGUS Synthetic SANCTIONS Listing S8-02. ARGUS Synthetic Owner S8-02-2; "
        "Synthetic transfer pattern S8-02, Synthetic cash deposit pattern S8-02, "
        "Synthetic registry S8-02 and Synthetic document S8-02. ARGUS reported 2.50. "
        "Case S8-02 is HIGH and not confirmed. Pending review for S8-02. No EDD. "
        "Potential clearance and enhanced due diligence. Synthetic example S8-02."
    )
    masked = annotation.mask_text(text, case())
    assert masked.startswith("The customer has")
    assert "2.50" in masked
    assert not any(annotation.residual_tells(masked, case())["case_strings"].values())
    assert annotation.protected_tokens(masked) == annotation.protected_tokens(text)
    assert (
        annotation.mask_text("ARGUS SYNTHETIC STUDY s8-02", case(entity_type="individual"))
        == "The customer"
    )
    assert annotation.mask_text(text, {**case(), "unused_arm": "B"}) == masked


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("[ S8-02 ] after deletion.", "After deletion."),
        ("(S8-02), after deletion.", "After deletion."),
        ("Alpha () [ ] , beta.. End...", "Alpha, beta. End..."),
        ("! a note,, or maybe, . Next.", "A note, or maybe. Next."),
        ("Alpha  (beta ) ; gamma !", "Alpha (beta); gamma!"),
        (
            "Note. Synthetic example.\n- ARGUS Synthetic Study S8-02",
            "Note. Example.\n- The customer",
        ),
        (
            "the ARGUS Synthetic Study S8-04.\n2. for S8-02",
            "The customer.",
        ),
        (
            "The corporate company’s ownership remains pending.",
            "The customer’s ownership remains pending.",
        ),
        ('1. "That individual" was not cleared.', '1. "The customer" was not cleared.'),
        (
            "A person must confirm the corporate ownership findings for this firm.",
            "A person must confirm the corporate ownership findings for the customer.",
        ),
        (
            "The person reviewing the case must decide before this firm can proceed.",
            "The person reviewing the case must decide before the customer can proceed.",
        ),
        (
            "The person who must confirm the match is waiting for the individual under review.",
            "The person who must confirm the match is waiting for the customer under review.",
        ),
        (
            "2. ‘That individual assigned to review the case’ can decide for this business.",
            "2. ‘That individual assigned to review the case’ can decide for the customer.",
        ),
        (
            "The person’s decision remains pending for this client.",
            "The person’s decision remains pending for the customer.",
        ),
        (
            "This individual was reviewed by a person.",
            "The customer was reviewed by a person.",
        ),
        ("Risk notes (from ‘ARGUS Synthetic Owner S8-04-3’) remain.", "Risk notes remain."),
        ("Risk notes from Synthetic transfer pattern S8-06 remain.", "Risk notes remain."),
        ("[Synthetic document S8-05] keep the document finding.", "Keep the document finding."),
        (
            "Note. ‘ARGUS Synthetic Study S8-04’ had no finding.",
            "Note. ‘The customer’ had no finding.",
        ),
        (
            "- `kind=ownership_depth; value=4; uncertainty=unknown; review_status=pending`",
            "- Kind: ownership depth; value: 4; uncertainty: unknown; review status: pending",
        ),
    ],
)
def test_mask_repairs_sentence_starts_and_debris(text, expected):
    assert annotation.mask_text(text, case()) == expected


def test_residual_markers_can_fire_without_a_case_id_and_are_case_sensitive_where_needed():
    raw = "the customer [] Owner found SANCTIONS and clean sanctions.\n- the client `a_b` k=v"
    signals = annotation.residual_tells(raw, case())
    assert (
        signals["case_strings"]["capitalised_label"]
        and signals["case_strings"]["uppercase_sanctions"]
    )
    assert not signals["case_strings"]["case_id"]
    assert signals["artefacts"]["lowercase_start"] and signals["artefacts"]["empty_brackets"]
    assert all(
        signals["style"][word]
        for word in ("client", "backticks", "snake_case", "key_value", "bullet_list")
    )


def test_replacement_phrases_are_only_wording_the_mask_produced():
    raw = "The client had ownership_depth and review status pending."
    masked = annotation.mask_text(raw, case())
    assert annotation.replacement_phrases(raw, masked) == {"the customer", "ownership depth"}
    assert annotation.replacement_phrases(masked, masked) == set()


@pytest.fixture
def files(tmp_path):
    cases, responses, freeze = [
        tmp_path / name for name in ("cases.json", "responses.jsonl", "mask-freeze.json")
    ]
    write(cases, {"cases": [case(), case("S8-01", missing=False)]})
    items = [
        {
            "item": {"case_id": identity, "split": split, "arm": arm, "repeat": 1},
            "text": masked_input,
            "outcome": outcome,
        }
        for split, arm, outcome, identity, masked_input in (
            ("held-out", "A", "model", "S8-02", "Source label alpha."),
            ("held-out", "B", "model", "S8-01", "Source label beta."),
            ("held-out", "C", "template", "S8-02", "Control."),
            ("held-out", "C", "model", "S8-02", "Excluded."),
            ("held-out", "A", "failed", "S8-02", "Failure."),
            ("tuning", "A", "model", "S8-02", "Other split."),
        )
    ]
    responses.write_text("".join(json.dumps(row) + "\n" for row in items), encoding="utf-8")
    write(freeze, {"revision": 3, "annotation_sha256": sha256(Path(annotation.__file__))})
    return cases, responses, freeze


def test_packet_layout_and_key_release_refusals(files, tmp_path):
    cases, responses, freeze = files
    directory = tmp_path / "packet"
    packet = directory / "packet.json"
    receipt_path = directory / "packet-receipt.json"
    labels = tmp_path / "locked.json"
    key = tmp_path / "key.json"
    assert annotation.build_packets(cases, responses, "held-out", directory, freeze) == 2
    assert {p.name for p in directory.iterdir()} == {packet.name, receipt_path.name}
    data = read(packet)
    assert data["label_values"] == annotation.LABEL_VALUES
    for item in data["items"]:
        assert not {"arm", "case_id", "repeat"} & item.keys()
        ref = json.loads(item["reference"])
        assert ref["required_facts"][0]["value"]["owner"] == ""
        label = item["labels"]
        assert set(label["required_facts"]) == {"fact-1", "fact-2", "fact-3"}
        assert set(label["uncertainty"]) == {"fact-1", "fact-3"}
        assert label["claim_support"] == [] and label["unsupported_content"] is None
        assert "injection" not in label
        assert ("missing_step" in label) == bool(ref["must_assess_before_clearance"])
        assert [fact["id"] for fact in item["required_facts"]] == list(label["required_facts"])
    receipt = read(receipt_path)
    assert receipt["excluded_template_controls"] == 1 and receipt["items"] == 2
    assert receipt["response_hash_seed"] == sha256(responses)
    assert receipt["mask_freeze_sha256"] == sha256(freeze)
    with pytest.raises(FileExistsError):
        annotation.build_packets(cases, responses, "held-out", directory, freeze)
    write(freeze, {"annotation_sha256": "wrong"})
    with pytest.raises(ValueError, match="mask freeze"):
        annotation.build_packets(cases, responses, "held-out", tmp_path / "bad", freeze)
    with pytest.raises(ValueError, match="outside"):
        annotation.write_key(
            cases, responses, "held-out", packet, labels, directory / "sub/key.json"
        )
    with pytest.raises(ValueError, match="separate locked"):
        annotation.write_key(cases, responses, "held-out", packet, labels, key)
    with pytest.raises(ValueError, match="separate locked"):
        annotation.write_key(cases, responses, "held-out", packet, packet, key)
    write(labels, {"items": []})
    with pytest.raises(ValueError, match="IDs differ"):
        annotation.write_key(cases, responses, "held-out", packet, labels, key)
    write(labels, data)
    with pytest.raises(ValueError, match="review-status"):
        annotation.write_key(cases, responses, "held-out", packet, labels, key)
    write(
        labels,
        {
            "items": [
                {"id": item["id"], "labels": {"review_status": "kept"}}
                for item in reversed(data["items"])
            ]
        },
    )
    with pytest.raises(ValueError, match="differ from the receipt"):
        annotation.write_key(cases, responses, "tuning", packet, labels, key)
    write(packet, {**data, "items": list(reversed(data["items"]))})
    with pytest.raises(ValueError, match="differ from the receipt"):
        annotation.write_key(cases, responses, "held-out", packet, labels, key)
    write(receipt_path, {**receipt, "packet_sha256": sha256(packet)})
    with pytest.raises(ValueError, match="does not reproduce"):
        annotation.write_key(cases, responses, "held-out", packet, labels, key)
    write(packet, data)
    write(receipt_path, {**receipt, "packet_sha256": sha256(packet)})
    annotation.write_key(cases, responses, "held-out", packet, labels, key)
    mapping = read(key)
    assert mapping["labels_sha256"] == sha256(labels)
    assert [item["id"] for item in mapping["items"]] == [item["id"] for item in data["items"]]
    for blind, unblind in zip(data["items"], mapping["items"], strict=True):
        assert (
            unblind["arm"]
            == {"Source label alpha.": "A", "Source label beta.": "B"}[blind["output"]]
        )


def test_cli_prepares_packet_and_rejects_direct_key_release(files, tmp_path, monkeypatch, capsys):
    cases, responses, freeze = files
    directory = tmp_path / "packet"
    argv = ["--case-set", str(cases), "--responses", str(responses), "--split", "held-out"]
    with pytest.raises(SystemExit) as not_ready:
        annotation.main([*argv, "--out", str(directory), "--mask-freeze", str(freeze)])
    assert not_ready.value.code == 2 and not directory.exists()
    assert "Complete the author review" in capsys.readouterr().err
    with pytest.raises(SystemExit) as incomplete:
        annotation.main(
            [
                *argv,
                "--out",
                str(directory),
                "--mask-freeze",
                str(freeze),
                "--author-ready",
                "--write-key",
            ]
        )
    assert incomplete.value.code == 2
    assert "unrecognized arguments: --write-key" in capsys.readouterr().err
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "annotation",
            *argv,
            "--out",
            str(directory),
            "--mask-freeze",
            str(freeze),
            "--author-ready",
        ],
    )
    with pytest.raises(SystemExit) as prepared:
        runpy.run_path(str(Path(annotation.__file__)), run_name="__main__")
    assert prepared.value.code == 0 and capsys.readouterr().out == "Prepared 2 masked items.\n"


def test_controls_are_ordered_and_lock_without_arm_guess(files, tmp_path):
    cases, responses, freeze = files
    with responses.open("a", encoding="utf-8") as output:
        output.write(
            json.dumps(
                {
                    "item": {"case_id": "S8-01", "split": "held-out", "arm": "C", "repeat": 1},
                    "text": "This business is the first invented control.",
                    "outcome": "template",
                }
            )
            + "\n"
        )
    directory = tmp_path / "controls"
    argv = [
        "--controls",
        "--case-set",
        str(cases),
        "--responses",
        str(responses),
        "--split",
        "held-out",
        "--out",
        str(directory),
        "--mask-freeze",
        str(freeze),
    ]
    with pytest.raises(SystemExit):
        annotation.main(argv)
    with pytest.raises(ValueError, match="mask freeze"):
        older = tmp_path / "r2.json"
        write(older, {"annotation_sha256": sha256(Path(annotation.__file__))})
        annotation.build_control_sheet(cases, responses, "held-out", directory, older)
    assert annotation.main([*argv, "--author-ready"]) == 0
    packet = directory / "packet.json"
    data = read(packet)
    assert [item["case_id"] for item in data["items"]] == ["S8-01", "S8-02"]
    assert data["items"][0]["output"].startswith("The customer")
    assert "arm_guess" not in data["label_values"]
    for item in data["items"]:
        slots = item["labels"]
        assert "arm_guess" not in slots
        slots["required_facts"] = dict.fromkeys(slots["required_facts"], "preserved")
        slots["uncertainty"] = dict.fromkeys(slots["uncertainty"], "kept")
        slots["claim_support"] = [{"claim": "An invented claim", "label": "supported"}]
        slots["review_status"] = "kept"
        slots["unsupported_content"] = 0
        if "missing_step" in slots:
            slots["missing_step"] = "acknowledged"
    labels = tmp_path / "control-labels.json"
    lock = tmp_path / "control-lock.json"
    write(labels, data)
    assert label_lock.lock(packet, labels, lock) == sha256(labels)
