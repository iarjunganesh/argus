"""Meter concurrent calls through the production explanation client."""

import argparse
import asyncio
import hashlib
import json
import logging
import math
from collections import Counter
from collections.abc import Awaitable, Callable
from contextvars import ContextVar
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from decimal import Decimal, InvalidOperation
from itertools import groupby
from pathlib import Path
from statistics import median
from unittest.mock import patch
from uuid import uuid4

from httpx2 import Request, Response
from openai import DefaultAsyncHttpxClient

from argus import models
from argus.agents.compliance.agent import prepare
from argus.agents.compliance.tools import explain_decision
from argus.agents.compliance.tools.explain_decision import AnalystRequest
from argus.data_plane import configured_backend, get_data_plane
from argus.study import matched, readiness_io
from argus.study.baseline import inside_working_directory
from argus.study.run_records import sha256, write_record
from argus.study.spend import STUDY_CEILING, Ledger, Prices, cost, upper_bound, usd

CONCURRENCY = (4, 8, 16)
PAUSE_SECONDS = 120
ATTEMPTS = 3
PHASE = "week 3 load"
RUN_CAP = Decimal("6.00")
RESPONSE_MODEL = matched.RESPONSE_MODEL
SETTINGS = matched.SETTINGS
CASE_SET_SHA256 = "bf5f7762ca59411e81d7e8912731e15ccab93820c597694239eb4cc8c54d7fc0"
REMAINING_ITEMS = 300 + 200


@dataclass(frozen=True)
class LoadItem:
    case_id: str
    concurrency: int
    analyst: AnalystRequest

    def identity(self) -> dict:
        return {"case_id": self.case_id, "concurrency": self.concurrency}

    def body(self) -> dict:
        return {
            "model": matched.MODEL["model"],
            "messages": [{"role": "user", "content": self.analyst.prompt}],
            **SETTINGS,
        }


async def build_plan(case_set: Path) -> list[LoadItem]:
    if configured_backend() != "local" or get_data_plane().backend != "local":
        raise ValueError("The load study requires the local data plane.")
    raw_cases = await asyncio.to_thread(case_set.read_bytes)
    if hashlib.sha256(raw_cases).hexdigest() != CASE_SET_SHA256:
        raise ValueError("The load study requires the original frozen case set.")
    cases = json.loads(raw_cases)["cases"]
    prepared = [
        (row["case_id"], (await prepare(row["payload"], row["case_id"])).analyst_request())
        for row in cases
    ]
    return [
        LoadItem(case_id, limit, analyst) for limit in CONCURRENCY for case_id, analyst in prepared
    ]


def planned_requests_hash(items: list[LoadItem]) -> str:
    rows = (matched._line({"item": item.identity(), "request": item.body()}) for item in items)
    return hashlib.sha256("".join(rows).encode()).hexdigest()


def _bound(prices: Prices, item: LoadItem) -> Decimal:
    return upper_bound(prices, item.analyst.prompt, SETTINGS)


class LoadCapError(ValueError):
    """The entire plan cannot fit under its run ceiling."""


def _plan_record(items: list[LoadItem], prices: Prices, cap: Decimal, provenance: dict) -> dict:
    bounds = [_bound(prices, item) for item in items]
    worst = sum(bounds, Decimal(0)) * ATTEMPTS
    if not cap.is_finite() or cap > RUN_CAP or worst >= cap:
        raise LoadCapError("The worst case must be strictly below the run cap.")
    return {
        "provenance": provenance,
        "created_at_utc": datetime.now(UTC).isoformat(),
        "planned_items": len(items),
        "planned_requests_sha256": planned_requests_hash(items),
        "worst_case_usd": usd(worst),
        "maximum_attempt_bound_usd": usd(max(bounds)),
        "run_cap_usd": usd(cap),
        "prices": prices.record(),
        "response_model": RESPONSE_MODEL,
        "concurrency": list(CONCURRENCY),
        "pause_seconds": PAUSE_SECONDS,
        "maximum_attempts_per_item": ATTEMPTS,
    }


def _new_run(out: Path, kind: str) -> Path:
    run = out / f"{kind}-{datetime.now(UTC):%Y%m%dT%H%M%SZ}-{uuid4().hex[:6]}"
    run.mkdir(parents=True, exist_ok=False)
    return run


@dataclass
class HttpAttempt:
    request: dict
    statuses: list[int]


# SDK retry indices remain the same across redirects. The context is inherited by the HTTP hooks.
_http_attempts: ContextVar[dict[int, HttpAttempt]] = ContextVar("load_http_attempts")


async def _on_request(request: Request) -> None:
    index = int(request.headers["x-stainless-retry-count"])
    attempts = _http_attempts.get()
    if index not in attempts:
        attempts[index] = HttpAttempt(json.loads(request.content), [])


async def _on_response(response: Response) -> None:
    index = int(response.request.headers["x-stainless-retry-count"])
    _http_attempts.get()[index].statuses.append(response.status_code)


