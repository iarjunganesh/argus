# Deploying ARGUS

How to put the API on Azure and the web UI on Vercel the way decision D1 describes it ("Hosting"
in [ARCHITECTURE.md](ARCHITECTURE.md)), fill the data plane, check it, and remove it again. Nothing here is needed to run ARGUS locally:
the local data plane, the default, uses no cloud service at all.

Every command runs the same in PowerShell and bash. None of them prints a key.

## What gets created

[`infra/main.bicep`](../infra/main.bicep) creates everything in one resource group:

| Resource | Tier | Cost when idle |
| --- | --- | --- |
| Container Apps environment and the API app | Consumption profile, 0 to 1 replicas, 0.5 vCPU and 1 GiB | $0 (within the monthly free grant) |
| Log Analytics workspace | Pay as you go, 30-day retention, 0.1 GB daily ingestion cap | About $0 |
| Azure AI Search | Free: 50 MB, 3 indexes, one per subscription | $0 |
| Cosmos DB | Free tier: one database of 1000 RU/s shared by four containers, one per subscription; continuous backup with 7 days of point-in-time restore | $0 (a restore is billed) |
| Foundry (AI Services) account with a `gpt-5.4-mini` deployment | S0, Data Zone Standard (EU), 10k tokens a minute | $0; pay per token |
| Document Intelligence | F0: 500 pages a month, one per subscription | $0 |

No keys are stored. The API's managed identity signs in to Cosmos DB, the model and Document
Intelligence, and their local (key) authentication is turned off. The one key is AI Search's
query key (read only), because the Free tier has no keyless access: the template reads it from
the service and hands it to the API as a Container Apps secret. The image comes from GitHub
Container Registry, so there is no container registry to pay for, and there is no virtual network.

The API does not accept identity documents yet, so Document Intelligence is deployed but not
called, and its public network access is off until it is (see "Known issues" in
[`CHANGELOG.md`](../CHANGELOG.md)). The Foundry account stays reachable over the internet, as
there is no virtual network; only Entra ID sign-in, with the API's role, is accepted there.

## Before the first deployment

1. **Approval.** Each deployment creates resources in an Azure subscription; get the
   maintainer's approval first ([`AGENTS.md`](../AGENTS.md)). Keep a budget alert on the
   subscription.
2. **Free-tier slots.** AI Search Free, the Cosmos DB free tier and Document Intelligence F0 each
   allow one per subscription. If one is already taken, the deployment fails; for Cosmos DB,
   `cosmosFreeTier=false` deploys a billed account instead.
