# Financial Document Intelligence Agent

A state-of-the-art financial document parser, analyzer, and health auditing platform designed for SMEs and hackathon showcases. The platform ingests financial spreadsheets (CSV, Excel) and PDFs, processes records page-by-page, extracts metrics via regex/pipeline steps, and triggers multi-agent AI workflows to deliver an executive summary, gap analysis, and forward risk reports.

---

## Technical Stack
- **Frontend**: React, Vite, TypeScript, Tailwind CSS, Framer Motion, Recharts
- **Backend**: FastAPI, Uvicorn, SQLAlchemy, SQLite, python-multipart
- **Parsing**: Pandas, OpenPyXL, pdfplumber
- **Agents**: Custom Agentic AI sub-agents (Current State, Gap Detection, Forward Flags) with fallback rule engines and OpenAI Chat API triggers

---

## Hackathon Judging & Presentation Deliverables

To assist tech advisors, judges, and venture coaches in auditing this submission, we have consolidated our project blueprints in the following document modules:

- 📊 **Investor Pitch Deck**: [docs/pitch_deck.md](docs/pitch_deck.md) — 10-slide startup outline explaining margins, agents workflow, and product roadmaps.
- ⚙️ **Technical System Architecture**: [docs/technical_architecture.md](docs/technical_architecture.md) — Component layout diagrams, database schema maps (ERD), parsing pipelines, and thread worker details.
- 🔌 **API Documentation Reference**: [docs/api_documentation.md](docs/api_documentation.md) — REST Endpoint lists complete with query parameters, request headers, error models, and JSON schema examples.
- 📘 **SME User Guide**: [docs/user_guide.md](docs/user_guide.md) — SME manual describing document limits, dashboard gauges, filters searching, and exporting.
- 🗣️ **5-Minute Live Demo Script**: [docs/presentation_script.md](docs/presentation_script.md) — High-impact oral script optimized for live judges presentations.
- ❓ **Judge Q&A Preparation**: [docs/qa_prep.md](docs/qa_prep.md) — Strategic answers addressing model hallucinations, grounding metrics, missing files, and software scaling patterns.

---

## Directory Architecture

```
financial-document-intelligence-agent/
├── app/                  # FastAPI Backend Application
│   ├── agents/           # CurrentState, GapDetection, ForwardFlags, Orchestrator
│   ├── database/         # SQLite engine and session binding
│   ├── middleware/       # Exceptions logging & transaction performance measurement
│   ├── models/           # SQLAlchemy Declarative Models (Documents, FinancialData, Reports)
│   ├── parsers/          # CSV, Excel, PDF parsing pipeline orchestration
│   ├── routers/          # Modular endpoints (health, upload, documents, report)
│   ├── schemas/          # Pydantic validation schemas
│   ├── services/         # Orchestrator and document services (background threads)
│   ├── tests/            # Test suite (test_parsers.py, test_agents.py, test_api.py)
│   └── main.py           # Application entrypoint
│
├── web/                  # React Frontend Single Page Application
│   ├── src/
│   │   ├── components/   # Sidebar layouts, radial score gauges, cards, upload zone
│   │   ├── pages/        # Dashboard home, Report details, Ingestion workspace
│   │   ├── services/     # Axios API connection layer
│   │   └── main.tsx      # React DOM bootstrap
│   └── package.json      # Node dependency registry
│
├── docs/                 # Hackathon presentation and roadmap documentation
├── sample_data/          # Mock spreadsheets compiled for demo upload walkthroughs
├── Dockerfile.backend    # Container definition for the FastAPI application
├── Dockerfile.frontend   # Container definition for the React/Vite preview layer
├── docker-compose.yml    # Coordinates server instances & volume mounts
├── generate_mock_data.py # Mock statements generator utility
├── run_tests.py          # Unified Python unittest runner
└── requirements.txt      # Python dependencies manifest
```

---

## Installation & Launch

### Prerequisites
- Node.js 18+
- Python 3.10+
- (Optional) Docker & Docker Compose

### 1. Manual Setup & Run
Configure environment variables by setting up your `.env` (optional: add `OPENAI_API_KEY` for LLM analysis. The app falls back to rule-based analysis seamlessly):
```bash
# In Root Directory
copy .env.example .env
```

#### Backend Setup:
```bash
python -m venv venv
# Windows powershell:
.\venv\Scripts\Activate.ps1
# Mac/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

#### Frontend Setup:
```bash
cd web
npm install
cd ..
```

#### Start Applications Concurrently:
```bash
python run.py
```
This runs the frontend on [http://localhost:5173](http://localhost:5173) and backend services on [http://localhost:8000](http://localhost:8000).

---

### 2. Docker Compose Setup (Recommended for Demo)
Build and spin up the complete container environment using single port exposure bindings:
```bash
docker-compose up --build
```
- Frontend client: [http://localhost:5173](http://localhost:5173)
- API endpoint entry: [http://localhost:8000](http://localhost:8000)

---

## Verification & Testing

### 1. Run Unit & API Tests
Run the built-in standard unittest suite to check parsing logic, reasoning agents fallback metrics, and API endpoints:
```bash
python run_tests.py
```
This writes stdout/stderr trace logs directly into `test_results.txt` and exits with code 0 on success.

### 2. Compose Demo Spreadsheet Datasets
Compile mock financial statements, OpEx registers, and ledger tables in your directory for workspace testing:
```bash
python generate_mock_data.py
```
This creates:
- `sample_data/pnl_statement_2026.csv` (Revenue, sales patterns, operating margins)
- `sample_data/balance_sheet_2026.xlsx` (Multi-tab assets, accounts payable structure)
- `sample_data/opex_transactions_q1_2026.csv` (Audit logs, SaaS subscriptions list)
