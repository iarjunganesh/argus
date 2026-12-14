# ARGUS handoff

Read [AGENTS.md](AGENTS.md), this file, then the [v2 plan](docs/ARGUS-V2-PLAN.md). Run the
start-of-session check below before any other work. Update Current state, Next step and Session
log before stopping.

This file is tracked and public. It holds project state only. Drafts and research notes are in
[`docs/research/`](docs/research/README.md). Account, billing and machine notes and private
measurement records stay in the ignored `.local/` folder.

Copy/paste initialization prompt (with this repository open):

```text
Read AGENTS.md and HANDOFF.md, then docs/ARGUS-V2-PLAN.md. Before anything else, run the start-of-session check in HANDOFF.md: check every fact it records against git, GitHub and the live site, review each pull request opened or merged since the last session-log entry, report every deviation you find, and fix the documents that no longer match. Then continue from Next step. Before stopping, update Current state and Next step in HANDOFF.md and add a Session log entry.
```

## Start-of-session check

Pull requests move faster than the documents that describe them. Before other work, check the
grounded facts and report what deviates, with file and line:

1. **Git and GitHub.** `git fetch --prune`; `main`'s commit and CI result
   (`gh run list --branch main --limit 3`); pull requests merged and open since the last
   session-log entry (`gh pr list --state all --limit 10`), each with its check results; merged
   branches not yet deleted. Compare all of it with Current state and Next step.
2. **Each of those pull requests.** It has a changelog entry that says what became true and how
   it was checked; this file, the README, `docs/`, `web/README.md` and the diagrams describe the
   code it merged; and no earlier entry or page now contradicts it (search for the old value:
   a version, a status such as "not deployed", a count, a name).
3. **The checks that read facts.** `check_docs.py` and `check_versions.py --check` (the
   commands in `AGENTS.md`), and markdownlint as CI's Documentation job runs it
   (`npx markdownlint-cli2 "**/*.md"`, which reads `.markdownlint-cli2.jsonc`).
4. **The live deployment.** Check <https://argus.arjunganesh.dev> and the API's `/health`. The
   request can wake the API. Compare the responses and timings with "Live since" below.

Fix each deviation in the documents, or record it under Open items when it needs the
maintainer's decision. Fixes reach GitHub only with the maintainer's go-ahead, like any change.

## Current state — 14 December 2026

