# PhishGuard

> UsefulBI Pre-Onboarding Engineering Challenge 2027
>
> Assignment ID: UBI-EC27-35
>
> Candidate: Aditya Anand Kavale
>
> Domain: Cybersecurity – Security Operations

## 1. Overview

PhishGuard is an AI-powered phishing report triage and Security
Operations Centre (SOC) response assistant.

The application aims to assist security analysts in investigating
suspicious emails, extracting threat indicators, identifying related
phishing campaigns and recommending containment actions through
a human-approved workflow.

### Business objectives

- Reduce manual email investigation effort.
- Automate threat indicator extraction and enrichment.
- Identify related phishing campaigns.
- Generate explainable risk scores and verdicts.
- Provide evidence-based security recommendations.
- Maintain an auditable approval workflow.

### Project status

Under active development.

The FastAPI foundation, synthetic data generation, Bronze, Silver
and Gold processing layers, threat intelligence enrichment,
data quality framework, risk scoring, campaign clustering and
unified pipeline orchestration have been implemented.

## 2. Architecture

The application follows a three-tier architecture supported by
data engineering, AI and DevOps components.

| Component | Technology | Directory | Status |
|---|---|---|---|
| Presentation | Angular, Angular Material, Chart.js | frontend/ | Planned |
| Application | FastAPI, Pydantic | backend/ | In progress |
| Database | PostgreSQL, SQLAlchemy, Alembic | backend/app/database/ | Planned |
| Data Engineering | Python, Pandas | pipelines/ | Implemented |
| Generative AI | Ollama, pgvector, Sentence Transformers | ai/ | Planned |
| Agentic AI | LangGraph | ai/ | Planned |
| CI | GitHub Actions | .github/workflows/ | Implemented |
| Deployment | Docker, Docker Compose | infra/ | Planned |

### Data engineering architecture

The data pipeline follows the Medallion Architecture.

| Layer | Responsibility | Status |
|---|---|---|
| Bronze | Original synthetic email records | Implemented |
| Silver | Email parsing and indicator extraction | Implemented |
| Reference | Synthetic threat intelligence and domain ages | Implemented |
| Enriched Silver | Threat intelligence enrichment | Implemented |
| Gold | Risk scores, verdicts and campaign clusters | Implemented |
| Quality | Data validation and pipeline execution reports | Implemented |
| Evaluation | Ground truth comparison and performance metrics | Implemented |

### Pipeline execution flow

```mermaid
flowchart TD
    A[Synthetic Email Generation] --> B[Bronze Email Records]
    B --> C[Silver Transformation]
    C --> D[Data Quality Validation]
    D --> E[Threat Intelligence Generation]
    E --> F[Indicator Enrichment]
    F --> G[Gold Email Verdicts]
    G --> H[Verdict Evaluation]
    H --> I[Campaign Clustering]
    I --> J[Campaign Evaluation]
    J --> K[Pipeline Execution Report]
```

The diagram represents the execution order of the pipeline stages.
Ground truth labels are reserved for evaluation and are excluded
from verdict generation and campaign clustering.

## 3. Features

### Mandatory functional requirements

- [x] FR-M01 – Generate 3,000 synthetic reported emails.
- [x] FR-M02 – Extract headers, URLs, domains and attachment hashes.
- [x] FR-M03 – Implement synthetic threat intelligence and domain age data.
- [x] FR-M04 – Generate verdict features and campaign clusters.
- [ ] FR-M05 – Implement the SOC triage dashboard.
- [ ] FR-M06 – Implement a RAG assistant with source citations.
- [ ] FR-M07 – Implement the Response Agent with SOC lead approval.

### Completed infrastructure

- [x] Python virtual environment configuration.
- [x] FastAPI application foundation.
- [x] Health check endpoint.
- [x] Swagger API documentation.
- [x] Environment-based configuration.
- [x] GitHub repository configuration.
- [x] GitHub Actions continuous integration.
- [x] Automated testing using Pytest.
- [x] Code quality checks using Ruff.
- [x] Automated test coverage measurement.
- [x] Reproducible synthetic data generation.
- [x] Bronze, Silver and Gold processing layers.
- [x] Eight automated data quality checks.
- [x] Persisted JSON data quality reports.
- [x] Explainable risk scoring.
- [x] Campaign clustering.
- [x] Automated verdict evaluation.
- [x] Automated campaign evaluation.
- [x] Unified pipeline orchestration.
- [x] Gold output reproducibility verification.

