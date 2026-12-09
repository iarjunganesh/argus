# Research notes

Working documents and artifacts for the study in [`../ARGUS-V2-PLAN.md`](../ARGUS-V2-PLAN.md).
Current progress is recorded in [the handoff](../../HANDOFF.md).

| Document | What it is | Status |
| --- | --- | --- |
| [data-rule-proposal.md](data-rule-proposal.md) | Why the data rule reads as it does, what changed with it, and the check of the stand-in names | Accepted on 2026-11-13 and carried out (#29); condensed to the record on 2026-11-16 |
| [baseline.md](baseline.md) | How to run the week 1 baseline command, its spending stop, and what its records hold | Model baseline captured 2026-11-25, with 24 model outputs across 30 items |
| [study-protocol.md](study-protocol.md) | Procedures for the matched explanation study: cases, arms, reference, failure conditions, measures and analysis | Frozen, 2026-11-25 (written 2026-11-16; model and budget approved 2026-11-22); binding on every study run, and later changes are dated amendments |
| [study-cases.json](study-cases.json) | The original generated study cases and their code-derived references | Generated and structurally checked 2026-11-25. Author review of the original set is pending. The separate confirmatory references were reviewed |
| [study-data-design.md](study-data-design.md) | The data rule and stand-in migration (done), typed findings as the scoring reference, and the design of two later studies | Working draft; the two later studies are deferred |
| [analyst-workspace-design.md](analyst-workspace-design.md) | The web UI as an analyst's workspace: the report as a case file, the demo cases as a queue, and a simulated review kept in the browser | Approved on 2026-11-18 and built: A in #40, B in #41 (2026-11-22) |
| [related-work.md](related-work.md) | Papers, regulation and data licences surveyed on 2026-09-30 | Dated notes; recheck before citing |
| [perpetual-kyc-sources.md](perpetual-kyc-sources.md) | Sources on ongoing monitoring, sanctions and PEP rules, and free public company data (2026-09-27) | Dated notes; the monitoring work is deferred |

## Reproduce the study cases

Run from the repository root with the local data plane.

```sh
uv run python -m argus.study.reference --out docs/research/study-cases.json
```

The generator uses seed `20261125` and records its version, the case payload hashes and
the policy version. Each of the eight strata has one tuning case and two held-out cases.
The generated reference includes required facts and their evidence, the retrieved regulatory
passages, uncertainty, pending review, and the actions and obligations from the same decision
record production uses. The corporate assessment skipped by design for an individual is
outside the required facts. Record author adjustments and their reasons in the reference
generator's `manual_changes` entries and regenerate the artifact. The export runs offline.

The [arm B builder](../../src/argus/study/minimised.py) shares the arm A instructions, decision
fields and regulatory excerpts. It removes the entity name and writes one bounded line per
typed finding. The line-to-finding IDs and required fact presence are saved-request metadata.
Arm B was structurally checked on the eight tuning cases.

## Week 3 matched runner

Both matched runs passed closeout verification. The original run remains exploratory. The
confirmatory blinding check used 159 held-out model outputs and failed the masking-artifact
criterion on 2026-12-08. Annotation stopped at that gate. See the [handoff](../../HANDOFF.md)
for the run history and next step.

Use `python -m argus.study.matched` with `--out`, `--case-set`, `--freeze` and `--prices`.
The default is an offline preflight. It prepares the 240 paired model inputs and writes one
fixed-template output per case. It verifies the frozen case and reference data, source and
template hashes before running, then seals the plan and records under the chosen output
directory. The case split stays in the item keys.

Dispatch requires `--execute`, the shared `--ledger`, an explicit `--max-usd`, and the
approved Azure OpenAI configuration. A separate per-run cap is checked before each attempt
alongside the study ceiling. Each attempt, retries included, waits the configured
`--interval-seconds`. The runner records a budget stop or a different reported model version
before ending dispatch. The protocol assigns the primary comparison to the held-out split.

The durable-execution proposal is in [`../roadmap/durable-execution.md`](../roadmap/durable-execution.md).
