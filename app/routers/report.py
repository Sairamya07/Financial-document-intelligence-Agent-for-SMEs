from fastapi import APIRouter, Depends, BackgroundTasks, HTTPException, status
from sqlalchemy.orm import Session
import logging

from app.database.db import get_db, SessionLocal
from app.models.models import Report
from app.agents.orchestrator_agent import OrchestratorAgent
from app.routers.auth import get_current_user

logger = logging.getLogger("finance_agent")
router = APIRouter(dependencies=[Depends(get_current_user)])


def run_orchestrator_background(document_id: int):
    # Obtain a fresh database session for the background thread context
    db = SessionLocal()
    try:
        orchestrator = OrchestratorAgent(db)
        orchestrator.run_analysis(document_id)
    except Exception as e:
        logger.error(f"Background analysis task failed for document {document_id}: {e}")
    finally:
        db.close()

@router.post("/analyze/{document_id}", status_code=status.HTTP_202_ACCEPTED, tags=["Reports"], summary="Start AI analysis")
def analyze_document(document_id: int, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """
    Triggers the Agentic AI analysis sequence on a parsed document in the background.
    """
    # 1. Register report row as pending or running
    report = db.query(Report).filter(Report.document_id == document_id).first()
    if not report:
        report = Report(document_id=document_id, status="Pending")
        db.add(report)
        db.commit()
    else:
        report.status = "Pending"
        db.commit()
        
    # 2. Add task to background thread coordinator
    background_tasks.add_task(run_orchestrator_background, document_id)
    return {"status": "Pending", "message": "Background analysis task queued."}

@router.get("/report/{document_id}", tags=["Reports"], summary="Retrieve generated report")
def get_report(document_id: int, db: Session = Depends(get_db)):
    """
    Returns the complete analysis JSON report structure stored in database.
    """
    report = db.query(Report).filter(Report.document_id == document_id).first()
    if not report or report.status != "Completed":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Report calculations not finished yet or failed for Document ID {document_id}."
        )
    return report.to_dict()

@router.get("/report/{document_id}/status", tags=["Reports"], summary="Check report progress status")
def get_report_status(document_id: int, db: Session = Depends(get_db)):
    """
    Returns the current execution status (Pending, Running, Completed, Failed).
    """
    report = db.query(Report).filter(Report.document_id == document_id).first()
    if not report:
        return {"status": "Not Started"}
    return {"status": report.status}

from pydantic import BaseModel
class ChatRequest(BaseModel):
    message: str