### Pending infrastructure

- [ ] PostgreSQL and pgvector integration.
- [ ] SQLAlchemy database models.
- [ ] Alembic database migrations.
- [ ] Database-backed pipeline outputs.
- [ ] JWT authentication and role-based access control.
- [ ] Angular frontend.
- [ ] RAG knowledge base.
- [ ] LangGraph Response Agent.
- [ ] Human approval and audit logging.
- [ ] Docker Compose deployment.
- [ ] Final architecture documentation.
- [ ] Technical runbook and project presentation.

## 4. Datasets

All datasets are synthetic and generated locally.

No real employee emails, confidential organisational data,
live malicious URLs or executable malware are used.

Reserved example domains are used to prevent accidental
interaction with external systems.

### 4.1 Dataset inventory

| Dataset | Source | Licence | Download date | Volume |
|---|---|---|---|---|
| Reported emails | Project-developed synthetic generator | N/A | N/A | 3,000 |
| Ground truth labels | Synthetic generator | N/A | N/A | 3,000 |
| Parsed emails | Silver transformation | N/A | N/A | 3,000 |
| Extracted indicators | Email parser | N/A | N/A | 14,641 |
| Threat intelligence | Synthetic threat feed | N/A | N/A | 216 |
| Domain age records | Synthetic domain registry | N/A | N/A | 55 |
| Enriched indicators | Silver enrichment | N/A | N/A | 14,641 |
| Email verdict features | Gold transformation | N/A | N/A | 3,000 |
| Campaign clusters | Gold transformation | N/A | N/A | 24 |
| Security playbooks | Project-authored documents | N/A | N/A | Planned |

The reported volumes correspond to the reference execution
using random seed 42.

### 4.2 FR-M01 – Synthetic email generation

The synthetic email generator produces reproducible,
EML-like JSON records containing email headers, message
identifiers, subjects, bodies, URLs and attachment metadata.

#### Email category distribution

| Category | Records | Percentage |
|---|---:|---:|
| Phishing | 1,200 | 40% |
| Spam | 900 | 30% |
| Benign | 900 | 30% |
| Total | 3,000 | 100% |

The dataset contains 24 planted phishing campaigns,
each containing 50 related reports.

Ground truth labels are stored separately to prevent
label leakage during processing.

#### Implementation

```text
pipelines/generators/generate_emails.py
```

#### Generated outputs

```text
data/bronze/reported_emails.json
data/evaluation/ground_truth.json
```

### 4.3 FR-M02 – Email parsing and indicator extraction

The Silver pipeline transforms raw email records into
structured email and indicator datasets.

Extracted attributes include:

- Message identifiers.
- Sender addresses and domains.
- Reply-to addresses and domains.
- Email subjects.
- Reporting users.
- Reporting timestamps.
- Received header hosts.
- URLs and URL domains.
- SHA-256 attachment hashes.
- Attachment counts.
- URL counts.
- Sender and reply-to domain mismatches.

#### Silver transformation results

| Metric | Result |
|---|---:|
| Bronze records loaded | 3,000 |
| Parsed emails | 3,000 |
| Duplicate records removed | 0 |
| Domain indicators | 11,371 |
| URL indicators | 2,371 |
| SHA-256 indicators | 899 |
| Total indicator records | 14,641 |
| Emails containing URLs | 2,371 |
| Emails containing attachments | 899 |
| Domain mismatches | 0 |

#### Implementation

```text
pipelines/silver/email_parser.py
pipelines/silver/silver_pipeline.py
```

#### Generated outputs

```text
data/silver/parsed_emails.json
data/silver/indicators.json
```

### 4.4 FR-M03 – Synthetic threat intelligence

The threat intelligence generator creates a synthetic
blocklist and domain registration dataset.

The enrichment pipeline associates extracted indicators
with available threat intelligence.

Enriched attributes include:

- Blocklist status.
- Threat category.
- Severity.
- Reputation score.
- Intelligence source.
- Domain age in days.
- Recently registered domain status.

Domain ages are calculated relative to the report date
during enrichment.

#### Threat intelligence results

