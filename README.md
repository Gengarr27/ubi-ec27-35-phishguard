PhishGuard
UsefulBI Pre-Onboarding Engineering Challenge 2027
Assignment ID: UBI-EC27-35
Candidate: Aditya Anand Kavale
Domain: Cybersecurity – Security Operations

1. Overview
PhishGuard is a phishing report triage and response assistant for Security Operations Centre (SOC) analysts. Analysts need to prioritise suspicious emails, identify related reports and decide which incidents require escalation. PhishGuard aims to reduce manual investigation time while keeping the SOC lead responsible for approving simulated containment actions.

Current status — The FastAPI service, synthetic generator and Silver pipeline run locally. The pipeline enriched 14,641 indicator records from 3,000 reports. Of those reports, 800 contained at least one indicator on the synthetic blocklist. The investigation dashboard, AI assistant and approval workflow are under development.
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
The generator currently uses the Python standard library. The Silver pipeline uses Pandas to transform reports into email and indicator tables. The planned Gold layer will supply verdicts and campaigns to the API.
3. Features
Mandatory functional requirements
- [x] FR-M01 – Generate 3,000 synthetic reported emails.
- [x] FR-M02 – Extract headers, URLs, domains and attachment hashes.
- [x] FR-M03 – Implement synthetic threat intelligence and domain age data.
- [ ] FR-M04 – Generate verdict features and campaign clusters.
- [ ] FR-M05 – Implement the SOC triage dashboard.
- [ ] FR-M06 – Implement a RAG assistant with source citations.
- [ ] FR-M07 – Implement the Response Agent with SOC lead approval.
Completed infrastructure
- [x] Python environment and environment-based configuration.
- [x] FastAPI service with a health check and Swagger documentation.
- [x] Automated backend, generator, parser, Silver pipeline and threat intelligence tests.
- [x] Initial GitHub Actions workflow for backend linting, formatting and coverage.
4. Datasets
Dataset	Source	Licence	Download date	Volume
Reported emails	Project generator	N/A	N/A	3,000 reports
Evaluation labels	Same generator, keyed by message ID	N/A	N/A	3,000 entries
Threat intelligence	Seeded synthetic reference data	N/A	N/A	216 blocklist entries and 55 domain age records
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
- Silver contains parsed headers, extracted indicators and their threat intelligence matches.
- Gold will contain email_verdict_features and campaign_clusters for the API.
Silver outputs for seed 42
File	Rows	Contents
data/silver/parsed_emails.json	3,000	One record per message ID, including 2,371 messages with URLs and 899 with attachments
data/silver/indicators.json	14,641	11,371 domain records, 2,371 URLs and 899 SHA-256 records
The parser retains each indicator's source. A domain found in both the sender and reply-to fields contributes two records. The seed-42 run removed zero duplicate emails and found zero mismatched sender and reply-to domains.
FR-M03 – Synthetic threat intelligence and enrichment
File	Rows	Contents
data/reference/threat_intel.json	216	16 domains, 189 URLs and 11 SHA-256 hashes
data/reference/domain_age.json	55	Registration dates and ages as of 1 December 2026
data/silver/enriched_indicators.json	14,641	Original indicator records with match status, severity, reputation and domain age where available
The reference table contains 17 domains aged 30 days or less on the reference date. Enrichment recalculates age on each email's reporting date. For example, office.example was 1,825 days old on 1 December and 1,837 days old on 13 December.

The seed-42 run matched 3,554 indicator records across 800 distinct reports. All 216 distinct blocklist entries appeared at least once. A single report can match multiple entries or repeat the same domain in several fields. The remaining 2,200 reports had no known match. Their safety is undetermined.

The generator starts with 16 of the 24 planted campaign domains and samples URLs and hashes associated with those domains. These results describe simulated feed coverage. They do not measure real-world detection accuracy.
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
python -m pipelines.silver.silver_pipeline
python -m pipelines.generators.generate_threat_intel --seed 42
python -m pipelines.silver.enrich_indicators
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
AC-01 extraction fixtures	30/30
Silver integration tests	12/12
Threat intelligence and enrichment tests	21/21
Total tests passed	82/82
Warnings	1
Test duration	11.85 seconds
Failed tests	0
Backend line coverage	100%
Email generator line coverage	83%
Email parser line coverage	87%
Silver pipeline line coverage	99%
Threat intelligence generator line coverage	94%
Indicator enrichment line coverage	98%
Combined line coverage	93.13% (366 of 393 statements)
Required minimum backend coverage	60%
Generator tests cover counts, unique IDs, field presence, reserved email and URL domains, hash format, campaign sizes, seeded reproducibility, label separation and timestamps. The Silver tests cover missing inputs, duplicate message IDs, indicator integrity and output creation. The rerun test compares both DataFrames and both saved files byte for byte in temporary directories.

Run the extraction fixtures and integration tests separately for the runbook.
python -m pytest tests/pipelines/test_email_parser.py tests/pipelines/test_silver_pipeline.py -v
python -m pytest tests/pipelines/test_threat_intelligence.py -v
Continuous integration
The [GitHub Actions workflow](.github/workflows/ci.yml) runs on pushes and pull requests and supports manual runs. The initial backend workflow passed. The expanded workflow adds pipeline linting, generator execution, combined coverage and a separate backend coverage check. The FR-M02 push passed on GitHub. The FR-M03 results above are local. GitHub verification for this branch is pending.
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
ChatGPT	Architecture guidance, FastAPI scaffolding, synthetic generator, email parser, Silver pipeline and threat intelligence implementation, automated tests, debugging, CI configuration and README drafting
The backend, generator, parser, Silver pipeline and enrichment code have been tested locally with Pytest. The current dataset is generated locally without external downloads.
13. Known Limitations
- The generator uses predictable subject and domain patterns. These may make classification and clustering easier than they would be on more varied data.
- The generator tests exercise the in-memory records. Automated verification of saved Bronze and evaluation files and a repository-wide indicator scan are pending.
- Database integration, the Angular dashboard, RAG and the response workflow are pending.
- The integrated Docker Compose deployment and frontend CI checks are pending.
- All containment actions will remain simulated and require SOC lead approval. The application is intended for synthetic-data demonstrations.