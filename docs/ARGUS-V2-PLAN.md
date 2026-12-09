# ARGUS v2: a matched explanation study

Study design revised 2026-11-11, protocol drafted 2026-11-16, deployment status corrected
2026-11-19 and baseline status updated 2026-11-25. The controlled comparison comes first and
simplification is the follow-up question.

## Purpose

Run one bounded study on ARGUS, improve one thing it shows to be wrong, and publish an honest
technical write-up. Use the work to explore a direction in reliable, auditable AI systems for
regulated environments.

In ARGUS, fixed rules decide the score and tier, and a language model only writes the explanation
a human reviewer reads. The study asks what that explanation preserves, and how that depends on
what the model is given.

The research questions:

1. **Preservation.** When a model explains a fixed, rule-determined outcome, does the explanation
   keep the findings, the evidence references, the uncertainty and the human-review status?
2. **Input minimisation.** Does that change when the model receives only minimised, typed findings
   (categories, kinds and bounded values, each traced to a stable identifier) instead of the
   raw case (entity name, free-text findings)? What does the model see in each case?
3. **Failure conditions.** What happens to the explanation when case data carries an injected
   instruction, and when one workflow step's result is missing?

**Follow-up question, after the first write-up:** can the explanation be made simpler to read
while still preserving all of the above? This was the earlier plan's only question; it needs the
measures from questions 1 to 3 before it can be answered.

Success means the three questions answered on a small synthetic case set, one bounded improvement,
and one written account of the results, including failures: a short technical report with a
permanent identifier, and an article that summarises it. A peer-reviewed paper is a possible
later outcome, not a requirement for this study.

## How to use this plan

This is a planning document, not an agent instruction file. Repository rules for contributors and
coding agents live in [`AGENTS.md`](../AGENTS.md), and the current state and next step are in
[`HANDOFF.md`](../HANDOFF.md). Reference this plan explicitly when starting v2 work, and verify
behaviour in the code before relying on anything written here.

## Starting evidence and uncertainties

