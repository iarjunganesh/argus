# Changelog

All notable changes to ARGUS are recorded here. The format follows
[Keep a Changelog 1.1](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

An entry states **what became true and how it was checked**, not which files moved.

Versioning restarted at `v0.1.0` on 2026-09-26. The history of the hackathon releases
(`v0.1.0-hackathon` to `v1.6.0`) is kept in
[`archive/hackathon-2026/CHANGELOG-v1.md`](archive/hackathon-2026/CHANGELOG-v1.md), and the former tags
are listed in [`archive/hackathon-2026/README.md`](archive/hackathon-2026/README.md).

## [Unreleased]

### Documentation

- The handoff records #63's merge as `da7fdb4`, the further round's local branch rebased on it
  with every check passing, and the label spreadsheet that branch gained on 14 December 2026.
  Its Source line no longer has to name the merge of the pull request that carries it, so a
  handoff no longer needs another to record its merge. Checked against GitHub (the merge
  commit, its CI, Attribution and CodeQL runs, all 18 checks on #62 and #63, no open pull
  request, only `main`, zero open Dependabot alerts), npm (`npm audit` in `web/`, 0
  vulnerabilities), the live site and `/health`, and git (the rebased branch differs from its
  previous tip only in #63's two files).

- The handoff records #62's merge as `61cefb5` and the further round's local branch rebased
  on it on 14 December 2026, with every check passing. Checked against GitHub (the merge
  commit, its CI, Attribution and CodeQL runs, no open pull request and only `main`) and git
  (the rebased branch differs from its previous tip only in #62's two files).

- The handoff records #61's merge as `e6b3675` and the further round's local branch rebased
  on it, with every check passing. Checked against GitHub (the merge commit, its CI,
  Attribution and CodeQL runs, no open pull request and only `main`) and git (the rebased
  branch differs from its previous tip only in #61's two files).

- The handoff records #60's merge as `938569f`, the further round's local branch rebased on it
  with every check passing, and the reader bundle builder that branch gained on 13 December
  2026. Nothing in that round is adopted, registered or run, and the branch is not pushed.
  Checked against GitHub (the merge commit, its CI, Attribution and CodeQL runs, no open pull
  request and only `main`) and git (the rebased branch differs from its previous tip only in
  #60's two files).

- The handoff records #59's merge as `4b14dd0` and what the further round's local branch,
  `round-four-code`, gained on 13 December 2026: the mask's development tools, the release
  rule for the load run's figures, the calibration packet builder and the final guide's hash
  in every packet receipt. Nothing in that round is adopted, registered or run, and the branch
  is not pushed. Checked against GitHub (the merge commit, its CI, Attribution and CodeQL
  runs, no open pull request and only `main`) and git (the branch contains `main`, and its
  regression corpus holds the three reviewer sentences the open item names).

- The handoff records the author's decision of 13 December 2026 that the report on the
  confirmatory stop is not deposited on its own: if a further evaluation round is adopted, the
  stop becomes a chapter of one report on the rounds, and otherwise the report is deposited as
  it stands. It also records #58's merge as `0d2a422`. Checked against GitHub (the merge
  commit, its scheduled, push and Attribution runs, no open pull request and only `main`) and
  git (the only tag is still `v0.1.0`).

- The handoff records #57's merge as `2ceda8b` and a new open item: a missing check other
  than sanctions screening (the PEP check, the adverse-media scan or a whole assessment)
  leaves the recommendation at the tier's own text instead of "Incomplete". Checked against
  GitHub (the merge commit, its CI, Attribution and CodeQL runs, and the branch list) and by
  running `decision.recommendation()` offline on synthetic inputs.

- The handoff records #55's merge as `b519100`, the deleted merged branches and the release
  tag as the next code step before a Zenodo deposit. Checked against GitHub: the merge
  commit, its CI, Attribution and CodeQL runs, and the branch list.

- A technical report on the stopped evaluation is drafted for author review. It gives
  separate accounts of the design, execution, blinding check, stop before annotation and
  reproduction, and stays outside the repository until it is published. Checked: its ten A4
  pages render without overlapping text; the author's offline verifier rebuilt both matched
  request plans and checked the retained baseline and matched-run file seals; and its ten
  references were checked against their public pages (the FATF page refused automated
  access, so its title and date were confirmed from search results).

- The research index now records the confirmatory stop before annotation and distinguishes
  original from confirmatory reference review. Checked against the signed amendments,
  worksheet completion and the handoff's run history.

- The Week 3 confirmatory run completed and verified on 8 December. Closeout verified the
  request plan, returned model version, run seals and ledger. A dated amendment approved
  one blinding check on the 159 available held-out model outputs. The check failed the
  masking-artifact criterion and the study stopped before annotation.

- The 7 December handoff records the open dependency update and alerts, the live deployment
  check and the pending confirmatory approval. Checked against GitHub, the public site and
  API health, and the ten saved study anchors.

### Added

- **The Week 3 confirmatory cases and matched plan replay offline.** The fresh synthetic
  cases have distinct identifiers and code-derived references, with every evidence link
  resolved. The frozen runner accepted the cases and reproduced the original and confirmatory
  plans. The replacement symmetric mask passed the tuning checks and invented regression
  tests for reviewer references. The separate production-path load harness passed its offline
  plan replay and mock transport tests for retries, fallback, model version and budget stops.

- **Annotation preparation uses the sealed Week 3 records.** The packet has per-fact and
  per-uncertain-fact slots. The answer key is released only for labels that fill every
  slot and still match a lock receipt written before release, and the labels, packet and
  key can be checked against that lock before analysis. A control sheet for the arm C
  template outputs, which are not blinded, locks the same way without an arm-guess slot,
  while a packet still needs every arm guess. Tier and score checks skip ratings
  and scores that describe a risk dimension rather than the case. The mask was tuned on
  the tuning split, frozen and measured once on held-out outputs. Protected tokens matched
  across all 240 model outputs, and the mask missed the proposed blinding threshold.
  Checked with synthetic fixtures (blank, invalid and unmatched labels; labels or packet
  changed after the lock; a control sheet with and without an arm guess; dimension ratings
  and scores) and the frozen input replay. The
  saved structural records and pooled parser counts predate the narrower checks.

- **The matched runner prepares three arms against the frozen case set.** It verifies its
  case, reference and source pins, and records the case split with each item. Model attempts
  use the study ledger and a separate cap, and an unexpected model version stops dispatch.
  Checked offline and by replaying 264 input records and 24 fixed-template outputs from the
  private source snapshot.

- **Study runs preserve their plan and evidence from start to closeout.** The baseline writes
  the pinned plan before a model request, seals the outcome files and indexes each event
  separately. Closeout distinguishes unstarted items, recorded failures, fallback outputs,
  settled cost and retained reservations. Checked with an interruption test, budget-stop
  tests and a zero-cost run through the CLI.

- **The study has a first model baseline and a reproducible case set.** The week 1 baseline
  saved 24 model outputs and six failed items across 30 planned items. The seeded generator
  produces 24 separate study cases and references drawn from production's typed findings,
  evidence and decision record. Arm B combines the same analyst instructions with bounded
  facts and returns their identifiers for the request record. Checked against the baseline
  request and response records, the spending ledger, a reproducible case export and offline
  prompt tests on the eight tuning cases. All 30 saved arm A prompts match the current builder.

- **ARGUS can be cited by DOI.** Zenodo archived `v0.1.0` as 10.5281/zenodo.24292414; the concept DOI
  10.5281/zenodo.24292413 always resolves to the latest version. The README's new "Citing ARGUS" section
  and `CITATION.cff` carry it. Checked: the Zenodo record lists the release's title, version and
  author from `CITATION.cff`; `cffconvert --validate` accepts the file.

- **The Azure sign-in can be checked without deploying.** A manual workflow, Azure sign-in check
  (`azure-check.yml`), signs in through the `azure` environment as Deploy does, reads the target
  resource group and has Azure validate `infra/main.bicep` there, creating nothing; the
  deployment guide lists it as a setup step. Checked: the same validation, run locally on
  18 November as the subscription owner against the empty `rg-argus`, succeeded for its 16
  resources and left no resource or deployment record; the workflow's action pins pass
  `check_versions.py`. On `main` on 18 November the workflow ran and passed: the identity
  signed in and the validation succeeded.

- **ARGUS runs live, on Azure and Vercel, for the six demo cases.** The API runs on Azure
  Container Apps (Sweden Central; AI Search in France Central) and the web UI at
  <https://argus.arjunganesh.dev> on Vercel. Both accept the synthetic demo cases only. A live
  model now writes the explanation, which clears the `v0.1.0` known issue that none had since the
  rebuild. The guide adds how the web UI is deployed: a Vercel project connected to this
  repository builds `web/`; a push to `main` deploys production, other branches get previews,
  and commits that change nothing under `web/` are skipped. `web/.vercelignore` keeps local
  settings, build output and the Playwright tests out of the deployment. The README, the architecture page and
  the two diagrams that said "not deployed" now say what runs live. Checked on 18 November:
  - The Deploy workflow on the `v0.1.0` tag deployed the template. Its smoke step failed as the
    guide expects, until `infra/populate.py` filled the data plane: 9 regulation documents, 500
    sanctions entries and 400 adverse-media articles in three knowledge bases, and 10,000
    entities, 1,256 ownership links and 6,321 transactions in Cosmos DB. The rerun passed.
  - Through the deployed API, Cayman Synth Capital came out CRITICAL at 76, as it does locally,
    with two regulations cited and the explanation written by `gpt-5.4-mini`
    (`explanation_source: model`).
  - The site answers at its domain with the demo notice. The API accepts that origin and
    refuses another. One scripted browser run and two by hand went through the site.
  - The API had scaled to zero replicas 12 minutes after its last request, and a report made
    before that was served afterwards from Cosmos DB. The first request after idle waited 14 to
    30 seconds.

- **A design for the web UI as an analyst's workspace.**
  `docs/research/analyst-workspace-design.md`, approved on 18 November, describes the report as
  a case file (the score's working, findings with their evidence, the sanctions match beside the
  customer) and a simulated review kept in the visitor's browser, built in two pull requests. It
  changes no code yet. Checked: the report fields it relies on were read from a live report;
  `check_docs.py` and markdownlint pass.

- **The web UI reads as an analyst's case file (A of that design).** A finished report opens
  with the case header: tier, score, what set the tier, the recommendation (a sanctions hold as
  a blocking notice) and one next step. For a hold, the potential match shows the listing
  (programme, entry, whether it is active, the list, the match and the score the screening
  source reported) beside the customer. "Why this score" shows each dimension's score times its
  weight, exact to two decimals and adding up to the overall score (where the sum has two
  decimals, the page says the score keeps one), and behind each dimension its findings with
  their uncertainty, source, time and evidence records, or the obligations for Regulatory. The
  investigation and the audit trail fold into one-line summaries. The start page lists the six
  demo cases with their last run in this browser (kept 24 hours from when the report was
  generated, as the API keeps it; stored by the case's position, never its name), riskiest
  first, and wide screens keep that list beside an open case. Reopening an older report does
  not replace a newer run. When the
  API has not answered after three seconds, the page says it is starting up. The API, the scores
  and the demo profiles are unchanged. Checked: 36 new unit tests (the arithmetic, the finding
  grouping and labels, the sanctions listing, the queue store's expiry, blocked storage, dating
  by report time and keeping the newer run, the queue's order), 66 in all; the 36 end-to-end tests against the local API in light, dark and
  phone layouts with axe on every page, covering each scenario's tier, score, working total,
  findings, evidence and hold, the queue after a run, and the notice with a four-second delay;
  lint, format, type check and build.

- **A visitor can play the review a person does after ARGUS recommends (B of that design).**
  Kept in the browser only and labelled on every case as a demo that sends nothing. With a
  sanctions hold, the analyst first confirms, clears or escalates the match in its panel; then
  decides the case with a reason: approve, approve with enhanced due diligence (the only
  approval offered when a rule requires it), decline or escalate, where a confirmed match leaves
  decline or escalate. A HIGH or CRITICAL decision then waits for the approver, who signs off or
  returns it; a LOW or MEDIUM one is decided. The role is a switch in the header, and the page
  says the demo cannot check that the two roles are two people. The case header, the cases
  queue and the audit trail show the review's state and steps, and each recorded step is
  announced to screen readers. Steps are named after the
  report's empty `decision_record` slots, kept by report ID (never the entity's name) for a day
  after the newest one, forgotten with a report the API no longer has, and replayed through the
  same rules, so an edited store cannot reach a forbidden state; a browser that blocks storage
  keeps the review for the open page and says so. The API, its `decision_record`, the scores and
  the demo profiles are unchanged. Checked: 30 new unit tests (every allowed and refused step,
  the replay, the store's expiry, blocked storage and the queue's review state), 96 in all; 45
  end-to-end runs (15 tests in light, dark and phone layouts) against the local API, including
  Cayman Synth Capital's match, decision and sign-off kept across a reload, Jane Synthetic
  decided without a sign-off, a missing reason, and blocked storage, with axe on each state;
  lint, format, type check and build.

- **The study's week 1 baseline has its command.** `python -m argus.study.baseline --out
  <folder>` runs today's analyst explanation (arm A) on the six demo scenarios, five times each,
  and writes the records of the study protocol's section 13: a manifest (commits, policy
  version, case hashes, model configuration, counts), every exact request with its input
  exposure and regulatory passages, and every response with its outcome, source, usage, latency
  and attempts. The prompt comes from the production code, now split into a prompt builder
  (`analyst_request`) and a recorded call (`request_explanation`); the Compliance agent's
  preparation (`prepare`) and the workflow's demo responses are shared the same way. A failed
  request is retried twice; the command refuses any data plane but the local one and writes no
  secret. The OpenAI client's own retries (two by default) are turned off for these calls, so a
  request is sent at most three times and every attempt is recorded; the live explanation keeps
  the client's defaults. No model baseline exists yet: that waits for the frozen protocol.
  Checked: 22 new tests, 434 in all, at 100% line and branch coverage, including that the
  baseline's prompt equals the one the workflow sends for each of the six scenarios, the
  retries with the client's own turned off (and that the OpenAI client honours that), a
  failure after them, an empty reply and the records' contents; the explanation and
  demo scenario tests pass unchanged; ruff and mypy. Run with `ARGUS_MODEL_PROVIDER=none`, it
  wrote 30 items, all labelled `fallback`.

- **A model run of the week 1 baseline stops at the study's spending ceilings.** The command
  takes `--prices` (US dollars per million tokens, with their source and check date, recorded in
  the manifest) and `--ledger` (one spend file for the whole study), and refuses a model run
  without them. Before each attempt, retries included, it reserves an upper bound on the
  attempt's cost (every prompt byte as an uncached input token, plus framing, and the whole
  completion allowance as output) and flushes it to disk. Afterwards it settles the
  reservation at the cost the reply's usage reports, or keeps it whole when the usage is
  unknown. A reservation that would take the study past US$20, or week 1 past US$2, is not
  made: the run stops, writes what ran, records where it stopped and exits with 1. A run
  without a model spends nothing. One run at a time holds the ledger (a lock file beside it)
  and reads it afresh when it does, so two runs cannot both reserve the last of the budget
  (Codex's review finding on #46). The command reads the prices and the ledger only from
  inside the working directory, since an agent may choose its arguments (SonarQube Cloud's
  path traversal rule on #46). Checked: 52 new tests, 495 in all, at 100% line and branch
  coverage, among them hand-worked bounds and costs, a reservation that reaches a ceiling but
  not past it, totals carried across restarts and earlier runs, a stop before an item and one
  between retries, two runs whose ledgers were opened together, a held ledger refused, and a
  prices file or ledger outside the working directory refused; ruff and mypy. Run offline with
  a prices file and a new ledger, it wrote 30 `fallback` items and wrote nothing to the
  ledger. At the 2026-11-22 rates (rechecked on
  2026-11-25), week 1's 30 items reserve about US$0.64, and 90 failed attempts would count
  US$1.91.

### Changed

- **AI Search runs in Sweden Central with every other ARGUS resource.** The template's
  `searchLocation` now defaults to the resource group's region. On 10 December Microsoft's
  region list no longer marked Sweden Central as too much in demand for new search services, and
  Azure's search offerings listed its Free tier. The Free tier allows one search service per
  subscription, and a what-if refused to move the service in place, so the France Central
  service was deleted, the template redeployed with the API's running image, and
  `infra/populate.py` run again. Checked on 10 December: the deployment succeeded with the
  API's image unchanged; every resource in `rg-argus` lists Sweden Central; the new service
  runs the Free tier with the semantic ranker's free plan; the refill indexed 9 regulation
  documents, 500 sanctions entries and 400 adverse-media articles and left Cosmos DB's records
  unchanged (no stale records); and `scripts/ci/smoke_api.py` passed against the live API,
  including cited regulations from the knowledge bases.

- **The study code stays as it ran.** SonarQube Cloud's eight path traversal findings in the
  annotation, label and case-set commands and the run-record helpers are accepted there, not
  fixed in code. The matched runner refuses to run unless `baseline.py`, `matched.py`,
  `reference.py` and `run_records.py` match the private freeze record's SHA-256 values, and
  the annotation tool checks `annotation.py` against the revision-three mask freeze, so a fix
  would change the code the study ran. Four review findings in the same code (the mask's
  handling of reviewer phrases, structural measurement of the template controls, key
  verification and the repeat comparison) are recorded in `HANDOFF.md` for any new round.
  Checked: a fix in the style of #46 passed every check but changed four of those pinned files
  and `annotation.py`; each review finding was reproduced or traced in the code.

- **ARGUS runs on Python 3.15.** `.python-version`, which CI, local runs and the Docker build
  read, `requires-python`, the Ruff and mypy targets, the Docker base image
  (`python:3.15.3-slim-trixie`, pinned by digest) and the README move from 3.14. The lock
  moves msgspec to 0.22.0 and PyYAML to 6.0.4, the first releases with Python 3.15 wheels.
  Checked: the project's wheel check finds Python 3.15 wheels for every locked package on
  Windows and Linux, `uv sync --locked --no-build` installs on Windows, and the tests (100%
  coverage), Ruff, mypy and the docs, version and asset checks pass on Python 3.15.3. The
  Docker image was not built locally.

- **The study status recorded the confirmatory approval gate on 7 December.** At that
  checkpoint, the original matched run was complete locally and the fresh confirmatory run
  awaited author approval under the signed amendment. Checked against the saved Stop 1
  integrity records and the worksheet as it stood that day.

- **The README and handoff record the protocol freeze on 25 November.** The README gives the
  freeze date and the handoff names the commit that froze it, `ca4ed18`. Checked against the
  merged protocol and the protocol commit in the 30-item offline baseline manifest.

- **The study protocol is frozen.** The maintainer approved it on 25 November with a single
  annotator (no second annotator, so agreement is not measured and the report says so) and
  without the optional uncapped raw arm. Its status line says "frozen", section 16 records the
  decisions, and section 2 says which ARGUS commit the held-out runs are held to. The plan, the
  research index and the baseline guide say it is frozen. Checked: arm A's prompt (first five
  findings, three passages cut to 100 characters, five dimension scores, 3 to 5 sentences), the
  PEP text cut, the missing-step defaults, the 4000-token limit, the two retries and the
  manifest fields match the code on 25 November; `check_docs.py` and markdownlint pass.

- **The baseline guide says how a local run signs in to the study's model.** The study account
  accepts no keys, so the command signs in as the `az login` user, who needs the Cognitive
  Services OpenAI User role; `ARGUS_MODEL_PROVIDER` goes on the command, not in `.env`.
  Checked: on 25 November one call outside the study, through `get_chat_model()`, signed in that
  way and the API answered as `gpt-5.4-mini-2026-03-17`.

- **The README leads with what ARGUS tests and where it is heading.** It opens with what ARGUS
  is and why an explanation must keep the facts, in place of two invented stories, and cites the
  World Bank's Global Findex 2025 (about 1.3 billion adults without an account, not 2021's 1.4
  billion) and the FATF's project on its standards' unintended consequences. It shows the web UI
  in two views, each in light and dark (`assets/screenshots/`), gives every demo scenario its score
  and tier, and sets out the study's questions, design and progress. Checked: the scores and
  tiers match `tests/fixtures/demo_scenarios.json`; the study's figures match the protocol; the
  screenshots come from a local run on 25 November with no model, labelled as such;
  `check_docs.py`, `check_versions.py --check` and markdownlint pass.

- **Merging to `main` needs every CI job to pass.** With the maintainer's approval, the `main`
  ruleset now also requires Web UI (with the Playwright and axe tests), Container image,
  Infrastructure template and No AI attribution, ten checks in all, and CodeQL results with no
  error and no high or critical security alert. Every pull request since #31 passed all of
  them. Checked: the ruleset read back from GitHub's API on 25 November with the ten checks and
  the code scanning rule; the release guide lists them.
- **The dependency refresh moves Agent Framework too.** Its first writing step,
  `check_versions.py --write-agent-framework`, moves the exact pin in `pyproject.toml` to the
  latest release (a newer prerelease only from a prerelease pin) before the lock upgrade, so the
  lock, the minimums and the README badge follow and the tests run the workflow on the new
  version; it was a manual step after `v0.1.0`. `AGENTS.md`, the release guide and the refresh
  report say so. Checked: five new tests (a move past a yanked release and a prerelease, a
  prerelease pin, a current pin, the command's output, the step's place before the lock
  upgrade); on 25 November the real inventory showed Agent Framework 1.26.0 as current.
- **The site and the README say the API can take up to a minute to wake.** The cold-start notice
  said "about 20 seconds", and the live API badge said nothing of the wait, but the first
  request after idle took 44.5 seconds on 25 November (14 to 30 seconds earlier). The badge now
  reads "demo cases only, wakes in up to a minute" and still links to the health check, whose
  address matches the running app. Checked: the web UI's lint, type check, 96 unit tests and
  build; the end-to-end test matches the notice's unchanged opening words; opened from a
  browser after the API scaled to zero, the link showed `{"status":"ok"}`.
- **The draft study protocol records the approved model and spending limits.** GPT-5.4 mini
  is pinned to the verified Azure deployment version. The protocol records the US$20
  study ceiling, the US$2 baseline ceiling, and the checked Azure retail rates. Checked on
  2026-11-25: the deployment reads back as `gpt-5.4-mini` version `2026-03-17`, Data Zone
  Standard, with automatic upgrades off, and the retail price list gives the recorded rates.

- **Each session starts by checking the recorded facts.** `HANDOFF.md` has a start-of-session
  check, named in its initialization prompt, in `AGENTS.md` and in the Claude Code and Copilot
  pointers: the recorded state against git, GitHub and the live site, and the changelog, README,
  guides and diagrams against every pull request opened or merged since the last session; each
  deviation is reported and fixed. It was added after a review found the handoff, the v2 plan
  and the guides behind #38 and #39. Checked: `check_docs.py` and markdownlint pass.
- **The web UI runs on Node.js 26, the current LTS.** `web/.nvmrc`, the `engines` field and
  `@types/node` (26.6.6, with `undici-types` 8.9.0) move from 24; CI and the release workflow
  read the version from `web/.nvmrc`, and the three Vercel projects' Node.js setting is 26.x. The
  README, `AGENTS.md` and `web/README.md` say 26. Checked: `check_versions.py --check` (the
  `.nvmrc`, `engines`, `@types/node` and workflow pins agree); the web UI's lint, type check, unit
  tests and build; the pull request's CI on Node.js 26, including the Playwright tests.
- **Dependencies refreshed after `v0.1.0`.** The Python lock and its minimums (FastAPI 0.163,
  Pydantic 2.14, OpenAI 3.51 and others), the container's Python 3.14.10 and uv 0.13.8 base
  images, the GitHub Actions pins and the web UI's packages moved to their latest releases within
  their major versions; `docs/DEPENDENCY-REFRESH.md` lists every version. Microsoft Agent
  Framework moved from 1.19.0 to 1.26.0 by hand, because the refresh keeps an exact pin at its
  locked version. ESLint 10 and TypeScript 7 wait for manual updates (Node.js 26 has since
  followed; see above). Checked: every
  gate in the refresh report; on Agent Framework 1.26.0, 412 tests (including the orchestrator
  workflow and API contract tests) pass with 100% line and branch coverage, and ruff and mypy
  pass; the pull request's CI, including the Playwright tests.
- **The web UI no longer overrides minimatch.** `@typescript-eslint/typescript-estree` 8.73.0
  requires minimatch 11 itself, so the override changed nothing; the lock resolves the same
  versions. Checked: `npm install --package-lock-only` with npm 11 and the pull request's web CI.
- **The deployment guide sets up the workflow's Azure identity as a user-assigned managed
  identity.** It lives in its own resource group (`rg-argus-ci`), so removing a deployment keeps
  it, and is trusted for the GitHub `azure` environment only; the guide gives the commands,
  including the condition that limits role assignment to the two roles the template grants the
  API, and says what to repeat after a teardown. An app registration still works where the
  account may create one. Checked: the same commands, with resource tags added, created the
  identity and its access on 18 November; the role assignments read back as Contributor and a
  conditioned Role Based Access Control Administrator on `rg-argus`; the role IDs match
  `infra/main.bicep`. The Azure sign-in check and the first Deploy run, both on 18 November,
  then signed in as that identity.

### Fixed

- **The study plan and baseline guide match the frozen protocol and the spending stop.** The
  plan distinguishes the six baseline demos from the 24 study cases. The guide links to a
  working Azure price query and explains how retries and settled costs count toward the ceiling.
  Checked against the frozen protocol, the three Azure retail meters and the 30 offline requests.

- **The Python upgrade check no longer asks for wheels a platform never installs.** It required
  a Windows and a Linux wheel of every locked package, so `uvloop`, which the lock installs
  only off Windows and which publishes no Windows wheels, blocked every new Python minor. The
  check now reads each package's platforms from the lock's markers, through dependencies,
  extras and groups, and still asks for both when the lock reaches a package on neither.
  Checked: four new tests (the platforms read from a lock with markers, extras, a group and a
  stray package; the wheel gate per platform; the interpreter PR's and the inventory's
  verdicts); on 25 November the real inventory's Python 3.15 row lists only `msgspec` 0.21.1
  and `pyyaml` 6.0.3, whose newer releases (0.22.0, 6.0.4) publish 3.15 wheels for both
  platforms.
- **The session check records the current source and deployment.** Verified #45's merge and
  checks on GitHub, #43's production build and public domain in Vercel, and HTTP 200 from the
  site and API. A local run produced 30 fallback items without sending requests.
- **Repository-local verification works with scratch files present.** Markdown lint excludes
  the ignored Superpowers task notes, and the baseline test for a directory outside Git also
  works with a repo-local pytest temporary folder. Checked with the full Markdown glob and
  434 Python tests at 100% line and branch coverage.
- **Four small faults in the demo review are gone.** A browser whose storage is full, not only
  one that blocks it, now gets an accurate notice ("Not kept: this browser's storage is blocked
  or full, so the review lasts only while this page is open."; it said the browser blocks
  storage). The Reason field is marked required to assistive technology as soon as a step that
  needs one is chosen, not only after a refusal. A form starts afresh whenever its set of open
  steps changes, so it cannot carry a stale choice. The header keeps "New assessment" on one line
  beside the role switch at phone width, and on screens too narrow for both it wraps the links
  below the logo instead of squeezing the logo. Checked: end-to-end tests for full storage, the
  required field and the header at 360 and 412 pixels failed on the old build and pass now; all
  51 end-to-end runs (17 tests in light, dark and phone layouts, with axe) and 96 unit tests
  pass; lint, format, type check and build; screenshots of the header at both widths. No test
  could make the stale choice happen: the form is replaced whenever its open steps change today,
  so that change is a guard.
- **A long label in a list of facts no longer squeezes its value.** In the sanctions match
  panel at desktop width, the label "Match score reported by the screening source" took the
  label column's full width, so the listing's programme, entry and match wrapped a few letters
  per line. Labels now take at most half the width and wrap. Checked: screenshots of Cayman Synth
  Capital at 1280 pixels and phone width before and after; the end-to-end axe checks pass.
- **The handoff's session check and the workspace design's status match the repository.** The
  check named markdownlint as one of the commands in `AGENTS.md`, which lists none; it now gives
  the command CI's Documentation job runs. The design and the research index said A's pull
  request was next; they say it merged in #40. Checked on 22 November: `check_docs.py`,
  `check_versions.py --check` and markdownlint pass.
- **A pull request whose last commit changes only documents still gets a preview.** The Vercel
  project's Ignored Build Step compared only the last commit (`git diff HEAD^ HEAD`), so it
  skipped #40's preview although the branch changes `web/`. It now compares with the branch's
  last successful deployment (`VERCEL_GIT_PREVIOUS_SHA`), which is empty on a branch's first
  push, so a new branch always builds; `docs/DEPLOYMENT.md` gives the command. The guide now
  puts a branch on the live domain with `vercel alias set` on its preview build, because
  `vercel promote` rebuilds it and that rebuild is skipped. Checked: the project setting reads
  back with the new command; #40's next push built a preview; with the domain pointed at it, a
  browser ran Cayman Synth Capital on the live site (CRITICAL 76).

- **The dependency-refresh report passes its own Markdown check.** The release workflow appended
  the run link as a bare URL after the refresh's Markdown gate had run, so the refresh pull
  request's Documentation job failed (MD034). The link is now written as `<…>`. Checked:
  markdownlint passes on the report.
- **The Markdown files no longer carry stale or unwanted content.** The handoff keeps its
  state, decisions and open items with a shorter history. The data-rule proposal and the study
  data design, both carried out, are condensed to their reasons and record, without the
  real-company names and the mapping from each stand-in to the company it replaced. Roadmap
  pages, source notes and the research index no longer describe the data rule as pending or the
  public adverse-media file as present, and an unsourced price figure is gone. Checked against
  `AGENTS.md`, the code and the merged pull requests; `check_docs.py` and markdownlint pass, and
  no tracked file outside the archive names those companies.
- **The release and deployment guides describe what happened on the first release.**
  `docs/RELEASING.md` and `AGENTS.md` say that the refresh leaves the exact Agent Framework pin
  at its locked version, and how to move it by hand (they said the refresh moved it); the
  one-time setup is recorded as done, apart from branch protection. `docs/DEPLOYMENT.md` says
  that a first deployment's smoke step fails until the data plane is filled, because it needs
  cited regulations. Checked against `release.yml`, `check_versions.py` and `smoke_api.py`;
  `check_docs.py` and markdownlint pass.

- **The release guide says what protects `main`.** It and the handoff said branch protection
  was off and not set yet. Two repository rulesets have been active since September and October
  2026: `main` requires a pull request merged with a merge commit, resolved review threads and
  six CI checks, and blocks force pushes and deletion; `release tags` blocks moving or deleting
  a `v*` tag. Checked on 22 November against the rulesets read from GitHub's API; #44 was held
  by its unresolved review thread, as the `main` ruleset requires.

### Security

- **Three locked dependencies moved past published advisories (#52 to #54, 7 December
  2026).** `filelock` 4.3.0 in `uv.lock` (#52) fixes GHSA-jcf5-mpj4-xfg8 (medium: a
  `ReadWriteLock` could remove unrelated empty directories) and GHSA-gvhc-qmqx-22pq and
  GHSA-69rv-9gxw-r2jh (low: `SoftFileLock` recovery could admit two holders). In `web/`, used
  only in development, `minimatch` 11.0.11 (#53) fixes GHSA-3924-r96c-gp9w (low) and
  `cross-spawn` 7.1.2 (#54) fixes GHSA-ghv9-86vm-4v8m (critical), GHSA-w3gc-668g-rf8f and
  GHSA-m6qr-m48x-3xhh (high), command and argument injection on Windows. Checked: GitHub
  closed the seven Dependabot alerts as fixed within a minute of each merge, all required
  checks passed on each pull request, and on 14 December GitHub reported no open alert and
  `npm --prefix web audit` found 0 vulnerabilities.

### Known issues

- **The API does not accept identity documents yet.** `POST /api/v1/kyc/assess` has no
  documents field, so OCR (local or Document Intelligence) runs only when the Identity agent is
  called directly with `documents`, as the tests do.
- **The Azure data plane has run live only in part.** The deployment runs the knowledge-base
  search (regulations) and the report store live. The entity store, the sanctions and
  adverse-media searches and Document Intelligence have not run live: the public demo takes the
  four parallel agents' results from recorded profiles, and the API takes no documents.
- **ARGUS does not tell foreign from domestic PEPs.** It requires enhanced due diligence for
  every PEP (the EU and UK rule), which is stricter than FATF Recommendation 12 for domestic PEPs
  in lower-risk relationships.

## [0.1.0] - 2026-11-16

The first release since the Microsoft Agents League 2026 submission, whose versions are archived.
ARGUS was rebuilt as one FastAPI process that runs its five agents as a Microsoft Agent Framework
workflow, with a Next.js web UI. Fixed rules compute the risk score and tier from typed findings;
a language model only writes the explanation, and a labelled template writes it when no model is
configured. Every tool reads through a data plane: the local implementation, on synthetic data,
is the default and needs no cloud account; the Azure implementation and the deployment workflow
exist but have not run against live services (see "Known issues"). Every case is synthetic.
ARGUS is a research prototype that makes recommendations for a human reviewer; it is not a
compliance tool and makes no claim about real-world screening outcomes. The next work is the
matched explanation study in
[`docs/ARGUS-V2-PLAN.md`](https://github.com/iarjunganesh/argus/blob/main/docs/ARGUS-V2-PLAN.md).

### Added

- **Citation metadata for the release archive.** `CITATION.cff` gives the title, author,
  licence, abstract and keywords that GitHub's "Cite this repository" and the Zenodo archive of
  each release read. Checked: `cffconvert --validate` accepts it.

- **A draft protocol fixes how the matched explanation study will run.**
  `docs/research/study-protocol.md` sets the 24-case design (eight strata, tuning cases separate
  from held-out ones), the raw, minimised and template arms, the per-case reference written
  before any output is read, the injection and missing-step pairs with their expected behaviour,
  the structural and annotated measures, the analysis, exclusions and run records. It is a
  draft: the model configuration, budget ceiling and second annotator are open, and no case,
  model call or result exists. Checked: `check_docs.py` and markdownlint pass; the arm
  descriptions and the injection fields were checked against `explain_decision.py`,
  `findings.py` and `decision.py`.

- **Typed facts are the only case inputs to scores and obligations.** Every discrepancy,
  screening hit, corporate risk flag, deep ownership chain, structuring/layering flag and
  typology hit has a stable record with evidence, provenance, uncertainty and pending human
  review. Reports add `findings`, an `evidence` index and a versioned `decision_record`; existing
  string summaries and score fields remain derived outputs. The live agents and Compliance use
  one policy, which ignores cached scores. Missing, skipped and partial assessments remain
  explicit, with the existing numeric defaults; no human decision is fabricated. Jane's score
  becomes 3.0, Synthetic Holdings' 44.0 and Cayman's 76.0; all six tiers and recommended actions
  stay unchanged, as do the other three scores. The analyst prompt template is unchanged.
  Checked: 412 Python tests pass with 100% line and branch coverage, including score-tampering,
  identifier stability, duplicate facts, caps, partial results, replay/evidence validation and
  all six recorded scenarios. Retrieved typologies retain their passage IDs and citations;
  live pattern and ownership findings retain their detector/history and node/jurisdiction
  observations. Recorded demo claims do not invent missing observations. Node.js 24: web lint,
  formatting, typecheck, 30 unit tests, the production build and all 30 Playwright tests pass.
  Repository docs/version/asset checks and markdownlint pass.

- **The handoff is a tracked file at the repository root.** `HANDOFF.md` holds the current
  state, the next step, a reusable initialization prompt and a session log, with public-safe content only; `AGENTS.md`,
  `CLAUDE.md` and the Copilot instructions give the same read order (rules, handoff, v2 plan).
  Private notes stay in the ignored `.local/` folder. `check_docs.py` no longer refuses a
  tracked `HANDOFF.md` and still refuses anything under `.local/` or `.tmp/`; Markdown lint now
  covers the handoff. Checked: `check_docs.py` and markdownlint pass with the file tracked.
- **The working drafts behind the study are in `docs/research/`.** The data-rule proposal, the
  study data design (stand-in inventory, typed findings, two deferred studies), the related-work
  survey and the monitoring sources were private notes; they are now tracked, each with a status
  line and its date, and the durable-execution proposal is in `docs/roadmap/`. None of them
  describes shipped behaviour or a result. Checked: `check_docs.py` (links, retired terms) and
  markdownlint pass; the files were searched for account, employer and private references and
  for the names of other projects, and hold none.
- **No commit or pull request credits an AI assistant.** A new Attribution workflow runs
  `scripts/ci/check_attribution.py` on every pull request (its commits and its description, again
  when the description is edited) and on every push to `main`. It fails on a `Co-authored-by`
  trailer naming an assistant (Claude, Copilot, Codex and others) or a "Generated with" footer.
  `AGENTS.md` states the rule, and `.claude/settings.json` turns off Claude Code's own commit and
  pull request attribution for everyone working in the repository. Checked: tests with real git
  commits and pull request events; run on the deploy branch's history before its trailers were
  removed, it names the four commits that had one.
- **A public deployment runs only the synthetic demo cases, and forgets reports after a day.**
  With `ARGUS_DEMO_ONLY=true`, which `infra/main.bicep` sets, the API answers 403 to anything but
  Synthetic Holdings B.V., Jane Synthetic and Cayman Synth Capital with nothing added, so a
  visitor can't enter a real person's details; a site built with
  `NEXT_PUBLIC_ARGUS_DEMO_ONLY=true` shows a notice and only those three cases instead of the
  form. Both are off by default, so local use is unchanged. Reports, statuses and progress events
  now expire 24 hours after their last change in both report stores (Cosmos through the
  `kyc_reports` container's default time to live), and the UI says so. The API and four agents no
  longer log the entity name. Checked: tests for the refusals (other names, other jurisdictions,
  added aliases, dates of birth or registration numbers), case-insensitive acceptance, the setting,
  expiry and its reset on change, logs without names, and that the template's time to live and
  setting match the code; Bicep builds and lints clean; the Cayman smoke and a browser run of the
  demo-only site against a demo-only local API (three cases, no form, CRITICAL report); the 30
  Playwright tests on the default build, whose API log held no entity names.
- **Deployment from GitHub Actions** (`deploy.yml`). It builds the API image, pushes it to GitHub
  Container Registry, deploys `infra/main.bicep` with the image's digest, and runs the synthetic
  Cayman Synth Capital demo against the deployed API, recording the cold start. It signs in to
  Azure with OpenID Connect (no client secret) from a protected `azure` environment. It runs by hand, and
  `release.yml` runs it after each published release once the repository variable
  `AZURE_RESOURCE_GROUP` is set, so tagging deploys the API. A new CI job compiles the template
  and fails on any Bicep linter warning. Checked: actionlint and zizmor (no new findings), the
  template locally; the Cayman smoke passed against an isolated local API, checking its CRITICAL
  tier, agent provenance and regulatory citations. The workflow itself has not run, because
  Azure is not set up for it yet.
- **An Azure deployment that follows decision D1** (`infra/main.bicep`, [`docs/DEPLOYMENT.md`](https://github.com/iarjunganesh/argus/blob/main/docs/DEPLOYMENT.md)),
  replacing the hackathon template (AI Search Basic, a `gpt-4o` deployment, a machine learning
  hub). One resource group: Container Apps (Consumption profile, 0 to 1 replicas) pulling the image from
  GitHub Container Registry; Log Analytics with a 0.1 GB daily cap and 30-day retention; AI Search
  Free; Cosmos DB free tier, whose four containers now share the database's 1000 RU/s (the old
  setup gave each container 400 RU/s of its own, 2000 in all, more than the free tier covers); a
  Foundry account with `gpt-5.4-mini` (Data Zone Standard, EU, 10k tokens a minute, which caps
  what a flood of requests to the public API can spend); Document Intelligence F0. Every resource
  is tagged, and the API has startup, readiness and liveness probes. No key
  is stored: the API's managed identity holds the data roles, and key authentication is off on
  Cosmos DB, the model and Document Intelligence; AI Search Free's query key reaches the API as a
  Container Apps secret. `infra/populate.py` fills the indexes, knowledge bases and containers
  with the operator's Entra ID login, and `infra/teardown.py` lists (dry run) or deletes the
  resource group and purges the soft-deleted AI accounts; both refuse anything but a valid
  resource group name before calling `az`, so a value can't be read as an option. Document
  Intelligence's public network access is off while nothing calls it. AI Search goes to France
  Central (`searchLocation`), because Microsoft's region list marks Sweden Central as taking no new
  search services. `populate.py` gives the
  signed-in operator the Cosmos DB data role on its first run, so filling the data plane works
  after a deployment from the workflow too. Each step now leaves its index or container holding
  exactly the current data: rejected records stop the run instead of being counted, and records
  the regenerated data no longer contains are deleted. The unused `pep_list` container is gone
  (no code read it, and most sanctions records it received lacked its partition key), as is the
  upload of adverse media into `kyc_reports`, and `index_sanctions_and_media.py` now indexes the
  adverse media as well as the sanctions when run as a script. `upload_to_cosmos.py` signs in with
  Entra ID when no key is set. Checked: the template builds and lints clean with Bicep 0.43;
  tests for the two scripts' Azure CLI calls and their order, and that the template's partition
  keys are fields of the synthetic records. The design was reviewed against Microsoft's Container Apps and
  AI workload guidance; `docs/ARCHITECTURE.md` records what was applied and what was left out on
  purpose. **Not deployed yet**: that waits for approval.
- **Keyless access to Azure OpenAI and Document Intelligence.** Like Cosmos DB already did, both
  now sign in with Microsoft Entra ID when no key is set: the managed identity when deployed, the
  developer's `az login` locally. `AZURE_OPENAI_API_KEY` and `DOC_INTELLIGENCE_KEY` become
  optional, and one shared credential serves every client, so its tokens are reused instead of
  fetched per query. AI Search still takes a key: the Free tier has no keyless access. Checked:
  tests for both sign-in paths of each client, including the token the model client sends.
- **A web UI that follows each assessment as it runs** (`web/`: Next.js, TypeScript,
  shadcn/ui). Submit an entity or one of the six demo cases; the assessment page draws the
  workflow's fan-out and fan-in from the progress stream, with each agent's state, time and where
  its result came from, then shows the report: tier, score, what set the tier, sanctions
  screening, enhanced due diligence, recommendation and findings; the evidence line (knowledge
  bases answered, or which tools fell back); risk dimensions; the analyst explanation and who
  wrote it; cited regulations; actions; the audit trail and the raw JSON. The browser calls the
  API, which must list the site in `ARGUS_CORS_ORIGINS`. The assessment's URL holds only the
  report ID; the entity's name stays in the browser tab (session storage), out of browser history,
  server logs and referrers. If the API stops answering, the page says so after three
  unanswered tries instead of waiting. Light and dark themes, landmarks, a live region for
  progress, visible focus, reduced motion respected. No npm package's install script runs
  (`--ignore-scripts` and `web/.npmrc`; none of the locked packages has one). Checked: unit tests
  for the API client, the report's wording, the progress reducer, the stream-error decision and
  the remembered name; Playwright runs the six demo scenarios through the site against the API
  container in CI and compares each report with the recorded outcomes, checks the URL carries no
  name and that an unreachable API is reported, in light, dark and phone layouts, and axe finds
  no WCAG 2.2 AA violations on any page. The site's colour pairs pass WCAG AA in both themes (`render_assets.py --check`) and its
  risk colours are the audited palette (`test_accessibility.py`). Not deployed yet.
- **The version inventory covers the web UI's npm packages and Node.js.** `check_versions.py
  --check` requires exact pins that match `package-lock.json`, and one Node.js major
  (`web/.nvmrc`) across `engines`, `@types/node` and the workflows. The post-release refresh moves
  each package to the newest release of its major, relocks, and runs the web checks; a new major
  is reported for a manual update. Dependabot watches `web/` for security updates. Checked by
  offline tests and one live run against the npm registry and nodejs.org.

- **Local OCR through Tesseract.** With the local backend, identity documents (PNG, or PDF,
  whose pages are rendered first) are read by Tesseract and their `Label: value` lines become the
  same fields Document Intelligence gives (name, date of birth, document number, and so on), each
  with its confidence. It needs the new `ocr` dependency group and the Tesseract program; without
  them, or for a file it cannot read (including a truncated image), the document is still
  reported as unread (`fallback`). The container image leaves it out: deployments use Document
  Intelligence. Checked: tests with Tesseract stand-ins; a real Tesseract 5 read of a rendered
  synthetic passport as PNG and as PDF, which CI now runs with Tesseract installed; and once by
  hand over the 48 documents from `generate_ocr_documents.py`: every PDF gave all its fields, the
  degraded PNGs fewer, down to none for the worst.

- **A container image for the API.** The root `Dockerfile` builds a multi-stage `uv` image on the
  pinned Python 3.14 image: runtime dependencies only, from wheels (`--no-build`), a non-root
  user, and a `HEALTHCHECK` on `/health`. `.dockerignore` is an allow-list, so `.env` never
  reaches the build. Checked: a new
  CI job builds the image, runs one demo assessment through it (`scripts/ci/smoke_api.py`: stream,
  report, tier and sources) and waits for the health check; the same passed locally.
- **The version inventory covers the container base images.** `check_versions.py` requires tag
  and digest pins, reports newer releases and rebuilt images from Docker Hub and GitHub Container
  Registry, and the post-release refresh moves them. Checked by offline tests and one live run.

- **An assessment can be followed as it runs.** `GET /api/v1/kyc/stream/{id}` sends server-sent
  events: each agent's start and finish (with its `source` and any fallbacks), then the final
  status. Events are kept in the report store, so a late or reconnecting client (`Last-Event-ID`)
  misses nothing. Checked: tests for replay, resume, 404, a running assessment and the time
  limit, and one assessment streamed by hand through uvicorn.
- **The API contract is pinned.** `tests/test_api_contract.py` compares the OpenAPI document with
  the reviewed `tests/fixtures/openapi.json` and pins the fields of the report and of the
  progress events, checked on reports computed by the real workflow.
- **`GET /health`** answers while the API process is up.

- **SonarQube Cloud analyses every pull request** (automatic analysis, quality gate on new code).
- **Ruff now also checks security, complexity and error handling.** Added rule sets: security
  (`S`, the bandit rules), complexity (`C90`, at most 10 branches per function), async misuse
  (`ASYNC`), broad exception handlers (`BLE`), performance (`PERF`) and pathlib use (`PTH`). Each
  finding was fixed, or kept with a `noqa` comment giving the reason; the only per-directory
  exceptions are `assert` in tests, `random` in the synthetic-data generators and https REST calls
  in the infra scripts. Checked: `ruff check .` passes with the new rules; the dependency
  inventory was run against PyPI and GitHub after its functions were split up.
- **Every tool reads data through one data plane, with a local and an Azure implementation.**
  Four interfaces in `src/argus/data_plane/` (retriever, entity store, report store, OCR);
  `ARGUS_DATA_BACKEND` picks `local` (the default: synthetic data in `data/`, no cloud account)
  or `azure` (AI Search, Cosmos DB, Document Intelligence). Both search the same documents: the
  regulations corpus and the search-document builders moved to `data_plane/corpus.py`, which
  `infra/foundry_iq/` now uploads. Checked: tests for both implementations; the Azure ones run
  against stand-ins for the Azure SDKs, not yet against live services.
- **Every result says where it came from.** Each agent response carries `source` (`computed`,
  `fallback` or `demo_profile`) and names the tools that fell back; the report's audit trace
  collects them with the data backend, counts only knowledge-base searches that answered, and
  `explanation_source` says whether a model or the fixed template wrote the explanation.
  Checked: a provenance test per agent; the web UI's end-to-end tests check each agent's source.
- **One setting chooses the language model:** `ARGUS_MODEL_PROVIDER` is `none` (the default),
  `azure-openai` (through Azure OpenAI's v1 endpoint), `openai` or `github-models`, in
  `src/argus/models.py`. Checked: `tests/test_models.py`.
- **The six demo scenarios are a regression test.** `tests/test_demo_scenarios.py` checks that
  tier, score, dimension scores, findings and recommended actions match what was recorded before
  this refactor. All six matched.
- **The hosting decision (D1) is written down** in `docs/ARCHITECTURE.md`: Container Apps scaling
  to zero, GitHub's container registry, Vercel, and the free tiers of AI Search, Cosmos DB and
  Document Intelligence in Sweden Central, about $0 a month when idle. Estimated from list prices;
  the exit gate observes a real idle day.
- **Release automation validates the tagged commit before publication.** The workflow reuses
  the full CI gate and requires a matching package version and changelog section. Local
  regression tests cover missing, duplicate and mismatched release metadata and prereleases.
  The rerun of CI receives only the Codecov token, the release is published with the runner's
  own `gh` CLI (no third-party action holds write access), and no CI checkout keeps git
  credentials on disk. Checked with actionlint and zizmor.
- **Post-release dependency reviews record failures as well as upgrades.** The refresh prepares
  a PR with the version inventory and gate results, and keeps interpreter upgrades separate.
  Offline fixture tests check version drift, wheel compatibility, action resolution and failed
  refresh reporting. GitHub publication and automatic PR creation await the first approved tag.
- **The standard GitHub community files:** `CONTRIBUTING.md`, `SECURITY.md` (private
  vulnerability reporting, which is enabled on the repository), `CODE_OF_CONDUCT.md`
  (Contributor Covenant 2.1), issue forms, a pull request template with the CI checklist,
  `CODEOWNERS` and `.editorconfig`.
- **One set of instructions for every coding agent.** `AGENTS.md` holds the rules, the commands,
  the definition of done, the post-release dependency refresh and a repository map; `CLAUDE.md`
  imports it and `.github/copilot-instructions.md` points to it, so Claude Code, Codex and
  GitHub Copilot follow the same file. `scripts/ci/check_docs.py` now fails if the repository map
  and the tracked top-level directories disagree (checked by renaming one row).
- **The Copilot coding agent starts with a working environment**
  (`.github/workflows/copilot-setup-steps.yml` installs the locked dependencies). Shared editor
  and agent settings: `.vscode/extensions.json` recommends Ruff, Python and markdownlint;
  `.claude/settings.json` pre-approves the read-only checks.
- **A brand built around the ARGUS eye**, in light and dark themes: README banner, 16:9 title
  card, GitHub social preview, stacked logo and the mark on its own (`assets/brand/`). The mark
  is an open eye in a diamond; five orbiting nodes stand for the five agents.
- **Three architecture diagrams that match the code** (`assets/architecture/`): the current
  runtime with each Azure service marked "live or mock" or "mock today"; one request end to
  end with the scoring weights and thresholds as coded, showing which steps are deterministic
  and which use a language model; and the planned v2 runtime, labelled as not built. They
  replace the Mermaid chart and the ASCII flow in the README.
- **`scripts/ci/render_assets.py`** writes each master's light and dark variants and its PNG/GIF
  exports. `--check` runs in CI: it fails if a variant is out of date or if any declared
  text/background pair is below WCAG AA in either theme. Checked: it caught a 4.49:1 gold on
  the review band before merge, which was darkened to 5.25:1.
- **An architecture page that matches the running code** (`docs/ARCHITECTURE.md`): processes,
  request flow, the demo-profile shortcut and every service fallback, checked against the code.
- **The v2 plan is public** (`docs/ARGUS-V2-PLAN.md`), with its starting evidence taken from the
  code review rather than from the old README.
- **A CI quality gate** (`.github/workflows/ci.yml`) that fails a pull request on: ruff lint or
  format drift, mypy errors, a failing test or line/branch coverage below 100%, a known
  vulnerability in the locked dependency graph (pip-audit), a committed secret (gitleaks), or
  documentation drift (markdownlint plus `scripts/ci/check_docs.py`: broken links, unfinished
  markers, Python version disagreement, unlisted docs, tracked local files).
- **100% line and branch coverage**, enforced (`fail_under = 100`) and mirrored by Codecov
  (`codecov.yml`: project and patch targets 100%). 75 new tests cover every agent's decision
  branches, the API gateway, the client factories, the UI's submit/poll/fetch paths and the
  Community Edition presets. The only exclusion is the UI's `__main__` launch guard. Tests run
  hermetically: `tests/conftest.py` ignores `.env` and removes Azure credentials from the
  environment, so local and CI runs take the same code paths.
- **Reproducible environments:** `pyproject.toml` with dependency groups, `uv.lock` and
  `.python-version` (3.14). CI, local runs and the Windows demo script use the same lock.

### Changed

- **No demo case names a real company, and the data rule says so.** The three recorded profiles
  that gave real companies (a payments firm and two banks) generated registry fields, scores and
  transactions are replaced by invented companies: Synthetic Payments AG (HIGH, 56.5: a PEP on
  the supervisory board, adverse media, two offshore owners, structuring and layering), Synthetic
  Nordic Bank A/S (MEDIUM, 36.0: a PEP chair and adverse media) and Synthetic Pacific Banking
  Corporation (LOW, 18.2: adverse media and a structuring flag). Their facts are new, not a
  retelling, and each profile score is what the live agent computes from those facts, so the
  tiers come from the rules. No GLEIF record matches the three names. All six demo cases are now
  invented, so a demo-only deployment (`ARGUS_DEMO_ONLY`) accepts all six and the site lists them
  without a "public record" label. `AGENTS.md` states the accepted rule (every case is
  synthetic; official reference data only unmodified, attributed and recorded first in the new,
  empty `docs/DATA-SOURCES.md`), and `CONTRIBUTING.md`, the README and the site's footer follow
  it. Checked: a test recomputes each stand-in's identity, screening, corporate and transaction
  score from its facts with the live agents' formulas; the demo-scenario fixture was re-recorded
  for the three stand-ins only, and the other three scenarios' outcomes did not move; a search of
  the repository finds the old names only in the dated research notes that record the decision.

- **The target-runtime diagram matches the revised plan.** Its planned explanation box now
  shows the study (raw and minimised input, preservation measured) instead of a plain-language
  explanation, and Fabric IQ and Work IQ are marked as coming after the study. Labels only;
  the layout is unchanged. Checked: `render_assets.py --check` passes and the regenerated
  images were inspected in both themes.
- **The v2 plan leads with a matched explanation study.** `docs/ARGUS-V2-PLAN.md` now asks
  whether a model's explanation of a rule-determined outcome keeps the findings, evidence,
  uncertainty and review status, whether that changes when the model receives minimised typed
  findings instead of the raw case, and what happens under an injected instruction or a missing
  workflow step. Simplifying the wording becomes the follow-up question; the customer-facing
  letter, event replay, durable execution and the Fabric IQ and Work IQ integrations are
  deferred. Two changes are listed before the first week: synthetic stand-ins with the data
  rule, and typed findings as the only inputs to scoring. Planning only: no application code
  changed. Checked: the plan's "Starting evidence" section was reread against
  `explain_decision.py`, the Compliance agent and `risk_scorer.py` at `b75d14c`.
- **SonarQube Cloud's security findings on `main` are fixed or scoped.** CI and release
  workflows run `uv run --no-build`, so no dependency's build script runs (every locked package
  installs from wheels); `pip-audit` comes from a new locked `audit` dependency group instead of an
  unpinned `uvx`; `check_versions.py` and `release_notes.py` write to fixed files in `.tmp/` and
  take no output path (`--report before|after`, `--write-candidate`; the release notes always go
  to `.tmp/release-notes.md`); `populate.py` and `teardown.py` pass `az` the resource group's name as Azure lists
  it. In `infra/main.bicep`, Cosmos DB moves from 8-hour periodic backups to continuous backup
  with 7 days of point-in-time restore (a tier whose backups cost nothing), and Cosmos DB, the
  Foundry account and Document Intelligence get a system-assigned identity. `.sonarcloud.properties`
  leaves out `archive/` (frozen) and the seeded synthetic data generators. Checked: every locked
  package installs with `--no-build`; tests for the output paths and the resource group lookup;
  Bicep lint and a read-only what-if (16 resources, nothing created).
- **The web UI's `npm audit` in CI blocks on the packages the site ships** (`npm audit
  --omit=dev`) and only reports advisories in the build tools. A `braces` advisory
  (GHSA-vfj7-8cjw-p6xm) with no fixed version reaches only the shadcn CLI and the Next.js ESLint
  config, and blocked every pull request. Checked: `npm audit --omit=dev` finds nothing.
- **The README badges say what the code does today, in six labelled rows:** repository state
  (CI, the SonarQube Cloud quality gate, Codecov, the latest release, licence, demo video); the
  Microsoft framework and every Azure service ARGUS uses, each with its job (Agent Framework,
  Azure OpenAI for the explanation only, Foundry IQ, AI Search, Cosmos DB, Document Intelligence,
  Container Apps for the API, Azure Monitor for its logs); the web UI (Next.js, React,
  TypeScript, Node.js, Tailwind CSS, shadcn/ui, Playwright, axe, Vercel Hobby); the backend
  (Python, FastAPI, Pydantic, uv, Ruff, Mypy, pytest, Docker, Tesseract); the tier decision D1
  chose for each Azure service (Azure OpenAI Data Zone Standard, the free agentic retrieval
  allowance, AI Search Free, the Cosmos DB free tier, Document Intelligence F0, the Container Apps
  consumption plan, Log Analytics with a daily cap), each opening its pricing page; and live
  hosting, marked not deployed yet, with the web UI's planned address `argus.arjunganesh.dev`
  (also recorded in the hosting decision). Gone: the Gradio badge, "Azure OpenAI GPT-4o" (no model is the
  default, and GPT-4o was the hackathon's), "Azure AI Search Vector" (retrieval goes through
  Foundry IQ knowledge bases), and two logos shields.io no longer draws. Each badge opens the
  component's own page: an Azure product page, a project site or repository (only the licence
  badge opens `LICENSE`). `check_docs.py` fails on a badge that links to a file here or to a
  documentation article, and `check_versions.py --check` on a version badge that disagrees with
  its pin (Agent Framework exactly; Next.js, React, TypeScript, Tailwind CSS, Playwright, axe,
  FastAPI, Pydantic and pytest at major.minor, so a patch or security update never has to touch
  the README; Node.js at `web/.nvmrc`); the post-release refresh moves version badges with the
  pins. Checked: tests for a wrong, a missing
  and a rewritten badge; every badge renders and every badge link answers.

- **Runtime dependencies are only what the API imports:** `faker` moved to the `data` group and
  `httpx` to the `ui` and `dev` groups. `uv sync` still installs every group.

- **One process runs the whole assessment, as a Microsoft Agent Framework workflow.** The
  orchestrator builds a fixed graph with `WorkflowBuilder` (`agent-framework-core` pinned to
  1.19.0): the Identity, Screening, Corporate and Transaction agents run concurrently, then fan in
  to Compliance. The agents are plain functions called in-process; no model routes the workflow.
  A local run is now the API and the web UI (ports 8000 and 3000) instead of seven processes. An agent
  that raises is reported as `unavailable` and the others continue, as before. Checked: the six
  demo scenarios give the same tiers, scores, findings and actions (unchanged fixture), and
  orchestrator tests cover fan-in, failure, demo profiles and event order.
- **The Azure retriever uses Foundry IQ knowledge bases** instead of querying the search indexes
  directly: the retrieve action of the stable 2026-04-01 API, with a semantic intent (minimal,
  extractive retrieval, no model), ranked by the semantic reranker.
  `infra/foundry_iq/create_knowledge_bases.py` now also creates the knowledge sources and the
  knowledge bases. Checked against a stand-in client with the SDK's request models; not yet
  against a live search service.

- **A potential sanctions match holds the case at CRITICAL, whatever the weighted score.**
  Sanctions are not a weighted risk: FATF Recommendation 6 requires funds of listed persons to be
  frozen without delay, and the Wolfsberg Group's sanctions-screening guidance has a person confirm
  or clear each match. The report says what set the tier (`risk_summary.tier_basis`: `score` or
  `sanctions_match`), recommends a hold until a compliance officer confirms or clears the match,
  and says to freeze and report if it is confirmed. The weights and score bands are unchanged.
  Checked: a sanctions-only case (weighted score 21) now reports CRITICAL; the six demo scenarios
  keep every score, and only Cayman Synth Capital changes tier (HIGH to CRITICAL).
- **A PEP match requires enhanced due diligence, whatever the tier** (`risk_summary.edd_required`).
  A PEP-only case could score LOW and be recommended for standard onboarding. PEP status calls for
  measures, not a higher tier (EU AMLR Article 42 and UK MLR regulation 35 for every PEP, FATF
  Recommendation 12 for foreign PEPs; FCA FG25/3: no single factor makes a customer higher risk
  automatically), so the tier stays as scored and the recommendation and actions name senior
  management approval, source of wealth and funds, and enhanced ongoing monitoring. Checked: a
  PEP-only case stays LOW with the EDD recommendation; in the demo scenarios no tier or score
  moved, Synthetic Holdings B.V. gets the EDD recommendation and both PEP scenarios gain the
  monitoring action.
- **The report says whether sanctions screening ran** (`risk_summary.sanctions_screening`:
  `potential_match`, `no_match` or `not_run`). A case whose screening agent failed or whose
  sanctions search fell back is reported as incomplete instead of being recommended for standard
  onboarding. Checked: a test for each way screening can fail to run.
- **Risk scoring is written down** in `docs/ARCHITECTURE.md`, including two rules that were in the
  code but in no document: the Regulatory dimension is estimated from PEP, adverse-media and
  ownership flags, not from retrieved regulations, and adverse media alone adds 12 points when the
  screening score is at least 70 (reached today only by recorded demo profiles).
- **Reports are stored through the report store:** in memory with the local backend, in Cosmos
  DB (`kyc_reports`) with the Azure one, replacing the gateway's module-level dicts.
- **Browser origins allowed to call the API come from `ARGUS_CORS_ORIGINS`** (none by default)
  instead of `*`, and only `GET` and `POST` are allowed. Checked: a request from another origin
  gets no CORS header.
- **A screening hit needs the entity's full name, or one alias, in the retrieved passage.**
  Sanctions queries no longer include the nationality, and adverse-media queries no longer add
  generic words such as "fraud". Checked on the generated data: an unlisted person no longer
  matched a sanctions entry through a shared country code, or adverse media through shared words.
- **Diagrams and docs describe the data plane**, and the retired "mock" wording can't return:
  `scripts/ci/check_docs.py` fails if it appears in the README, `AGENTS.md`, `CONTRIBUTING.md`,
  `docs/` or the image sources (checked with a probe line).
- **Citations are `citation`** (was `foundry_iq_citation`), with the knowledge base named
  `regulations`, `sanctions` or `adverse_media`.
- **Local working files have a durable home, separate from scratch.** The cross-tool handoff and
  the working plans live in the ignored `.local/`, which must never be cleared; `.tmp/` is
  disposable scratch. `AGENTS.md` and the Copilot instructions point to `.local/HANDOFF.md`.
  Checked: `check_docs.py` fails when a file under `.local/` is tracked (tested with a probe file).
- **ARGUS is an installable package in the standard src layout.** The application
  (`agents/`, `api/`, `utils/`, `accessibility/`, `community/`, `config.py`) moved to
  `src/argus/` and installs in editable mode with `uv sync`; imports are `argus.*`. The API
  starts as `uv run uvicorn argus.api.main:app`.
  Checked: `uv build` produces a wheel, all 50 moves are recorded as git renames, and the suite
  passes unchanged at 100% coverage.
- **The repository root went from 16 directories to 8.** Scripts are sorted by role
  (`scripts/dev/`, `scripts/ci/`), the Foundry IQ setup moved to `infra/foundry_iq/`, and the
  roadmap to `docs/roadmap/`.
- **Tests are organised by subject.** The catch-all `test_coverage_boost.py`, `test_tools.py`
  and `test_agents.py` were split into the per-area files; three tests that mixed several
  modules became eight single-subject tests.
- **Python 3.14 and the latest dependency releases.** This crosses majors (openai 3.x,
  azure-search-documents 12.x, azure-ai-projects 2.x). Checked: the suite passes unchanged on
  the new lock.
- **Line endings are normalised to LF** by `.gitattributes`; PowerShell scripts keep CRLF.
- **Hackathon material is archived, not deleted.** Submission runbooks, narration, slides, the
  original architecture spec and the v1 changelog moved to `archive/hackathon-2026/` with
  `git mv`, so their history is preserved.
- **Versioning restarted.** Tags `v1.2.0` to `v1.6.0` were deleted locally and on GitHub; each
  tag's commit is recorded in the archive README. The orphaned `v1.6.0` commit (`9aee081`) was
  checked to have a tree identical to `d2c9380` on `main` before deletion, so no content was lost.
- **The README describes the code as it is.** It adds a status table of what works live, what
  falls back to mock data, and what doesn't work, and removes claims the code didn't support
  (Semantic Kernel, the A2A protocol, Azure AI Foundry Agent Service, a runnable community
  edition, a passing WCAG example).

### Fixed

- **The documents no longer contradict the code or each other.** The roadmap page for the
  plain-language explanation withdrew a design that promised contact "within 5 business days"
  and reassured the reader whatever was found; the community-edition page describes the data
  plane that exists instead of components ARGUS does not use; the accessibility page no longer
  lists finished work as a target; the open-knowledge-graph page no longer calls copyrighted or
  non-commercial sources public domain; the multimodal and witness pages say that they need a
  data-rule decision first. `ARCHITECTURE.md` no longer states that explanations keep their
  findings, which has not been measured. The README states that its two opening stories are
  illustrations and that ARGUS makes no claim to improve real screening outcomes. Stale dates
  and "being cleaned up" wording were corrected. Checked: each statement was compared with the
  code at `b75d14c`; `check_docs.py` and markdownlint pass.
- **A cited regulation states its whole rule.** Each regulatory trigger was the retrieved
  passage cut at 120 characters, often mid-word ("…whose s"). It is now the passage's first
  sentence, where each passage states its rule, cut at a word and marked with "…" only past 300
  characters; the citation still names the document and article. Checked: tests for the
  sentence split and the cut, every passage in the regulations corpus gives a whole rule, and
  the end-to-end tests check each rule the web UI shows.
- **The v2 diagram says what is built.** It was labelled "planned, not built" although the Agent
  Framework workflow, the container, the data plane, the model setting and the web UI exist.
  Built parts are now drawn solid and planned ones dashed, under "partly built, not deployed".

- **Explanations work with GPT-5 and o-series models.** They reject `max_tokens` and
  `temperature`, so every explanation from the planned `gpt-5.4-mini` deployment would have
  fallen back to the template. Reasoning models now get `max_completion_tokens` only;
  `ARGUS_MODEL_REASONING` (`auto`, `true`, `false`) says which kind the model is. The prompts are
  unchanged. Checked by tests on the arguments sent; not yet against a live model.
- **`scripts/dev/start_demo.ps1` parses again**: a corrupted line had broken it.

- **The Cosmos transactions query passes its row limit as a query parameter** instead of
  formatting it into the SQL text. The value was already an integer, so this was not exploitable.
  Not yet run against a live Cosmos account.
- **The dependency inventory can only fetch from PyPI and the GitHub API,** and percent-encodes
  every path segment it reads from repository files (package names, action repositories, tags),
  so none can change the request path. Found by SonarQube Cloud (path traversal in
  `check_versions.fetch`). Checked: a test for the host allow-list and the encoding; the live
  inventory report is unchanged.
- **The WCAG contrast check raises instead of using `assert`,** so it still runs under
  `python -O`.
- **The report no longer shows a confidence it never computed.** Every report said 83%
  (`risk_summary.confidence`), and every PEP finding said 0.92; both were fixed numbers. The
  report shows what set the tier and the sanctions screening status instead.
- **The regulations knowledge base says what its sources say.** Checked against the published
  texts: FATF Recommendation 20 no longer carries two sentences that are not in it; the 6th AML
  Directive's predicate offences are cited to Article 2, not Article 3; the enhanced due diligence
  entry names 4AMLD Article 18a; the DORA entry separates Article 5 from Article 6; the Wolfsberg
  entry is the AML Principles for Private Banking, which it quotes; and FATF Recommendation 12
  now includes family members and close associates. FATF Recommendation 6 (targeted financial
  sanctions) was missing and is added, so a sanctions case can cite it.
- **Unknown entities no longer get invented evidence.** When a data service was unavailable,
  tools returned fabricated positives: a registry match (`MOCK-001`), a 51% beneficial owner, a
  transaction history with a structuring pattern for any name, OCR fields that then failed the
  name check, and typology citations to report chapters that weren't retrieved. They now return
  results that assert nothing, labelled `fallback`. Checked: a fallback test per tool.
- **An outage is no longer presented as regulatory evidence.** When the regulations search was
  unavailable, or found nothing relevant, the report cited a fixed FATF Recommendation 10 text as
  if it had been retrieved. It now lists no regulatory triggers, and the fallback is named in the
  audit trace. Checked: a test for each path.
- **A typology search that falls back is reported.** The transaction agent said `computed` even
  when `typology_matcher`'s search was unavailable; it now says `fallback` and names the tool.
- **Settings in `.env` take effect in every service.** The gateway (CORS origins), the data plane
  (backend) and the model factory now load the repository's `.env` themselves; before, a service
  that didn't happen to import another loader ignored them. Checked: a test that each module
  loads it on import.
- **The Azure Cosmos containers are partitioned on fields the uploaded records have:**
  `corporate_graph` on `/parent_entity` and `transactions` on `/entity_name` (was `/entity_id`,
  which neither record type carries). Checked: a test against the synthetic record shapes.
- **The audit trace no longer reports fixed counts.** `tool_calls` was always 15 and the
  knowledge-base query count always 3; the count is now of searches that answered.
- **OCR can reach Document Intelligence.** It uses `azure-ai-documentintelligence` and the
  prebuilt ID model; before, it imported a package that wasn't installed. Not yet run live.
- **Risk and status badges now meet the normal-text AA contrast threshold.** Darker green,
  amber and red tokens replace the failing palette; the UI uses the shared audited pairs
  with explicit white text on colored backgrounds. The formerly expected failure now passes,
  and rendered-HTML checks cover each risk tier and status, including unknown values. This
  verifies badge contrast, not full UI accessibility.
- **Structured logs now include their context fields.** `JsonFormatter` looked for a single
  `record.extra` attribute that `logging` never sets, so every `extra=` field (task IDs, report
  IDs, entity names) was silently dropped. Checked: `tests/test_structured_logger.py`.
- **The test suite runs from the repository root.** The empty root `__init__.py` made pytest
  treat the parent directory as the import root. Checked: 50 passed, 1 xfailed.

### Removed

- **The public adverse-media file and the adverse-media boost.** `data/public/` (four unsourced
  paraphrases about real companies, one of them about a fourth company, and their generator)
  is gone from local retrieval, the image, the Azure indexing step and `infra/populate.py`. The
  scorer no longer adds 12 points when adverse media is the only screening hit at a screening
  score of 70 or more: only the recorded real-company profiles reached that score, since live
  screening scores adverse media alone at 15. Checked: the tests for the scorer, retrieval and
  indexing were rewritten for synthetic articles only; the suite passes at 100% coverage.

- **The unused Community Edition sketch.** `argus.community` (configuration presets naming
  SQLite, Qdrant and fixed model names), its test and `docs/roadmap/community-edition.compose.yml`
  predated the data plane; no code imported the package and the Compose file could not run. The
  roadmap page now describes what a community edition would add to the local data plane.
  Checked: a search of the repository finds no remaining reference; the suite passes at 100%
  coverage without them.
- **The Gradio UI** (`src/argus/ui/`, the `ui` dependency group and the 29 packages only it
  needed), replaced by the web UI, which shows everything it did plus live progress. Its static
  "OCR visibility" box is gone: it described document uploads the API does not accept. Checked:
  the web UI's end-to-end tests cover the six demo scenarios the Gradio page offered.

- **The five per-agent FastAPI services and their custom `/a2a/invoke` JSON envelope** (never the
  A2A protocol), the `*_AGENT_URL` settings, and the admin endpoints that listed and polled the
  services (`/api/v1/admin/agents`, `/api/v1/admin/health`).

- **`azure-ai-projects`**, which only backed a knowledge-base call that didn't exist, and the old
  model settings `USE_GITHUB_MODELS` and `AZURE_OPENAI_API_VERSION` (replaced by
  `ARGUS_MODEL_PROVIDER`). Also an unused orchestrator system prompt.
- **Every `sys.path` hack** (9 files): scripts now import the installed `argus` package.
- **`observability/`**, which held only a "planned" note (OpenTelemetry is in the v2 plan), and
  **`scripts/create_test_doc.py`**, which nothing used. The Community Edition compose file left
  the Python package and is kept as a labelled sketch in `docs/roadmap/`.
- **Hackathon-era images and the scripts that made them** (the pentagon logo, the Mermaid
  architecture sources, the 1300×500 banner and GIFs, `build_animated_diagram.py`,
  `capture_gif_frames.js`) moved to `archive/hackathon-2026/` with `git mv`.
- **Unreachable code:** a `try/except` around plain dictionary reads in `risk_scorer`, and an
  empty-JSON guard in the UI that `json.dumps` can never trigger.
- **Unused dependencies:** semantic-kernel, pandas, numpy, networkx, tenacity, rich,
  asyncio-throttle, opentelemetry-sdk, azure-monitor-opentelemetry, azure-ai-inference,
  azure-ai-documentintelligence, python-multipart, pytest-httpx, requests. Checked: nothing imports
  them.
- **`infra/setup.ps1` and `infra/create_cosmos_db.py`**, the hackathon setup: the first wrote
  every service's key into `.env`; the template now creates the Cosmos DB containers, and
  `infra/populate.py` does the rest without keys on disk.
- **`requirements.txt`, `.coveragerc` and `python-tests.yml`**, replaced by `pyproject.toml`,
  `uv.lock` and `ci.yml`.
- **Generated files are no longer tracked:** `coverage.xml` and `data/reports_batch.jsonl`.
- **Files nothing used:** `infra/create_typology_index.py` (a fourth search index the Free tier
  does not allow), `scripts/dev/check_cosmos_counts.py` (it signed in with a Cosmos DB key, which
  the deployment turns off), `scripts/dev/batch_run_kyc.py`, the Gradio UI's ARIA label strings
  (`src/argus/accessibility/aria.py`; the web UI has its own), and three `.gitkeep` files in
  folders that hold tracked files. Also unused definitions (`KYCResponse`, `KNOWLEDGE_BASES`, a
  structuring "window" the detector never applied) and the `API_HOST`, `API_PORT` and `LOG_LEVEL`
  settings, which no code reads, from `.env.example` and the template. Checked: a search of the
  repository and a dead-code scan (vulture) find no other user; every command in `AGENTS.md`
  passes.

### Security

- **No dependency of the web UI has a known advisory, development tools included.** The site no
  longer installs the `shadcn` command-line package, the only path to deepmerge 4.3.1, whose
  prototype-poisoning advisory has no fixed release. The one file the site took from it, its
  stylesheet, is copied unchanged into `web/src/app/shadcn.css` with its MIT notice; components
  are still added with `npx shadcn@4.23.0 add`. That removes 163 packages and the minimatch
  override for ts-morph; no remaining package changed version. Checked with Node.js 24 after
  `npm ci`: `npm audit` (development dependencies included) finds nothing; the copied rules are
  byte-identical to the package's; lint, format, typecheck, unit tests and the build pass, and
  the 30 Playwright tests (with their axe checks) pass against a local API. The copy is excluded
  from SonarQube Cloud, whose CSS rules read its Tailwind syntax (`@custom-variant`, `@utility`)
  as invalid plain CSS: 71 such findings on the pull request, none in ARGUS's own files.
- **The locked Python packages have no known advisory.** Pillow 12.3.0 → 13.0.0 (the `ocr` and
  `data` groups now require `pillow>=13.0.0`), certifi 2026.7.22 → 2026.10.23, filelock 4.0.10 →
  4.2.10 and opentelemetry-api 1.45.0 → 1.45.2; nothing else in `uv.lock` moved. These were the
  packages behind the open Dependabot alerts for Python, which had made CI's dependency audit
  fail on every pull request since October; this supersedes Dependabot's Pillow pull request
  (#26). Checked: `pip-audit --strict` on the exported lock, run as CI runs it, reports nothing;
  the 381 tests pass with 100% line and branch coverage; ruff, mypy and
  `render_assets.py --check` (which draws the images with Pillow) pass.
- **What the web UI ships has no known advisory, and its build tools are down to one with no
  fix.** Next.js 16.3.8 → 16.4.6 (critical and high advisories, among them remote code execution
  in the image optimizer and in `use cache` functions), `eslint-config-next` aligned at 16.4.6,
  Vitest 5.0.2 → 5.0.5, and shadcn 4.21.0 → 4.23.0, whose command-line tool no longer pulls in
  zod 3 or an MCP server stack (hono, express). `npm audit fix` moved vite, undici, fast-uri and
  systeminformation within their ranges. An `overrides` entry in `web/package.json` gives
  typescript-eslint and ts-morph minimatch 11, because no 10.x release has the fix. The only
  change to shadcn's stylesheet is a reduced-motion rule for its shimmer animation. The README's
  Next.js badge now says 16.4. Supersedes Dependabot's vite pull request (#25). Left open:
  deepmerge 4.3.1, used only by the shadcn command-line tool, which has no fixed release.
  Checked with Node.js 24 after `npm ci`: `npm audit --omit=dev` finds nothing; lint, format,
  typecheck, the 31 unit tests and the build pass; the 30 Playwright tests pass against a local
  API.

### Known issues

- **The API does not accept identity documents yet.** `POST /api/v1/kyc/assess` has no
  documents field, so OCR (local or Document Intelligence) runs only when the Identity agent is
  called directly with `documents`, as the tests do.
- **The Azure data plane has not run against live services.** AI Search, Cosmos DB and Document
  Intelligence are tested against stand-ins for their SDKs; they are verified during deployment.
- **No live model has written an explanation since the rebuild.** The model factory and the
  explanation prompts are tested against stand-in clients, not yet by a call to Azure OpenAI,
  OpenAI or GitHub Models. Without a configured model, the labelled template writes the
  explanation.
- **ARGUS does not tell foreign from domestic PEPs.** It requires enhanced due diligence for
  every PEP (the EU and UK rule), which is stricter than FATF Recommendation 12 for domestic PEPs
  in lower-risk relationships.
