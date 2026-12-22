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
- Automate threat indicator extraction.
- Identify related phishing campaigns.
- Provide evidence-based security recommendations.
- Maintain an auditable approval workflow.
- Ensure data quality throughout the processing pipeline.

### Project status

Under active development.

The current implementation supports synthetic email generation,
Bronze and Silver data processing, indicator extraction, synthetic
threat intelligence, indicator enrichment and automated data
quality validation.

### Current implementation highlights

| Metric | Result |
|---|---:|
| Synthetic email reports | 3,000 |
| Planted phishing campaigns | 24 |
| Extracted indicator records | 14,641 |
| Unique domains | 55 |
| Threat intelligence entries | 216 |
| Enriched indicator records | 14,641 |
| Emails containing known threat indicators | 800 |
| Data quality checks implemented | 8 |
| Automated tests passed locally | 96 |
| Combined code coverage | 92.35% |

## 2. Architecture

The application follows a three-tier architecture, supported by
cross-cutting DevOps practices.

| Tier | Technology | Folder |
|---|---|---|
| Presentation | Angular, Angular Material, Chart.js | frontend/ |
| Application | FastAPI, PostgreSQL, SQLAlchemy | backend/ |
| Data Engineering | Python, Pandas | pipelines/ |
| Generative AI | Ollama, pgvector, Sentence Transformers | ai/ |
| Agentic AI | LangGraph | ai/ |
| DevOps | Docker, Docker Compose, GitHub Actions | infra/, .github/workflows/ |

### High-Level Architecture

```mermaid
flowchart TD
    A[Synthetic Email Generator] --> B[Bronze Layer]
    B --> C[Email Parsing and Transformation]
    C --> D[Silver Layer]
    D --> E[Data Quality Validation]
    E --> F[Threat Intelligence Enrichment]
    F --> G[Gold Layer]
    G --> H[PostgreSQL and pgvector]
    H --> I[FastAPI Backend]
    I --> J[Angular Frontend]
    I --> K[RAG Assistant]
    I --> L[LangGraph Response Agent]
    L --> M[Human Approval]
    M --> N[Audit Log]
```

The architecture diagram represents the intended end-to-end
system. Implementation progress is tracked in Section 3.

### Project structure