| Metric | Result |
|---|---:|
| Unique domains | 55 |
| Domain age records | 55 |
| Recently registered domains in reference data | 17 |
| Blocklisted domains | 16 |
| Blocklisted URLs | 189 |
| Blocklisted SHA-256 hashes | 11 |
| Total blocklist records | 216 |
| Enriched indicator records | 14,641 |
| Matched indicator records | 3,554 |
| Unique blocklist matches | 216 |
| Reports containing blocklisted indicators | 800 |

Unknown indicators retain their original information and
receive an unlisted status.

#### Implementation

```text
pipelines/generators/generate_threat_intel.py
pipelines/silver/enrich_indicators.py
```

#### Generated outputs

```text
data/reference/threat_intel.json
data/reference/domain_age.json
data/silver/enriched_indicators.json
```

### 4.5 Data quality framework

The data quality framework performs automated validation
of email records and extracted indicators.

Eight checks have been implemented.

| Check ID | Validation | Records checked | Failures | Status |
|---|---|---:|---:|---|
| DQ01 | Message ID present | 3,000 | 0 | PASS |
| DQ02 | Unique message ID | 3,000 | 0 | PASS |
| DQ03 | Valid HTTP(S) URLs | 3,000 | 0 | PASS |
| DQ04 | Valid SHA-256 format | 3,000 | 0 | PASS |
| DQ05 | Required fields | 3,000 | 0 | PASS |
| DQ06 | Timezone-aware report timestamps | 3,000 | 0 | PASS |
| DQ07 | Reserved domains | 17,641 | 0 | PASS |
| DQ08 | Indicator has a parent email | 14,641 | 0 | PASS |

#### Data quality summary

| Metric | Result |
|---|---:|
| Implemented checks | 8 |
| Passed checks | 8 |
| Failed checks | 0 |
| Total record-level checks | 50,282 |
| Overall status | PASS |

Validation results are persisted in JSON format,
including check identifiers, checked record counts,
failure counts and execution status.

Database persistence and dashboard integration are planned.

#### Implementation

```text
pipelines/quality/checks.py
```

#### Generated output

```text
data/quality/results.json
```

### 4.6 FR-M04 – Gold email verdict features

The Gold pipeline generates explainable risk scores,
email verdicts and severity classifications using
enriched indicators and email metadata.

Each email receives a risk score between 0 and 100.

#### Risk scoring rules

| Risk indicator | Points |
|---|---:|
| Blocklisted attachment hash | 85 |
| Blocklisted URL | 70 |
| Blocklisted domain | 60 |
| Sender and reply-to domain mismatch | 25 |
| Domain age of 30 days or less | 20 |
| Sensitive subject term | 20 |
| Presence of a URL | 10 |

The final risk score is capped at 100.

Repeated occurrences of the same blocklisted indicator
type do not repeatedly increase the score.

Individual scoring contributions are retained to provide
an explanation for each verdict.

#### Verdict classification

| Condition | Verdict |
|---|---|
| Risk score greater than or equal to 50 | Phishing |
| Risk score below 50 with promotional subject | Spam |
| Remaining reports | Benign |

#### Severity classification

| Risk score | Severity |
|---|---|
| 80–100 | Critical |
| 50–79 | High |
| 25–49 | Medium |
| 0–24 | Low |

#### Generated verdict distribution

| Verdict | Reports |
|---|---:|
| Phishing | 850 |
| Spam | 900 |
| Benign | 1,250 |
| Total | 3,000 |

#### Severity distribution

| Severity | Reports |
|---|---:|
| Critical | 738 |
| High | 112 |
| Medium | 298 |
| Low | 1,852 |
| Total | 3,000 |

#### Implementation

```text
pipelines/gold/verdicts.py
```

#### Generated output

```text
data/gold/email_verdict_features.json
```

### 4.7 Verdict evaluation

Generated verdicts are evaluated against separately
stored synthetic ground truth labels.

The evaluation calculates accuracy, precision, recall,
F1-score and a confusion matrix.

#### Classification results

| Category | Precision | Recall | F1-score | Support |
|---|---:|---:|---:|---:|
| Phishing | 100.00% | 70.83% | 82.93% | 1,200 |
| Spam | 100.00% | 100.00% | 100.00% | 900 |
| Benign | 72.00% | 100.00% | 83.72% | 900 |

**Overall classification accuracy — 88.33%**

#### Confusion matrix

Rows represent actual categories and columns represent
predicted categories.

| Actual / Predicted | Phishing | Spam | Benign |
|---|---:|---:|---:|
| Phishing | 850 | 0 | 350 |
| Spam | 0 | 900 | 0 |
| Benign | 0 | 0 | 900 |

