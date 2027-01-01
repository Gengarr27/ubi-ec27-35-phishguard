# PhishGuard — Phishing Report Triage and SOC Response Assistant

UsefulBI Pre-Onboarding Engineering Challenge 2027 · UBI-EC27-35 · Aditya Anand Kavale

## 1. Overview

PhishGuard helps a security operations team triage employee-reported emails. Analysts inspect evidence, find related reports and ask questions about the response playbook. A SOC lead approves or rejects simulated containment proposals, with each decision recorded for review.

## 2. Architecture

![PhishGuard service architecture](docs/architecture.png)

| Tier | Implementation | Location |
|---|---|---|
| Presentation | Angular and Nginx | frontend/ |
| Application | FastAPI, JWT, SQLAlchemy, Alembic | backend/, migrations/ |
| Data | pandas, PostgreSQL 16, pgvector | pipelines/, infra/ |
| AI | Ollama, LangGraph, embedding retrieval | ai/ |
| Delivery | Docker Compose and GitHub Actions | docker-compose.yml, .github/workflows/ |

[Approval sequence, core ER diagram and architecture decisions](docs/design.md)

[Deployment](docs/deployment.png) · [Data flow](docs/flow.png) · [Entity relationships](docs/er.png)

## 3. Features

- [x] **FR-M01** – Generate 3,000 synthetic reports with seed 42
- [x] **FR-M02** – Parse email headers, URLs, domains and attachment hashes
- [x] **FR-M03** – Enrich indicators with synthetic blocklist and domain age data
- [x] **FR-M04** – Score risk, explain verdicts and cluster related reports
- [x] **FR-M05** – Filter the triage queue and inspect emails, campaigns and quality checks
- [x] **FR-M06** – Answer playbook questions with cited excerpts and decline unsupported questions
- [x] **FR-M07** – Propose block, purge and notify actions for SOC lead review

## 4. Datasets

All email and threat data are synthetic. No external email dataset or download is needed. The local knowledge base uses three project documents covering investigation, escalation and communications.

| Dataset | Source URL or origin | Licence | Downloaded on | Volume |
|---|---|---|---|---:|
| Reported emails | Generated locally | Project data | No download | 3,000 |
| Phishing / spam / benign | Generated locally | Project data | No download | 850 / 900 / 1,250 |
| Enriched indicators | Generated locally | Project data | No download | 14,641 |
| Blocklist entries / domain age records | Generated locally | Project data | No download | 216 / 55 |
| Campaigns / grouped reports | Generated locally | Project data | No download | 24 / 1,200 |
| Quality checks | Generated locally | Project data | No download | 8 |
| Knowledge chunks | Project playbooks | Project data | No download | 24 |

Regenerate the synthetic data with `python -m pipelines.run_pipeline --seed 42 --through gold`.

Bronze stores generated reports. Silver extracts and enriches indicators. Gold produces verdict features and clusters. The runner loads these outputs when the database is empty. Existing records are preserved on restart.

## 5. Prerequisites

Use Git, Docker Desktop with Linux containers, Docker Compose v2, and a running host installation of Ollama. The commands below use Windows PowerShell. Python 3.11 is needed for local verification scripts. Docker builds the frontend and backend.

```powershell
git clone https://github.com/Gengarr27/ubi-ec27-35-phishguard.git
Set-Location ubi-ec27-35-phishguard
ollama pull qwen2.5:1.5b
ollama pull all-minilm:22m
ollama list
```

## 6. Configuration

Create a local configuration once. The following block generates distinct random values for new installations. Keep the file private and out of Git. Existing databases retain their original passwords.

```powershell
if (Test-Path .env) { throw "Existing .env found. Keep the current configuration." }
$settings = Get-Content .env.example
$rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
try {
    $settings = foreach ($line in $settings) {
        if ($line -match '^(POSTGRES_PASSWORD|JWT_SECRET|DEMO_ANALYST_PASSWORD|DEMO_SOCLEAD_PASSWORD)=') {
            $key = $Matches[1]
            $bytes = New-Object byte[] 32
            $rng.GetBytes($bytes)
            $key + '=' + [BitConverter]::ToString($bytes).Replace('-', '')
        } else {
            $line
        }
    }
    $settings | Set-Content -Encoding ASCII .env
} finally {
    $rng.Dispose()
}
git check-ignore .env
```

| Variable | Purpose |
|---|---|
| POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_DB | Database credentials and name |
| POSTGRES_HOST, POSTGRES_PORT | Host development connection, default 127.0.0.1 and 5434. Compose uses db and 5432 internally |
| JWT_SECRET | Local signing secret of at least 32 bytes |
| DEMO_ANALYST_PASSWORD, DEMO_SOCLEAD_PASSWORD | Initial passwords for analyst and soclead |
| FRONTEND_PORT, BACKEND_PORT | Default ports 4200 and 8000 |
| DOCKER_OLLAMA_URL | Host Ollama address inside Docker Desktop |
| LLM_MODEL, EMBEDDING_MODEL | Local chat and embedding models |