```text
ubi-ec27-35-phishguard/
├── .github/
│   └── workflows/
├── ai/
│   ├── agents/
│   ├── knowledge_base/
│   ├── rag/
│   └── tools/
├── backend/
│   └── app/
│       ├── api/
│       ├── core/
│       ├── database/
│       ├── models/
│       ├── schemas/
│       └── services/
├── data/
│   ├── bronze/
│   ├── silver/
│   ├── gold/
│   ├── reference/
│   ├── evaluation/
│   └── quality/
├── docs/
├── frontend/
├── infra/
├── pipelines/
│   ├── generators/
│   ├── bronze/
│   ├── silver/
│   ├── gold/
│   └── quality/
├── tests/
│   ├── backend/
│   ├── pipelines/
│   └── ai/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

Generated datasets and empty development directories may be
absent from a fresh Git clone.

## 3. Features

### Mandatory functional requirements

- [x] FR-M01 – Generate 3,000 synthetic reported emails.
- [x] FR-M02 – Extract headers, URLs, domains and attachment hashes.
- [x] FR-M03 – Implement synthetic threat intelligence and domain age data.
- [ ] FR-M04 – Generate verdict features and campaign clusters.
- [ ] FR-M05 – Implement the SOC triage dashboard.
- [ ] FR-M06 – Implement a RAG assistant with source citations.
- [ ] FR-M07 – Implement the Response Agent with SOC lead approval.

### Completed infrastructure

- [x] Python virtual environment configuration.
- [x] Environment-based application configuration.
- [x] FastAPI application foundation.
- [x] Health check endpoint.
- [x] Swagger API documentation.
- [x] GitHub repository and feature branch workflow.
- [x] Initial GitHub Actions continuous integration.
- [x] Automated backend and pipeline testing.
- [x] Ruff linting and formatting.
- [x] Bronze data generation.
- [x] Silver data transformation.
- [x] Indicator extraction and deduplication.
- [x] Synthetic threat intelligence generation.
- [x] Domain age calculation.
- [x] Indicator enrichment.
- [x] Eight automated data quality checks.
- [x] Local JSON quality report implementation.
- [x] Silver pipeline idempotency testing.

### Planned enhancements

- [ ] Reporter feedback message draft.
- [ ] Campaign timeline.
- [ ] SPF and DKIM header anomaly checks.
- [ ] Machine learning classification, if time permits.

## 4. Datasets

| Dataset | Source | Licence | Download date | Volume |
|---|---|---|---|---:|
| Reported emails | Synthetic generator | N/A | N/A | 3,000 |
| Evaluation labels | Synthetic generator | N/A | N/A | 3,000 |
| Extracted indicators | Silver pipeline | N/A | N/A | 14,641 |
| Threat intelligence | Synthetic reference generator | N/A | N/A | 216 |
| Domain age records | Synthetic domain registry | N/A | N/A | 55 |
| Enriched indicators | Enrichment pipeline | N/A | N/A | 14,641 |
| Security playbook | Planned project-authored documents | N/A | N/A | Pending |

All current datasets are generated locally.

No real employee emails, personal information or live malicious
indicators are required.

### 4.1 Synthetic email generation

The synthetic dataset is generated using a reproducible Python
script with a default random seed of 42.

```powershell
python pipelines/generators/generate_emails.py --seed 42
```

### Dataset distribution

| Category | Records | Percentage |
|---|---:|---:|
| Phishing | 1,200 | 40% |
| Spam | 900 | 30% |
| Benign | 900 | 30% |
| **Total** | **3,000** | **100%** |

### Dataset characteristics

- 3,000 unique message identifiers.
- 24 deliberately planted phishing campaigns.
- 50 reports per planted campaign.
- Synthetic employee email addresses.
- Reserved example domains.
- Synthetic SHA-256 attachment hashes.
- Reproducible data generation.
- Separate ground-truth labels for evaluation.

### 4.2 Medallion architecture

The data engineering pipeline follows the Bronze, Silver and
Gold architecture.

| Layer | Purpose | Status |
|---|---|---|
| Bronze | Original synthetic email JSON | Completed |
| Silver | Parsed emails and extracted indicators | Completed |
| Silver enrichment | Threat intelligence and domain age enrichment | Completed |
| Gold | Verdict features and campaign clusters | Pending |

### 4.3 Generated files

| File | Purpose |
|---|---|
| data/bronze/reported_emails.json | Raw synthetic email reports |
| data/evaluation/ground_truth.json | Correct labels and campaign IDs |
| data/silver/parsed_emails.json | Structured email records |
| data/silver/indicators.json | Extracted security indicators |
| data/reference/domain_age.json | Synthetic domain registration information |
| data/reference/threat_intel.json | Synthetic blocklist |
| data/silver/enriched_indicators.json | Enriched security indicators |
| data/quality/results.json | Latest data quality report |

Generated datasets are excluded from Git and can be recreated
using the supplied Python scripts.

Ground-truth labels are stored separately from classification
and clustering inputs to prevent direct label leakage.

### 4.4 Silver pipeline results

The following results were obtained using seed 42.

| Metric | Result |
|---|---:|
| Bronze records loaded | 3,000 |
| Parsed email records | 3,000 |
| Duplicate message IDs removed | 0 |
| Total indicator records | 14,641 |
| Domain records | 11,371 |
| URL records | 2,371 |
| Attachment hash records | 899 |
| Emails containing URLs | 2,371 |
| Emails containing attachments | 899 |
| Domain mismatches | 0 |

Indicator records preserve their extraction source.

A domain appearing in multiple fields can produce multiple
indicator records for the same email.

### 4.5 Synthetic threat intelligence

The synthetic intelligence component generates domain, URL
and SHA-256 attachment hash blocklists.

| Metric | Result |
|---|---:|
| Unique domains | 55 |
| Domain age records | 55 |
| Blocklisted domains | 16 |
| Blocklisted URLs | 189 |
| Blocklisted attachment hashes | 11 |
| Total blocklist entries | 216 |
| Recently registered domains | 17 |

Domain registration dates are generated using a fixed reference
date of 1 December 2026 to ensure reproducibility.

The enrichment process calculates domain age at the time each
email was reported.

### 4.6 Indicator enrichment results

| Metric | Result |
|---|---:|
| Total enriched indicators | 14,641 |
| Blocklisted indicator matches | 3,554 |
| Unique blocklist matches | 216 |
| Reports containing known threat indicators | 800 |
| Reports without known threat matches | 2,200 |

The synthetic threat feed covers 16 of the 24 planted phishing
campaign domains.

These figures represent simulated threat intelligence coverage.
An unlisted indicator may still be suspicious.

### 4.7 Data Quality Framework

The application implements eight automated data quality checks.

| Check ID | Validation | Purpose |
|---|---|---|
| DQ01 | Message ID presence | Detect missing message identifiers |
| DQ02 | Message ID uniqueness | Detect duplicate email records |
| DQ03 | URL validation | Validate HTTP and HTTPS URL structure |
| DQ04 | SHA-256 validation | Validate attachment hash format |
| DQ05 | Mandatory fields | Ensure required email attributes exist |
| DQ06 | Timestamp validation | Validate timezone-aware timestamps |
| DQ07 | Reserved domains | Check synthetic domains and URLs |
| DQ08 | Referential integrity | Detect indicators without parent emails |

The framework generates a quality report containing:

- Execution timestamp.
- Overall quality status.
- Individual check identifiers.
- Number of records examined.
- Number of failed records.
- Sample failing row numbers.
- Individual validation results.

Execute the quality framework using:

```powershell
python -m pipelines.quality.checks
```

The report is saved to:

```text
data/quality/results.json
```

### Quality framework exit codes

| Exit code | Status | Meaning |
|---|---|---|
| 0 | PASS | All quality checks passed |
| 1 | FAIL | One or more quality checks failed |
| 2 | ERROR | Input or processing error |

The latest quality report is stored locally in JSON format.
PostgreSQL persistence and dashboard integration are planned.

## 5. Prerequisites

### Current development environment

| Software | Version |
|---|---|
| Operating system | Windows 11 |
| Python | 3.11.9 |
| Node.js | 22.17.0 |
| npm | 10.9.2 |
| Angular CLI | 20.0.5 |
| Git | 2.47.1 |
| Docker | 27.5.1 |
| Docker Compose | 2.32.4 |

### Python dependencies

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
- PyJWT
- pwdlib
- HTTPX
- Pytest
- Pytest-cov
- Ruff

Additional AI dependencies and model requirements will be
documented during implementation.

## 6. Configuration

Create a local environment configuration file using PowerShell
after cloning the repository.

```powershell
if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
}
```

Replace placeholder credentials with locally generated values.

Never commit the .env file.

| Variable | Purpose |
|---|---|
| APP_NAME | Application name |
| APP_VERSION | Application version |
| APP_ENV | Runtime environment |
| DEBUG | Debugging configuration |
| POSTGRES_USER | Database username |
| POSTGRES_PASSWORD | Database password |
| POSTGRES_DB | Database name |
| POSTGRES_HOST | Database hostname |
| POSTGRES_PORT | Database port |
| JWT_SECRET | Authentication signing secret |
| JWT_ALGORITHM | JWT signing algorithm |
| ACCESS_TOKEN_EXPIRE_MINUTES | Token expiration duration |
| FRONTEND_URL | Angular application URL |
| BACKEND_PORT | Intended backend port |
| LLM_PROVIDER | Language model provider |
| OLLAMA_BASE_URL | Ollama service address |
| LLM_MODEL | Language model name |
| SYNTHETIC_EMAIL_COUNT | Planned configurable dataset size |
| RANDOM_SEED | Planned pipeline seed configuration |

The standalone email generator currently produces 3,000 records
and accepts the random seed through its command-line argument.

### Security practices

- Environment-based credential management.
- Dummy configuration values in .env.example.
- Local credentials excluded through .gitignore.
- Synthetic datasets and reserved domains.
- No real malicious URLs or executable attachments.
- Planned human approval for simulated containment actions.

## 7. Run Locally

### 7.1 Clone the repository

```powershell
git clone https://github.com/Gengarr27/ubi-ec27-35-phishguard.git
Set-Location ubi-ec27-35-phishguard
```

### 7.2 Create a virtual environment

```powershell
py -3.11 -m venv .venv
```

Activate the environment.

```powershell
.\.venv\Scripts\Activate.ps1
```

### 7.3 Install dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
```