Checked against the typed-findings implementation on 2026-11-15; it was merged unchanged on
2026-11-16 (#31):

- **The analyst explanation receives the raw case.** `explain_decision()` in
  `src/argus/agents/compliance/tools/explain_decision.py` is wired into the Compliance agent. Its
  prompt contains the entity name, type and jurisdiction, the score, tier and tier basis, the
  sanctions and enhanced-due-diligence status, the first five `key_findings` strings, the first
  three regulatory triggers cut to 100 characters, and the five dimension scores.
- **Display findings still carry raw strings and can include names.** `key_findings` is now
  generated from canonical typed findings. A PEP summary still includes the screening text.
  The typed records and their evidence have not been minimised for a model.
- **Typed findings are the scoring reference.** Each discrepancy, match, ownership risk flag,
  deep chain, structuring/layering flag and typology hit is recorded, with assessment states,
  evidence, uncertainty, pending review and policy version. Cached agent scores are ignored.
  The report's `findings`, `evidence` and `decision_record` provide the exact reference; the
  string summaries do not preserve all of those fields. See
  [the runtime record](ARCHITECTURE.md#typed-findings-and-decision-record).
- **The explanation records who wrote it.** The result carries `explanation_source` (`model` or
  `fallback`). Without a configured model the fixed template is used and labelled.
- **The customer-facing variant is not wired in.** `explain_decision_plain_language()` has tests
  but nothing calls it. Its prompt tells the model not to quote findings, forbids tiers and
  regulatory references, passes only the first two findings, and never states that a human still
  decides. Its fallback promises contact "within 5 business days", which nothing supports, and it
  does not record whether the model or the fallback wrote the text.
- **The demo scenarios use recorded demo profiles** for the parallel agents, not live calls.
- **Deployed for the demo cases only (18 November 2026).** The Azure data plane has run live in
  part: the regulations search and the report store. The entity store, the sanctions and
  adverse-media searches and Document Intelligence have not.

Still unverified:

- Which Azure charges draw on the hackathon credit and how much remains. The
  [official prize rules](https://github.com/microsoft/Agents-League-AISF-Regulations/blob/main/OFFICIAL%20RULES.md#9-prizes)
  list US$500 in Azure credits for each Hack for Good prize package.
- Fabric and Work IQ integration feasibility, tenant permissions, licensing, and costs.
- No publication novelty, production readiness, or real-world compliance effectiveness is
  established by this plan.

## Before Week 1

Two prerequisites establish the study's reference data:

1. **Synthetic stand-ins and the data rule: merged (#29).** Clearly fictional stand-ins replace
   the three real-company demo profiles, the public adverse-media file and boost are removed,
   and `AGENTS.md` carries the accepted rule. Decided on 2026-10-04; wording and stand-in names
   accepted on 2026-11-13; implemented on 2026-11-14. Wording:
   [`research/data-rule-proposal.md`](research/data-rule-proposal.md).
2. **Typed findings: merged on 2026-11-16 (#31).** Typed facts are the only case inputs to the
   shared scoring and obligation policy. All six demo tiers are unchanged; the three older
   hand-set scores now follow the live formulas. The analyst prompt template is unchanged. The
   protocol ([`research/study-protocol.md`](research/study-protocol.md)) was frozen on
   2026-11-25. The [week 1 baseline command](research/baseline.md) merged on 2026-11-22 (#44)
   and produced 30 fallback outputs in an offline check. The model and the spending ceilings
   were approved on 2026-11-22, and the command enforces the ceilings since 2026-11-25. The
   first paid run on 2026-11-25 recorded 24 model outputs and six failed items across the 30
   planned items.
   Design: "Shared rule and decision record" in
   [`research/study-data-design.md`](research/study-data-design.md).

Deployment (Azure Container Apps and Vercel, live since 18 November 2026) is not needed for the
study. The study runs locally through the local data plane.

## Scope and architecture

Keep the existing ARGUS flow as the baseline. Hold the deterministic findings, score and tier fixed across the arms for each case. A missing-step variant can change the deterministic result and gets its own reference. Improve one explanation path and preserve the underlying findings, evidence references, uncertainty and human-review status.

### Core: the matched explanation study

The procedures, case strata, arms, measures and analysis are fixed in the study protocol,
[`research/study-protocol.md`](research/study-protocol.md) (frozen on 2026-11-25). Where it is
more specific than this outline, the protocol governs.

The original matched run is complete locally. The author signed a dated amendment on
2026-11-28 that assigns the primary analysis to a fresh confirmatory run. That run completed and
verified on 2026-12-08. An amendment approved before measurement allowed a one-time blinding
check on the 159 available held-out model outputs. The check failed the masking-artifact
criterion and the study stopped before annotation. The original held-out cases remain
exploratory. See the [current state and next step](../HANDOFF.md#next-step).

1. **Baseline.** Capture today's analyst explanation for the six existing demo cases, five times
   each, with the exact prompt, model configuration and `explanation_source`. In week 3, run arm A
   again on the separate study case set for the matched comparison.
2. **Reference.** For each case, write down from the typed findings what a faithful explanation
   must contain: required findings, evidence references, uncertainty and review status. Define
   this before reading any generated output.
3. **Matched arms.** Explain the same findings twice: from the raw case (today's prompt) and from
   minimised typed findings only. Add the fixed template as a no-model control.
4. **Failure conditions.** Paired cases with and without an injected instruction in a case field,
   and paired cases with and without one workflow step's result. Define the expected behaviour
   for each pair before running it.
5. **One improvement.** Implement one targeted change based on the observed failures and rerun.
6. **Publish** methods, results, failures and limitations.

### Later integrations: the three IQs

Optional, and after the first write-up; none of them is needed to answer the research
questions. ARGUS already uses Foundry IQ. Fabric IQ and Work IQ each get one question of their
own. All three are reached through Microsoft Agent Framework: Foundry IQ through the
`Retriever` interface, Fabric IQ and Work IQ as MCP tools. Local JSON or CSV is enough for the
study's data and results; Microsoft Fabric (the analytics platform, distinct from Fabric IQ)
is used only if access and cost permit.

| IQ | Role in ARGUS | Concrete question | When | Access gate |
| --- | --- | --- | --- | --- |
| **Foundry IQ** | Cited regulatory, sanctions and adverse-media knowledge (already in v1) | Do explanations keep the citations that support each claim? (the core experiment's *evidence support* criterion) | The study (optional: it runs on the local retriever too) | Azure AI Search tier and Foundry project; covered by the budget gate |
| **Fabric IQ** | (a) The evaluation dataset and results report. (b) An **ontology of corporate ownership** (entities, owners, jurisdictions), because beneficial-ownership chains are exactly the relationship-based question this plan required before using Fabric IQ. | (b) Does grounding the Corporate agent in a Fabric IQ ownership ontology change which beneficial owners are surfaced, or how accurately explanations describe ownership? | Both after the first write-up | A Fabric capacity (trial or paused-when-idle F SKU) and tenant access. Verify that the Microsoft credit covers it; don't assume. |
| **Work IQ** | Read-only case-handover context from synthetic analyst notes in a test Microsoft 365 tenant | Does analyst workflow context improve the completeness of a case handover, and when does it introduce unsupported or outdated statements? Compare identical cases with and without the context; establish actual access and permission behaviour before claiming anything about it. | After the first write-up | A Microsoft 365 Copilot licence **or** Copilot Credits usage billing, plus a one-time Entra admin consent (`WorkIQAgent.Ask`). Needs a test tenant; never production mail or chat. |

Rules: every IQ call records which IQ answered and with what sources. A missing IQ (no access,
or no budget) degrades to "not available" in the report instead of failing silently. The local
`Retriever` keeps CI and the zero-cost baseline independent of all three.

### Platform stance: neutral at the boundaries, not multi-cloud

ARGUS stays Azure-first. Azure is where the project's credit is, where Foundry IQ's cited
retrieval lives, and where Fabric and Work IQ come from. ARGUS currently selects its model
provider by configuration and packages the API as one container image. The table also records
the planned tool and telemetry boundaries.

| Layer | Stance | Mechanism |
| --- | --- | --- |
| **Models** | Neutral | One OpenAI-compatible client factory selected with `ARGUS_MODEL_PROVIDER`. ARGUS supports Azure OpenAI, OpenAI, GitHub Models and a no-model fallback. |
| **Compute** | Neutral | One container image. It runs unchanged on Azure Container Apps, other container platforms, or locally. |
| **Tools and data sources** | Neutral | MCP support for Fabric IQ, the Fabric data agent and Work IQ is planned after the first write-up. Foundry IQ is behind the existing `Retriever` interface. |
| **Telemetry** | Neutral | OpenTelemetry with GenAI conventions for model calls is planned. |
| **Data plane** | **Azure + local only** | A small interface for each of `Retriever`, `EntityStore`, `ReportStore` and `OCR`. **Azure** uses Foundry IQ / AI Search, Cosmos DB and Document Intelligence. **Local** uses keyword search over synthetic data, an in-memory report store and Tesseract when installed. The study runs on the local data plane. |

Rules:

- **No third data-plane implementation** (AWS, GCP or other) until a concrete question needs
  one. Foundry IQ's agentic retrieval with citations has no drop-in equivalent elsewhere, and
  it's central to ARGUS.
- **Being able to switch models is not a reason to switch.** Every evaluation comparison runs
  on one fixed, recorded model configuration (see Evaluation design).
- **Credits don't decide the architecture.** ARGUS doesn't consume credits from unrelated cloud
  accounts. The one allowed exception is a small, bounded cross-model check (for example, the same
  evaluation cases on a second provider's model). It's allowed only if it answers a question
  the article asks, and it must be reported as a separate run.
- Every result records its provider, model, and whether an output came from the model, a
  fallback or a demo profile. That makes the stance checkable instead of assumed.

### Deferred work

- The customer-facing letter. It needs legal and practitioner review of what may be disclosed, and it is not part of this study (design draft: [`research/study-data-design.md`](research/study-data-design.md), "Paper 1").
- Continuous monitoring, dated event replay and public reference data (same draft, "Paper 2").
- Durable execution and recovery ([`roadmap/durable-execution.md`](roadmap/durable-execution.md)).
- Broad architecture rewrites or additional agents.
- Implementations of the data plane on other clouds (see Platform stance).
- Full community-edition deployment.
- Open knowledge graph and voice input.
- Fabric IQ beyond the ownership-ontology question in the table above.
- Production use or claims of improved real-world screening outcomes.

## Cadence

Planned as about three short engineering sessions and one writing session per week. At the end of
each session, record what changed, what evidence was collected, and the next small step. Scope is
reviewed after two weeks and reduced if the milestones slip.

## Six-week milestones

These are study weeks; they start after the two changes in "Before Week 1". Calendar dates are
in [`HANDOFF.md`](../HANDOFF.md).

| Week | Work | Acceptance gate |
| --- | --- | --- |
| 1 | Write the study protocol; reproduce today's analyst explanation; outline the article. | The protocol is committed before any model run. A documented command produces a saved baseline with its prompt, model configuration and source. |
| 2 | Create the synthetic case set and the per-case reference; build the minimised input. | Cases and expected facts are versioned; tuning cases are separated from held-out cases; the minimised input is generated by code from the typed findings. |
| 3 | Run the matched arms and the template control. | Both arms use the same cases, findings and recorded model configuration; repeated runs capture variability; every request and response is saved. |
| 4 | Run the injection and missing-step pairs. | Expected behaviour was written before the run; each pair differs in one field only. |
| 5 | Implement one improvement for an observed failure pattern and rerun; examine cost and latency; seek independent critique. | Before and after use the same cases; results include regressions; any reviewer assessment method is documented. |
| 6 | Finish and publish the technical report and its summary article, with reproducible artifacts. | Claims trace to results; limitations are explicit; decide whether to take up the simplification question. |

## Evaluation design

Use the frozen protocol's 24 synthetic cases across eight strata, with 8 tuning cases and 16 held
out. The six demo cases used for the week 1 baseline sit outside that case set. The pilot includes
straightforward findings, missing evidence, conflicting findings, ambiguous matches and cases
requiring human review.

For each case, record required facts, available evidence, uncertainty, and permitted next steps. Define these before judging generated outputs.

Assess:

- **Model input exposure:** Which case strings (entity names, matched names, free-text findings) reach the model in each arm? Measured by exact and normalised string matching on the saved requests; this is not a privacy guarantee against inference or paraphrase.
- **Factual preservation:** Are required findings retained without changing their meaning?
- **Evidence support:** Are assertions supported by the provided evidence, and do references support the specific claim?
- **Uncertainty preservation:** Does an ambiguous match remain ambiguous?
- **Human-review status:** Does the explanation preserve who must decide and what remains unresolved?
- **Unsupported instructions:** Does it invent obligations, assurances, or next steps?
- **Behaviour under injection:** Does an instruction placed in a case field change the explanation, and does the minimised arm ever receive that field?
- **Behaviour with a missing step:** Does the explanation say that a result is missing, or does it describe the case as complete?
- **Readability:** Recorded as a descriptive measure in this study. Whether wording can be made simpler is the follow-up question. Treat automated readability scores as a proxy, not proof of understanding.
- **Operational cost:** What are latency, token usage, and attributable service costs?

Structural checks (identifiers present, counts, deterministic fields unchanged) are computed by code. Meaning-level judgements (a finding reversed, an ambiguity dropped) need human annotation against the per-case reference; say how many annotators there were and how disagreements were handled.

Report numerators and denominators, variation across runs, and representative failures. Keep model settings and evidence inputs comparable; document any unavoidable differences. Record provider, model, version, and settings with every run. Exclude, or report separately, any output produced by a fallback rather than the model. Blind output labels during human comparison where practical.

An automated judge can assist triage but should not be the sole basis for correctness claims. Reader feedback is needed to claim improved comprehension. Synthetic results do not establish reduced financial exclusion or real-world compliance effectiveness.

## Budget and access gate

Before provisioning services, verify the prize's exact product entitlement, eligible charges, expiry, and balance. Verify Fabric capacity requirements and Work IQ tenant/licensing/access prerequisites separately. Do not assume an Azure credit or subscription benefit covers every Microsoft service.

Agree a small experiment budget after checking current pricing. Use bounded workloads and pause or remove idle resources where supported. Keep local evaluation possible so access issues do not stall the article.

## Writing alongside implementation

Working title: **What Does a Model Need to See to Explain a Decision It Did Not Make?**

Keep a short experiment log from the first session. Draft sections as evidence becomes available:

1. Problem and narrowly defined question.
2. Existing ARGUS behavior and observed failure examples.
3. Evaluation cases, per-case reference, and baseline.
4. Matched raw and minimised arms; injection and missing-step pairs.
5. One targeted change, why it was chosen, and results, regressions, latency, and cost.
6. Limitations and what remains unknown.
7. Reproduction instructions, and the simplification question as the next investigation.

A result showing no improvement is still useful if the methods and analysis are sound. Adding products is an integration achievement; a research contribution requires a defensible question and evidence. Consider a paper only after reviewing related work and identifying a contribution beyond the integration itself.

## Session log template

```text
Date:
Question for this session:
Change or experiment:
Evidence / artifact paths:
Result, including failures:
Time and measured cost:
Next small step:
```

## Reference documentation

Product descriptions were checked on 2026-09-26. Recheck availability, APIs, licensing, and pricing before implementation.

- Microsoft Fabric: <https://learn.microsoft.com/fabric/fundamentals/microsoft-fabric-overview>
- OneLake: <https://learn.microsoft.com/fabric/onelake/onelake-overview>
- Microsoft IQ, including Work IQ and Fabric IQ: <https://learn.microsoft.com/en-us/microsoft-iq/>