## 7. Run locally

```powershell
docker compose up -d --build
docker compose ps -a
docker compose logs --tail=60 pipeline
Invoke-RestMethod http://localhost:4200/api/health
```

Wait for initialization to complete. The pipeline is a one-time job and should exit with code 0. Open [PhishGuard](http://localhost:4200) or [Swagger](http://localhost:8000/docs). Sign in as **analyst** using the corresponding value from your local .env. Inspect report 2 from Triage Queue and run the Response Agent. Sign out, then sign in as **soclead** to review pending proposals under Action Approvals. Decisions are simulated.

Stop with `docker compose stop` and resume with `docker compose up -d`. Keep the database volume to retain decisions. If indexing fails, check the model names and host connectivity, then inspect the pipeline logs.

## 8. Tests and CI

From the repository root, use a separate Python environment. Generating the datasets below refreshes local data files. It does not run the database loader.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pipelines.run_pipeline --seed 42 --through gold
python -m ruff check backend pipelines ai tests scripts infra/docker
python -m pytest tests -q --cov=backend --cov=pipelines --cov=ai --cov-fail-under=60
python -m coverage report --include="backend/*" --fail-under=60
python -m scripts.verify_domains
python -m scripts.verify_acceptance
```

The acceptance script needs the running stack and prompts for both local account passwords. Database-enabled integration tests use a separate CI database. The local run recorded 262 passes and 58 skips, 81% backend coverage and 64.36% combined coverage. All 30 extraction fixtures passed.

The backend workflow checks formatting, pipeline reproducibility, migrations, database loads and coverage. The frontend workflow builds Angular and runs browser tests. Docker CI builds the three application images. Check the Actions tab for the final commit.

## 9. Deployment

The supported deployment is local Docker Compose. On 1 January 2027 a fresh GitHub clone of commit 516f158b4d2d33ff8bb580d7b92709d424d5d2a0 reached application health in 95.84 seconds using a separate database, preinstalled models and available Docker cache. The test used ports 4211 and 8011 for isolation. It verified seeded counts, both logins, role restrictions, dashboard totals and Ollama availability. This timing excludes model downloads. The log did not record a memory limit.

## 10. RAG evaluation results

With Qwen 2.5 1.5B, all-minilm 22M embeddings and top-k 3, the evaluation recorded the following results.

| Metric | Result |
|---|---:|
| Questions / unsupported | 20 / 5 |
| Retrieval hits | 15/15 |
| Answer correctness proxy | 14/15 (93.33%) |
| Citation coverage | 100% |
| Unsupported questions declined | 5/5 |
| Mean response time | 1.46 s |

The response agent produced 20 proposals in 10 sampled runs. All passed the citation checks. The deployed queue averaged 29.8 ms over ten API requests with a maximum of 157.4 ms. All 15 recorded investigations had a nonempty trace. The observed approval had a matching audit record.

## 11. Screenshots

### Dashboard

The dashboard separates 3,000 reports into 850 phishing, 900 spam and 1,250 benign emails.

![Dashboard](docs/screenshots/dashboard.png)

### Triage Queue

Filter reports by risk, verdict or campaign before choosing an email to investigate.

![Triage Queue](docs/screenshots/queue.png)

### Campaign Explorer

Compare sender domains, subject patterns and report counts across 24 campaigns.

![Campaign Explorer](docs/screenshots/campaigns.png)

### Data Quality

All eight validation rules passed for the seeded dataset.

![Data Quality](docs/screenshots/quality.png)

### AI Assistant

Ask a playbook question and check the supporting sections in the answer.

![AI Assistant](docs/screenshots/assistant.png)

### Response Agent

The agent displays four successful tool calls and two proposed actions.

![Response Agent](docs/screenshots/agent.png)

### Cited answer

The assistant cites the analyst policy and human approval rule in its answer.

![Cited answer](docs/screenshots/answer.png)

### Action Approvals

A SOC lead can approve or reject a simulated purge after reading the evidence.

![Action Approvals](docs/screenshots/approvals.png)

## 12. Acknowledgements and AI assistance

ChatGPT assisted with implementation, debugging, test design, Docker configuration and documentation. Local Ollama models provide application inference and embeddings. The project uses Angular, FastAPI, SQLAlchemy, Alembic, PostgreSQL, pgvector, pandas, Faker, LangGraph, Playwright, Docker, Nginx and Gitleaks. The assignment supplied the project brief and documentation templates.

## 13. Known limitations

- Synthetic indicators and simulated decisions cannot establish real-world detection accuracy. No mailbox or network operations are performed.
- Playbook coverage is limited to the indexed documents. The correctness proxy missed one answerable question. Analysts should check citations.
- Host Ollama must be reachable from Docker Desktop. Cold builds and model downloads can take longer than the recorded run.
- The domain check validates generated hosts and lists literal external URL hosts for review. Git history scanning includes one documented exception for an exact historical dummy placeholder.