Complete the environment configuration described in Section 6.

### 7.4 Generate synthetic emails

```powershell
python pipelines/generators/generate_emails.py --seed 42
```

### 7.5 Execute the Silver pipeline

```powershell
python -m pipelines.silver.silver_pipeline
```

### 7.6 Execute data quality validation

```powershell
python -m pipelines.quality.checks
```

Review any failed checks before proceeding.

### 7.7 Generate synthetic threat intelligence

```powershell
python -m pipelines.generators.generate_threat_intel --seed 42
```

### 7.8 Execute indicator enrichment

```powershell
python -m pipelines.silver.enrich_indicators
```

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

The current health endpoint verifies that the application
process is running.

## 8. Tests and CI

### 8.1 Automated testing

Run the complete automated test suite.

```powershell
python -m pytest tests -v --cov=backend --cov=pipelines --cov-report=term-missing --cov-fail-under=60
```

Verify backend coverage independently.

```powershell
python -m coverage report --include="backend/*" --fail-under=60
```

### 8.2 Individual test execution

Backend tests:

```powershell
python -m pytest tests/backend/test_health.py -v
```

Synthetic email generation tests:

```powershell
python -m pytest tests/pipelines/test_generate_emails.py -v
```

Indicator extraction tests:

```powershell
python -m pytest tests/pipelines/test_email_parser.py -v
```