def _reserve_item(
    ledger: Ledger, run: Path, item: LoadItem, bound: Decimal, cap: Decimal
) -> list[str]:
    reservation = bound * ATTEMPTS
    current = Decimal(ledger.for_run(run.name)["counted_usd"])
    if current + reservation > cap or ledger.totals(PHASE)["study"] + reservation > STUDY_CEILING:
        return []
    keys = [
        f"{run.name}/{item.case_id}/c{item.concurrency}/attempt-{n}" for n in range(1, ATTEMPTS + 1)
    ]
    # There is no await between the combined ceiling check and these reservations.
    for key in keys:
        ledger.reserve(key, PHASE, bound)
    return keys


def _settle_item(ledger, keys, observed, final_cost, bound) -> list[dict]:
    final = max(observed, default=-1)
    attempts = []
    for index, key in enumerate(keys):
        http = observed.get(index)
        amount = final_cost if index == final else None
        if http is None:
            amount = Decimal(0)
        if amount is not None:
            ledger.settle(key, amount)
        attempts.append(
            {
                "key": key,
                "sent": http is not None,
                "statuses": http.statuses if http else [],
                "request": http.request if http else None,
                "reserved_usd": usd(bound),
                "settled_usd": usd(amount) if amount is not None else None,
            }
        )
    return attempts


async def _item(
    run: Path, item: LoadItem, prices: Prices, ledger: Ledger, cap: Decimal
) -> tuple[dict, dict]:
    request = {"item": item.identity(), "request": item.body(), "sent": False}
    bound = _bound(prices, item)
    keys = _reserve_item(ledger, run, item, bound, cap)
    if not keys:
        return request, {"item": item.identity(), "outcome": "not_sent", "attempts": []}
    observed: dict[int, HttpAttempt] = {}
    token = _http_attempts.set(observed)
    try:
        call = await explain_decision.request_explanation(item.analyst)
    finally:
        _http_attempts.reset(token)
    request["sent"] = bool(observed)
    attempts = _settle_item(ledger, keys, observed, cost(prices, call.usage), bound)
    outcome: str = call.source
    if matched._mismatched_model(call):
        outcome = "model_mismatch"
    elif call.error_kind in {"call", "unavailable"}:
        outcome = "failed"
    return request, {
        "item": item.identity(),
        "outcome": outcome,
        "text": call.text,
        "explanation_source": call.source,
        "response_model": call.response_model,
        "response_id": call.response_id,
        "usage": call.usage,
        "latency_seconds": call.latency_seconds,
        "error_kind": call.error_kind,
        "attempts": attempts,
    }


def _burst_summary(rows: list[dict]) -> dict:
    attempts = [attempt for row in rows for attempt in row["attempts"]]
    sent = [attempt for attempt in attempts if attempt["sent"]]
    latencies = sorted(
        row["latency_seconds"] for row in rows if row.get("latency_seconds") is not None
    )
    outcomes = Counter(row["outcome"] for row in rows)
    fallback = sum(row.get("explanation_source") == "fallback" for row in rows)
    denominator = len(rows) - outcomes["not_sent"]
    tokens: Counter = Counter()
    for row in rows:
        usage = row.get("usage") or {}
        tokens.update({name: usage.get(name, 0) for name in ("prompt_tokens", "completion_tokens")})
        tokens["reasoning_tokens"] += (usage.get("completion_tokens_details") or {}).get(
            "reasoning_tokens"
        ) or 0
    return {
        "outcomes": outcomes,
        "fallback": {
            "items": fallback,
            "denominator": denominator,
            "rate": fallback / denominator if denominator else None,
        },
        "sent_attempts": len(sent),
        "http_429": sum(attempt["statuses"].count(429) for attempt in sent),
        "latency_seconds": {
            "median": median(latencies),
            "p95": latencies[math.ceil(0.95 * len(latencies)) - 1],
            "max": latencies[-1],
        }
        if latencies
        else None,
        "tokens": tokens,
        "spend": _meter_summary(attempts),
    }


def _meter_summary(attempts: list[dict]) -> dict:
    settled = [Decimal(a["settled_usd"]) for a in attempts if a["settled_usd"] is not None]
    retained = [Decimal(a["reserved_usd"]) for a in attempts if a["settled_usd"] is None]
    usage, unknown = sum(settled, Decimal(0)), sum(retained, Decimal(0))
    return {
        "reserved_attempts": len(attempts),
        "settled_attempts": len(settled),
        "settled_usd": usd(usage),
        "retained_usd": usd(unknown),
        "counted_usd": usd(usage + unknown),
    }