#### Evaluation observations

- 2,650 of 3,000 reports were classified correctly.
- 850 phishing reports were identified.
- Zero false-positive phishing predictions were recorded.
- 350 phishing reports were incorrectly classified as benign.
- Seven planted campaigns accounted for the missed phishing reports.
- All synthetic spam reports were classified correctly.

The current implementation provides an explainable
rule-based classification baseline.

The evaluation identifies opportunities to improve
phishing recall in subsequent iterations.

These metrics apply to the synthetic evaluation dataset
and do not establish real-world detection performance.

#### Implementation

```text
pipelines/gold/evaluate_verdicts.py
```

#### Generated output

```text
data/evaluation/verdict_metrics.json
```

### 4.8 Campaign clustering

The campaign clustering pipeline groups related email
reports using observable email characteristics.

Clustering considers:

- Sender domain.
- Normalised email subject.
- Reporting time window.
- Minimum number of related reports.

The implementation uses a 12-hour grouping window
and a minimum cluster size of five reports.

Campaign identifiers are generated deterministically
to support reproducible processing.

Campaign clustering operates independently of email
verdicts and ground truth campaign identifiers.

#### Campaign clustering results

| Metric | Result |
|---|---:|
| Planted campaigns | 24 |
| Predicted campaign clusters | 24 |
| Exact campaign matches | 24 |
| Grouped email reports | 1,200 |
| Unmatched predictions | 0 |
| Missed campaigns | 0 |
| Campaign recovery rate | 100.00% |
| Campaign precision | 100.00% |
| Required minimum recovery | 80.00% |
| Acceptance target | PASS |

The clustering implementation recovered all 24 planted
campaigns in the reference synthetic dataset.

Campaign recovery and individual email classification
are evaluated separately.

#### Implementation

```text
pipelines/gold/campaigns.py
pipelines/gold/evaluate_campaigns.py
```

#### Generated outputs

```text
data/gold/campaign_clusters.json
data/evaluation/campaign_metrics.json
```

### 4.9 Unified pipeline orchestration

A unified Python pipeline runner executes all data
processing stages through a single command.

The orchestrator supports:

- Configurable random seed.
- Layer-based execution.
- Sequential stage execution.
- Stage-level execution timing.
- Failure detection.
- Termination following a failed stage.
- Persisted pipeline execution reports.
- Reproducible Gold outputs.

#### Reference pipeline execution

| Stage | Status | Duration |
|---|---|---:|
| Synthetic Email Generation | PASS | 0.45s |
| Silver Transformation | PASS | 2.80s |
| Data Quality Validation | PASS | 0.95s |
| Threat Intelligence Generation | PASS | 0.40s |
| Indicator Enrichment | PASS | 0.44s |
| Gold Email Verdicts | PASS | 0.81s |
| Verdict Evaluation | PASS | 0.42s |
| Campaign Clustering | PASS | 0.23s |
| Campaign Evaluation | PASS | 0.17s |

| Metric | Result |
|---|---|
| Completed stages | 9/9 |
| Failed stages | 0 |
| Overall status | PASS |
| Total execution time | 6.70 seconds |
| Random seed | 42 |

Execution times were measured in the local development
environment and may vary across systems.

#### Implementation

```text
pipelines/run_pipeline.py
```

#### Generated output

```text
data/quality/pipeline_run.json
```

### 4.10 Idempotency and reproducibility

The complete pipeline was executed repeatedly using
the same random seed.

SHA-256 file hashes were compared before and after
re-execution for both Gold datasets.

| Dataset | Result |
|---|---|
| email_verdict_features.json | Identical |
| campaign_clusters.json | Identical |

No differences were observed between the Gold file hashes
during the reference execution.

This verifies deterministic Gold output generation for
the tested configuration.

## 5. Prerequisites

### Current development environment

| Technology | Version | Purpose |
|---|---|---|
| Python | 3.11.9 | Backend and data engineering |
| Node.js | 22.17.0 | Frontend development |
| npm | 10.9.2 | Frontend dependency management |
| Angular CLI | 20.0.5 | Frontend tooling |
| Git | 2.47.1 | Version control |
| Docker | 27.5.1 | Containerisation |
| Docker Compose | 2.32.4 | Service orchestration |
| Pytest | 9.2.0 | Automated testing |
| Pytest-cov | 7.1.0 | Test coverage |