3. **A region that takes new search services.** AI Search goes to the resource group's region
   unless `searchLocation` names another. Microsoft's
   [region list](https://learn.microsoft.com/azure/search/search-region-support) marks some
   regions as too much in demand for new search services. Sweden Central is not among them
   (checked 2026-12-10), and it runs agentic retrieval and the semantic ranker on the Free tier.
   From October to 10 December 2026 it was, so AI Search ran in France Central until then.
4. **Model quota.** `gpt-5.4-mini` Data Zone Standard needs 10k tokens a minute of quota in the
   region (`chatCapacity` sets it). The API is public, so this rate is also the most that a flood
   of requests can spend on the model.
5. **Tools.** The Azure CLI, signed in (`az login`), with Owner (or Contributor and Role Based
   Access Control Administrator) on the resource group. `uv` for the data scripts.
6. **The image.** A public image of the API on GitHub Container Registry, built from the root
   `Dockerfile`. Container Apps pulls it anonymously, so the package must be public (package
   settings on GitHub, once).

## Deploy

Create the resource group once, then deploy the template. The deployment must be named `argus`:
the scripts below read its outputs by that name.

```sh
az group create --name rg-argus --location swedencentral
az deployment group create --resource-group rg-argus --name argus \
  --template-file infra/main.bicep \
  --parameters image=ghcr.io/iarjunganesh/argus@sha256:<digest> \
  --query properties.outputs.apiUrl.value --output tsv
```

In PowerShell, continue the lines with a backtick instead of a backslash. The command prints the
API's address. Other parameters
(region, model, capacity, the web UI's origin in `corsOrigins`) are described in the template.

Redeploying the same template with a new `image` replaces the API's revision and leaves the data
alone.

## Fill the data plane

Generate the synthetic data, then upload it and build the three knowledge bases:

```sh
uv run python data/synthetic/generate_entities.py
uv run python data/synthetic/generate_corporate_graph.py
uv run python data/synthetic/generate_transactions.py
uv run python data/synthetic/generate_sanctions.py
uv run python data/synthetic/generate_adverse_media.py
uv run python infra/populate.py --resource-group rg-argus
```

[`infra/populate.py`](../infra/populate.py) creates the search indexes, knowledge sources and
knowledge bases, indexes the regulation texts, sanctions and adverse media, and uploads the
entities, ownership graph and transactions to Cosmos DB. On its first run it gives you, the
person signed in, the Cosmos DB data role the upload needs (on the database only), whether the API
was deployed by hand or by the workflow; if the upload is then refused, wait a minute for the role
to take effect and run it again. It reads the search admin key with your Azure access and passes
it to those steps only. Each step leaves its index or container holding exactly the current data:
records the service rejects stop the run, and records the regenerated data no longer contains are
deleted, so it can run again after the data is regenerated.

## Check it

```sh
uv run python scripts/ci/smoke_api.py https://<the API's address>
```

This runs the synthetic Cayman Synth Capital demo through the deployed API: the progress stream,
the report, its CRITICAL tier (a potential sanctions match), where each result came from, and
cited regulations (which need the filled knowledge bases).
It prints how long `/health` took to answer, which is the cold start when the API was scaled to
zero.

## Deploy from GitHub

[`deploy.yml`](../.github/workflows/deploy.yml) does the same from GitHub Actions: it builds the
image, pushes it to GitHub Container Registry as `sha-<commit>`, deploys the template with the
image's digest, and runs the smoke test against the result. It runs when started by hand (Actions
→ Deploy → Run workflow) and after `release.yml` publishes a release from a tag push. It signs in to Azure
with OpenID Connect, so no client secret exists anywhere. Setting it up, once:

1. **An identity for the workflow.** A user-assigned managed identity with a federated
   credential for GitHub Actions, trusted only for the `azure` environment. It lives in its own
   resource group, so removing the deployment ("Remove it") leaves it in place. Both are free.

   ```sh
   az group create --name rg-argus-ci --location swedencentral --query name --output tsv
   az identity create --resource-group rg-argus-ci --name id-argus-deploy --query name --output tsv
   az identity federated-credential create --resource-group rg-argus-ci \
     --identity-name id-argus-deploy --name github-argus-environment-azure \
     --issuer https://token.actions.githubusercontent.com \
     --subject repo:iarjunganesh/argus:environment:azure \
     --audiences api://AzureADTokenExchange --query name --output tsv
   ```

   An app registration with the same federated credential also works, where the account may
   create one.
2. **Its access, on `rg-argus` only.** Create the resource group (see "Deploy"), then give the
   identity Contributor, plus Role Based Access Control Administrator constrained to assigning
   the two roles the template grants the API: Cognitive Services OpenAI User (`5e0bd9bd-…`) and
   Cognitive Services User (`a97b65f3-…`). In the portal, the "Allow user to only assign selected
   roles" condition does this; from the command line (bash):

   ```sh
   id=$(az identity show --resource-group rg-argus-ci --name id-argus-deploy --query principalId --output tsv)
   scope=$(az group show --name rg-argus --query id --output tsv)
   roles='5e0bd9bd-7b93-4f28-af87-19fc36ad61bd, a97b65f3-24c7-4388-baec-2e87135dc908'
   az role assignment create --assignee-object-id "$id" --assignee-principal-type ServicePrincipal \
     --role Contributor --scope "$scope" --query id --output none
   az role assignment create --assignee-object-id "$id" --assignee-principal-type ServicePrincipal \
     --role "Role Based Access Control Administrator" --scope "$scope" --condition-version 2.0 \
     --condition "((!(ActionMatches{'Microsoft.Authorization/roleAssignments/write'})) OR (@Request[Microsoft.Authorization/roleAssignments:RoleDefinitionId] ForAnyOfAnyValues:GuidEquals {$roles})) AND ((!(ActionMatches{'Microsoft.Authorization/roleAssignments/delete'})) OR (@Resource[Microsoft.Authorization/roleAssignments:RoleDefinitionId] ForAnyOfAnyValues:GuidEquals {$roles}))" \
     --query id --output none
   ```

   In Git Bash on Windows, set `MSYS_NO_PATHCONV=1` first, or it rewrites the scope path.
3. **The GitHub environment.** Settings → Environments → `azure`: allow deployments from `main`
   and `v*` tags only (optionally require a reviewer), and add the environment secrets
   `AZURE_CLIENT_ID` (the identity's client ID), `AZURE_TENANT_ID` and `AZURE_SUBSCRIPTION_ID`.
   They are identifiers, not credentials; as secrets they are masked in the public logs.
4. **The target.** The repository variable `AZURE_RESOURCE_GROUP` (for example `rg-argus`).
   `release.yml` deploys only when it is set.
5. **Check the sign-in.** Actions → Azure sign-in check → Run workflow, on `main`.
   [`azure-check.yml`](../.github/workflows/azure-check.yml) signs in as Deploy does, reads the
   resource group and asks Azure to validate the template there. It creates nothing, so it can
   run before the deployment is approved. Locally, `az deployment group validate` with the
   same arguments as the deployment ("Deploy") runs the same validation as your own account.
6. **The package.** The first Deploy run creates the `argus` package on GitHub Container
   Registry. Linked to this public repository, it was public from the start on 18 November 2026.
   If yours is private, make it public (Packages → argus → Package settings → Change
   visibility), then run Deploy again. An anonymous pull token from
   `https://ghcr.io/token?scope=repository:iarjunganesh/argus:pull` means anonymous pulls work.

The deployed API runs only the synthetic demo cases (`ARGUS_DEMO_ONLY=true` in the template):
anything else gets a 403, so visitors can't enter a real person's details. Reports and their
progress events expire 24 hours after their last change (the `kyc_reports` container's default
time to live), and the logs, kept 30 days, record report IDs but not entity names.

The workflow deploys with the template's defaults; filling the data plane stays a step you run
yourself. On a first deployment the workflow's smoke step therefore fails with "no regulatory
triggers": fill the data plane, then run the smoke check again (or rerun the workflow).

## The web UI

The web UI runs on Vercel (Hobby plan) at `https://argus.arjunganesh.dev`, from the Vercel
project `argus`, which is connected to this repository:

- **What it builds.** Root Directory `web`, framework Next.js, and the Node.js major version in
  `web/.nvmrc`.
- **When it deploys.** Vercel evaluates pushes to `main` for production and pushes to other
  branches for previews. The pull request shows the preview status and link. The Ignored Build
  Step skips a deployment when nothing under `web/` changed since the branch's last successful
  deployment (`VERCEL_GIT_PREVIOUS_SHA`, empty on a branch's first push, which therefore always builds).
  Comparing only the last commit, as Vercel's example does, skipped a whole pull request whose
  last commit changed only documents.
- **Its settings.** `NEXT_PUBLIC_API_URL` (the API's address) and
  `NEXT_PUBLIC_ARGUS_DEMO_ONLY=true`, for Production and Preview. Both are read at build time:
  the site calls that API and offers only the demo cases it accepts. The API accepts calls only
  from the origins in `corsOrigins` (the template's default is this domain), so a preview
  deployment's own address shows the site but cannot run an assessment.
- **What it leaves out.** [`web/.vercelignore`](../web/.vercelignore) keeps local settings,
  build output, test results and the Playwright tests out of the deployment.

To show a branch on the live domain before it is merged, point the domain at its preview
deployment. That serves the exact build that was checked, with the same settings (both are set
for Preview too). `vercel promote` would rebuild it as a production deployment instead, and the
Ignored Build Step skips that rebuild because the branch has not changed since its preview. To
go back, point the domain at the latest production deployment
(`vercel ls argus --environment production`); the next merge to `main` takes the domain back on
its own:

```sh
vercel alias set <the preview deployment's address> argus.arjunganesh.dev
```

Deploy through Git, not with `vercel deploy` from a working copy: with the Root Directory set,
a CLI upload starts from the repository root, where untracked files such as `.env` and `.local/`
live.

Setting it up, once (from `web/`, after `vercel login`; add `--scope <team>` if the account has
several teams; in Git Bash, set `MSYS_NO_PATHCONV=1` for `vercel api`):

```sh
vercel project add argus
vercel link --yes --project argus
vercel api /v9/projects/argus -X PATCH -f rootDirectory=web -f framework=nextjs \
  -f nodeVersion="$(cat .nvmrc).x" \
  -f 'commandForIgnoringBuildStep=[ -n "$VERCEL_GIT_PREVIOUS_SHA" ] && git cat-file -e "$VERCEL_GIT_PREVIOUS_SHA^{commit}" 2>/dev/null && git diff --quiet "$VERCEL_GIT_PREVIOUS_SHA" HEAD -- .'
printf %s "https://<the API's address>" | vercel env add NEXT_PUBLIC_API_URL production
printf %s true | vercel env add NEXT_PUBLIC_ARGUS_DEMO_ONLY production
printf %s "https://<the API's address>" | vercel env add NEXT_PUBLIC_API_URL preview
printf %s true | vercel env add NEXT_PUBLIC_ARGUS_DEMO_ONLY preview
vercel domains add argus.arjunganesh.dev argus
```

Then connect the repository (the project's Settings → Git). `vercel link` writes `web/.vercel/`
(ignored). It may also write `web/.env.local` with a short-lived token and add lines to
`web/.gitignore`: delete the first and revert the second, since `.env*` is already ignored.

## Limits to know

- **Requests end after 240 seconds.** Container Apps' ingress closes any HTTP request after 240
  seconds. An assessment finishes well within that; a progress stream that is cut reconnects and
  resumes from its last event.
- **Cold starts.** At zero replicas, the first request waits for the API to start: 14 to 45
  seconds between 18 and 25 November 2026. The smoke test measures it; the web UI's notice and
  the README's live API badge say that waking can take up to a minute.
- **Reports live in Cosmos DB,** so they survive the API scaling to zero.
- **AI Search Free** may be deleted after a long time without use when the region runs short of
  capacity. Moving to Basic means a new service and a rerun of `infra/populate.py`.

## Remove it

```sh
uv run python infra/teardown.py --resource-group rg-argus
uv run python infra/teardown.py --resource-group rg-argus --yes
```

The first command only lists what would be deleted. The second deletes the Log Analytics
workspace for good, then the resource group with everything in it, then purges the two AI
accounts, which Azure otherwise keeps soft-deleted for 48 hours with their names and model quota.
Use a resource group that holds nothing but ARGUS.

The workflow identity in `rg-argus-ci` stays, but its role assignments go with `rg-argus`. Before
deploying from GitHub again, create the resource group and repeat step 2 of "Deploy from GitHub".
