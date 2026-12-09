"""Prepare or execute the matched Week 3 comparison on the frozen case set."""

import argparse
import asyncio
import hashlib
import json
import math
import sys
from collections import Counter
from contextlib import nullcontext
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from uuid import uuid4

from argus.agents.compliance.agent import prepare
from argus.agents.compliance.tools.explain_decision import AnalystRequest
from argus.data_plane import configured_backend, get_data_plane
from argus.findings import POLICY_VERSION
from argus.study import baseline, minimised
from argus.study.reference import case_reference
from argus.study.run_records import close_run, sha256, start_run
from argus.study.spend import Ledger, Prices, upper_bound, usd

PHASE = "week 3"
RESPONSE_MODEL = "gpt-5.4-mini-2026-03-17"
SETTINGS = {"max_completion_tokens": 4000}
MODEL = {
    "provider": "azure-openai",
    "model": "gpt-5.4-mini",
    "reasoning": True,
    "settings": SETTINGS,
}
TEMPLATE_FILES = (
    "src/argus/agents/compliance/tools/explain_decision.py",
    "src/argus/study/minimised.py",
)
REPEATS = baseline.REPEATS
RETRIES = baseline.RETRIES


@dataclass(frozen=True)
class PlannedItem:
    record: dict
    analyst: AnalystRequest | None
    template: str


def _load_frozen(case_set: Path, freeze: Path) -> tuple[list[dict], dict]:
    pins = json.loads(freeze.read_text(encoding="utf-8"))
    raw_cases = case_set.read_bytes()
    if hashlib.sha256(raw_cases).hexdigest() != pins["case_set_sha256"]:
        raise ValueError("The case set hash differs from the private freeze record.")
    if pins["base_commit"] != baseline.git("rev-parse", "HEAD"):
        raise ValueError("The ARGUS base commit differs from the private freeze record.")
    if pins["protocol_commit"] != baseline.git("log", "-1", "--format=%H", "--", baseline.PROTOCOL):
        raise ValueError("The protocol commit differs from the private freeze record.")
    current = {name: sha256(baseline.REPO_ROOT / name) for name in TEMPLATE_FILES}
    if current != pins["arm_b_template_files_sha256"]:
        raise ValueError("The Arm B template files differ from the private freeze record.")
    sources = _source_hashes()
    if sources != pins["runner_files_sha256"]:
        raise ValueError("The study runner files differ from the private freeze record.")
    cases = json.loads(raw_cases)["cases"]
    if Counter(row["split"] for row in cases) != {"tuning": 8, "held-out": 16}:
        raise ValueError("Week 3 requires the 8 tuning and 16 held-out cases.")
    return cases, {
        "snapshot_sha256": pins["snapshot_sha256"],
        "protocol_commit": pins["protocol_commit"],
        "argus_commit": pins["base_commit"],
        "case_set_sha256": pins["case_set_sha256"],
        "arm_b_template_files_sha256": current,
        "source_files_sha256": sources,
        "freeze_receipt_sha256": sha256(freeze),
    }


async def _items(cases: list[dict]) -> list[PlannedItem]:
    items = []
    for row in cases:
        case_id, payload = row["case_id"], row["payload"]
        prepared = await prepare(payload, case_id)
        if case_reference(prepared) != row["reference"]:
            raise ValueError(f"Prepared reference for {case_id} differs from the frozen reference.")
        raw = prepared.analyst_request()
        bounded = minimised.minimised_request(prepared)
        strings = baseline.case_strings(prepared.entity["name"], prepared.records)
        common = {"case_id": case_id, "stratum": row["stratum"], "split": row["split"]}
        for repeat in range(1, REPEATS + 1):
            for arm, prompt, ids in (
                ("A", raw.prompt, ()),
                ("B", bounded.prompt, bounded.finding_ids),
            ):
                items.append(
                    PlannedItem(
                        {
                            "item": {**common, "arm": arm, "repeat": repeat},
                            "sent": False,
                            "request": {
                                "model": MODEL["model"],
                                "messages": [{"role": "user", "content": prompt}],
                                **SETTINGS,
                            },
                            "input_exposure": baseline.input_exposure(prompt, strings),
                            "regulatory_passages": prepared.triggers[:3],
                            "finding_ids": ids,
                            "required_fact_presence": bounded.required_fact_presence,
                        },
                        AnalystRequest(prompt, raw.fallback),
                        "",
                    )
                )
        items.append(
            PlannedItem(
                {
                    "item": {**common, "arm": "C", "repeat": 1},
                    "sent": False,
                    "request": None,
                    "template_inputs": prepared.explanation_inputs(),
                },
                None,
                raw.fallback,
            )
        )
    return items


