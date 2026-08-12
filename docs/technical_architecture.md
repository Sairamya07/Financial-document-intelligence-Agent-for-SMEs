# Technical Architecture Documentation: Financial Document Intelligence Agent

## 1. Project Overview
The Financial Document Intelligence Agent is an end-to-end platform enabling SMEs to upload unstructured financial files (PDFs, CSVs, Excel files), parse relevant data tables page-by-page, and execute a multi-agent reasoning chain. The system categorizes P&L positions, audits balance sheet ratios, detects missing reporting layers, publishes forward risk flags, and matches all outputs back to verifiable source file coordinates.

---

## 2. Overall System Architecture
The application runs as a decoupled Web client and REST API server communicating over CORS-validated JSON payloads:

```mermaid
graph TD
    Client[React SPA Client] <-->|HTTP REST / JSON| Server[FastAPI App Instance]
    
    subgraph FastAPI Framework
        Server -->|Routes| Routers[Health, Upload, Documents, Report Routers]
        Routers -->|Operations| Service[DocumentService Orchestrator]
        Service -->|Background Job| TaskExecutor[Daemon Worker Thread]
        Service <-->|CRUD Session| DBEngine[SQLite / SQLAlchemy ORM]
    end
    
    subgraph Data & Storage Filesystem
        Service <-->|File Stash| Storage[(Local uploads/ directory)]
        DBEngine <-->|Queries| SQLiteDB[(finance.db)]
    end
```

---

## 3. Database Schema Design
The persistent SQLite layer consists of three models with cascade rules ensuring clean deletion:

```mermaid
erDiagram
    DOCUMENTS ||--o| REPORTS : "1-to-1 (CASCADE)"
    DOCUMENTS ||--o{ FINANCIAL_DATA : "1-to-many (CASCADE)"
    
    DOCUMENTS {
        int id PK
        string original_filename
        string stored_filename
        string extension
        string mime_type
        int size
        string status "uploaded | processing | completed | failed"
        datetime created_at
        datetime updated_at
    }

    FINANCIAL_DATA {
        int id PK
        int document_id FK
        string field_name "e.g., Revenue"
        float field_value
        string source_document
        int page_number
        float confidence
        datetime extracted_at
    }

    REPORTS {
        int id PK
        int document_id FK
        string status "Pending | Analyzing | Completed | Failed"
        string analysis_json "Contains executive_summary, current_state, gaps, flags"
        datetime generated_at
    }
```

- **Documents**: Retains file attributes, parsing status, and filesystem pathways.
- **FinancialData**: Contains extracted lines and float values parsed from raw ledgers, tagged with `page_number` for tracing.
- **Reports**: Tracks analysis status and contains the final JSON compiled by the agents.

---

## 4. Document Processing Pipeline
When a user uploads a spreadsheet or PDF, the ingestion pipeline structures the financial values:

```mermaid
graph LR
    Upload[Uploaded File] --> Validation{Extension Validation}
    Validation -->|.csv| CSV[CSVParser / Pandas]
    Validation -->|.xlsx / .xls| Excel[ExcelParser / OpenPyXL]
    Validation -->|.pdf| PDF[PDFParser / pdfplumber]
    
    CSV --> RegexMatcher[Regex Metric Extractor]
    Excel --> RegexMatcher
    PDF --> RegexMatcher
    
    RegexMatcher --> SchemaMapping[Pydantic Schema Validation]
    SchemaMapping --> DBInsertion[FinancialData DB Records Insertion]
```

1. **Parser Selection**: Differentiates stream structures automatically.
2. **Tabular Cleansing**: Normalizes line labels (lowercase, stripped whitespace).
3. **Regex Extraction**: Maps labels against financial aliases:
   * *Revenue*: `['revenue', 'sales', 'turnover', 'total revenue']`
   * *Net Profit*: `['net profit', 'net income', 'net earnings']`
   * *Cash*: `['cash', 'cash balance', 'cash equivalents']`
   * *Operating Expenses*: `['operating expenses', 'opex', 'total opex']`
   * *Assets*: `['current assets', 'total assets', 'cash and bank']`
   * *Liabilities*: `['current liabilities', 'total liabilities', 'accounts payable']`

---

## 5. Agentic AI Reasoning Engine
The analytical heart of the application is a multi-agent system coordinating fallbacks:

```mermaid
sequenceDiagram
    autonumber
    actor Daemon as Daemon Worker Thread
    participant Orchestrator as OrchestratorAgent
    participant CurrentState as CurrentStateAgent
    participant GapDetect as GapDetectionAgent
    participant FwdFlags as ForwardFlagsAgent
    
    Daemon ->> Orchestrator: run(document_id, original_filename, parsed_data)
    Note over Orchestrator: Initialize Agents & Report Status
    
    Orchestrator ->> CurrentState: analyze(financial_values)
    Note over CurrentState: Math calculations: liquidity ratio, debt-to-equity, profit margins
    CurrentState -->> Orchestrator: current_state JSON (metrics, notes)
    
    Orchestrator ->> GapDetect: analyze(financial_values)
    Note over GapDetect: Structure checks: matches assets against liabilities, looks for missing P&L tables
    GapDetect -->> Orchestrator: gaps JSON (list of items missing/incomplete)
    
    Orchestrator ->> FwdFlags: analyze(financial_values)
    Note over FwdFlags: Risk checks: debt vulnerabilities, cash runway depletion, operational deficits
    FwdFlags -->> Orchestrator: flags JSON (list of risk alerts & warning levels)
    
    Note over Orchestrator: Aggregate sections & generate executive summary summary
    Orchestrator ->> Daemon: final_report JSON
```

- **CurrentStateAgent**: Analyzes ratios such as `Liquidity Ratio` (Current Assets / Current Liabilities) and `Net Profit Margin` (Net Profit / Revenue).
- **GapDetectionAgent**: Checks for structural gaps (e.g., if a balance sheet lists Accounts Payable but lacks Accounts Receivable, or lists Total Assets but has no Liabilities segment).
- **ForwardFlagsAgent**: Projects cash runway and issues alarms for structural risk factors (e.g., margins dropping, liabilities outgrowing assets).

---

## 6. Folder Directory Blueprint
- `app/agents/`: Code housing specialized analytical layers and orchestrator models.
- `app/parsers/`: Ingestion classes mapping PDF/CSV/Excel streams.
- `app/routers/`: FastAPI endpoint routes bindings.
- `app/models/`: Declarative SQL representation of metadata and reports.
- `web/src/pages/`: Contains the upload layout, dashboard analytics center, and tabs reports cards.
- `web/src/components/`: Modular navigation elements (gauge visualizations and dropzone boundaries).
