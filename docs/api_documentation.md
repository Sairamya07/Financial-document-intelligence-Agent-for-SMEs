# API Documentation Reference: Financial Document Intelligence Agent

This reference outlines all endpoints exposed by the FastAPI backend server under the custom `/api/` path.

---

## 1. Health Status check
Tests server uptime state and tests SQLite dialect connectivity rules.

- **URL**: `/api/health`
- **Method**: `GET`
- **Query Parameters**: None
- **Request Headers**: None
- **Response Schema** (`200 OK`):
  ```json
  {
    "status": "healthy",
    "service": "Financial Document Intelligence Agent",
    "version": "1.0.0"
  }
  ```
- **Error Codes**:
  - `500 Internal Server Error`: SQLite driver locks or general operational block.

---

## 2. Ingest Document File
Accepts multi-part file uploads (CSV, Excel sheets, PDFs) and triggers db metadata creation.

- **URL**: `/api/upload`
- **Method**: `POST`
- **Content-Type**: `multipart/form-data`
- **Form Parameters**:
  - `file`: Raw binary stream payload.
- **Response Schema** (`201 Created`):
  ```json
  {
    "id": 4,
    "original_filename": "q1_ledger.csv",
    "stored_filename": "171928424_q1_ledger.csv",
    "extension": "csv",
    "mime_type": "text/csv",
    "size": 24083,
    "status": "uploaded",
    "created_at": "2026-07-31T22:00:00.12456"
  }
  ```
- **Error Codes**:
  - `400 Bad Request`: Disallowed type extension (e.g. `.exe`, `.png`), empty stream payload, or corrupt boundary headers.
  - `500 Internal Server Error`: Disk write privileges permission conflict.

---

## 3. List Ingested Records
Lists historical records cataloged in SQLite database storage.

- **URL**: `/api/documents`
- **Method**: `GET`
- **Query Parameters**: None
- **Response Schema** (`200 OK`):
  ```json
  [
    {
      "id": 1,
      "original_filename": "balance_sheet_2026.xlsx",
      "stored_filename": "171928399_balance_sheet_2026.xlsx",
      "extension": "xlsx",
      "mime_type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
      "size": 45192,
      "status": "completed",
      "created_at": "2026-07-31T21:40:00"
    }
  ]
  ```

---

## 4. Delete Ingested Document
Deletes document log from database and initiates a cascading delete on linked `FinancialData` and `Report` rows, then unlinks the raw physical asset from the disk storage.

- **URL**: `/api/documents/{id}`
- **Method**: `DELETE`
- **URL Parameters**:
  - `id` (integer, required): Target document database primary index reference.
- **Response Schema** (`200 OK`):
  ```json
  {
    "status": "success",
    "message": "Document 1 successfully deleted from catalog and memory filesystem."
  }
  ```
- **Error Codes**:
  - `404 Not Found`: Target integer ID does not map to any active catalog log row.

---

## 5. Fetch Parsing/Analysis Status
Fetches the daemon analyzing worker lifecycle status indicators.

- **URL**: `/api/report/{id}/status`
- **Method**: `GET`
- **URL Parameters**:
  - `id` (integer, required): Document primary index key.
- **Response Schema** (`200 OK`):
  ```json
  {
    "document_id": 1,
    "status": "Completed"
  }
  ```
  *(Status matches: `"Pending" | "Analyzing" | "Completed" | "Failed"`)*

---

## 6. Retrieve Report Body
Retrieves the comprehensive analysis payload.

- **URL**: `/api/report/{id}`
- **Method**: `GET`
- **URL Parameters**:
  - `id` (integer, required): Document primary index key.
- **Response Schema** (`200 OK`):
  ```json
  {
    "id": 1,
    "document_id": 1,
    "status": "Completed",
    "analysis_json": {
      "executive_summary": "Company exhibits healthy profit metrics, but exhibits a key information deficit in Balance Sheet inventories...",
      "current_state": {
        "metrics": {
          "Revenue": 150000.0,
          "Net Profit": 50000.0,
          "Liquidity Ratio": 2.5
        },
        "notes": "Calculated Liquidity Ratio represents healthy current solvency coverage."
      },
      "gaps": [
        {
          "item": "Inventory Asset Log",
          "severity": "Medium",
          "details": "Asset inventories missing from sheets tables."
        }
      ],
      "flags": [
        {
          "type": "Leverage Warning",
          "level": "Low",
          "details": "Long term liabilities represent 35% of total capital structure."
        }
      ]
    },
    "generated_at": "2026-07-31T21:40:02"
  }
  ```
- **Error Codes**:
  - `404 Not Found`: Target report doesn't exist for the document yet.

---

## 7. Trigger Parsing & Analysis Task (Rest endpoint)
Allows manually queuing or restarting background worker threads on a given document upload record.

- **URL**: `/api/analyze/{id}`
- **Method**: `POST`
- **URL Parameters**:
  - `id` (integer, required): Document catalog ID.
- **Response Schema** (`202 Accepted`):
  ```json
  {
    "document_id": 1,
    "status": "Analyzing",
    "message": "Background agent thread analysis job successfully scheduled."
  }
  ```