Silver pipeline integration tests:

```powershell
python -m pytest tests/pipelines/test_silver_pipeline.py -v
```

Threat intelligence tests:

```powershell
python -m pytest tests/pipelines/test_threat_intelligence.py -v
```

Data quality tests:

```powershell
python -m pytest tests/pipelines/test_quality.py -v
```

### 8.3 Code quality

Run Ruff linting.

```powershell
python -m ruff check backend pipelines tests
```

Check formatting.

```powershell
python -m ruff format --check backend pipelines tests
```

### 8.4 Latest local test results

| Test category | Passed | Failed |
|---|---:|---:|
| FastAPI backend | 7 | 0 |
| Synthetic email generator | 12 | 0 |
| Indicator extraction fixtures | 30 | 0 |
| Silver pipeline integration | 12 | 0 |
| Threat intelligence and enrichment | 21 | 0 |
| Data quality framework | 14 | 0 |
| **Total** | **96** | **0** |

### 8.5 Code coverage

| Component | Coverage |
|---|---:|
| FastAPI backend | 100% |
| Synthetic email generator | 83% |
| Threat intelligence generator | 94% |
| Email parser | 87% |
| Silver pipeline | 99% |
| Indicator enrichment | 98% |
| Data quality framework | 90% |
| **Combined coverage** | **92.35%** |

### Testing summary

| Metric | Result |
|---|---:|
| Total automated tests | 96 |
| Passed tests | 96 |
| Failed tests | 0 |
| Total executable statements | 510 |
| Covered statements | 471 |
| Uncovered statements | 39 |
| Minimum required backend coverage | 60% |
| Combined coverage | 92.35% |
| Latest local execution time | 15.89 seconds |
| Warnings | 1 |

The current warning concerns Starlette TestClient's HTTPX
dependency deprecation.

### 8.6 Continuous Integration

GitHub Actions is configured to execute automated checks on
pushes and pull requests.

Workflow file:

```text
.github/workflows/ci.yml
```

The workflow includes:

- Repository checkout.
- Python environment setup.
- Dependency installation and verification.
- Ruff linting.
- Code formatting validation.
- Synthetic email generation.
- Automated Pytest execution.
- Combined code coverage reporting.
- Independent backend coverage enforcement.

The expanded pipeline workflow is being updated to include:

- Silver pipeline execution.
- Data quality validation.
- Threat intelligence generation.
- Indicator enrichment.

Previous FR-M02 and FR-M03 push workflows passed successfully.
The latest 96-test result was obtained locally.

### 8.7 Idempotency testing

Automated integration tests verify that repeated Silver pipeline
and enrichment executions with identical inputs produce consistent
outputs without accumulating duplicate records.

Temporary test directories isolate automated tests from actual
development datasets.

### 8.8 Acceptance criteria progress

