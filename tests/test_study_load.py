"""Exercise the metered production call through SDK retries in a mock transport."""

import json
from decimal import Decimal
from types import SimpleNamespace

import httpx
import httpx2
import pytest
from openai import AsyncOpenAI, DefaultAsyncHttpxClient

from argus import models
from argus.agents.compliance.tools.explain_decision import AnalystRequest
from argus.study import load
from argus.study.spend import Ledger, cost, upper_bound
from tests.test_study_baseline import PRICES
from tests.test_study_matched import CASE_SET, lines


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.fixture
def offline_inputs(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    prices = tmp_path / "prices.json"
    prices.write_text(
        json.dumps(
            {
                "currency": "USD",
                "input": 0.825,
                "cached_input": 0.0825,
                "output": 4.95,
                "source": "Synthetic test receipt",
                "checked": "2026-11-28",
            }
        ),
        encoding="utf-8",
    )
    cases = tmp_path / "cases.json"
    cases.write_bytes(CASE_SET.read_bytes())
    return ["--case-set", "cases.json", "--prices", "prices.json"]


def test_offline_plan_reproduces_and_does_not_touch_the_ledger(
    offline_inputs, tmp_path, monkeypatch, capsys
):
    ledger = tmp_path / "spend.jsonl"
    original = b'{"phase":"week 1","key":"old", "event":"reserved","usd":"1"}\n'
    ledger.write_bytes(original)

    def forbidden():
        pytest.fail("preflight called the model factory")

    monkeypatch.setattr(models, "get_chat_model", forbidden)
    for name in ("one", "two"):
        assert load.main([*offline_inputs, "--out", name]) == 0
    first = read(next((tmp_path / "one").rglob("plan.json")))
    second = read(next((tmp_path / "two").rglob("plan.json")))
    assert first["planned_requests_sha256"] == second["planned_requests_sha256"]
    assert first["planned_items"] == 72
    assert Decimal(first["worst_case_usd"]) < load.RUN_CAP
    assert ledger.read_bytes() == original
    assert capsys.readouterr().out.splitlines()[:3] == [
        "72 items planned",
        "Plan hash reproduced: yes",
        "Worst case below the cap: yes",
    ]


def completion(model=load.RESPONSE_MODEL, content="An invented reply."):
    return {
        "id": "stub",
        "model": model,
        "object": "chat.completion",
        "created": 0,
        "choices": [
            {
                "index": 0,
                "message": {"role": "assistant", "content": content},
                "finish_reason": "stop",
            }
        ],
        "usage": {"prompt_tokens": 20, "completion_tokens": 10, "total_tokens": 30},
    }


@pytest.fixture
def stub(monkeypatch):
    seen = []
    replies = []
    pauses = []

    async def pause(seconds):
        pauses.append(seconds)

    def handler(request):
        seen.append(json.loads(request.content))
        reply = replies.pop(0)
        if isinstance(reply, httpx.Response):
            return reply
        return (
            httpx.Response(429, json={"error": "invented"})
            if reply is None
            else httpx.Response(200, json=reply)
        )

    client = AsyncOpenAI(api_key="invented", base_url="https://example.invalid/")
    mock = httpx.MockTransport(handler)

    async def handle(request):
        # The locked SDK's default client uses HTTPX2. Feed it the legacy mock's response.
        legacy = httpx.Request(request.method, str(request.url), content=request.content)
        reply = await mock.handle_async_request(legacy)
        return httpx2.Response(
            reply.status_code, headers=reply.headers.items(), content=reply.content
        )

    monkeypatch.setattr(AsyncOpenAI, "_calculate_retry_timeout", lambda *args, **kw: 0)
    monkeypatch.setattr(
        load,
        "DefaultAsyncHttpxClient",
        lambda **options: DefaultAsyncHttpxClient(
            transport=httpx2.MockTransport(handle),
            **options,
        ),
    )
    monkeypatch.setattr(
        models,
        "get_chat_model",
        lambda: models.ChatModel(
            "azure-openai",
            "gpt-5.4-mini",
            client,
            True,
        ),
    )
    return replies, seen, pauses, pause


def plan(*limits):
    return [
        load.LoadItem("S1-01", limit, AnalystRequest("Invented request.", "Invented fallback."))
        for limit in limits
    ]


@pytest.mark.parametrize(
    ("replies", "statuses", "outcome", "settlements"),
    [
        ([completion()], [[200]], "model", 3),
        ([None, completion()], [[429], [200]], "model", 2),
        ([None, None, None], [[429], [429], [429]], "failed", 0),
        ([completion(content="")], [[200]], "fallback", 3),
    ],
)
async def test_records_and_settles_actual_sdk_attempts(
    replies,
    statuses,
    outcome,
    settlements,
    stub,
    tmp_path,
):
    queued, seen, _, pause = stub
    queued.extend(replies)
    ledger = Ledger(tmp_path / "spend.jsonl")
    run, result = await load.execute(tmp_path, plan(4), PRICES, ledger, load.RUN_CAP, {}, pause)
    assert result == {"status": "completed", "ledger_reconciles": True, "headroom": True}
    (request,) = lines(run / "requests.jsonl")
    (response,) = lines(run / "responses.jsonl")
    assert request["request"] == seen[-1]
    assert [attempt["statuses"] for attempt in response["attempts"] if attempt["sent"]] == statuses
    assert response["outcome"] == outcome
    assert response["text"] == (
        "An invented reply." if outcome == "model" else "Invented fallback."
    )
    totals = ledger.for_run(run.name)
    assert totals["reserved_attempts"] == 3 and totals["settled_attempts"] == settlements
    bound = upper_bound(PRICES, "Invented request.", load.SETTINGS)
    assert Decimal(totals["retained_usd"]) == bound * (3 - settlements)
    expected = cost(PRICES, completion()["usage"]) if settlements else Decimal(0)
    assert Decimal(totals["settled_usd"]) == expected
    assert read(run / "closeout.json")["bursts"]["4"]["http_429"] == sum(
        429 in row for row in statuses
    )


async def test_version_change_stops_next_burst_and_keeps_its_usage(stub, tmp_path):
    queued, _, pauses, pause = stub
    queued.extend((completion(), completion(model="invented-other-version")))
    ledger = Ledger(tmp_path / "spend.jsonl")
    run, result = await load.execute(
        tmp_path, plan(4, 8, 16), PRICES, ledger, load.RUN_CAP, {}, pause
    )
    assert result["status"] == "model_mismatch"
    assert result["ledger_reconciles"]
    assert pauses == [120]
    assert [row["outcome"] for row in lines(run / "responses.jsonl")] == ["model", "model_mismatch"]


async def test_worst_case_reaching_run_cap_refuses_before_dispatch(stub, tmp_path):
    _, seen, _, pause = stub
    ledger = Ledger(tmp_path / "spend.jsonl")
    price = upper_bound(PRICES, "Invented request.", load.SETTINGS)
    with pytest.raises(ValueError, match="worst case"):
        await load.execute(tmp_path, plan(4), PRICES, ledger, price * 3, {}, pause)
    assert not seen and not ledger.path.exists()


async def test_study_cap_refuses_whole_item_without_partial_reservation(stub, tmp_path):
    _, seen, _, pause = stub
    ledger = Ledger(tmp_path / "spend.jsonl")
    ledger.reserve("old", "week 3", Decimal("19.99"))
    before = ledger.path.read_bytes()
    run, result = await load.execute(tmp_path, plan(4, 8), PRICES, ledger, load.RUN_CAP, {}, pause)
    assert result == {"status": "budget_stopped", "ledger_reconciles": True, "headroom": False}
    assert not seen and ledger.path.read_bytes() == before
    assert lines(run / "responses.jsonl")[0]["outcome"] == "not_sent"


async def test_redirect_keeps_both_statuses_under_one_sdk_attempt(stub, tmp_path):
    queued, seen, _, pause = stub
    queued.extend((httpx.Response(307, headers={"location": "/redirected"}), completion()))
    ledger = Ledger(tmp_path / "spend.jsonl")
    run, result = await load.execute(tmp_path, plan(4), PRICES, ledger, load.RUN_CAP, {}, pause)
    (response,) = lines(run / "responses.jsonl")
    assert result["ledger_reconciles"]
    assert len(seen) == 2
    sent = [attempt for attempt in response["attempts"] if attempt["sent"]]
    assert [attempt["statuses"] for attempt in sent] == [[307, 200]]


@pytest.mark.parametrize("configured", ["local", "azure"])
async def test_build_plan_refuses_other_data_planes(configured, monkeypatch):
    monkeypatch.setattr(load, "configured_backend", lambda: configured)
    monkeypatch.setattr(load, "get_data_plane", lambda: SimpleNamespace(backend="azure"))
    with pytest.raises(ValueError, match="local data plane"):
        await load.build_plan(CASE_SET)


def test_offline_cli_refuses_changed_cases(offline_inputs, tmp_path, capsys):
    (tmp_path / "cases.json").write_text("{}", encoding="utf-8")
    assert load.main([*offline_inputs, "--out", "sealed"]) == 2
    assert capsys.readouterr().out == "Load-run preflight failed\n"
    assert not (tmp_path / "sealed").exists()


def test_paid_cli_requires_both_dispatch_flags(offline_inputs, tmp_path, capsys):
    with pytest.raises(SystemExit) as error:
        load.main([*offline_inputs, "--out", "sealed", "--execute"])
    assert error.value.code == 2
    assert "requires a shared ledger" in capsys.readouterr().err
    assert not (tmp_path / "sealed").exists()


@pytest.mark.parametrize("mismatch", [False, True])
def test_paid_cli_reports_only_allowed_status_lines(
    mismatch, offline_inputs, stub, monkeypatch, capsys
):
    queued, _, _, _ = stub
    response_model = "invented-other-model" if mismatch else load.RESPONSE_MODEL
    queued.append(completion(model=response_model))

    async def invented_plan(_case_set):
        return plan(4)

    monkeypatch.setattr(load, "build_plan", invented_plan)
    args = [*offline_inputs, "--out", "sealed", "--ledger", "ledger.jsonl", "--max-usd", "6.00"]
    assert load.main([*args, "--execute"]) == int(mismatch)
    assert capsys.readouterr().out.splitlines() == [
        "Stopped: model_mismatch" if mismatch else "Completed",
        "Ledger reconciles: yes",
        "Remaining headroom covers Weeks 4 and 5: yes",
    ]


def test_paid_cli_refuses_nonproduction_settings(offline_inputs, monkeypatch, capsys):
    client = AsyncOpenAI(api_key="invented", max_retries=0)
    monkeypatch.setattr(
        models,
        "get_chat_model",
        lambda: models.ChatModel("azure-openai", "gpt-5.4-mini", client, True),
    )
    args = [*offline_inputs, "--out", "sealed", "--ledger", "ledger.jsonl", "--max-usd", "6.00"]
    assert load.main([*args, "--execute"]) == 2
    assert capsys.readouterr().out.splitlines()[-3:] == [
        "Stopped: preflight or recording error",
        "Ledger reconciles: no",
        "Remaining headroom covers Weeks 4 and 5: no",
    ]
