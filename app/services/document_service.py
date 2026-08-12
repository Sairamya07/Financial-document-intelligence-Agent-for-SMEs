import os
import uuid
import logging
from datetime import datetime
from typing import List, Optional, Tuple, Dict, Any
from fastapi import UploadFile, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import desc, asc

from app.models.models import Document, FinancialData
from app.schemas.schemas import DocumentResponse
from app.utils.helpers import validate_file_metadata, sanitize_filename
from app.config.config import settings
from app.parsers.pipeline import ParsingPipeline

logger = logging.getLogger("finance_agent")

class DocumentService:
    @staticmethod
    def get_upload_dir() -> str:
        upload_dir = settings.UPLOAD_DIRECTORY or "uploads"
        os.makedirs(upload_dir, exist_ok=True)
        return upload_dir

    @classmethod
    async def upload_document(cls, file: UploadFile, db: Session) -> Document:
        # Seek size check
        try:
            file.file.seek(0, 2)
            file_size = file.file.tell()
            file.file.seek(0)
        except Exception as e:
            logger.error(f"Error checking file properties: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Unable to verify uploaded file bytes stream metadata."
            )

        # 1. Validate file format criteria
        is_val, err_msg = validate_file_metadata(file.filename, file.content_type, file_size)
        if not is_val:
            logger.warning(f"Validation rejection for file {file.filename}: {err_msg}")
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=err_msg)

        original_name = file.filename
        _, ext = os.path.splitext(original_name)
        ext = ext.lower()

        # 2. Prevent duplicate files upload
        existing = db.query(Document).filter(Document.original_filename == original_name).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Duplicate filename error: '{original_name}' has already been uploaded."
            )

        # 3. Generate stored name
        clean_name = sanitize_filename(original_name)
        base_part, ext_part = os.path.splitext(clean_name)
        unique_prefix = uuid.uuid4().hex[:12]
        stored_name = f"{unique_prefix}_{base_part}{ext_part}"

        upload_dir = cls.get_upload_dir()
        target_path = os.path.join(upload_dir, stored_name)

        # 4. Save upload stream onto disk
        try:
            import shutil
            with open(target_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
        except Exception as e:
            logger.error(f"Error transferring file copy: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Unable to save file block payload."
            )

        # 5. Insert primary document record
        db_doc = Document(
            original_filename=original_name,
            stored_filename=stored_name,
            extension=ext,
            mime_type=file.content_type or "application/octet-stream",
            size=file_size,
            status="uploaded",
            processing_status="pending",
            uploaded_at=datetime.utcnow(),
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )

        try:
            db.add(db_doc)
            db.commit()
            db.refresh(db_doc)
        except Exception as e:
            logger.error(f"Database insertion failed: {e}")
            if os.path.exists(target_path):
                os.remove(target_path)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Unable to register document metadata in database."
            )

        # 6. Parse document and extract financial fields
        logger.info(f"Parsing started for {original_name}")
        parser_name = "PDFParser" if ext == ".pdf" else "CSVParser" if ext == ".csv" else "ExcelParser"
        logger.info(f"Parser used: {parser_name}")

        try:
            parsed_results = ParsingPipeline.parse_document(target_path, db_doc.id, original_name)
            
            # Log metrics info
            pages_count = len(parsed_results.get("pages", []))
            logger.info(f"Pages processed: {pages_count}")
            
            if ext == ".csv" and pages_count > 0:
                first_page = parsed_results["pages"][0]
                tables = first_page.get("tables", [])
                if tables:
                    logger.info(f"Rows processed: {len(tables[0]) - 1}") # Less headers

            # Write financial entries
            for f in parsed_results.get("financial_values", []):
                db_val = FinancialData(
                    document_id=db_doc.id,
                    field_name=f["field_name"],
                    field_value=f["field_value"],
                    unit=f["unit"],
                    currency=f["currency"],
                    source_document=f["source_document"],
                    page_number=f["page_number"],
                    sheet_name=f["sheet_name"],
                    confidence=f["confidence"],
                    created_at=datetime.utcnow()
                )
                db.add(db_val)

            db_doc.processing_status = "completed"
            db.commit()
            db.refresh(db_doc)
            logger.info(f"Parsing completed for {original_name}")

            # Auto-trigger Agentic AI Analysis Workflow in the background immediately
            import threading
            from app.database.db import SessionLocal
            from app.models.models import Report

            # Initialize report status row
            report_row = db.query(Report).filter(Report.document_id == db_doc.id).first()
            if not report_row:
                report_row = Report(document_id=db_doc.id, status="Pending")
                db.add(report_row)
                db.commit()

            def run_analysis_daemon(doc_id: int):
                logger.info(f"Daemon Thread: Auto-analysis starting for Document ID: {doc_id}")
                thread_db = SessionLocal()
                try:
                    from app.agents.orchestrator_agent import OrchestratorAgent
                    orchestrator = OrchestratorAgent(thread_db)
                    orchestrator.run_analysis(doc_id)
                except Exception as ex:
                    logger.error(f"Daemon Thread: Auto-analysis failed for Document ID {doc_id}: {ex}")
                finally:
                    thread_db.close()

            t = threading.Thread(target=run_analysis_daemon, args=(db_doc.id,), daemon=True)
            t.start()
            logger.info(f"Daemon Thread: Auto-analysis spawned for Document ID: {db_doc.id}")

        except Exception as e:
            logger.error(f"Parsing failed for {original_name}: {e}")
            db_doc.processing_status = "failed"
            db.commit()
            # Clean up cataloged trace if fatal parsing corrupted file issues arise
            if os.path.exists(target_path):
                os.remove(target_path)
            db.delete(db_doc)
            db.commit()
            raise e

        return db_doc

    @classmethod
    def get_document_details(cls, document_id: int, db: Session) -> Document:
        doc = db.query(Document).filter(Document.id == document_id).first()
        if not doc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Document with ID {document_id} was not found."
            )
        return doc

    @classmethod
    def delete_document(cls, document_id: int, db: Session) -> Dict[str, str]:
        doc = cls.get_document_details(document_id, db)

        # Clear physical file
        upload_dir = cls.get_upload_dir()
        target_path = os.path.join(upload_dir, doc.stored_filename)
        try:
            if os.path.exists(target_path):
                os.remove(target_path)
        except Exception as e:
            logger.error(f"Disk deletion error: {e}")

        # Delete database row cascade clears matches
        try:
            db.delete(doc)
            db.commit()
        except Exception as e:
            logger.error(f"DB deletion error: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Unable to delete database tracking record."
            )

        logger.info(f"Successfully deleted document: {doc.stored_filename} [ID: {document_id}]")
        return {"success": "true", "message": f"Document ID {document_id} has been completely deleted."}

    @classmethod
    def fetch_documents(
        cls,
        db: Session,
        page: int = 1,
        limit: int = 20,
        sort_by: str = "uploaded_at",
        sort_order: str = "desc",
        original_filename: Optional[str] = None,
        extension: Optional[str] = None,
        status_filter: Optional[str] = None,
        processing_status: Optional[str] = None
    ) -> Tuple[List[Document], int]:
        query = db.query(Document)

        # Filters
        if original_filename:
            query = query.filter(Document.original_filename.ilike(f"%{original_filename}%"))
        if extension:
            ext_check = extension if extension.startswith(".") else f".{extension}"
            query = query.filter(Document.extension == ext_check.lower())
        if status_filter:
            query = query.filter(Document.status == status_filter)
        if processing_status:
            query = query.filter(Document.processing_status == processing_status)

        # Sorting attrs
        sort_attr = getattr(Document, sort_by, Document.uploaded_at)
        if sort_order.lower() == "desc":
            query = query.order_by(desc(sort_attr))
        else:
            query = query.order_by(asc(sort_attr))

        # Pagination
        total = query.count()
        offset = (page - 1) * limit
        results = query.offset(offset).limit(limit).all()

        return results, total

    @classmethod
    def get_parsed_document(cls, document_id: int, db: Session) -> Dict[str, Any]:
        """
        Reads document logs, executes parser on-the-fly to reconstruct text and tables grids,
        and retrieves exact financial values from database.
        """
        doc = cls.get_document_details(document_id, db)
        upload_dir = cls.get_upload_dir()
        target_path = os.path.join(upload_dir, doc.stored_filename)

        # Parse text/tables properties on-the-fly
        parsed_results = ParsingPipeline.parse_document(target_path, doc.id, doc.original_filename)

        # Get values
        entries = db.query(FinancialData).filter(FinancialData.document_id == document_id).all()

        return {
            "document_id": doc.id,
            "document_name": doc.original_filename,
            "document_type": doc.extension.upper()[1:] if doc.extension else "UNKNOWN",
            "pages": parsed_results.get("pages", []),
            "metadata": {
                "uploaded_at": doc.uploaded_at.isoformat() if doc.uploaded_at else "",
                "file_size": f"{doc.size / 1024:.1f} KB",
                "extension": doc.extension
            },
            "financial_values": entries
        }

    @classmethod
    def generate_placeholder_report(cls, document_id: int, db: Session) -> Dict[str, Any]:
        cls.get_document_details(document_id, db)
        return {
            "document_id": document_id,
            "status": "Pending Analysis",
            "current_state": [],
            "gap_detection": [],
            "forward_flags": []
        }
