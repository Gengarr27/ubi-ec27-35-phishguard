PhishGuard
UsefulBI Pre-Onboarding Engineering Challenge 2027
Assignment ID: UBI-EC27-35
Candidate: Aditya Anand Kavale
Domain: Cybersecurity – Security Operations

1. Overview
PhishGuard is a phishing report triage and response assistant for Security Operations Centre (SOC) analysts. Analysts need to prioritise suspicious emails, identify related reports and decide which incidents require escalation. PhishGuard aims to reduce manual investigation time while keeping the SOC lead responsible for approving simulated containment actions.

Current status — The FastAPI service and synthetic email generator run locally. The generator produces 3,000 reports and a separate evaluation file. The investigation dashboard, AI assistant and approval workflow are under development.
Business objectives
- Extract indicators consistently across reported emails.
- Group related reports so analysts can investigate a campaign together.
- Support recommendations with citations from the response playbook.
- Record decisions, approvers and timestamps in an audit log.
The project targets a queue response time under two seconds and recovery of at least 80% of planted campaigns. Both measurements are pending.
2. Architecture
The planned application has three tiers. DevOps supports all three.
Tier	Technology	Folder
1. Presentation	Angular, Angular Material, Chart.js	frontend/
2. Application	FastAPI, PostgreSQL, SQLAlchemy	backend/
3. Data engineering	Python, Pandas	pipelines/
3. Generative AI	Ollama, pgvector, Sentence Transformers	ai/
3. Response Agent	LangGraph	ai/
Cross-cutting DevOps	Docker, Docker Compose, GitHub Actions	infra/, .github/workflows/
The generator currently uses the Python standard library. Later stages will parse the raw reports and prepare campaign and verdict data for the API.
3. Features
Mandatory functional requirements
- [x] FR-M01 – Generate 3,000 synthetic reported emails.
- [ ] FR-M02 – Extract headers, URLs, domains and attachment hashes.
- [ ] FR-M03 – Implement synthetic threat intelligence and domain age data.
- [ ] FR-M04 – Generate verdict features and campaign clusters.
- [ ] FR-M05 – Implement the SOC triage dashboard.
- [ ] FR-M06 – Implement a RAG assistant with source citations.
- [ ] FR-M07 – Implement the Response Agent with SOC lead approval.
Completed infrastructure
- [x] Python environment and environment-based configuration.
- [x] FastAPI service with a health check and Swagger documentation.
- [x] Automated backend and generator tests.
- [x] Initial GitHub Actions workflow for backend linting, formatting and coverage.
4. Datasets
Dataset	Source	Licence	Download date	Volume
Reported emails	Project generator	N/A	N/A	3,000 reports
Evaluation labels	Same generator, keyed by message ID	N/A	N/A	3,000 entries
Threat intelligence	Planned synthetic reference data	N/A	N/A	Pending
Security playbook	Planned project-authored documents	N/A	N/A	Pending
Generate the dataset
Run from the repository root with Python 3.11.
python pipelines/generators/generate_emails.py --seed 42
The generator uses a default seed of 42. Repeating the command with the same seed and Python environment reproduces the dataset and replaces the two output files. The generated files are excluded from Git.
Category	Reports	Share
Phishing	1,200	40%
Spam	900	30%
Benign	900	30%
Total	3,000	100%
The generator creates unique message IDs and plants 24 phishing campaigns with 50 reports each. It uses synthetic employee addresses, reserved .test and .example domains, and SHA-256 hashes of synthetic content. It creates no attachment files.
Output	Purpose
data/bronze/reported_emails.json	Raw reports with headers, body text, URLs, attachment metadata and reporting details
data/evaluation/ground_truth.json	Expected labels and campaign IDs, keyed by message ID
Keep the evaluation file separate from classification and clustering inputs. Use it only to compare predictions with expected results.
Data pipeline
- Bronze stores the original synthetic email JSON.
- Silver will contain parsed headers and extracted indicators.
- Gold will contain email_verdict_features and campaign_clusters for the API.
5. Prerequisites
The current backend and generator require Git, Python 3.11 and pip. The commands below use Windows PowerShell. Access to the private repository is required to clone it.