async def _bursts(run, items, prices, ledger, cap, pause) -> tuple[str, dict[int, list[dict]]]:
    status = "completed"
    rows: dict[int, list[dict]] = {}
    with (
        (run / "requests.jsonl").open("x", encoding="utf-8", newline="\n") as requests,
        (run / "responses.jsonl").open("x", encoding="utf-8", newline="\n") as responses,
    ):
        for limit, group in groupby(items, key=lambda item: item.concurrency):
            if rows:
                await pause(PAUSE_SECONDS)
            semaphore = asyncio.Semaphore(limit)
            batch: list[dict] = []

            async def record(
                item: LoadItem, semaphore: asyncio.Semaphore = semaphore, batch: list[dict] = batch
            ) -> None:
                async with semaphore:
                    request, response = await _item(run, item, prices, ledger, cap)
                    requests.write(matched._line(request))
                    responses.write(matched._line(response))
                    requests.flush()
                    responses.flush()
                    batch.append(response)

            await asyncio.gather(*(record(item) for item in group))
            rows[limit] = batch
            if any(row["outcome"] == "model_mismatch" for row in batch):
                status = "model_mismatch"
                break
            if any(row["outcome"] == "not_sent" for row in batch):
                status = "budget_stopped"
                break
    return status, rows


def _model() -> models.ChatModel:
    chat = models.get_chat_model()
    settings = {"provider": chat.provider, "model": chat.model, "reasoning": chat.reasoning}
    if (
        settings != {name: matched.MODEL[name] for name in settings}
        or chat.client.max_retries != ATTEMPTS - 1
    ):
        raise ValueError("The production client settings differ from the frozen load plan.")
    return chat


async def execute(
    out: Path,
    items: list[LoadItem],
    prices: Prices,
    ledger: Ledger,
    cap: Decimal,
    provenance: dict,
    pause: Callable[[float], Awaitable[None]] = asyncio.sleep,
) -> tuple[Path, dict]:
    plan = _plan_record(items, prices, cap, provenance)
    chat = _model()
    run = _new_run(out, "load")
    with ledger.held(run.name):
        write_record(run / "plan.json", plan)
        hooks: dict[str, list[Callable[..., Awaitable[None]]]] = {
            "request": [_on_request],
            "response": [_on_response],
        }
        async with DefaultAsyncHttpxClient(event_hooks=hooks) as http_client:
            instrumented = replace(chat, client=chat.client.with_options(http_client=http_client))
            with patch.object(explain_decision, "get_chat_model", return_value=instrumented):
                status, rows = await _bursts(run, items, prices, ledger, cap, pause)
        measured = _meter_summary(
            [a for batch in rows.values() for row in batch for a in row["attempts"]]
        )
        reconciles = measured == ledger.for_run(run.name)
        total = ledger.totals(PHASE)["study"]
        headroom = (
            STUDY_CEILING - total >= Decimal(plan["maximum_attempt_bound_usd"]) * REMAINING_ITEMS
        )
        result = {"status": status, "ledger_reconciles": reconciles, "headroom": headroom}
        write_record(
            run / "closeout.json",
            {
                **result,
                "provenance": provenance,
                "ended_at_utc": datetime.now(UTC).isoformat(),
                "files_sha256": {
                    name: sha256(run / name)
                    for name in ("plan.json", "requests.jsonl", "responses.jsonl")
                },
                "meter": measured,
                "study_total_usd": usd(total),
                "bursts": {str(limit): _burst_summary(batch) for limit, batch in rows.items()},
            },
        )
    return run, result


def _yes(flag: bool) -> str:
    return "yes" if flag else "no"


def _report(result: dict) -> None:
    status = result["status"]
    print("Completed" if status == "completed" else f"Stopped: {status}")
    print(f"Ledger reconciles: {_yes(result['ledger_reconciles'])}")
    print(f"Remaining headroom covers Weeks 4 and 5: {_yes(result['headroom'])}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case-set", required=True)
    parser.add_argument("--prices", required=True)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--ledger")
    parser.add_argument("--max-usd", type=Decimal)
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args(argv)
    if args.execute and (args.ledger is None or args.max_usd is None):
        parser.error("Execution requires a shared ledger and an explicit run ceiling.")
    try:
        case_set = inside_working_directory(args.case_set)
        prices_path = inside_working_directory(args.prices)
        prices = Prices.load(prices_path)
        items = asyncio.run(build_plan(case_set))
        provenance = readiness_io.provenance(
            (case_set, prices_path), (Path(__file__), Path(matched.__file__))
        )
        if args.execute:
            _, result = asyncio.run(
                execute(
                    args.out,
                    items,
                    prices,
                    Ledger(inside_working_directory(args.ledger)),
                    args.max_usd,
                    provenance,
                )
            )
            _report(result)
            return int(result["status"] != "completed" or not result["ledger_reconciles"])
        plan = _plan_record(items, prices, RUN_CAP, provenance)
        replay = asyncio.run(build_plan(case_set))
        reproduced = planned_requests_hash(replay) == plan["planned_requests_sha256"]
        write_record(_new_run(args.out, "preflight") / "plan.json", plan)
        print(f"{len(items)} items planned")
        print(f"Plan hash reproduced: {_yes(reproduced)}")
        print("Worst case below the cap: yes")
        return int(not reproduced)
    except OSError, ValueError, RuntimeError, InvalidOperation:
        if args.execute:
            _report(
                {
                    "status": "preflight or recording error",
                    "ledger_reconciles": False,
                    "headroom": False,
                }
            )
        else:
            print("Load-run preflight failed")
        return 2


if __name__ == "__main__":
    logging.disable(logging.CRITICAL)
    raise SystemExit(main())