### Python libraries

The project uses the following major Python libraries.

- FastAPI
- Uvicorn
- Pydantic
- Pydantic Settings
- SQLAlchemy
- Psycopg
- Alembic
- pgvector
- Pandas
- NumPy
- Faker
- Python-dotenv
- PyJWT
- Pytest
- Pytest-cov
- Ruff

Python dependencies are maintained in `requirements.txt`.

Additional frontend and AI dependencies will be documented
during implementation.

## 6. Configuration

Create a local environment configuration file from
the supplied template.

```powershell
Copy-Item .env.example .env
```

Replace placeholder credentials with locally generated values.

Never commit the `.env` file or real credentials.

### Environment variables

| Variable | Purpose |
|---|---|
| APP_NAME | Application name |
| APP_ENV | Runtime environment |
| POSTGRES_USER | Database username |
| POSTGRES_PASSWORD | Database password |
| POSTGRES_DB | Database name |
| POSTGRES_HOST | Database hostname |
| POSTGRES_PORT | Database port |
| JWT_SECRET | Authentication signing secret |
| FRONTEND_URL | Angular application URL |
| LLM_PROVIDER | Language model provider |
| OLLAMA_BASE_URL | Ollama service address |
| LLM_MODEL | Language model name |
| SYNTHETIC_EMAIL_COUNT | Number of generated emails |
| RANDOM_SEED | Reproducible data generation |

The reference dataset contains 3,000 emails and uses
random seed 42.

## 7. Run Locally

### 7.1 Clone the repository

```powershell
git clone https://github.com/Gengarr27/ubi-ec27-35-phishguard.git
```

```powershell
Set-Location ubi-ec27-35-phishguard
```

### 7.2 Create the Python virtual environment

```powershell
py -3.11 -m venv .venv
```

### 7.3 Activate the virtual environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### 7.4 Install dependencies

```powershell
python -m pip install --upgrade pip
```

```powershell
python -m pip install -r requirements.txt
```

Verify installed dependencies.

```powershell
python -m pip check
```

### 7.5 Configure environment variables

For a fresh installation, create the local configuration
file and replace placeholder values as described in Section 6.

```powershell
Copy-Item .env.example .env
```

### 7.6 Execute the complete data pipeline

Run all nine processing stages using a single command.

```powershell
python -m pipelines.run_pipeline --seed 42 --through gold
```

Expected completion summary:

```text
Completed stages: 9/9
Overall status: PASS
```

### 7.7 Execute individual pipeline stages

Individual pipeline stages can also be executed separately
for development and troubleshooting.

#### Generate synthetic emails

```powershell
python -m pipelines.generators.generate_emails
```

#### Execute Silver transformation

```powershell
python -m pipelines.silver.silver_pipeline
```

#### Execute data quality checks

```powershell
python -m pipelines.quality.checks
```

#### Generate synthetic threat intelligence

```powershell
python -m pipelines.generators.generate_threat_intel --seed 42
```

#### Enrich extracted indicators

```powershell
python -m pipelines.silver.enrich_indicators
```

#### Generate Gold verdict features

```powershell
python -m pipelines.gold.verdicts
```

#### Evaluate email verdicts

```powershell
python -m pipelines.gold.evaluate_verdicts
```

#### Generate campaign clusters

```powershell
python -m pipelines.gold.campaigns
```

#### Evaluate campaign clustering

```powershell
python -m pipelines.gold.evaluate_campaigns
```

### 7.8 Verify pipeline reproducibility

Run the complete pipeline once before executing this check.

Capture the existing Gold file hashes.

```powershell
$before = Get-FileHash .\data\gold\*.json -Algorithm SHA256
```

Execute the pipeline again.

```powershell
python -m pipelines.run_pipeline --seed 42 --through gold
```

Capture the regenerated Gold file hashes.

```powershell
$after = Get-FileHash .\data\gold\*.json -Algorithm SHA256
```

Compare both sets of hashes.

```powershell
Compare-Object $before $after -Property Path,Hash
```

An empty comparison result indicates that the compared
Gold datasets are identical.

### 7.9 Start the FastAPI backend

```powershell
python -m uvicorn backend.app.main:app --reload
```

### Available endpoints