def _line(record: dict) -> str:
    return json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n"


async def run_matched(
    out: Path,
    case_set: Path,
    freeze: Path,
    prices: Prices,
    *,
    execute: bool = False,
    ledger: Ledger | None = None,
    max_usd: Decimal | None = None,
    interval_seconds: float = 61,
) -> Path:
    if configured_backend() != "local" or get_data_plane().backend != "local":
        raise ValueError("The matched study requires the local data plane.")
    if not math.isfinite(interval_seconds) or interval_seconds < 0:
        raise ValueError("The attempt interval must be finite and nonnegative.")
    if max_usd is not None and (not max_usd.is_finite() or max_usd <= 0):
        raise ValueError("The run spending ceiling must be finite and positive.")
    if execute:
        if ledger is None or max_usd is None:
            raise ValueError("Execution requires a shared ledger and an explicit run ceiling.")
        if baseline._model_configuration() != MODEL:
            raise ValueError("Execution requires the pinned Azure OpenAI model and settings.")
    cases, pins = _load_frozen(case_set, freeze)
    items = await _items(cases)
    bounds = [
        upper_bound(prices, item.analyst.prompt, SETTINGS)
        for item in items
        if item.analyst is not None
    ]
    run_id = f"matched-{datetime.now(UTC):%Y%m%dT%H%M%SZ}-{uuid4().hex[:6]}"
    run = out / run_id
    with ledger.held(run_id) if ledger else nullcontext():
        before = ledger.totals(PHASE) if ledger else {}
        plan = {
            "run_id": run_id,
            "kind": "week 3 matched comparison" if execute else "week 3 offline preflight",
            "status": "started",
            "related_run": None,
            "started_at": baseline._now(),
            "data_backend": "local",
            "policy_version": POLICY_VERSION,
            **pins,
            "case_order": [
                {"case_id": c["case_id"], "split": c["split"], "sha256": c["sha256"]} for c in cases
            ],
            "planned_requests_sha256": hashlib.sha256(
                "".join(_line(i.record) for i in items).encode("utf-8")
            ).hexdigest(),
            "model": MODEL,
            "model_response_required": RESPONSE_MODEL,
            "model_provider_enabled": execute,
            "planned_model_items": len(bounds),
            "planned_template_items": len(cases),
            "repeats": REPEATS,
            "retries": RETRIES,
            "client_retries": baseline.CLIENT_RETRIES,
            "attempt_interval_seconds": interval_seconds,
            "prices": prices.record(),
            "one_attempt_per_item_bound_usd": usd(sum(bounds, Decimal(0))),
            "all_attempts_bound_usd": usd(sum(bounds, Decimal(0)) * (RETRIES + 1)),
            "run_ceiling_usd": usd(max_usd) if max_usd is not None else None,
            "ledger_before_usd": baseline._usd(before),
            "study_ceilings_usd": baseline._usd(Ledger.ceilings(PHASE)),
        }
        meter = (
            baseline.Meter(prices, ledger, SETTINGS, PHASE, run_id, max_usd)
            if execute and ledger
            else None
        )
        run.mkdir(parents=True, exist_ok=False)
        start_run(run, plan)
        closeout = await _record_items(run, items, meter, interval_seconds)
        spend = ledger.for_run(run_id) if ledger else None
        if spend is not None:
            # The ledger retains charges for attempts independently of output classification.
            spend["matches_recorded_spend"] = (
                spend["reserved_attempts"] == closeout["metered_attempts"]
                and Decimal(spend["counted_usd"]) == closeout["recorded_spend"]
            )
        close_run(
            run,
            {
                **plan,
                "status": closeout["status"],
                "ended_at": baseline._now(),
                "stop": closeout["stop"],
                "progress": closeout["progress"],
                "spend_reconciliation": spend,
                "ledger_after_usd": baseline._usd(ledger.totals(PHASE)) if ledger else {},
            },
        )
    return run


