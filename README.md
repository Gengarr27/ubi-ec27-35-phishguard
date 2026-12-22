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

### Project status

Under development.

## 2. Architecture

The application follows a three-tier architecture.

| Tier | Technology | Folder |
|---|---|---|
| Presentation | Angular, Angular Material, Chart.js | frontend/ |
| Application | FastAPI, PostgreSQL, SQLAlchemy | backend/ |
| Data Engineering | Python, Pandas | pipelines/ |
| Generative AI | Ollama, pgvector, Sentence Transformers | ai/ |
| Agentic AI | LangGraph | ai/ |
| DevOps | Docker, Docker Compose, GitHub Actions | infra/, .github/workflows/ |

Architecture diagrams will be added during implementation.

## 3. Features

### Mandatory functional requirements

- [ ] FR-M01 – Generate 3,000 synthetic reported emails.
- [ ] FR-M02 – Extract headers, URLs, domains and attachment hashes.
- [ ] FR-M03 – Implement synthetic threat intelligence and domain age data.
- [ ] FR-M04 – Generate verdict features and campaign clusters.
- [ ] FR-M05 – Implement the SOC triage dashboard.
- [ ] FR-M06 – Implement a RAG assistant with source citations.
- [ ] FR-M07 – Implement the Response Agent with SOC lead approval.

### Completed infrastructure

- [x] Python environment configuration.
- [x] FastAPI application foundation.
- [x] Health check endpoint.
- [x] Swagger API documentation.
- [x] Initial automated backend tests.
- [x] Environment-based configuration.

## 4. Datasets

| Dataset | Source | Licence | Download date | Planned volume |
|---|---|---|---|---|
| Reported emails | Student-developed synthetic generator | N/A | N/A | 3,000 |
| Threat intelligence | Synthetic reference data | N/A | N/A | To be determined |
| Security playbook | Project-authored documents | N/A | N/A | To be determined |

The project uses synthetic data and reserved example domains.

No real employee emails or live malicious indicators will be used.

The planned data processing pipeline consists of:

- Bronze – Original email JSON.
- Silver – Parsed email records and extracted indicators.
- Gold – Verdict features and campaign clusters.

## 5. Prerequisites

Current development environment:

- Python 3.11
- Node.js 22
- npm
- Git
- Docker Desktop
- Docker Compose

Additional AI dependencies will be documented during implementation.

## 6. Configuration

Create a local environment configuration file using PowerShell.

```powershell
Copy-Item .env.example .env
```

Replace placeholder credentials with locally generated values.

Never commit the .env file.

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

## 7. Run Locally

Clone the repository.

```bash
git clone https://github.com/Gengarr27/ubi-ec27-35-phishguard.git
cd ubi-ec27-35-phishguard
```

Create and activate the Python virtual environment.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies.

```powershell
python -m pip install -r requirements.txt
```

Start the backend.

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

## 8. Tests and CI

Run automated tests with coverage.

```powershell
python -m pytest tests -v --cov=backend --cov-report=term-missing --cov-fail-under=60
```

Run code quality checks.

```powershell
python -m ruff check backend tests
```

### Initial backend test results

| Metric | Result |
|---|---|
| Tests executed | 7 |
| Tests passed | 7 |
| Tests failed | 0 |
| Backend line coverage | 100% |
| Required minimum coverage | 60% |
| Ruff errors | 0 |

These results apply to the initial backend implementation.

GitHub Actions configuration is pending.

## 9. Deployment

The planned deployment uses Docker Compose for local execution.

The application will support:

- Angular frontend
- FastAPI backend
- PostgreSQL with pgvector
- Data pipeline runner
- Local AI model integration

Deployment instructions will be updated after integration testing.

## 10. RAG Evaluation Results

| Metric | Target | Result |
|---|---|---|
| Evaluation questions | At least 15 | Pending |
| Unanswerable questions | At least 3 | Pending |
| Retrieval hit rate | Measure and report | Pending |
| Answer correctness | Measure and report | Pending |
| Unsupported question refusal | 100% | Pending |

## 11. Screenshots

Application screenshots will be maintained in docs/screenshots/.

## 12. Acknowledgements and AI Assistance

AI assistance has been used during development.

| Tool | Purpose |
|---|---|
| ChatGPT | Architecture guidance, implementation assistance, debugging, testing and documentation |

The initial backend implementation has been locally tested using
Pytest and Ruff.

Additional external resources and AI assistance will be documented
as development progresses.

## 13. Known Limitations

- The application is currently under development.
- Database integration is pending.
- Frontend implementation is pending.
- RAG and agentic workflows are pending.
- Docker Compose deployment is pending.
- Security containment actions will remain simulated.
- The application is intended for demonstration using synthetic data.