| ID | Requirement | Status |
|---|---|---|
| AC-01 | Indicator extraction on 30 fixtures | Implemented and tested |
| AC-02 | At least 80% planted campaign grouping | Pending |
| AC-03 | Valid playbook citations in 10 agent outputs | Pending |
| AC-04 | Approval enforcement and audit logging | Pending |
| AC-05 | Queue response under 2 seconds | Pending |
| AC-06 | Zero live malicious indicators | Partial validation |
| AC-07 | Docker Compose clean deployment | Pending |
| AC-08 | GitHub Actions continuous integration | Implemented, ongoing verification |
| AC-09 | Minimum 60% backend coverage | Currently achieved |
| AC-10 | Swagger documentation | Implemented for current endpoints |
| AC-11 | Authentication and role enforcement | Pending |
| AC-12 | RAG evaluation | Pending |
| AC-13 | Agent execution trace | Pending |
| AC-14 | No secrets in Git history | Final verification pending |

## 9. Deployment

The planned deployment uses Docker Compose for local execution.

The complete application will support:

- Angular frontend.
- FastAPI backend.
- PostgreSQL with pgvector.
- Data pipeline runner.
- Local AI model integration.

The intended startup command is:

```powershell
docker compose up --build
```

Docker Compose integration and clean-clone deployment
verification are pending.

The deployment will be designed to support execution on an
8 GB RAM laptop.

## 10. RAG Evaluation Results

The planned Retrieval-Augmented Generation assistant will use
the following knowledge sources:

- Phishing response playbook.
- Escalation matrix.
- User communication templates.

| Metric | Target | Result |
|---|---|---|
| Evaluation questions | At least 15 | Pending |
| Unanswerable questions | At least 3 | Pending |
| Retrieval hit rate | Measure and report | Pending |
| Answer correctness | Measure and report | Pending |
| Unsupported question refusal | 100% | Pending |
| Valid agent citations | 10 out of 10 sampled outputs | Pending |

The assistant will provide source citations and decline
questions unsupported by the available knowledge base.

## 11. Screenshots

Application screenshots will be maintained in:

```text
docs/screenshots/
```

Planned screenshots include:

- Login page.
- SOC triage dashboard.
- Email analysis view.
- Campaign analysis view.
- Data quality dashboard.
- RAG assistant.
- Response Agent execution trace.
- Action approval interface.
- Swagger documentation.
- GitHub Actions results.
- Automated testing and coverage reports.

## 12. Acknowledgements and AI Assistance

AI-assisted development tools have been used during
the implementation of this project.

| Tool | Assistance |
|---|---|
| ChatGPT | Architecture guidance, implementation assistance, debugging, synthetic data generation, automated testing, GitHub Actions configuration and documentation |

The current backend, synthetic generators, parsing logic,
Silver pipeline, threat intelligence components and data
quality framework have been tested locally using Pytest.

### Technologies and resources

- [Python](https://www.python.org/)
- [FastAPI](https://fastapi.tiangolo.com/)
- [Pandas](https://pandas.pydata.org/)
- [Pytest](https://docs.pytest.org/)
- [Ruff](https://docs.astral.sh/ruff/)
- [GitHub Actions](https://docs.github.com/en/actions)
- [RFC 2606 Reserved Domains](https://www.rfc-editor.org/rfc/rfc2606)

Additional external resources and significant AI assistance
will be documented as development progresses.

## 13. Known Limitations

- The application is currently under development.
- The synthetic dataset uses predictable subject and domain
  patterns that may simplify classification and clustering.
- Synthetic threat intelligence does not represent real-world
  threat intelligence coverage.
- The quality report currently stores only the latest execution
  in JSON format.
- PostgreSQL persistence of data quality results is pending.
- A repository-wide reserved-domain and secret scan is pending.
- Gold-layer risk scoring and campaign clustering are pending.
- Database integration and authentication are pending.
- Angular frontend implementation is pending.
- RAG and agentic workflows are pending.
- Docker Compose deployment is pending.
- Security containment actions will remain simulated and
  require human approval.
- The application is intended for demonstration using
  synthetic data.

### Future enhancements

- Improve synthetic dataset diversity.
- Implement configurable risk scoring.
- Introduce campaign timeline visualisation.
- Implement advanced header anomaly detection.
- Evaluate machine learning classification.
- Support optional cloud deployment.