@router.post("/report/{document_id}/chat", tags=["Reports"], summary="Query document using AI Chatbot")
def chat_with_document(document_id: int, payload: ChatRequest, db: Session = Depends(get_db)):
    from app.models.models import Document, FinancialData
    import logging
    import json

    user_question = payload.message
    intent_detected = "Generic Search"
    retrieved_text_length = 0
    retrieved_chunks = []
    selected_answer = None

    try:
        # Step 1: Check whether a financial document has been uploaded.
        if document_id == 0 or db.query(Document).count() == 0:
            selected_answer = "Please upload a financial document first."
            logger.info(f"DEBUG CHAT: Question: {user_question} | Intent: {intent_detected} | Doc ID: {document_id} | Text Len: 0 | Answer: {selected_answer}")
            return {"answer": selected_answer}

        doc = db.query(Document).filter(Document.id == document_id).first()
        if not doc:
            selected_answer = "Please upload a financial document first."
            logger.info(f"DEBUG CHAT: Question: {user_question} | Intent: {intent_detected} | Doc ID: {document_id} | Text Len: 0 | Answer: {selected_answer}")
            return {"answer": selected_answer}

        # Step 2: Load the extracted text, tables and metadata for the uploaded document
        import os
        from app.services.document_service import DocumentService
        from app.parsers.pipeline import ParsingPipeline, parse_number_string

        upload_dir = DocumentService.get_upload_dir()
        target_path = os.path.join(upload_dir, doc.stored_filename)
        parsed_results = ParsingPipeline.parse_document(target_path, doc.id, doc.original_filename)

        pages = parsed_results.get("pages", [])
        all_text = "\n".join([page.get("text", "") for page in pages])
        retrieved_text_length = len(all_text)
        retrieved_chunks = [page.get("text", "")[:300] for page in pages]

        # Fetch report analysis JSON
        report = db.query(Report).filter(Report.document_id == document_id).first()
        analysis_data = {}
        if report and report.analysis_json:
            try:
                analysis_data = json.loads(report.analysis_json)
            except Exception:
                pass

        # Helper to format currency values to Indian style or normal style
        def format_rupees(val):
            try:
                val_int = int(float(val))
                val_str = str(abs(val_int))
                if len(val_str) <= 3:
                    res = val_str
                else:
                    last_three = val_str[-3:]
                    other_parts = val_str[:-3]
                    formatted = ""
                    while len(other_parts) > 0:
                        if len(other_parts) > 2:
                            formatted = "," + other_parts[-2:] + formatted
                            other_parts = other_parts[:-2]
                        else:
                            formatted = other_parts + formatted
                            other_parts = ""
                    res = f"{formatted},{last_three}"
                if val_int < 0:
                    return f"-₹{res}"
                return f"₹{res}"
            except Exception:
                return f"₹{val}"

        q = user_question.strip(" ?,.!:;()\"'").lower()
        financial_values = parsed_results.get("financial_values", [])
        greetings_map = {
            "hi": "Hello! 👋 Welcome to the AI Financial Assistant. How can I help you with your uploaded financial document today?",
            "hello": "Hi! 😊 Please ask me anything about your uploaded financial document.",
            "good morning": "Good Morning! ☀️ I'm ready to help you analyze your uploaded financial document.",
            "good afternoon": "Good Afternoon! 😊 How may I assist you?",
            "good evening": "Good Evening! 🌙 Ask me any question about your uploaded financial document.",
            "bye": "Goodbye! 👋 Have a great day.",
            "thank you": "You're welcome! 😊 Happy to help.",
            "thanks": "Anytime! Let me know if you need more help with your financial document."
        }

        if q in greetings_map:
            intent_detected = "Greeting"
            selected_answer = greetings_map[q]
            logger.info(f"DEBUG CHAT: Question: {user_question} | Intent: {intent_detected} | Answer: {selected_answer}")
            return {"answer": selected_answer}

        # 2. Intent Detection: Out-of-domain questions
        financial_keywords = [
            "revenue", "sales", "turnover", "income", "earnings",
            "expense", "expenses", "spend", "spending", "cost", "costs", "opex", "deduction", "deductions",
            "profit", "loss", "margin", "ebitda", "gross profit", "net profit",
            "cash", "cash flow", "cashflow", "cashflows", "bank", "statement",
            "transaction", "transactions", "ledger", "entry", "entries",
            "gap", "gaps", "missing", "gap detection",
            "status", "health", "position", "condition", "financial status",
            "risk", "risks", "threat", "threats", "forward looking", "forward-looking",
            "tax", "taxes", "liability", "liabilities", "asset", "assets", "debt", "equity",
            "summary", "summarize", "overview", "report", "document", "financial",
            "ratio", "ratios", "liquidity", "solvency", "monthly summary", "document summary"
        ]

        is_financial = any(fk in q for fk in financial_keywords)

        if not is_financial:
            intent_detected = "Out-of-domain questions"
            selected_answer = "I can answer only questions related to the uploaded financial document."
            logger.info(f"DEBUG CHAT: Question: {user_question} | Intent: {intent_detected} | Answer: {selected_answer}")
            return {"answer": selected_answer}

        # 3. Intent Detection: Financial-document questions
        intent_detected = "Financial-document questions"

        # Define mapped intents
        current_status_keywords = [
            "current financial status", "current financial position", "financial summary",
            "company overview", "financial health", "current status", "business status",
            "revenue summary", "profit summary", "income summary", "business overview",
            "summarize this document", "details about the financial document"
        ]

        gap_keywords = [
            "gap detection", "financial gaps", "missing financial data", "detected gaps",
            "missing records", "risk analysis", "weaknesses", "compliance gaps", "audit gaps",
            "financial risks"
        ]

        forward_keywords = [
            "forward looking", "future risks", "financial forecast", "upcoming risks",
            "forward analysis", "business outlook", "future financial status", "forward looking flags"
        ]

        if any(kw in q for kw in current_status_keywords):
            summary_txt = analysis_data.get("executive_summary") or analysis_data.get("current_state", {}).get("summary")
            if summary_txt:
                selected_answer = f"Current Financial Status\n\n{summary_txt}\n\nSource:\nGenerated Financial Report"
            else:
                summary_parts = []
                for f in financial_values:
                    if f["field_name"] in ["Revenue", "Net Profit", "Operating Expenses"] and f["field_value"] is not None:
                        summary_parts.append(f"{f['field_name']}: {format_rupees(f['field_value'])}")
                if summary_parts:
                    selected_answer = f"Current Financial Status\n\n" + ", ".join(summary_parts) + f"\n\nSource:\nPage 1"

        elif any(kw in q for kw in gap_keywords):
            gaps = analysis_data.get("gap_detection", {}).get("gaps", [])
            if gaps:
                lines = ["Gap Detection\n"]
                for g in gaps:
                    lines.append(f"• {g['item']}: {g['importance']}\n  Blocked Decision: {g['blocked_decision']}")
                lines.append("\nSource:\nGap Detection Analysis")
                selected_answer = "\n".join(lines).strip()
            else:
                selected_answer = "No financial gaps were detected in the uploaded financial document.\n\nSource:\nGap Detection Analysis"

        elif any(kw in q for kw in forward_keywords):
            flags = analysis_data.get("forward_flags", {}).get("flags", [])
            if flags:
                lines = ["Forward Looking Risk Flags\n"]
                for f in flags:
                    lines.append(f"• {f['flag']}: {f['description']}\n  Evidence: {f.get('evidence', {}).get('reason', '')}")
                lines.append("\nSource:\nForward Looking Analysis")
                selected_answer = "\n".join(lines).strip()
            else:
                forecasts = analysis_data.get("forecasts", [])
                if forecasts:
                    lines = ["Financial Forecasts\n"]
                    for f in forecasts:
                        lines.append(f"• {f.get('period', 'Future')}: Revenue Forecast {format_rupees(f.get('forecasted_revenue'))}")
                    lines.append("\nSource:\nFinancial Forecasts")
                    selected_answer = "\n".join(lines).strip()

        elif "recommendations" in q:
            recs = analysis_data.get("health_reasons", [])
            if recs:
                lines = ["Recommendations:\n"]
                for r in recs:
                    lines.append(f"• {r}")
                lines.append("\nSource:\nFinancial Health Analysis")
                selected_answer = "\n".join(lines).strip()

        # Search direct metrics
        if not selected_answer:
            if any(w in q for w in ["revenue", "sales", "turnover", "income"]):
                found = None
                for f in financial_values:
                    if f["field_name"] in ["Revenue", "Sales"] and f["field_value"] is not None:
                        found = f
                        break
                if found:
                    src = "Source:\n"
                    if found.get("sheet_name"):
                        src += f"Sheet: {found['sheet_name']}\n"
                    src += f"Page {found.get('page_number') or 1}"
                    selected_answer = f"Total Revenue:\n{format_rupees(found['field_value'])}\n\n{src}"

            elif any(w in q for w in ["expenses", "expense", "spend"]):
                expense_categories = []
                for page in pages:
                    page_num = page.get("page_number", 1)
                    sheet_name = page.get("sheet_name")
                    tables = page.get("tables", [])
                    for table in tables:
                        for row in table:
                            if len(row) >= 2:
                                name = str(row[0]).strip()
                                val_str = str(row[1]).strip()
                                name_lower = name.lower()
                                keywords = ["salary", "salaries", "rent", "utility", "utilities", "marketing", "advertising", "travel", "office", "admin", "electricity", "insurance"]
                                if any(k in name_lower for k in keywords) and not any(x in name_lower for x in ["total", "net", "gross", "operating"]):
                                    val = parse_number_string(val_str)
                                    if val is not None and val > 0:
                                        expense_categories.append({
                                            "name": name,
                                            "value": val,
                                            "sheet_name": sheet_name,
                                            "page_number": page_num
                                        })
                seen = set()
                unique_expenses = []
                for e in expense_categories:
                    key = (e["name"].lower(), e["value"])
                    if key not in seen:
                        seen.add(key)
                        unique_expenses.append(e)

                if unique_expenses:
                    lines = ["Operating Expenses\n"]
                    for e in unique_expenses:
                        lines.append(f"• {e['name']}: {format_rupees(e['value'])}")
                    lines.append("\nSource:")
                    sources = []
                    for e in unique_expenses:
                        src_str = ""
                        if e["sheet_name"]:
                            src_str += f"Sheet: {e['sheet_name']}\n"
                        src_str += f"Page {e['page_number']}"
                        if src_str not in sources:
                            sources.append(src_str)
                    lines.append("\n".join(sources[:2]))
                    selected_answer = "\n".join(lines).strip()
                else:
                    found = None
                    for f in financial_values:
                        if f["field_name"] == "Operating Expenses" and f["field_value"] is not None:
                            found = f
                            break
                    if found:
                        src = "Source:\n"
                        if found.get("sheet_name"):
                            src += f"Sheet: {found['sheet_name']}\n"
                        src += f"Page {found.get('page_number') or 1}"
                        selected_answer = f"Operating Expenses:\n{format_rupees(found['field_value'])}\n\n{src}"

            elif any(w in q for w in ["profit", "loss", "net profit", "gross profit"]):
                found = None
                for f in financial_values:
                    if f["field_name"] in ["Net Profit", "Gross Profit"] and f["field_value"] is not None:
                        found = f
                        break
                if found:
                    label = "Net Profit" if found["field_name"] == "Net Profit" else "Gross Profit"
                    src = "Source:\n"
                    if found.get("sheet_name"):
                        src += f"Sheet: {found['sheet_name']}\n"
                    src += f"Page {found.get('page_number') or 1}"
                    selected_answer = f"{label}:\n{format_rupees(found['field_value'])}\n\n{src}"

            elif any(w in q for w in ["assets", "liabilities", "cash"]):
                matching_keys = []
                if "assets" in q:
                    matching_keys = ["Assets", "Current Assets", "Fixed Assets"]
                elif "liabilities" in q:
                    matching_keys = ["Liabilities", "Current Liabilities"]
                elif "cash" in q:
                    matching_keys = ["Cash", "Bank Balance"]

                found = None
                for f in financial_values:
                    if f["field_name"] in matching_keys and f["field_value"] is not None:
                        found = f
                        break
                if found:
                    src = "Source:\n"
                    if found.get("sheet_name"):
                        src += f"Sheet: {found['sheet_name']}\n"
                    src += f"Page {found.get('page_number') or 1}"
                    selected_answer = f"{found['field_name']}:\n{format_rupees(found['field_value'])}\n\n{src}"

        # Fallback text scanner
        if not selected_answer:
            best_line = None
            best_score = 0
            best_page = 1
            best_sheet = None
            query_words = [w.strip("?,.:;\"'") for w in q.split() if len(w) > 3]

            for page in pages:
                text = page.get("text", "")
                lines = text.split("\n")
                for line in lines:
                    score = sum(1 for w in query_words if w in line.lower())
                    if score > best_score:
                        best_score = score
                        best_line = line.strip()
                        best_page = page.get("page_number")
                        best_sheet = page.get("sheet_name")

            if best_score >= 2 and best_line:
                src = "Source:\n"
                if best_sheet:
                    src += f"Sheet: {best_sheet}\n"
                src += f"Page {best_page}"
                selected_answer = f"{best_line}\n\n{src}"

        if not selected_answer:
            selected_answer = "I couldn't find that information in the uploaded financial document."

        logger.info(
            f"DEBUG CHAT: Question: {user_question} | Intent: {intent_detected} | "
            f"Doc ID: {document_id} | Text Len: {retrieved_text_length} | "
            f"Chunks: {len(retrieved_chunks)} | Answer: {selected_answer}"
        )
        return {"answer": selected_answer}

    except Exception as e:
        logger.error(
            f"DEBUG CHAT ERROR: Question: {user_question} | Intent: {intent_detected} | "
            f"Doc ID: {document_id} | Exception: {e}", exc_info=True
        )
        raise HTTPException(
            status_code=500,
            detail="Unable to process your request. Please try again."
        )