| Service | URL |
|---|---|
| Backend | http://127.0.0.1:8000 |
| Health check | http://127.0.0.1:8000/health |
| Swagger UI | http://127.0.0.1:8000/docs |
| ReDoc | http://127.0.0.1:8000/redoc |
| OpenAPI schema | http://127.0.0.1:8000/openapi.json |

Stop the development server using `Ctrl+C`.

### 7.10 Inspect generated datasets

```powershell
Get-ChildItem .\data\bronze\
Get-ChildItem .\data\silver\
Get-ChildItem .\data\reference\
Get-ChildItem .\data\gold\
Get-ChildItem .\data\quality\
Get-ChildItem .\data\evaluation\
```

Generated datasets can be recreated using the pipeline
and are excluded from version control.

## 8. Tests and CI

### 8.1 Automated testing

The project uses Pytest for automated testing and
Pytest-cov for coverage measurement.

Run the complete test suite.

```powershell
python -m pytest tests -v --cov=backend --cov=pipelines --cov-report=term-missing --cov-fail-under=60
```

Run backend tests independently.

```powershell
python -m pytest tests/backend -v
```

Run pipeline tests independently.

```powershell
python -m pytest tests/pipelines -v
```

### 8.2 Code quality

Run Ruff linting.

```powershell
python -m ruff check backend pipelines tests
```

Verify code formatting.

```powershell
python -m ruff format --check backend pipelines tests
```

Apply automatically fixable linting corrections.

```powershell
python -m ruff check backend pipelines tests --fix
```

Format Python source files.

```powershell
python -m ruff format backend pipelines tests
```

### 8.3 Latest local test results

| Metric | Result |
|---|---:|
| Tests executed | 129 |
| Tests passed | 129 |
| Tests failed | 0 |
| Warnings | 1 |
| Total executable statements | 750 |
| Covered statements | 660 |
| Combined line coverage | 88.00% |
| Backend line coverage | 100.00% |
| Required minimum coverage | 60% |
| Test execution time | 19.30 seconds |

The current warning relates to a deprecated HTTPX
integration in Starlette TestClient.

All automated tests completed successfully.

### 8.4 Module-level test coverage

| Module | Coverage |
|---|---:|
| FastAPI backend | 100% |
| Synthetic email generator | 83% |
| Threat intelligence generator | 94% |
| Email parser | 87% |
| Silver pipeline | 99% |
| Indicator enrichment | 98% |
| Data quality framework | 90% |
| Gold verdict generation | 71% |
| Verdict evaluation | 73% |
| Campaign clustering | 79% |
| Campaign evaluation | 73% |
| Unified pipeline orchestration | 91% |

Coverage values represent the latest recorded local
test execution and may change as development progresses.

### 8.5 Test scope

Automated tests cover:

- FastAPI endpoint behaviour.
- Health response schemas.
- Synthetic email generation.
- Email category distribution.
- Unique message identifiers.
- Reproducibility across random seeds.
- Ground truth separation.
- Email header parsing.
- URL and domain extraction.
- Attachment hash validation.
- Duplicate removal.
- Indicator integrity.
- Silver pipeline idempotency.
- Synthetic threat intelligence generation.
- Domain age calculation.
- Threat intelligence enrichment.
- Missing and invalid input handling.
- Automated data quality validation.
- Risk scoring rules and thresholds.
- Verdict classification.
- Evaluation metric calculations.
- Campaign clustering and evaluation.
- Unified pipeline orchestration.

### 8.6 Continuous integration

GitHub Actions is used to automate continuous integration.

Workflow configuration:

```text
.github/workflows/ci.yml
```

The CI workflow includes:

- Repository checkout.
- Python environment setup.
- Dependency installation.
- Dependency consistency verification.
- Ruff linting.
- Code formatting verification.
- Automated pipeline execution.
- Gold dataset validation.
- Campaign recovery verification.
- Pipeline reproducibility verification.
- Automated testing.
- Coverage threshold enforcement.

The workflow is configured to run on pushes and pull requests.

The latest CI execution status is available under the
GitHub Actions tab.

### 8.7 Acceptance criteria tracking

