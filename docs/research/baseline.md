# The week 1 baseline command

Status: **model baseline captured on 2026-11-25.** The command was built on 2026-11-22 and its
spending stop was added on 2026-11-25. The protocol it follows was frozen on 2026-11-25
([`study-protocol.md`](study-protocol.md), section 16).

The first paid run recorded 24 model outputs and six failed items across 30 planned items.
Every demo had at least three model outputs. All successful replies reported
`gpt-5.4-mini-2026-03-17`. The ledger counts both reported usage and retained reservations
from rate-limit and connection errors.

The command captures today's analyst explanation (arm A) for the six demo scenarios, five times
each, with the exact prompt, the model configuration and who wrote each output:

```sh
uv run python -m argus.study.baseline --out <folder> [--repeats 5]
    [--prices <prices.json> --ledger <spend.jsonl>] [--related-run <run-id>]
```

The last line of standard output gives the run's folder,
`<folder>/baseline-<UTC time>-<suffix>/`. Each run gets its own folder. The command exits with
0 when the run finished, 1 when it stopped at a spending ceiling (the reason is on standard
error and in the manifest), and 2 on a configuration or file error.

## What it runs

Each scenario reaches the Compliance agent as the workflow builds it: the request and the four
recorded agent responses (`demo_response` and `compliance_payload` in the orchestrator). The
Compliance agent's own preparation (`prepare`) evaluates the findings and retrieves the
regulations. The production code then writes the prompt (`analyst_request`) and sends it
(`request_explanation`), so the prompt is the one a live assessment sends; a test checks that
for all six scenarios. A request that fails is retried twice with the identical request
(protocol section 8). The OpenAI client's own retries (two by default) are turned off for these
calls, so every request sent is an attempt the run records. The run refuses any data plane but
the local one (section 2).

The model is the one `ARGUS_MODEL_PROVIDER` configures (`src/argus/models.py`). Without one
(`ARGUS_MODEL_PROVIDER=none`, the default), every output is the template, labelled `fallback`:
that checks the command, is not a model baseline, and spends nothing.

For the study's Azure OpenAI deployment, set `ARGUS_MODEL_PROVIDER=azure-openai` on the command
itself rather than in `.env`, where it would make local API runs paid as well, with
`AZURE_OPENAI_ENDPOINT` and `AZURE_OPENAI_DEPLOYMENT=gpt-5.4-mini` in `.env` and no
`AZURE_OPENAI_API_KEY`. The account accepts no keys (the template turns key access off), so the
command signs in as the `az login` user, who needs the Cognitive Services OpenAI User role on
the account: Owner grants no access to the model itself. On 25 November 2026 one test call
outside the study signed in this way and the API answered as `gpt-5.4-mini-2026-03-17`.

## Prices and the spending stop

A run with a model refuses to start without `--prices` and `--ledger` (protocol section 8;
`src/argus/study/spend.py`). Both must be inside the folder the command runs in (usually the
repository, for example under the ignored `.local/`); a path that leads elsewhere, through `..`
or a link, is refused, because an agent may choose the command's arguments.

- **Prices** are a JSON file in US dollars per million tokens, with where and when they were
  checked. Check them on the day of the run; the manifest records the file's values.

  ```json
  {"currency": "USD", "input": 0.825, "cached_input": 0.0825, "output": 4.95,
   "source": "<the retail price query and its meters>", "checked": "2026-11-22"}
  ```

  These are the Data Zone Standard rates for `gpt-5.4-mini` in Sweden Central checked on
  2026-11-22 and again on 2026-11-25. Use the
  [Azure retail price query](https://prices.azure.com/api/retail/prices?currencyCode=%27USD%27&api-version=2023-01-01-preview&$filter=armRegionName%20eq%20%27swedencentral%27%20and%20productName%20eq%20%27Azure%20OpenAI%20GPT5%27%20and%20contains%28meterName%2C%20%275.4%20mini%27%29)
  with the three consumption SKUs `5.4 mini Inp Dz`, `5.4 mini cd Inp Dz` and `5.4 mini Opt Dz`.
- **The ledger** is one file of JSON lines for the whole study, so its totals carry across runs
  and restarts. Use the same file for every run; a new file starts the study's total at zero.
  It is created on the first attempt.
- **One run at a time.** A run holds the ledger while it runs, through a lock file beside it
  (`<ledger>.lock`, naming the run), and reads the ledger afresh once it holds it. A second run
  refuses to start (exit 2) while the lock exists. If a run is killed, its lock stays: remove
  it by hand once no run is active.
- **Before each attempt**, retries included, the run reserves an upper bound on the attempt's
  cost: every prompt byte priced as an uncached input token (a token is at least one byte), 16
  tokens of message framing, and the whole completion allowance (`max_completion_tokens`, 4000
  for a reasoning model, reasoning included) priced as output. The reservation is written and
  flushed to disk before the request is sent.
- **After the attempt**, the reservation is settled at the cost the reply's usage reports
  (cached input at its own rate). A failed call, or a reply without usage, keeps its whole
  reservation, since it may still be billed.
- **The stop.** A reservation that would take the study's total past US$20, or week 1's past
  US$2, is not made: the run sends nothing more, writes what ran, and records the stop.

At the rates rechecked on 2026-11-25, the 30 first attempts reserve about US$0.64 in total. If
all 90 possible attempts keep their full reservations, the run counts about US$1.91 against
week 1's US$2. The cost settled for one run determines how much of the ceiling is available
for any later run.

## What a run holds

The records of protocol section 13:

| File | What it holds |
| --- | --- |
| `plan.json` | Written before dispatch. The run ID, ARGUS and protocol commits, relevant source SHA-256 hashes, policy version, ordered case IDs and payload hashes, case set hash, arm, planned items, retry settings, model, sourced prices and starting ledger position |
| `manifest.json` | The plan plus the closeout status, planned, recorded, unstarted, sent, usable, failed and fallback counts, actual request attempts, settled and retained spend, ledger reconciliation, and SHA-256 hashes of the plan and both JSONL files |
| `requests.jsonl` | Per item (case, arm, repeat): the exact request (model, messages, settings), whether it was sent, the input exposure and the regulatory passages retrieved |
| `responses.jsonl` | Per item: the outcome (`model`, `fallback` or `failed`), the explanation source, the text, the response's model and ID, the usage, the latency, and each attempt's error and, in a run with a model, what it counted against the ceilings |

Input exposure lists each case string (the entity name, the matched names in the screening
evidence, and the typed findings' summaries) with whether it appears in the prompt exactly and
after case-folding and collapsing spaces (section 9.1). No secret, endpoint or key is written.

A model output in arm A counts only when its outcome is `model`; `fallback` and `failed` items
are excluded and counted (section 11). A run that stopped at a ceiling reports its partial
results as such.

Use an ignored directory such as `.local/study/runs` for `--out`. Its `run-index/` has
write-once `<run-id>.started.json` and `<run-id>.closed.json` entries that hash the plan
and final manifest respectively. If the process is interrupted, inspect the plan, any
completed item records and the ledger together. An in-flight attempt may have a retained
reservation with no recorded response. A separate follow-up can refer to the original with
`--related-run` and gets its own ID. The baseline's protocol still governs when a paid
follow-up is allowed.
