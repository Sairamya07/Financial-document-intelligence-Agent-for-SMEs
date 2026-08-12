# Judge Q&A Preparation: Financial Document Intelligence Agent

This document lists the most challenging and probable questions that hackathon judges are likely to ask, along with comprehensive, clear, and high-impact answers.

---

### Q1: Why use Agentic AI instead of a standard LLM chatbot interface?
- **Answer**: 
  - **No Complex Prompting Required**: SME business owners do not know how to construct complex financial prompts. A simple query bar shifts the burden of auditing to the user.
  - **Structured Workflow Automation**: Agentic AI divides the auditing problem into distinct sub-tasks: margin calculation, gap assessment, and long-term risk checking.
  - **Proactive Auditing**: Sub-agents run automatically immediately after upload without human intervention, presenting consolidated warnings.

---

### Q2: How do you prevent LLM hallucinations, especially with sensitive financial figures?
- **Answer**:
  - **Grounded Pipeline Isolation**: Calculations (such as liquidity ratios, profit margins, and debt ratios) are performed programmatically by Python code rather than LLM text generation. The AI reads these precise values to write the summaries.
  - **Reference Context Injection**: LLMs are prompted with extremely strict system boundaries, restricting them only to the extracted Pydantic-validated structures database.
  - **Deterministic Rule Fallbacks**: If the OpenAI service is slow, disconnected, or blocked, our classes naturally switch to mathematical rule engines that construct standard templates dynamically without any LLM requests.

---

### Q3: How is data or evidence traceability implemented?
- **Answer**:
  - **Coordinate Tracking**: During parsing (Excel, PDF, or CSV), records are saved in the `financial_data` table alongside their source coordinate keys:
    - PDF: `page_number` and source line text content.
    - Excel: `sheet_name` and cell index.
    - CSV: `file_row_index`.
  - **Traceability Card**: In the web UI, observations on the dashboard include an evidence card showing the exact file name, page, and extraction confidence. Clicking it displays the source context.

---

### Q4: How does the agent handle missing data or incomplete sheets?
- **Answer**:
  - **Structural Auditing**: The **Gap Detection Agent** checks for the presence of essential financial segments.
  - **Missing Segment Flags**: If the system detects Accounts Payable records, it verifies if Accounts Receivable values exist. If they are missing, it flags a "Medium" severity gap stating a Balance Sheet segment is incomplete.
  - **Safe Ratio Computes**: Ratios (like current assets to liabilities) handle zero divisions smoothly, displaying clear warning notes instead of throwing runtime errors.

---

### Q5: Why FastAPI for the backend architecture?
- **Answer**:
  - **Speed**: Built on Starlette and Pydantic, FastAPI is one of the fastest Python web frameworks available.
  - **Asynchronous Contexts**: Its compatibility with standard python async uvicorn sockets lets us handle uploads concurrently while routing tasks to backend threads cleanly.
  - **Interactive OpenAPIs panel**: Generates Swagger documentation under `/docs` automatically, allowing judges to test request/response structures instantly.

---

### Q6: Why React + TypeScript for the frontend dashboard?
- **Answer**:
  - **Type Safety**: TypeScript prevents runtime component breaks by enforcing JSON response typing.
  - **State-driven Responsiveness**: Responsive charts (Recharts) and collapsible accordion panels load instantly because React only re-draws updated DOM structures when upload state events changes.
  - **Component Isolation**: The modularity of React enables a clean dashboard layout, separating the Radial Health Gauge and upload dropzones.

---

### Q7: If you were to scale this to a production startup next week, how would you design the architecture?
- **Answer**:
  - **Celery + Redis Task Queue**: Migrate thread workers to a dedicated Celery task layer to handle processing workloads asynchronously.
  - **PostgreSQL Database Storage**: Replace Sqlite with PostgreSQL in AWS RDS or Google Cloud SQL to handle multi-tenant queries.
  - **Tesseract/AWS Textract OCR**: Mount a scalable OCR server container to parse hand-scanned or photographed invoice sheets.
  - **Vector Database + RAG**: Store parsed reports in Pinecone or Milvus to allow natural language search across thousands of pages.