| ID | Acceptance criterion | Current result | Status |
|---|---|---|---|
| AC01 | Indicator extraction and repeatable processing | Extraction tests and repeat execution completed | Local verification complete |
| AC02 | Recover at least 80% of planted campaigns | 100% recovery | PASS |
| AC03 | Valid playbook citations for agent actions | Pending | Pending |
| AC04 | Role enforcement and action auditing | Pending | Pending |
| AC05 | Queue response within 2 seconds | Pending | Pending |
| AC06 | No live malicious indicators | Synthetic data and reserved-domain validation implemented | In progress |
| AC07 | Clean Docker Compose deployment | Pending | Pending |
| AC08 | Successful continuous integration | Workflow configured | Ongoing |
| AC09 | Minimum 60% backend test coverage | 100% backend coverage | PASS |
| AC10 | Swagger documentation for API endpoints | Available for current endpoints | In progress |
| AC11 | Authentication and authorisation enforcement | Pending | Pending |
| AC12 | RAG evaluation and unsupported question refusal | Pending | Pending |
| AC13 | Agent execution trace | Pending | Pending |
| AC14 | No committed secrets | Environment file exclusion configured | Final verification pending |

## 9. Deployment

The planned deployment uses Docker Compose for local
execution of the integrated application.

### Planned services

| Service | Technology | Status |
|---|---|---|
| Frontend | Angular | Planned |
| Backend | FastAPI | Local implementation available |
| Database | PostgreSQL with pgvector | Planned |
| Data pipeline | Python | Local implementation available |
| Language model | Ollama | Planned |
| Response Agent | LangGraph | Planned |

The final deployment will support reproducible application
startup using Docker Compose.

Deployment instructions, health checks, database
initialisation and service configuration will be documented
after integration testing.

## 10. RAG Evaluation Results

The planned Retrieval-Augmented Generation assistant will
use project-authored security documentation.

### Planned knowledge base

- Phishing response playbook.
- Security incident escalation matrix.
- User communication templates.
- Containment and approval procedures.

### Evaluation targets

| Metric | Target | Result |
|---|---|---|
| Evaluation questions | At least 15 | Pending |
| Unanswerable questions | At least 3 | Pending |
| Retrieval hit rate | Measure and report | Pending |
| Answer correctness | Measure and report | Pending |
| Unsupported question refusal | 100% | Pending |
| Source citations | Grounded document references | Pending |
| Agent action citations | 10 out of 10 valid | Pending |

The assistant will be designed to answer using retrieved
evidence and decline questions unsupported by the
available knowledge base.

## 11. Screenshots

Application screenshots and execution evidence will be
maintained in the following directory.

```text
docs/screenshots/
```

Planned evidence includes:

- FastAPI Swagger documentation.
- Health check response.
- GitHub Actions workflow execution.
- Automated test coverage.
- Data quality validation.
- Complete pipeline execution.
- Pipeline reproducibility verification.
- Verdict evaluation.
- Campaign clustering evaluation.
- PostgreSQL database integration.
- SOC triage dashboard.
- Email investigation view.
- Campaign analysis view.
- RAG assistant with citations.
- Response Agent execution trace.
- SOC lead approval workflow.
- Audit log.
- Docker Compose deployment.

## 12. Acknowledgements and AI Assistance

AI assistance has been used during project development.

| Tool | Purpose |
|---|---|
| ChatGPT | Architecture guidance, implementation assistance, debugging, testing, evaluation and documentation |
| GitHub Actions | Automated continuous integration |
| Pytest | Automated testing |
| Pytest-cov | Coverage measurement |
| Ruff | Python linting and formatting |
| Pandas | Data transformation and processing |
| Faker | Synthetic data generation |
| FastAPI | Backend API development |

AI-assisted implementation has been reviewed and tested
through local execution, automated tests and pipeline
validation.

The synthetic datasets are generated specifically for
this project.

No external phishing datasets or live malicious infrastructure
are required for the current implementation.

Additional AI assistance, third-party resources and external
references will be documented as development progresses.

## 13. Known Limitations

- The application is currently under development.
- PostgreSQL and pgvector integration are pending.
- Pipeline outputs are currently persisted as JSON files.
- Database-backed data quality reporting is pending.
- Frontend implementation is pending.
- Authentication and role-based access control are pending.
- RAG and agentic workflows are pending.
- Docker Compose deployment is pending.
- The current verdict engine uses deterministic heuristic rules.
- The current phishing recall is 70.83%.
- The current verdict engine misses 350 synthetic phishing reports.
- Campaign recovery has been evaluated on synthetic data.
- Real-world detection performance has not been evaluated.
- A Starlette TestClient dependency deprecation warning remains.
- Security containment actions will remain simulated.
- The application is intended for demonstration and evaluation
  using synthetic data.