Node.js 22 and npm are planned for the frontend. Docker Desktop and Docker Compose will support the integrated deployment. AI model setup instructions will follow during integration.
6. Configuration
After cloning, run the following from the project root to create a local configuration file if one does not already exist.
if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
}
Replace credential placeholders with locally generated values. Keep .env out of Git and use dummy values in .env.example.
Variable	Purpose
APP_NAME, APP_VERSION	Service identity and version
APP_ENV, DEBUG	Runtime environment and debugging
FRONTEND_URL	Allowed frontend origin
BACKEND_PORT	Intended API port. The command below uses Uvicorn's default port 8000
POSTGRES_USER, POSTGRES_PASSWORD	Planned database credentials
POSTGRES_DB, POSTGRES_HOST, POSTGRES_PORT	Planned database connection settings
JWT_SECRET, JWT_ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES	Planned authentication settings
LLM_PROVIDER, OLLAMA_BASE_URL, LLM_MODEL	Planned AI provider and model settings
SYNTHETIC_EMAIL_COUNT, RANDOM_SEED	Reserved for pipeline integration. The current standalone generator fixes the count at 3,000 and reads its seed from --seed
7. Run Locally
Clone the repository and create a virtual environment.
git clone https://github.com/Gengarr27/ubi-ec27-35-phishguard.git
Set-Location ubi-ec27-35-phishguard
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip check
Complete the configuration in Section 6, then generate the data and start the backend.
python pipelines/generators/generate_emails.py --seed 42
python -m uvicorn backend.app.main:app --reload
Service	URL
Backend	http://127.0.0.1:8000
Health check	http://127.0.0.1:8000/health
Swagger UI	http://127.0.0.1:8000/docs
ReDoc	http://127.0.0.1:8000/redoc
The health endpoint currently checks the API process. Press Ctrl+C to stop Uvicorn before running tests in the same terminal.
8. Tests and CI
Run the full test suite and measure combined coverage. The second command checks the assignment's 60% backend minimum independently.
python -m pytest tests -v --cov=backend --cov=pipelines --cov-report=term-missing --cov-fail-under=60
python -m coverage report --include="backend/*" --fail-under=60
Run linting and formatting checks.
python -m ruff check backend pipelines tests
python -m ruff format --check backend pipelines tests
Latest local results
Metric	Result
Backend tests passed	7/7
Generator tests passed	12/12
Total tests passed	19/19
Failed tests	0
Backend line coverage	100%
Generator line coverage	83%
Combined line coverage	90.53%
Required minimum backend coverage	60%
Ruff lint errors	0
Generator tests cover counts, unique IDs, field presence, reserved email and URL domains, hash format, campaign sizes, seeded reproducibility, label separation and timestamps. The local run produced one Starlette test client deprecation warning concerning HTTPX.
Continuous integration
The [GitHub Actions workflow](.github/workflows/ci.yml) runs on pushes and pull requests and supports manual runs. The initial backend workflow passed. The expanded workflow adds pipeline linting, generator execution, combined coverage and a separate backend coverage check. Its GitHub run is pending verification.
9. Deployment
The planned local Docker Compose deployment includes the Angular frontend, FastAPI backend, PostgreSQL with pgvector and a pipeline runner, with local AI model integration. The current development commands are in Section 7. Clean-clone Docker startup has yet to be verified.
10. RAG Evaluation Results
The planned retrieval-augmented generation (RAG) assistant will use a phishing response playbook, escalation matrix and user communication templates.
Metric	Target	Result
Evaluation questions	At least 15	Pending
Unanswerable questions	At least 3	Pending
Retrieval hit rate at k	Measure and report	Pending
Answer correctness	Measure and report	Pending
Unsupported questions declined	100%	Pending
11. Screenshots
Application screenshots will be maintained in docs/screenshots/.
12. Acknowledgements and AI Assistance
Tool	Assistance
ChatGPT	Architecture guidance, FastAPI scaffolding, synthetic generator implementation, automated tests, debugging, CI configuration and README drafting
The backend and generator have been tested locally with Pytest and checked with Ruff. The current dataset is generated locally without external downloads.
13. Known Limitations
- The generator uses predictable subject and domain patterns. These may make classification and clustering easier than they would be on more varied data.
- The generator tests exercise the in-memory records. Automated verification of the saved JSON files and a repository-wide indicator scan are pending.
- Database integration, the Angular dashboard, RAG and the response workflow are pending.
- The integrated Docker Compose deployment and frontend CI checks are pending.
- All containment actions will remain simulated and require SOC lead approval. The application is intended for synthetic-data demonstrations.