def _source_hashes() -> dict[str, str]:
    # The private overlay records the study tooling as well as the frozen template files.
    modules = (
        "baseline.py",
        "matched.py",
        "minimised.py",
        "reference.py",
        "run_records.py",
        "spend.py",
    )
    return {name: sha256(Path(__file__).with_name(name)) for name in modules}


def _mismatched_model(call: baseline.ExplanationCall) -> bool:
    return (
        call.source == "model" or call.response_model is not None
    ) and call.response_model != RESPONSE_MODEL


async def _record_items(
    run: Path, items: list[PlannedItem], meter: baseline.Meter | None, interval: float
) -> dict:
    progress: Counter = Counter(
        {
            "sent_model_items": 0,
            "sent_model_attempts": 0,
            "recorded_model_items": 0,
            "usable_model_outputs": 0,
            "failed_model_items": 0,
            "fallback_model_items": 0,
            "model_mismatch_items": 0,
            "template_outputs": 0,
        }
    )
    status = "completed"
    stop = None
    recorded_spend = Decimal(0)
    metered_attempts = 0

    async def pace():
        await asyncio.sleep(interval)

    with (
        (run / "requests.jsonl").open("w", encoding="utf-8", newline="\n") as requests,
        (run / "responses.jsonl").open("w", encoding="utf-8", newline="\n") as responses,
    ):
        for planned in items:
            request = dict(planned.record)
            item = request["item"]
            if planned.analyst is None:
                progress["template_outputs"] += 1
                response = {
                    "item": item,
                    "outcome": "template",
                    "explanation_source": "fallback",
                    "text": planned.template,
                    "attempts": [],
                }
            elif meter is None:
                requests.write(_line(request))
                continue
            else:
                key = f"{run.name}/{item['case_id']}/{item['arm']}/{item['repeat']}"
                done = await baseline._attempts(planned.analyst, RETRIES, meter, key, pace)
                if done.stop is not None:
                    status = "budget_stopped"
                    stop = {**done.stop, "before": {**item, "attempt": len(done.calls) + 1}}
                if not done.calls:
                    break
                sent = [call for call in done.calls if call.request is not None]
                if sent:
                    request.update(sent=True, request=sent[-1].request)
                progress["sent_model_items"] += int(bool(sent))
                progress["sent_model_attempts"] += len(sent)
                progress["recorded_model_items"] += 1
                metered_attempts += len(done.spent)
                recorded_spend += sum(done.spent)
                response = baseline._response_record(item, baseline._now(), done, metered=True)
                last = done.calls[-1]
                if _mismatched_model(last):
                    status = "model_mismatch"
                    stop = {"item": item, "reported_model": last.response_model}
                    response["outcome"] = "model_mismatch"
                progress[
                    {
                        "model": "usable_model_outputs",
                        "failed": "failed_model_items",
                        "fallback": "fallback_model_items",
                        "model_mismatch": "model_mismatch_items",
                    }[response["outcome"]]
                ] += 1
            requests.write(_line(request))
            responses.write(_line(response))
            requests.flush()
            responses.flush()
            if stop is not None:
                break
    progress["unstarted_model_items"] = (
        sum(item.analyst is not None for item in items) - progress["recorded_model_items"]
    )
    return {
        "status": status,
        "stop": stop,
        "progress": dict(progress),
        "metered_attempts": metered_attempts,
        "recorded_spend": recorded_spend,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--case-set", required=True)
    parser.add_argument("--freeze", required=True)
    parser.add_argument("--prices", required=True)
    parser.add_argument("--ledger")
    parser.add_argument("--max-usd")
    parser.add_argument("--interval-seconds", type=float, default=61)
    parser.add_argument(
        "--execute", action="store_true", help="send the approved paid model requests"
    )
    args = parser.parse_args(argv)
    try:
        inside = baseline.inside_working_directory
        run = asyncio.run(
            run_matched(
                args.out,
                inside(args.case_set),
                inside(args.freeze),
                Prices.load(inside(args.prices)),
                execute=args.execute,
                ledger=Ledger(inside(args.ledger)) if args.ledger else None,
                max_usd=Decimal(args.max_usd) if args.max_usd is not None else None,
                interval_seconds=args.interval_seconds,
            )
        )
    except (ValueError, OSError, KeyError, InvalidOperation, RuntimeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(run)
    result = json.loads((run / "manifest.json").read_text(encoding="utf-8"))
    return int(result["status"] != "completed")


if __name__ == "__main__":
    sys.exit(main())