- **Source.** `main` is at `da7fdb4` ([#63](https://github.com/iarjunganesh/argus/pull/63), the
  handoff after #62; CI, Attribution and CodeQL passed on `main`), not counting the pull
  request that carries this update: a handoff cannot name its own merge, so the next session's
  check confirms it rather than this line. Before #63 came `61cefb5` (#62, the handoff after
  #61), `e6b3675` (#61, the
  handoff for the reader bundle builder), `938569f` (#60, the handoff for the further round's
  local tools), `4b14dd0` (#59, the stop report's deposit deferred), `0d2a422` (#58, the
  handoff after #57), `2ceda8b`
  ([#57](https://github.com/iarjunganesh/argus/pull/57), AI Search in Sweden Central),
  `e8932aa` (#56, the handoff after #55), `b519100`
  ([#55](https://github.com/iarjunganesh/argus/pull/55), the study code, the confirmatory stop
  and Python 3.15), `a996a61` (#54, `cross-spawn` 7.1.2 in `web/`), `955fc53` (#53,
  `minimatch` 11.0.11 in `web/`), `ff19592` (#52, `filelock` 4.3.0) and `01f751f` (#51, the
  handoff and README's freeze date). GitHub has only `main`; the merged branches are deleted.
- **The README leads with what ARGUS tests and where it is heading (#50).** The tagline is
  "Rules decide. A language model explains. A person reviews."; the opening cites Global
  Findex 2025 and the FATF's unintended-consequences project in place of two invented stories;
  two views of the report, each in light and dark, are in `assets/screenshots/`; every demo
  scenario shows its score and tier; and the study's questions, design and progress are set out.
- **The week 1 baseline command (#44) and its spending stop (#46) are merged.** `python -m argus.study.baseline` runs arm A on the six demo scenarios and
  writes the protocol's run records ([`docs/research/baseline.md`](docs/research/baseline.md)).
  The analyst prompt comes from the production code, split into a prompt builder and a recorded
  call; study calls turn off the OpenAI client's own retries, so a request is sent at most three
  times, as protocol section 8 allows (Codex's review finding on #44). A model run now needs
  `--prices` (recorded in the manifest with their source and check date) and `--ledger` (one
  spend file for the study): each attempt reserves an upper bound on its cost first, settles at
  the reported usage, and the run stops before an attempt that would take the study past US$20
  or week 1 past US$2. One run at a time holds the ledger (a lock file beside it) and rereads it
  once it does, so two runs cannot both spend the last of the budget (Codex's finding on #46);
  the prices file and the ledger are read only from inside the working directory. At the
  rechecked rates, the 30 first attempts reserve about US$0.64 in total. If all 90 attempts
  retain their full reservations, they count about US$1.91. The local recheck passed 495 tests
  at 100% coverage and recorded 30 offline fallbacks with zero requests sent. The approved
  model baseline on 25 November recorded 24 model outputs and six failed items across the six
  demos, with three to five model outputs per demo. The ledger remained within both ceilings.
- **The analyst workspace is live (#40, #41 and #43).** The site reads a report as a case file (case
  header, sanctions match panel, "Why this score" with each finding's evidence) and lists the
  demo cases with their last run and review state in this browser (A, #40). A visitor can play
  the review: resolve a sanctions match, decide the case with a reason, and have the approver
  sign off a HIGH or CRITICAL decision, all kept in the browser and labelled as a demo (B, #41,
  with a layout fix in the match panel). The public domain serves production from `16f124d`
  (#46, which changed the cold-start notice); the four review fixes came in #43. Vercel skipped
  the production builds for #44, #45 and #47 to #51. Its history also shows ready previews
  for #48 to #51 and #52.
- **Released: `v0.1.0`, 16 November.** The tag is on `874ef46`; the
  [GitHub Release](https://github.com/iarjunganesh/argus/releases/tag/v0.1.0) carries the
  changelog notes. Zenodo archived it as 10.5281/zenodo.24292414; the concept DOI
  10.5281/zenodo.24292413 always resolves to the latest version. The post-release dependency
  refresh (#35) is merged, which finishes the release; Agent Framework moved to 1.26.0 by hand.
- **What runs.** ARGUS is a technical demonstration with no active customers. The v2 study
  uses synthetic cases for a technical report. The FastAPI API runs the five-agent Microsoft
  Agent Framework workflow in one process. The Next.js UI calls the API. Fixed rules compute
  the score and tier from typed findings. A language model writes the explanation. The default
  is the local data plane with synthetic data and no cloud account. Known issues: the Azure data plane has run live only in
  part (the entity store, sanctions and adverse-media searches and Document Intelligence have
  not), and the API takes no documents.
- **Live since 18 November, for the six demo cases.** With the maintainer's go-ahead:
  - **Azure.** The API runs on Azure Container Apps in `rg-argus`, deployed by a manual run of
    the Deploy workflow for the `v0.1.0` tag and redeployed by hand on 10 December to move AI
    Search (everything in Sweden Central since then; free tiers; the model `gpt-5.4-mini`, pay
    per token). `infra/populate.py` filled the data plane.
    Deploy signs in as the user-assigned managed identity `id-argus-deploy`, kept in its own group
    `rg-argus-ci` and trusted for the GitHub `azure` environment only (deployments from `main`
    and `v*` tags). The Azure sign-in check (`azure-check.yml`) passed. Because
    `AZURE_RESOURCE_GROUP` is set, the release workflow deploys the API after publishing
    a release from a tag push.
  - **Vercel.** The web UI runs at <https://argus.arjunganesh.dev> (project `argus`, Hobby),
    connected to this repository with Root Directory `web` and Node.js 26. Pushes to `main`
    are evaluated for production and other branches for previews. A branch's first build runs
    even for a docs-only change. Later builds are skipped when nothing under `web/` changed
    since the branch's last successful deployment. The repository's homepage points to the site.
  - **Checked.** The smoke check passed on the rerun; Cayman Synth Capital came out CRITICAL 76
    with two regulations cited and a model-written explanation (the first since the rebuild);
    CORS allows the site's browser origin. The API scaled to zero 12 minutes after its last
    request and served an earlier report afterwards from Cosmos DB. The first request after
    idle took 14 to 30 seconds in the deployment smoke check. On 22 November the site and API
    health check both returned HTTP 200, with the API taking 22.4 seconds. On 25 November both
    returned HTTP 200 again; from zero replicas the health check took 44.5 seconds the first
    time, and the second time a browser showed `{"status":"ok"}` within 8 seconds but reported
    the page loaded only after 27 seconds. On 5 December the site returned HTTP 200 in
    0.48 seconds and `/health` returned HTTP 200 with `{"status":"ok"}` in 19.47 seconds, with CORS
    for the site's origin. On 7 December both returned HTTP 200 again, in 0.66 and 27.76 seconds
    respectively, and the API returned the same body and CORS origin. On 14 December (21:09
    UTC) the site returned HTTP 200 in 0.66 seconds and `/health` HTTP 200 with the same body
    and CORS origin in 20.40 seconds, then 0.10 seconds once awake. Azure reports a
    zero-replica minimum and a 300-second scale cooldown.
    The README's live API badge links to the running app's health check. Since #46 the badge and the
    site's cold-start notice say that waking can take up to a minute (the notice said about 20
    seconds), and the live site serves the new notice. Azure Monitor recorded zero
    requests and zero replicas on 20 November (UTC). The corresponding daily cost entry was
    read on 22 November and kept in `.local/`.
- **Every demo case is invented (#29).** The data rule is in `AGENTS.md`, with an empty
  `docs/DATA-SOURCES.md` register. The six scenarios keep their tiers: Jane Synthetic 3.0 (LOW),
  Synthetic Holdings B.V. 44.0 (MEDIUM), Cayman Synth Capital 76.0 (CRITICAL), Synthetic
  Payments AG 56.5 (HIGH), Synthetic Nordic Bank A/S 36.0 (MEDIUM), Synthetic Pacific Banking
  Corporation 18.2 (LOW).
- **Typed findings (#31).** Canonical facts and explicit assessment states are the only case
  inputs to the shared score and obligation policy. Reports add `findings`, `evidence` and a
  versioned `decision_record`, pending human review; cached agent scores cannot affect
  decisions. The analyst prompt is unchanged and typed records still contain raw strings, so
  the minimised input is study work. The customer-facing variant is not wired in.
- **Study protocol: frozen on 25 November (drafted in #32, frozen in #49).** The maintainer
  chose no second annotator and no uncapped raw arm, and approved the text. The commit that
  froze it is `ca4ed18`, the protocol commit a study run records (merged as `1ac83f4`).
  [`docs/research/study-protocol.md`](docs/research/study-protocol.md) fixes 24 synthetic cases
  in eight strata (8 tuning, 16 held out), three arms (today's raw prompt, minimised typed
  findings, the fixed template), a per-case reference written before outputs are read, injection
  and missing-step variants with their expected behaviour, the measures and the analysis. About
  770 model calls before retries. The maintainer approved the existing Azure OpenAI
  `gpt-5.4-mini` deployment, version `2026-03-17`, and a US$20 study token-spend ceiling
  including up to US$2 for week 1. On 25 November the deployment read back as that version,
  Data Zone Standard, with automatic upgrades off, and the retail price list still gave the
  recorded rates. Local runs sign in to it with Microsoft Entra ID (the account accepts no
  keys); one test call outside the study on 25 November answered as
  `gpt-5.4-mini-2026-03-17` (see [the baseline guide](docs/research/baseline.md)). The week 1
  model outputs all report that same model version. The 24 study cases are a separate set.
- **Week 2 engineering is complete locally.** The [generated case set](docs/research/study-cases.json) has
  24 synthetic cases, a fixed seed and a payload hash for each case. The case generator and
  reference exporter reuse the production findings and decision policy. The arm B builder
  was checked offline on the eight tuning cases, and all 30 saved week 1 prompts match
  the current arm A prompt. All 24 references passed the implementation review and
  the private snapshot replayed successfully. Author review of those references and a
  decision on the separate Week 2 provenance draft remain open.
- **The study code is merged; the report is on hold.** The study code, its tests, the case
  set and these documents merged in #55. The report material stays in `.local/` until the
  report is published. The offline week 2 preflight reproduced all 24 references and saved
  the two prompts for each tuning case privately. The latest readiness review passed locally.
- **Local run records.** The baseline now writes its pinned plan before dispatch and seals
  the completed or budget-stopped evidence with hashes, closeout counts and ledger
  reconciliation. The local index also has receipts for the original paid baseline and
  the week 2 preflight. Demo, tuning and held-out membership are recorded separately.
- **Week 3 matched run is complete.** The runner pins the case set, shared analyst renderer,
  arm B input code and runner files to a private snapshot. It interleaves arms A and B
  by case and repeat and saves one fixed-template control per case. The private replay
  reproduced all 264 input records and 24 template outputs byte for byte. The approved
  paid run finished at 00:39 Stockholm time on 26 November with 240 model outputs and
  24 template controls. Closeout verified the source pins, actual request bodies,
  file seals and ledger reconciliation. Two connection errors recovered within the
  retry limit. The primary split has 80 complete arm A/B repeat pairs across 16 held-out
  cases. On 28 November the revised mask passed the case-string and cleanup checks and
  preserved the protected tokens, but missed the proposed held-out blinding threshold.
  The author declined to proceed with that mask and signed the confirmatory amendment.
  The original packet remains on hold. The key needs complete, locked labels. The tier and
  score checks skip dimension ratings. The saved structural records predate that change.
- **Week 3 confirmatory dispatch finished and verified on 8 December.** The maintainer
  reviewed the new references, recorded the anchors off-machine, and approved the paid run
  on 7 December. Closeout checked the frozen plan, sent requests, returned model version,
  file seals, run index and ledger append. The run produced 239 model outputs and 24
  template controls, with one failed item and 159 of 160 usable held-out model outputs.
  The author approved and anchored a dated missing-output amendment. The one-time blinding
  check used all 159 available outputs under the frozen mask. B2 (masking artifacts) failed.
  B1, B3(iii), B3(iv) and B4 passed. The outputs remain sealed and annotation is on hold.
  The replacement mask passed its offline tuning and reviewer-reference checks. The
  production-path load harness passed its mock transport tests and offline plan replay.
  Both mask freezes remain in `.local/`.
- **Web UI on Node.js 26 (#39).** CI and the release workflow read `web/.nvmrc`. The
  Vercel project is set to 26.x.
- **Checks.** CI, Attribution and CodeQL pass on `b519100`, and #55's 18 pull request checks
  passed, SonarQube Cloud included. CI, Attribution and CodeQL pass on `01f751f` and
  `639c835`. On `1ac83f4` the `main` CI run was cancelled, and Attribution and all three CodeQL analyses passed. The pull
  request checks for #49 through #51 show 18 successes each on 5 December. On `16f124d` the
  Python and JavaScript CodeQL uploads
  had failed as GitHub's 25 November incident began, and GitHub refused a rerun. On
  9 and 14 December GitHub reported zero open Dependabot alerts, after #52 to #54. The `main`
  ruleset requires ten checks and CodeQL results (Decisions, `docs/RELEASING.md`).

## Next step

**The analyst workspace is done (approved 18 November).** The design is in
[`docs/research/analyst-workspace-design.md`](docs/research/analyst-workspace-design.md):

1. **A: done (#40, 19 November).** The cases queue, the case header, the score's working,
   findings with their evidence, the sanctions match panel and the cold-start notice.
2. **B: done (#41, 22 November).** The simulated review kept in the browser (design section 8,
   and "Calls made while building B"). The four minor points from its self-review are fixed
   (#43, 22 November): full storage gets an accurate notice, the Reason field is marked
   required, a form starts afresh when its open steps change, and the header stays whole at
   phone widths.

Waiting for the maintainer: which of the four long Markdown files to shorten, in a docs pull
request of its own: `CHANGELOG.md` (the released `[0.1.0]` section to a summary and a link),
this file (the session log to the last few entries; the unconfirmed schedule), the generated
`docs/DEPENDENCY-REFRESH.md` (only what moved) and `docs/roadmap/durable-execution.md`.

The study proceeds in order:

1. **The protocol freeze: done on 25 November** (protocol section 16): no second annotator, no
   uncapped raw arm, text approved, merged to `main` in #49 (frozen by `ca4ed18`).
2. Before the first model run. Done on 25 November: the deployment runs the approved version;
   the command records the sourced prices and enforces the spending stop (tests and an offline
   run); the local `.env` names the `gpt-5.4-mini` deployment with the provider left at `none`
   (it goes on the study command), and a local run signs in with Entra ID (one test call outside
   the study; [`docs/research/baseline.md`](docs/research/baseline.md)). Still open:
   - Whether the study's charges draw on the hackathon credit, and its balance. Microsoft's
     credit documentation says Azure Sponsorship credits might cover models sold directly by
     Azure, `gpt-5.4-mini` among them, and do not cover partner models. The balance shows only
     in the credit's own portal, which needs the maintainer's sign-in. The US$20 ceiling holds
     either way.
   - The rates and pinned deployment were rechecked and the price receipt was prepared on
     25 November. Recheck both on the day of execution and use one ledger for all study runs
     ([`docs/research/baseline.md`](docs/research/baseline.md)).
3. **Week 1 baseline: captured on 25 November.** The run records and ledger reconcile. Keep
   the six failed items in the denominator.
4. **Week 2 engineering: complete locally.** The generator, references and minimised input
   were built and checked in that order. All 24 references passed the implementation review.
   The private snapshot records the case and candidate arm B template hashes.
5. **Week 3 model run: completed and verified privately.** The matched study ran on the
   frozen source and case set. The closeout records every planned item and both retries.
6. **The confirmatory stop's report waits for the further round.** The approved missing-output
   amendment allowed one blinding check on 159 held-out model outputs. B2 failed and the study
   stopped before annotation. Any further evaluation round needs a new author-approved
   amendment. The original held-out cases remain exploratory. On 13 December 2026 the author
   decided that the report on this stop is not deposited on its own. If a further round is
   adopted, one report covers the evaluation rounds, with this stop (the completed dispatch,
   the missing item, the dated amendment and the failed criterion) as a chapter, and is
   deposited after that round. If none is adopted, this report is deposited as it stands, in
   the steps below. The current report and editable source
   use the same structure and typography as the maintainer's earlier technical report.
   The evidence map, focused related-work refresh and locally verified reproduction package
   are ready for author review. Practitioner feedback and approval of the release files
   and deposit remain open. The report's author placeholders were filled from the private
   records on 9 December. On 11 December its limitations section gained the points a reader
   would raise first: the amendment was recorded after the shortfall, its anchors are the
   author's own, the planned assessment had one annotator who was not naive, and the sealed
   figures stay sealed. Its criteria table also says that B3(i) and B3(ii) were never computed.
   Planning for a further evaluation round continues privately. Nothing in it is adopted,
   registered or run, and no study record exists for it. Its code is on the local branch
   `round-four-code`, which is not pushed and merges only after the round is adopted and
   registered. On 13 December the branch gained the mask's development tools, the release
   rule for the load run's figures, the calibration packet builder, the final guide's hash
   in every packet receipt and the reader bundle builder; on 14 December it gained the label
   spreadsheet's export and import and was rebased on `main` after #63 (Session log). The next steps are the author's: signing the
   amendment, reviewing the private drafts and open decisions that go with it, registration,
   and recruiting a second annotator. The development run, the load run and any push each
   need their own go-ahead. Before the report's Zenodo deposit,
   in order: a release is tagged with the maintainer's go-ahead, so Zenodo archives the code
   the report cites; public descriptions of the amendments and public reproduction notes are
   written; the release identifiers, licence and a reserved report DOI go into the report; then
   the files are deposited.
7. **Separate load run (Stop 2).** The load run can proceed independently. It measures the
   production explanation path under concurrent bursts. It requires execution-day price and
   model confirmation and a separate explicit go-ahead with its US$6.00 cap. Figures stay
   sealed until unblinding. The local branch's release command writes them only after the
   further round's key is released or its stop is recorded; that rule is not yet adopted.

Nothing is pushed, tagged, deployed or paid for without the maintainer's go-ahead in the session.

**Keeping the live demo running.** A merge to `main` that changes `web/` deploys the site on
its own. Fixes the live run needs ship as `v0.1.1` through the release workflow, which then
redeploys the API. `infra/teardown.py` removes the Azure side (see `docs/DEPLOYMENT.md`, "Remove it").

### Original proposed schedule (11 November 2026; not confirmed)

The dated proposal assumed about three short sessions a week. The baseline, case preparation
and original matched run finished earlier than proposed. The current report follows the
confirmatory stop recorded above.

| Calendar week | Dates | Work | Done when |
| --- | --- | --- | --- |
| 3 | 26 Nov–2 Dec | Capture the week 1 baseline with the approved model and budget | The saved baseline records the frozen protocol, prompts, model configuration and explanation sources |
| 4 | 3–9 Dec | Case set (24 synthetic cases), per-case reference, minimised input | Cases and expected facts versioned; 8 tuning and 16 held-out cases separated |
| 5 | 10–16 Dec | Matched arms: raw input, minimised input, template control, with repeats | Every request and response saved; structural checks computed |
| 6 | 17–23 Dec | Annotate meaning-level errors; first results note, including failures | Numerators, denominators and examples written down |

January 2027: the injection and missing-step pairs, the one improvement and its rerun, then the
write-up.

## Decisions already made

| ID | Decision |
| --- | --- |
| D1 | Next.js on Vercel Hobby and FastAPI on Azure Container Apps, scaling to zero. Image on GitHub Container Registry, capped logs, no VNet. AI Search on the Free tier first |
| D2 | Latest stable Python (3.15 since 9 December 2026); move to the next minor once every dependency has wheels |
| D3 | `pyproject.toml`, `uv.lock` and `.python-version` |
| D4 | Versioning restarted at `v0.1.0`; the former tags are recorded in the archive |
| D5 | Microsoft Agent Framework. Foundry IQ now; Fabric IQ and Work IQ as MCP tools later |
| D6 | Neutral at the boundaries; the data plane is Azure and local only |

- 28 September 2026: merge commits only on `main`.
- 29 September 2026: no Key Vault (one secret, held by Container Apps); no embedding model;
  Document Intelligence on the free tier although the API takes no documents yet.
- 4 October 2026: synthetic stand-ins and a reworded data rule (done in #29); a public
  deployment accepts the demo cases only and expires reports after 24 hours (merged).
- 11 November 2026 (proposed, not yet confirmed): the study is written up as a short technical
  report with a DOI, about 8 to 12 pages, in late January or February 2027, with an article as
  its summary. A workshop submission is decided only after the results are in.
- 11 November 2026: the two later studies, the public legal-entity cohort, event replay,
  durable execution, Fabric IQ and Work IQ are deferred until the first study is written up.
- 13 November 2026: the data-rule wording is accepted as written, with the empty
  `docs/DATA-SOURCES.md` register and the three stand-in names. ARGUS files name none of the
  author's other projects, not even as cited earlier work.
- 14 November 2026: typed findings are fact-level (one finding per fact, agent scores computed
  from them by the live formulas); the three original recorded profiles' scores may move, their
  tiers may not.
- 16 November 2026: `v0.1.0` is tagged before the first Azure deployment, because the study does
  not need hosting. Fixes the live run needs ship as `v0.1.1`.
- 18 November 2026: the deploy workflow signs in as a user-assigned managed identity, not an app
  registration (the account's right to create one is unconfirmed). It lives in `rg-argus-ci` so
  that a teardown of `rg-argus` keeps it; its role assignments are on `rg-argus` only and are
  repeated after a teardown.
- 18 November 2026: the live demo goes up now rather than in the 23 to 25 November slot. The
  maintainer connected the Vercel project to this repository, so Vercel builds from GitHub (the
  Root Directory is `web`) and pull requests get preview deployments; nothing is uploaded from a
  working copy.
- 18 November 2026: the web UI becomes an analyst's workspace, for a KYC analyst at a bank who
  works cases all day: the report as a case file and a simulated review kept in the browser,
  built together (options A and B in the design). Accounts and stored decisions (option C) are
  out of scope.
- 25 November 2026: merging to `main` requires every CI job: the `main` ruleset now also
  requires Web UI, Container image, Infrastructure template and No AI attribution (ten checks)
  and CodeQL results with no error and no high or critical alert. The API keeps scaling to
  zero; the site and the README's badge say that waking can take up to a minute.
- 13 December 2026: the report on the confirmatory stop is not deposited on its own. If a
  further evaluation round is adopted, one report covers the rounds, with the stop as a
  chapter, and is deposited after that round (Next step, item 6).

## Open items

- **Requirements for any new evaluation round, from the review of #55.** The study code
  stays as it ran, so each waits for a new amendment, and each was checked against the code:
  - The revision-three mask turns reviewer phrases into "the customer", which changes who
    decides, and the protected-token check misses it. Use as regression cases for any
    replacement mask: "The person responsible for the final decision must review the case.",
    "The individual making the onboarding decision should confirm the match." and "The
    person who will make the final decision must confirm the match." The local branch's
    regression corpus holds all three, which a mask must leave unchanged.
  - `structural.measure()` fails on the arm C template controls: their request records have
    no `input_exposure`, and it reads model usage and latency unconditionally.
  - `labels.verify()` checks the labels hash, blind ID order and split, but not the key's
    `case_id`, `arm` and `repeat` values. Bind the whole mapping to a receipt at release, or
    replay it from the sealed records, before any key is used.
  - `provision.distinct_requests()` compares the dispatch flag `sent`, so repeats that differ
    only in whether they were dispatched look like changed requests.
  - SonarQube Cloud's eight path traversal findings (`pythonsecurity:S8707`) in
    `annotation.py`, `labels.py`, `readiness_io.py`, `reference.py` and `run_records.py` are
    accepted as frozen study code. A later change to those commands needs a new freeze
    record or amendment first.
- **A missing check other than sanctions screening does not change the recommendation.**
  Found on 11 December by running the policy on synthetic inputs offline.
  - `decision.recommendation()` returns "Incomplete" only when sanctions screening did not run.
  - When the PEP check, the adverse-media scan or a whole assessment such as identity did not
    run, the tier's own text stands, for example "Standard onboarding — periodic review
    recommended".
  - The risk score still counts the missing assessment as unknown, as
    `docs/ARCHITECTURE.md` says.
  - Whether to change this is undecided. A change is a new policy version, not an edit to
    `argus-risk-v1`, because the study's references depend on it.
- **The dependency updates merged without changelog entries.** #52 (`filelock` 4.3.0), #53
  (`minimatch` 11.0.11) and #54 (`cross-spawn` 7.1.2) cleared the open Dependabot alerts.
  On 14 December `npm --prefix web audit` found 0 vulnerabilities and GitHub reported zero open
  Dependabot alerts. The missing changelog entries remain.
- **Manual upgrades the refresh reported.** Node.js 26, the LTS, is done (#39).
  - ESLint 10 and TypeScript 7 are still held back, by the plugins `eslint-config-next` 16.4.6
    depends on (rechecked on 25 November): `eslint-plugin-react` 7.37.5,
    `eslint-plugin-jsx-a11y` 6.10.2 and `eslint-plugin-import` 2.32.0 accept ESLint up to 9.
    The locked `typescript-eslint` 8.73.0 and the checked 8.74.0 both require TypeScript below 6.1.
  - Python 3.15 (3.15.2 is out) is no longer waiting on wheels. `msgspec` 0.22.0 and `pyyaml`
    6.0.4 publish 3.15 wheels for Windows and Linux; the lock still holds 0.21.1 and 6.0.3,
    which the next dependency refresh moves. `uvloop`, never installed on Windows, blocked
    only because the upgrade check asked it for a Windows wheel; #46 fixed that check.
    After the next release's refresh, the release workflow prepares the interpreter pull
    request.
- **A stale contributor entry.** The repository sidebar lists an AI assistant as a contributor.
  The cause is two commits brought in by #1 (June 2026) with co-author trailers; `main` was later
  rewritten and no longer contains them, and GitHub's contributor data for `main` lists only the
  maintainer and Dependabot. Only GitHub Support can remove the leftover commits from #1 and
  refresh the list; the maintainer has the request text.
- **Editor setup.** Use Ruff as the Python formatter, to match the project's formatting checks
  (the recommended VS Code extensions include it); machine-specific diagnostics and suggested
  settings are recorded locally.
- **Documents field.** `v0.1.0` ships with "the API takes no documents" as a known issue; whether
  to add a `documents` field later is undecided.

## Session log

Newest first. Keep about ten entries; older history is in `CHANGELOG.md` and the merged pull
requests.

### 14 December 2026 (evening) — #63 merged; the label spreadsheet; the branch rebased

- Start-of-session check, three deviations, all fixed here: the branch's handoff still said
  `main` was at `e6b3675` and the branch rebased after #62, while `main` was at `da7fdb4`
  (#63); the branch was based on `61cefb5`, not on #63; and its newest commit, the label
  spreadsheet, was in no handoff. #62 and #63 each have a changelog entry, all 18 of their
  pull request checks passed, and nothing else in the documents contradicts them. GitHub has
  only `main`, no pull request is open, and CI, Attribution and CodeQL passed on `da7fdb4`.
  The site and `/health` answered (Current state, "Checked").
- Each handoff pull request has had to be followed by another that records its merge. The
  Source line now names the last merge before this update and leaves the update's own merge
  to the next session's check.
- `round-four-code` gained the label spreadsheet (amendment draft, section 7): `export` turns
  a packet that still matches its build receipt into a reading document and a CSV of label
  slots, and `import` reads the filled sheet into a labels file for `labels lock`, listing
  every problem without repeating what was written. It was then rebased on `da7fdb4` without
  conflicts; it differs from its previous tip only in #63's two files. Every check passed on
  it: 955 tests at 100% line and branch coverage and mypy (in the Linux test container, since
  this machine blocks their compiled modules), Ruff, `check_docs.py`, `check_versions.py`,
  `render_assets.py --check` and markdownlint on every Markdown file. It is not pushed.
- Nothing in the further round is adopted, registered or run, and nothing was spent. No output
  text, sealed result or figure by arm was read.

### 14 December 2026 — #62 merged; the local branch rebased again

- #62 merged as `61cefb5`. CI, Attribution and CodeQL passed on `main`; no pull request is
  open, and GitHub has only `main`.
- `round-four-code` was rebased on `61cefb5` without conflicts; it differs from its previous
  tip only in #62's two files. Every check passed on it: 944 tests at 100% line and branch
  coverage, mypy, Ruff, `check_docs.py`, `check_versions.py`, `render_assets.py --check` and
  markdownlint on every Markdown file. It is not pushed.
- Nothing in the further round is adopted, registered or run, and nothing was spent. No output
  text, sealed result or figure by arm was read.

### 13 December 2026 — #61 merged; the local branch rebased again

- #61 merged as `e6b3675`. CI, Attribution and CodeQL passed on `main`; no pull request is
  open, and GitHub has only `main`.
- `round-four-code` was rebased on `e6b3675` without conflicts; it differs from its previous
  tip only in #61's two files. Every check passed on it: 944 tests at 100% line and branch
  coverage, mypy, Ruff, `check_docs.py`, `check_versions.py`, `render_assets.py --check` and
  markdownlint on every Markdown file. It is not pushed.
- Nothing in the further round is adopted, registered or run, and nothing was spent. No output
  text, sealed result or figure by arm was read.

### 13 December 2026 — #60 merged; the further round's reader bundle builder

- #60 merged as `938569f`. CI, Attribution and CodeQL passed on `main`; no pull request is
  open, and GitHub has only `main`.
- `round-four-code` was rebased on `938569f` without conflicts; it differs from its previous
  tip only in #60's two files. Every check passed on it: 927 tests at 100% line and branch
  coverage, mypy, Ruff, `check_docs.py`, `check_versions.py`, `render_assets.py --check` and
  markdownlint on every Markdown file.
- The branch then gained the reader bundle builder (amendment draft, section 9.5), with its
  tests and `[Unreleased]` changelog entry. It runs once, after the key is released and the
  results record is written. It repeats the key's verification, checks that the held-out check
  records, mask freeze, guesser rules, final guide and results record each name the next, and
  copies the published records with a description of each and every file's SHA-256. Before
  copying, it refuses a file that holds the home folder's path or a private text the author
  names. The volunteer recruitment record, spend ledger, development runs, calibration packets
  and load run are left out. A second command checks a bundle against its digests. On the
  branch, 944 tests passed at 100% line and branch coverage, with mypy clean.
- The author settled the bundle's contents. The private amendment draft and volunteer
  agreement draft were updated to match; both still wait for the author's approval. Nothing is
  adopted, registered or run, and nothing was spent.
- No output text, sealed result or figure by arm was read.

### 13 December 2026 — the further round's mask, load-run and calibration tools

- #59 merged as `4b14dd0`. CI, Attribution and CodeQL passed on `main`; no pull request is
  open, and GitHub has only `main`.
- The local branch `round-four-code` (not pushed; it contains `main`) gained, each with its
  tests and its `[Unreleased]` changelog entry on that branch:
  - a shared tuple for the discrepancy levels in `findings.py`, with no change in behaviour;
  - a concept inventory, read from the two arms' prompts for one invented finding, of what
    only arm A names (the entity name) and the field values arm B shows;
  - a regression corpus of invented sentences for the mask: masking debris it must catch,
    clean sentences, expected replacements and the three reviewer sentences (Open items);
  - a development check that reads only pinned development data and is numbered and kept,
    and a one-time mask freeze that also writes the marker guesser's rules;
  - the release rule for the load run's figures (Next step, item 7), written once;
  - a calibration packet builder: after a passed check, 20 tuning texts drawn by seed, in its
    own order for each annotator;
  - the final annotation guide's hash in every packet receipt, the control sheet and the
    results record, which refuses differing guides.
- On that branch, 927 tests passed at 100% line and branch coverage; mypy, Ruff,
  `check_docs.py` and markdownlint passed.
- The amendment and its private drafts wait for the author in `.local/`. Nothing is adopted,
  registered or run; no model was called and nothing was spent.
- No output text, sealed result or figure by arm was read.

### 13 December 2026 — the stop report's deposit deferred

- #58 merged as `0d2a422`. Scheduled, push and Attribution runs passed on `main`; no pull
  request is open, and GitHub has only `main`.
- The author decided not to deposit the report on the confirmatory stop on its own. If a
  further round is adopted, the stop becomes a chapter of one report on the rounds (Next step,
  item 6). Nothing was tagged or deposited.
- Planning and code for a further evaluation round continued privately: nothing is adopted,
  registered or run. The code is on the local branch `round-four-code`, not pushed: the
  analysis and the one-time results record, the run freeze writer, the coverage record, the
  claim and the single blinding check, and a packet builder that needs a passed check. Its
  tests pass at 100% line and branch coverage, with mypy clean; the blinding check waits for
  a rebuilt mask, which needs development outputs first. Before it merges: rebase on `main`
  and rerun every check.
- No output text, sealed result or figure by arm was read.

### 11 December 2026 — handoff after #57, report limitations

- #57 merged as `2ceda8b`. CI, Attribution and CodeQL passed on `main`, and GitHub has only
  `main`.
- Private report draft:
  - Section 8 now names the amendment recorded after the shortfall, the author's own anchors,
    the single annotator who was not naive, and the sealed figures.
  - The criteria table records that B3(i) and B3(ii) were never computed. A later inspection of
    the frozen code (no outputs) is described as an inspection, not a result.
  - The PDF has been rebuilt (eleven pages, no overlapping text), and its checksum manifest
    has been regenerated.
- Planning for a further evaluation round continued privately: nothing is adopted, registered
  or run. Running the policy offline on synthetic inputs surfaced the open item on missing
  checks other than sanctions.
- No output text, sealed result or figure by arm was read.

### 10 December 2026 — AI Search moved to Sweden Central

- AI Search had run in France Central because Microsoft's region list marked Sweden Central as
  too much in demand for new search services (checked 4 October). On 10 December the list no
  longer did, and Azure's search offerings listed the Free tier in Sweden Central.
- With the maintainer's go-ahead: the template's `searchLocation` now defaults to the resource
  group's region. A what-if with the running image showed no real change to any other
  resource and refused to move the service in place. The Free tier allows one service per
  subscription, so the France Central service was deleted (21:52 UTC), the template
  redeployed with the unchanged image (21:54 UTC), the API's revision restarted for the new
  query key, and `infra/populate.py` refilled the indexes and knowledge bases from the
  18 November data. Cosmos DB's records were unchanged.
- Every resource in `rg-argus` is now in Sweden Central, and the smoke test passed against the
  live API, including cited regulations.

### 9 December 2026 — report placeholders filled

- Filled all 33 author placeholders in the private report draft from the amendments, freeze,
  anchor, claim and run records and from the study code, then rebuilt the PDF (ten pages, no
  overlapping text) and its checksum manifest. Every digest was recomputed from its file and
  matched against the record that pinned it. No model output or sealed result was opened.
- The records corrected three points in the draft: the dispatch closed at 23:26:51 UTC on
  7 December, not 8 December; the Week 1 baseline record is the 30-item run, not the later
  record that used no model; and the plan digests are the planned-request digests that the
  offline verifier compares. The coverage-stop record was kept in scratch storage and is
  gone, so its time is given as inferred from file times.
- A redaction filter on one search printed the round-two pooled guesser result. Amendment r3
  already records that figure as seen. No December value, per-arm figure or output text was
  shown.
- Open before deposit: the author's confirmation of the Section 8 sentence on withheld
  figures, the licence and the report DOI.

### 9 December 2026 — report review, revision and the study branch

- An independent read of the report found that it needed a fixed decision-flow figure, the full
  stop-rule criteria, a dated order of operations, clearer limits on what was measured,
  reproduction details and complete references. The revision addresses each and leaves
  open author placeholders for facts only the author's records hold. The rebuilt report
  has ten pages with no overlapping text, and its checksum manifest verifies.
- Its ten references were checked against their public pages, including the full text where
  an abstract was not enough. The FATF page refused automated access, so its title and date
  were confirmed from search results.
- Committed the study code, tests, case set and documents on the branch
  `study-confirmatory-stop`. In a clean worktree of the branch, the tests
  (100% coverage), ruff, formatting and the three repository checks passed on Python 3.15
  with the PyYAML 6.0.4 lock; mypy passed on the identical source. The tests, lint and
  docs and version checks also passed on the first commit alone. Python 3.14 could not run
  on this machine: its Application Control policy blocks the downloaded interpreter.
- The maintainer moved the whole repository to Python 3.15 (decision D2). The project's
  wheel check found Python 3.15 wheels for every locked package on Windows and Linux once
  msgspec moved to 0.22.0 and PyYAML to 6.0.4. Its writer moved `.python-version`,
  `requires-python`, the Ruff and mypy targets, the Docker base image and the README badge.
- With the maintainer's go-ahead, pushed the branch and opened PR #55. Its CI did not start
  because the branch conflicted with `main`, where #52 to #54 had merged since `01f751f`.
  Merged `main` into the branch; the lock keeps the Python 3.15 resolution with `filelock`
  4.3.0.
- SonarQube Cloud failed the PR's security rating on eight path traversal findings in the
  annotation, label and case-set commands and the run-record helpers. A fix in the style of
  #46 passed every check, but it changed study files that the private freeze records pin by
  SHA-256. The maintainer chose to keep the study code as it ran and accept the findings in
  SonarQube Cloud instead. The unused fix was kept on a local branch, deleted at the
  maintainer's request after #55 merged.
- At the maintainer's request, accepted the eight findings in SonarQube Cloud with that
  reason; the quality gate then passed. The Codex and Copilot reviews left six threads on
  frozen study code: four distinct findings, each confirmed against the code, answered,
  recorded under Open items and resolved. All 18 checks on #55 pass.
- #55 merged as `b519100` after its 18 checks passed; CI, Attribution and CodeQL passed on
  `main`. Deleted the merged branches on GitHub: `study-confirmatory-stop` and the two
  Dependabot branches left from #53 and #54. This handoff followed in its own pull request.

### 9 December 2026 — technical report restyled

- Reflowed the report to eight A4 pages in the maintainer's earlier technical report format,
  with continuous numbered sections and appendices for reproducibility, evidence and
  protocol history. Checked the embedded font families, rendered layout, references and
  report figures. Both earlier review candidates remain available locally.

### 8 December 2026 — expanded technical report

- Expanded the private report to ten formatted pages with editable source. It documents the
  rule-derived reference, synthetic cohorts, input packages, execution accounting, blinding
  stop, practitioner implications and offline verification.
- Rendered and inspected all ten pages and checked the PDF's page numbers, evidence counts,
  bookmarks and reference links. The original review candidate still matches its checksums.

### 8 December 2026 — report candidate and offline verification

- Prepared a private manuscript and summary, claim-to-evidence map, focused related-work
  refresh, local reproduction guide and proposed deposit metadata. The manuscript reports
  the masking stop and the absence of a comparative faithfulness estimate.
- Reproduced both 264-record request plans offline and verified the retained baseline and
  matched-run files against their seals. Practitioner critique and author publication
  approval remain open.

### 8 December 2026 — technical report documentation audit

- Cross-checked the handoff, v2 plan, research index, protocol, baseline, study design,
  related work and current amendment history. The research index now records the stop
  before annotation. The documentation index identifies the protocol as frozen.
- Recorded the order of report work and the need to refresh related work for analyst-facing
  explanations. The customer-facing and event-replay designs remain deferred.

### 8 December 2026 — amended held-out blinding check

- The author approved a dated amendment to check the 159 available held-out model outputs.
  The amendment was anchored off-machine before the one-time measurement was claimed.
- The frozen mask passed B1, B3(iii), B3(iv) and B4 and failed B2. The check used the full
  amended set. The result remains sealed and the study stopped before annotation.

### 7–8 December 2026 — confirmatory dispatch and coverage stop

- The maintainer reviewed the references, recorded the anchors off-machine, and approved
  the confirmatory run. A preliminary invocation was interrupted during pacing, before
  its first request, and the ledger kept its reservation.
- The approved run finished after about 4 hours and 15 minutes. Closeout verified the
  planned and sent requests, returned model version, file seals, run index and ledger.
  The run produced 239 model outputs and 24 template controls, with one failed item.
- The held-out coverage check counted 159 of the original 160 required model outputs. The
  run initially stopped before the blinding measurement. Integrity checks passed for the
  frozen inputs, prior records and permitted additions.

### 7 December 2026 — session audit and Stop 1 recheck

- Fetched and pruned. GitHub `main` remains at `01f751f`. Reviewed the only new pull request,
  [#52](https://github.com/iarjunganesh/argus/pull/52), including its lockfile diff and check
  results. No PRs merged and no merged branches remain. Recorded the active Dependabot
  branch, four open alerts and the missing changelog entry for the proposed update. The
  full npm audit also flagged a critical development dependency.
- Production still serves `16f124d`. The site and API health returned HTTP 200 in 0.66 and
  27.76 seconds respectively. The deployed cold-start notice, API CORS and scale settings
  match the handoff. The `v0.1.0` release and both Zenodo DOI links were checked.
- At Stop 1, all integrity checks passed and all ten anchors matched. Read-only Azure
  metadata and retail rates matched the saved settings. The worksheet signature, off-machine
  anchor confirmation, execution-day price and model confirmation and the author's approval
  of the US$6.50 cap are pending.
- Docs, versions, markdownlint and asset checks passed. Ruff and mypy passed, and 646 Python
  tests reached 100% line and branch coverage. Node.js 26 passed the locked install, lint,
  format, type check, build, 96 unit tests and 51 browser tests against a local API.

### 5 December 2026 — session audit and Stop 1 recheck

- Fetched and pruned. GitHub has only `main` at `01f751f`, with CI, Attribution and CodeQL
  successful and zero open security alerts. No pull requests opened or merged after the
  previous entry. The ten required checks, CodeQL rule, `v0.1.0` tag and both Zenodo DOIs match.
- Production still serves `16f124d`. Vercel skipped the later production builds and built
  previews for #48 to #51. The site and API health returned HTTP 200 in 0.48 and 19.47 seconds,
  respectively. The deployed cold-start notice, API CORS and scale settings match the handoff.
- Aligned the handoff, README and v2 plan with the signed confirmatory amendment and the
  remaining author approval. The older Week 2 provenance draft is a separate open item.
  Corrected the deployment guide's description of when Vercel builds production and previews.
- At Stop 1, reran the integrity checks in read-only mode and matched all ten saved anchors.
  The Azure deployment metadata and retail rates match the saved settings. The unsigned
  worksheet, off-machine anchor confirmation and explicit authorization are still pending.
  The study ledger and frozen records were unchanged.
- Docs, versions, markdownlint and asset checks passed. Ruff and mypy passed, and 646 Python
  tests reached 100% line and branch coverage. Node.js 26 passed the locked install, lint,
  format, type check, build, 96 unit tests and 51 browser tests against a local API.

### 28 November 2026 — confirmatory preparation and first approval gate

- Verified the signed amendment, the frozen protocol, the study files and the source pins.
  Archived the previous mask. The symmetric mask passed the original tuning checks and its
  diagnostics were sealed. An invented reviewer-reference check then failed. With the
  maintainer's authorization, preserved the first freeze and froze a corrected version.
  Both the invented regression tests and the original tuning checks passed on the replacement.
- Generated the confirmatory cases and an unsigned reference worksheet. Rebuilt the references
  with zero unresolved evidence links and reproduced both matched plans offline. The load
  harness passed mock transport tests for retries, fallback, model version and budget stops.
  The load preflight reproduced its plan and passed its spending check. The offline integrity
  check passed at the first approval gate. All 646 Python tests passed at 100% line and branch
  coverage. The author signs the worksheet and confirms the anchors, price, model version and
  paid-run go-ahead before dispatch.

### 28 November 2026 — independent check; key lock and narrower decision checks

- An independent offline review confirmed the evidence, ledger and source pins were
  unchanged, and that the receipts agree with each other. It found that the key writer
  checked one label field, that tier and score checks still counted dimension ratings, and
  that the receipts cannot independently date the mask freeze before the held-out
  measurement. The mask defaults also drew on earlier held-out aggregate counts.
- Added a label lock: the key is released only for labels that fill every slot and match a
  lock receipt, and a verify step checks labels, packet and key against it. The annotation
  module stays byte-identical to the mask freeze. Narrowed the tier and score checks.
  New tests failed first, and all 611 Python tests pass at 100% line and branch coverage.
- The author declined to accept the measured blinding limitation and chose a stricter
  standard, a pre-registered procedure, sealed per-arm reporting and a fresh confirmatory
  run. The amendment and the brief for the next round are drafted privately. No private
  record was regenerated and no paid request was sent.
- Checked the confirmatory run against the production path. Its prompt, preparation,
  deployment, model settings and retry count already match production. The pacing, the local
  data plane and the exclusion of fallbacks do not. The amendment now adds secondary outcomes
  that judge each output as if others relied on it, raises the cap above the run's worst
  case, defines a separate metered load run, and fixes a revised annotation guide, so no
  design decision is left open.
- The label lock now also accepts a control sheet for the arm C template outputs, which has
  no arm-guess slot; a packet still requires every arm guess. The new test failed first, and
  the full suite passes at 100% line and branch coverage.
- The author signed the amendment. Its hash was checked against the saved file, which
  differed from the unsigned draft only in the adoption lines.

### 28 November 2026 — follow-up blinding check missed the proposed threshold

- Preserved the first-round drivers and derived records. Added type-aware masking and
  sentence cleanup. Froze the tuning version before one held-out measurement. The hard
  marker checks passed and protected tokens matched across all 240 model outputs. The
  marker guesser exceeded the proposed limits, so the mask stayed frozen and the packet
  remained on hold for the author's decision.
- Checked per-fact packet labels and delayed key release using synthetic fixtures. Narrowed
  the decision parsers and regenerated the structural measures offline. The input plan
  replayed exactly, and all 566 Python tests passed at 100% line and branch coverage.
- Prepared revised private drafts and an unsigned reference worksheet with its cited
  evidence. The offline brief limited verification to local records and source.

### 26 November 2026 — annotation preparation checked offline

- Prepared the private worksheet for all 24 references, the draft amendment and annotation
  guide, a masking procedure and text-free checks of all 240 model outputs. Some stylistic
  cues remain after masking. Author sign-off and decisions are pending before packet creation.
- Replayed the frozen input plan offline, and all 547 Python tests passed with 100% line
  and branch coverage. This session used the local evidence under an offline-only brief.

### 26 November 2026 — matched run closed and verified

- The approved run completed in 4 hours and 15 minutes. The 240 model items all returned
  usable outputs from the pinned model, and the 24 template controls matched the offline
  controls. Two connection errors were recovered by retries. All 80 held-out and 40 tuning
  arm A/B repeat pairs are complete.
- Verified the plan and both index entries, all three file hashes, the exact requests against
  the offline plan, and the ledger totals against the attempt records. The run stayed within
  both caps. The raw records and verification receipt stay private. Author review,
  the draft amendment decision, the annotation guide and masking procedure remained
  open at closeout.

### 25 November 2026 — paid week 3 run started

- With the maintainer's go-ahead, rechecked the pinned deployment, retail rates and ledger
  and started the private week 3 matched run with the US$6.50 run cap and US$20 study cap.
  The plan was written before dispatch. The first model output and its usage were saved.
  The closeout check is running locally.

### 25 November 2026 — matched runner and paid-run preflight

- Verified the implementation review for all 24 references and preserved the case set
  and arm B template in the private runner snapshot. The study protocol file is still
  at its frozen version. The implementation review supplies no independent human review.
- Built the matched runner and verified it offline. It planned 240 model requests and
  saved 24 fixed-template outputs with zero model attempts. A replay from the saved
  base plus overlay reproduced both input and output files. All 529 Python tests passed
  at 100% line and branch coverage.
- Rechecked Azure's pinned version and retail prices. The 240 first attempts reserve
  up to US$5.163039750 at those rates. The proposed US$6.50 run ceiling and exact command
  are recorded privately for approval. The dry run left the shared ledger unchanged.

### 25 November 2026 — planned and sealed local run records

- Added pre-dispatch plans, a write-once run index, outcomes and ledger reconciliation at
  closeout, and hashes for the saved files. A test interrupted an in-flight attempt and
  verified that the plan and prior item record persisted.
- Separately indexed the existing paid baseline and offline tuning preflight, and saved
  the three case sets under the ignored study directory. Verified the new CLI path offline
  with six template outputs and zero model requests. The earlier paid evidence and ledger
  are unchanged. All 510 Python tests passed at 100% line and branch coverage.

### 25 November 2026 — local readiness and evidence workflow

- Rechecked the locked Python environment, 503 Python tests at 100% coverage, Ruff,
  mypy, docs, versions, assets and markdownlint. Node.js 26 passed the locked install,
  lint, formatting, type check, build, 96 unit tests and 51 browser tests. Verified the
  GitHub base and the private snapshot's source hashes.
- The maintainer chose to finish the study locally before publication. Compared the earlier
  cohort evidence workflow with the current ARGUS records and saved the proposed approach
  in the private notes. The work remains local and uncommitted.

### 25 November 2026 — private week 2 checkpoint

- The implementation review checked all 24 references, case hashes, evidence links, uncertainty,
  review status and next steps. The review made zero manual adjustments. Saved the exact
  source overlay, case set and candidate arm B template hash in a private snapshot.
- Recreated the snapshot from its recorded Git base and overlay. All 37 targeted study tests
  passed, including case-set reproduction. A draft private provenance amendment is ready
  for the study author's review. The checkpoint ran offline.

### 25 November 2026 — private week 2 preflight

- Reproduced the 24 references offline and saved 16 prompt records for the eight tuning cases
  under `.local/study/`. The preflight sent zero model requests and added zero spend. The
  maintainer directed that the new study work and report material stay local and uncommitted
  until the final technical report is ready.

### 25 November 2026 — week 1 model baseline and week 2 engineering

- With the maintainer's go-ahead, ran the six baseline demos five times each using arm A and
  the pinned model. Verified 30 matched request and response records, 24 model outputs from
  the approved version, and six failed items. Across 51 attempts, 24 returned usage and 27
  kept their full reservations after rate-limit or connection errors. The run stayed within
  both ceilings. The run records and ledger are kept locally.
- Built the seeded case generator, the per-case references, and the minimised input in that
  order. Verified the case split, payload hashes, reference evidence and reproducible export.
  On the eight tuning cases, arm B preserves the shared decision fields, citations and
  instructions, with one bounded line per typed finding. A replay matched all 30 saved arm A
  prompts byte for byte. Study case assessment outputs have yet to be generated.
- The final Python suite passed 503 tests at 100% line and branch coverage. Ruff, mypy and the
  docs, version, asset and Markdown checks passed. All 51 Node.js 26 browser tests passed
  against the updated local API.

### 25 November 2026 — #51 merged; baseline preflight

- Fetched GitHub refs. #51 was the only pull request opened or merged after the previous
  entry. All reported checks passed on #51 and CI, Attribution and CodeQL passed on its merge
  `01f751f`. Reviewed the freeze and README in #49 and #50 as well. #49's `main` CI run was
  cancelled. Corrected the handoff and added the changelog entry missing from #51.
- Only `main` remains, with zero open pull requests or security alerts. The ten required
  checks, CodeQL results, release tag and both Zenodo DOIs were verified. Vercel skipped #51's
  production build and still serves `16f124d`. The site and API health both returned HTTP 200.
  Health took 21.08 seconds and allowed the site's origin.
- Aligned the study plan and baseline guide with the frozen case count and retry-inclusive
  budget. Rechecked the pinned Azure deployment and its three retail meters. The offline
  baseline wrote 30 fallbacks and sent zero requests. The paid run was presented for approval.
- Local checks passed. Python recorded 495 tests at 100% line and branch coverage, with Ruff,
  mypy and the docs, version, asset and Markdown checks green. With Node.js 26, the locked
  package install, lint, formatting, type check, build, 96 unit tests and 51 end-to-end tests
  passed.

### 25 November 2026 — #49 and #50 merged

- The maintainer merged #49 (the protocol freeze, `1ac83f4`) and #50 (the README rewrite,
  `639c835`); both passed all 17 checks, and Codex found nothing in either. CI, Attribution and
  CodeQL pass on `639c835`; Vercel skipped the production build. With the maintainer's go-ahead,
  deleted both merged branches (local and on GitHub). `git log` gives `ca4ed18` as the protocol's last
  commit, so the baseline's manifest will record it as the protocol commit.
- #50's screenshots come from the web UI built from `main` against a local API with no model;
  the explanation shown is the template's, labelled as such.
- #51 recorded the merges and gave the README's study table the freeze date.

### 25 November 2026 — #48 merged; the protocol freeze

- The maintainer merged #48 (17 checks passing, Codex found nothing); CI, Attribution and
  CodeQL pass on `d419115`. With the maintainer's go-ahead, deleted the merged
  `docs/handoff-after-47` branch (local and on GitHub).
- The maintainer took the recommendations on the protocol's two open choices: no second
  annotator (a single annotator, said plainly in the report) and no uncapped raw arm (the
  measure over the facts provided separates the cap's effect; the arm would differ from arm A
  only on the S8 cases, those with more than five display findings). The freeze pull request
  records both, marks the protocol frozen on 25 November, clarifies which ARGUS commit the
  held-out runs are held to (the one recorded with the frozen arm B template), and updates the
  plan, the research index and the baseline guide. Before the freeze, arm A's prompt, the
  PEP text cut, the missing-step defaults, the token limit, the retries and the manifest
  fields were checked against the code.

### 25 November 2026 — #47 merged

- GitHub reported Actions, pull requests and webhooks operational at 16:37 UTC. With the
  maintainer's go-ahead, pushed #47's last two commits; all 17 checks on its head passed,
  CodeQL included, and the maintainer merged it as `9d4e535` (four commits; the repository
  allows merge commits only, so a single commit needs the branch squashed and force-pushed
  first). On `9d4e535` CI, Attribution and CodeQL pass, with all three CodeQL analyses
  uploaded; zero open code scanning alerts. Vercel skipped the build (no change under `web/`).
- With the maintainer's go-ahead, deleted the merged `docs/handoff-after-46` branch (local and
  on GitHub) and opened this file's update as its own pull request.

### 25 November 2026 — #46 merged

- The maintainer merged #46 (18 checks passing, SonarQube Cloud's gate passed, Codex's thread
  resolved). `main` is at `16f124d`; its CI and Attribution runs pass. CodeQL's Python and
  JavaScript jobs failed while uploading results, with no error logged, although the same
  analysis passed on #46's last commit. GitHub declared an incident at 15:55 UTC (Actions, pull
  requests and Git operations degraded), three minutes later; a rerun was refused with HTTP 500
  twice. The handoff pull request's merge runs CodeQL again. The merge deployed production from
  `16f124d`, the domain points to it, and the site serves the new cold-start notice.
- With the maintainer's go-ahead, deleted the merged `feat/study-spending-stop` branch (local
  and on GitHub). Opening the handoff's pull request failed through both of GitHub's APIs during
  the incident; the maintainer opened it from the web as #47, and its title and description
  were set through the REST API. #47's first CodeQL run failed to start (`startup_failure`),
  GitHub refuses to rerun such a run (HTTP 403), and the `main` ruleset waits for CodeQL
  results, so the branch's next commit, pushed once Actions recovered, starts CodeQL again.
- The maintainer gave their own user the Cognitive Services OpenAI User role on the study
  account (key access is off, and Owner grants no model access), and it read back. With their
  go-ahead, one test call outside the study, through `get_chat_model()` with one attempt and a
  500-token cap, signed in with Entra ID and returned `ready` from
  `gpt-5.4-mini-2026-03-17`, at about US$0.00003 at the protocol's rates. It is not in the
  study ledger, which counts study runs. The baseline guide now says how a local run signs in.

### 25 November 2026 — session check and the spending stop

- Session check. GitHub matches the record: `main` at `041d7ca` with CI, Attribution and
  CodeQL passing, no pull request opened or merged since #45, only `main`, the `v0.1.0` tag and
  release, and no Dependabot, code scanning or secret scanning alert. Vercel's production is
  still #43's `390a86c` (#44 and #45 skipped) and the domain points to it. `check_docs.py`,
  `check_versions.py --check` and markdownlint pass. The site answered at once; the API's
  `/health` answered after 44.5 seconds from zero replicas, beyond the 14 to 30 seconds
  recorded. The maintainer asked whether the README's live API badge opens as expected: its
  address is the app's own, and opened in a browser after the API had scaled to zero again, it
  showed `{"status":"ok"}`; the wait from zero replicas is the open question (Open items).
  Deviations: the 22 November session's changes (its corrections, the protocol's
  model and budget, a test fix) were never committed, so GitHub's copy of this file and the
  protocol still say the model and budget are open; and the local `.env` does not select the
  approved model (Next step).
- Verified the approved deployment (version `2026-03-17`, Data Zone Standard, automatic
  upgrades off) and today's retail rates (unchanged). Microsoft's credit documentation says
  Sponsorship credits might cover models sold directly by Azure; the balance needs the
  maintainer.
- Built the spending stop, test first (`argus.study.spend` and the baseline's `--prices` and
  `--ledger`): 45 new tests, each watched failing first, 479 in all at 100% coverage; ruff,
  mypy, the docs, version and asset checks and markdownlint pass. An offline run with a prices
  file wrote 30 fallback items and nothing to the ledger. Updated the baseline guide, the v2
  plan, the research index, the repository map, the README and the changelog.
- The maintainer asked to fix the open items and open the pull request. Fixed, test first
  where code changed: the refresh now moves the Agent Framework pin itself (five tests); the
  Python upgrade check reads each package's platforms from the lock's markers, so `uvloop` no
  longer blocks Python 3.15 (four tests; the real inventory now lists only `msgspec` and
  `pyyaml`, whose newer releases have the wheels); the site's cold-start notice and the README's
  live API badge say waking can take up to a minute. With the maintainer's explicit approval,
  the `main` ruleset now requires the other four CI jobs and CodeQL results (read back from the
  API). Rechecked ESLint 10 and TypeScript 7: still held back by `eslint-config-next`'s
  plugins. Left open: the stale contributor entry (only GitHub Support can clear it) and the
  documents field (undecided). 495 tests at 100% coverage (after the fixes below), ruff, mypy,
  the docs, version and asset checks, markdownlint, and the web UI's lint, format, type check,
  96 unit tests and build pass; the end-to-end tests run in the pull request's CI (Node 26 is
  not installed here). Committed on `feat/study-spending-stop` and opened #46. All its required checks
  passed; SonarQube Cloud's gate failed on two path traversal findings (the prices file and the
  ledger are read from any path an agent passes), so the command now reads them only from
  inside the working directory, with two tests that failed first. Codex then found (P2) that
  two runs opening the ledger before either writes could both reserve the last of the budget;
  reproduced in a test, fixed with a lock that holds the ledger for a whole run and a fresh read
  once it is held (five tests that failed first), and replied to and resolved its thread.

### 22 November 2026 — model and budget approved

- Confirmed the existing Azure model's version and automatic-upgrade setting and checked
  Microsoft's retail token rates. Proposed a study model and spending ceiling under
  Next step. The maintainer's decision is pending. No study model calls were sent.
- The maintainer confirmed ARGUS is a technical demonstration with no active customers.
  Revised the proposed ceiling to US$20 and recorded how the runner should enforce it.
- Confirmed the published US$500 Azure credit for Hack for Good winners. The study budget
  proposal remains at US$20. Remaining credit and model-charge eligibility are unverified.
- The maintainer approved GPT-5.4 mini and the US$20 ceiling, including US$2 for week 1.
  Recorded the configuration, rates and spending stop in protocol section 8. The next
  decisions concern the second annotator and optional raw arm.

### 22 November 2026 — session check and baseline readiness

- Fetched and checked GitHub. #45 is the only pull request opened or merged after the previous
  entry. It changes only the handoff and passed all 18 checks. Main CI and Attribution pass on
  `041d7ca`. Rechecked #41 through #44, their changelog and guide updates, and the historical
  check totals for #31 through #40. There are no open pull requests, other remote branches or
  open security alerts. The #42 and #45 documentation-only merges recorded state in the
  handoff and carried no changelog entry.
- Corrected the recorded tip of `main`, the active Vercel deployment (#43's `390a86c`), and
  how Vercel's Node.js version is set. The site and the API's `/health` both returned HTTP 200.
  A CORS preflight succeeded for the site and was refused for an unrelated origin. The
  release tag, Zenodo DOI, GitHub rulesets and Azure deployment history matched the records.
  Read the cost entry for a day with zero API requests and replicas and saved it privately.
- Updated the v2 plan for #44 and the current model and local data-plane implementations.
  Dated the workspace design's description of the old UI and clarified the release workflow's
  deploy trigger. The model baseline guide records that price capture and the spending stop
  are still pending, and the protocol links to the current decision list.
  The local check ran six scenarios five times each and produced 30 matched request and
  response records, all labelled fallback with zero requests sent.
- Fixed the Git discovery test for a repo-local pytest temporary directory and excluded
  ignored Superpowers scratch notes from the Markdown glob. The Python suite passed with
  434 tests and 100% line and branch coverage. Documentation, version and asset checks
  passed, as did 96 web unit tests. The installed Node 27 prerelease failed at server
  startup. All 51 Playwright runs passed on Node 26.13.1.
- The protocol stays in draft pending the maintainer's model, budget, annotation and arm
  decisions.

### 22 November 2026 (continued) — B's minor points and the week 1 code

- At the maintainer's request, fixed the four minor points from B's self-review on
  `fix/review-minors`, each with an end-to-end test that failed first, except the stale form
  choice, which no test can produce today (the form is replaced whenever its open steps
  change), so its key is a guard. A browser check at 360 pixels found the header overlapping
  the logo with the first fix; it now wraps below the logo there.
- Built the week 1 code on `feat/study-baseline`, test first: the analyst explanation split
  into `analyst_request` and `request_explanation` (which records the request, model, usage,
  latency and error), the Compliance agent's `prepare` and the workflow's demo responses
  shared, and `argus.study.baseline`, which writes the protocol's section 13 records, retries a
  failed request twice, refuses a non-local data plane and writes no secret. A test checks that
  its prompt equals the workflow's for all six scenarios.
- The maintainer merged #42 and asked for its branch to be deleted. With the go-ahead, pushed
  both branches and opened #43 and #44 (18 checks passing on each). The maintainer merged #43.
  Codex found on #44 that the OpenAI client's own two retries would multiply the study's: up to
  nine requests per item instead of three, only three of them recorded. Study calls now turn
  them off, with tests that failed first; the run manifest records it.
- #44 then showed as blocked: the `main` ruleset requires resolved review threads. The release
  guide and Open items said branch protection was off; two rulesets (`main`, `release tags`)
  have been active since September and October. Corrected both. Replied to and resolved Codex's
  thread, and deleted the merged `fix/review-minors` branch.
- The maintainer merged #44 (18 checks passing). `main`'s CI and Attribution runs on `78f6fde`
  pass; #44 changed nothing under `web/`. Deleted the merged `feat/study-baseline` branch; only
  `main` remains.

### 22 November 2026 — #41 merged

- The maintainer pointed the live domain at #41's preview, reviewed B there and merged #41
  (18 checks passing; SonarQube's gate passed; Codex found nothing). `main`'s CI, Attribution
  and CodeQL runs on `bb1a67e` pass; the merge deployed production and the domain moved to it;
  the site answers with B's role switch. Deleted the merged `feat/analyst-workspace-b` and
  `docs/handoff-after-40` branches; only `main` remains.

### 22 November 2026 — session check, then B built

- Session check: `main` (`2ec6197`) and its CI as recorded; no pull request since #40, which
  passed its 18 checks; only `main` on GitHub; no Dependabot, code scanning or secret scanning
  alert; `check_docs.py` and `check_versions.py --check` pass, and markdownlint passes on every
  tracked file; 412 tests at 100% coverage; the site answers and the API's `/health` answered
  after a 25-second cold start; Vercel's production deployment is the one built from the #40
  merge, and the domain points to it. Deviations: the handoff commit made after #40 was never
  pushed, so `main`'s copy of this file still says #40 is open (it needs the go-ahead to push);
  the design and the research index still said A's pull request was next; this file's check
  named markdownlint as one of the `AGENTS.md` commands, which list none; and the next step
  pointed at "plan tasks 6 to 9" in a plan kept only in one machine's scratch folder (now it
  points at the design). Fixed in the documents. One idle day's cost was not read: the Azure
  command line does not start on this machine.
- Built B on `feat/analyst-workspace-b`, test first: the review's rules (every allowed and
  refused step, and a replay that skips stored steps the rules would refuse), its store (keyed by
  report ID, 24 hours, blocked storage), the review panels, the role switch, the review states in
  the queue and the audit trail, and their end-to-end tests. The calls made while building it are
  in the design. A browser check found the match panel squeezing the listing's values beside a
  long label (an A defect); fixed in its own commit. A self-review found that a recorded step
  was not announced to screen readers; fixed with a test that failed first.
- With the maintainer's go-ahead, pushed `docs/handoff-after-40` and `feat/analyst-workspace-b`
  and opened #41 for both; all 18 checks pass, SonarQube's gate passed and Codex found nothing.
  The maintainer then pointed the live domain at #41's preview build; the site answers with B's
  role switch. Nothing deployed to production or paid for.

### 19 November 2026 — #40 merged

- The maintainer reviewed A on the live site and merged #40 (18 checks passing). Deleted the
  `feat/analyst-workspace-a` branch; only `main` remains. The merge deployed production from
  `2ec6197` and the domain moved to it from the preview. B starts on 20 November.

### 18 to 19 November 2026 — Node.js 26 and the analyst workspace (A)

- #38 (the live deployment in the docs) and #39 (the web UI on Node.js 26) merged with every
  check passing. The README's live badges link to the site and the API's health check. The
  Vercel project shows each commit and builds on Node.js 26.x; the repository's homepage link
  points to the site. Deleted the merged `docs/record-deployment` and `deps/node-26` branches.
- Built A of the analyst workspace on `feat/analyst-workspace-a` (rebased on #39): the report
  opens with the case header, then the sanctions match beside the customer, then "Why this
  score" with each finding's evidence; the audit trail is collapsed; the start page lists the
  demo cases with their last run in this browser; a slow first request says the API is
  starting. Unit tests cover the arithmetic, the finding grouping and labels, the queue store
  and its sorting.
- The first end-to-end run caught a real mismatch: the working rounded each dimension's points
  to one decimal, so Synthetic Holdings B.V. added up to 44.1 against its score of 44. Each
  dimension's points are now exact (a whole score times a whole percentage has at most two
  decimals), the total is the API's score, and where the exact sum has two decimals (Synthetic
  Pacific Banking Corporation: 18.25 against 18.2) the page says the score keeps one.
- The maintainer pointed out that the handoff and guides had fallen behind the merged work.
  Corrected every stale statement found in a review of all tracked Markdown files; shortening
  the long ones waits for the maintainer's answer. At the maintainer's request, added the
  start-of-session check above and put it in the initialization prompt and `AGENTS.md`.
- #40 opened (A). Vercel skipped its preview: the Ignored Build Step compared only the last
  commit, which changed only documents. Within the Vercel setup approved earlier, the step now
  compares with the branch's last successful deployment; the guide says so. `vercel promote`
  then failed too: it rebuilds the preview for production, and the new step skipped that
  rebuild. Pointed the domain at the preview build instead (`vercel alias set`), and checked
  it in a browser: the queue, then Cayman Synth Capital run against the live API, CRITICAL 76
  with the hold notice, the match panel and a working total of 76.
- Review on #40: Codex found that reopening a report re-recorded it with the current time, so an
  older report could replace a newer run in the queue and restart its 24 hours. Runs are now
  dated by the report's `generated_at`, and a newer run is kept. SonarQube flagged `tabIndex` on
  the raw evidence record; it now wraps instead of scrolling, so it needs no focus.

### 18 November 2026 — Azure readiness, the deploy identity and the live demo

- Read-only check of the subscription, the GitHub settings and Vercel: nothing blocks the live
  run. The free-tier slots are unused, the providers the template needs are registered, the
  template's model version is offered in Sweden Central with its quota free, France Central
  takes a Free search service with agentic retrieval, and `infra/main.bicep` builds.
- With the maintainer's go-ahead, created the deploy sign-in (Current state) with the commands
  now in the guide (plus resource tags); the role assignments read back as expected. The guide
  describes the managed identity, and what to repeat after a teardown.
- A deploy sign-in can only be tested from a GitHub job in the `azure` environment, which
  accepts only `main` and tags, and Deploy creates resources as soon as it signs in. Added the
  Azure sign-in check, which signs in the same way and only validates. Ran the same validation
  locally as the owner: it succeeded for the template's 16 resources and created nothing.
  After #37 merged, the check ran on `main` and passed.
- With the maintainer's go-ahead, deployed: Deploy on the `v0.1.0` tag, then
  `infra/populate.py`, then the rerun's smoke step passed. The container package came out public
  on its own, linked to the public repository; the guide now says so. Then the Vercel project,
  first deployed from `web/` with the CLI; its first build failed because `next build`
  type-checked the Playwright tests, which read `tests/fixtures/` outside `web/`, so
  `web/.vercelignore` leaves them out. The maintainer then connected the project to GitHub;
  its first Git build failed without a Root Directory, now set to `web`, with an Ignored Build
  Step and the two variables for previews too. Recorded the deployment in the README, the guides, the two diagrams and the
  changelog, which carries the current known issues.
- Reviewed the live UI as a bank's KYC analyst would. The maintainer chose to build the analyst
  workspace (A and B) and approved its design.
- Deleted the merged `docs/markdown-cleanup` and `docs/deploy-managed-identity` branches.

### 16 November 2026 — Markdown cleanup

- At the maintainer's request, reviewed every tracked Markdown file outside the frozen archive
  for stale or unwanted content. Condensed this handoff (same state, decisions and open items;
  shorter history) and the data-rule proposal and study data design, which are carried out.
  Their real-company names and the mapping from each stand-in to the company it replaced are
  removed; the rule, its reasons and the GLEIF check of the stand-in names remain. Corrected
  statements that predate the merged data rule or the removal of the public adverse-media file
  (roadmap pages, the source notes, the research index) and dropped an unsourced price figure.
  The released `[0.1.0]` changelog section is unchanged.

### 16 November 2026 — typed findings, protocol and the v0.1.0 release

- Published and merged in order, each with every CI check passing: #31 (typed findings), #32
  (the draft study protocol), #33 (release prep), #34 (a handoff note from a separate editor
  formatter review) and #35 (the post-release dependency refresh).
- The protocol was checked against the code before it was written down: only the first 100
  characters of a PEP match reach today's prompt, so the injection uses a corporate flag or a
  typology label; a missing transaction assessment scores 0, the same as a clear one.
- Before the tag, a read-only review of the whole repository found no blocker. Fixed with it:
  a summary at the top of the release notes, a known issue that no live model has written an
  explanation since the rebuild, an absolute link in the notes, the README container wording, an
  unused `.env.example` setting, and the budget amounts in `docs/ARCHITECTURE.md`. Added
  `CITATION.cff`; the maintainer switched on Zenodo archiving. Updated the repository description
  and topics, created the `deps-broken` label and deleted every merged branch.
- With the maintainer's go-ahead, pushed the annotated `v0.1.0` tag. The release workflow
  validated it, reran CI, published the release, skipped the deploy job and opened #35. Zenodo
  minted the DOI with only the maintainer as author.
- #35's Documentation job failed on a bare run link that the release workflow appends after its
  own Markdown gate; Codex's two review comments asked for the exact Agent Framework pin to move
  and for a changelog entry. Fixed all three, removed the redundant web minimatch override, and
  documented the manual Agent Framework step and the first-deploy smoke failure. Replied to and
  resolved both review threads.
- Traced the AI assistant in the repository's contributor sidebar to #1's leftover commits
  (Open items).

### 15 November 2026 — fact-level findings and decision record

- Implemented canonical facts, retained evidence and a pending-review machine decision record;
  all scoring and obligation mappings use those facts, and the live agents share the formulas.
  Missing or skipped assessments and individual tool fallbacks are explicit.
- Re-recorded the six demo scenarios only after asserting the approved scores and unchanged
  tiers and actions.
- An independent review found two missing supporting observations (layering-only detector
  evidence, ownership nodes behind corporate flags); regression tests reproduced both before the
  fix. Recorded demo claims stay labelled as recorded rather than inventing observations.

### 11 to 14 November 2026 — root handoff, security refresh, stand-ins

- Moved the handoff to this tracked root file and the working drafts into `docs/research/`;
  revised the v2 plan around the matched explanation study; audited every Markdown file against
  the code; removed the unused `argus.community` package.
- The security refresh (#27) cleared the advisories that made every pull request's dependency
  audit fail; removing the `shadcn` command-line package (#30) cleared the last one (deepmerge),
  with its stylesheet copied into `web/src/app/shadcn.css`.
- The maintainer accepted the data rule and the stand-in names; the stand-in branch (#29) carried
  them, removed the public adverse-media file and its 12-point boost, and made every demo case
  invented. Mentions of the author's other projects were removed from the plan and the
  durable-execution page.

### 27 September – 16 October 2026 — pre-v2 cleanup (summary)

- Hackathon material archived; CI quality gate, release and dependency-refresh automation added;
  version reset to 0.1.0.
- Runtime rebuilt as one process on Microsoft Agent Framework with a data plane (local and
  Azure), one container image, and the Next.js web UI replacing Gradio.
- Deployment workflow, Bicep template, demo-only mode and 24-hour report expiry merged; nothing
  deployed.
- Attribution check added; SonarCloud findings fixed or accepted; Dependabot security updates
  merged on 15 October.
