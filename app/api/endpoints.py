import os
import re
import uuid
import shutil
import logging
from typing import List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.orm import Session
from app.database.db import get_db, engine
from app.models.models import Document
from app.schemas.schemas import DocumentResponse, HealthResponse
from app.config.config import settings

logger = logging.getLogger("finance_agent")

router = APIRouter()

@router.get("/health", response_model=HealthResponse)
def health_check(db: Session = Depends(get_db)):
    """
    Check the health of the application and database connectivity.
    """
    db_status = "healthy"
    try:
        # Simple query to verify DB connectivity
        db.execute(engine.dialect.dbapi().connect().cursor().execute("SELECT 1"))
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        db_status = "unhealthy"

    return {
        "status": "online",
        "database": db_status,
        "version": "1.0.0"
    }

@router.post("/upload", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
@router.post("/documents/upload", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """
    Upload a financial document (PDF, CSV, XLSX, etc.), validate content-type and size,
    and save cataloged metadata in SQLite.
    """
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No filename provided in upload request."
        )

    original_name = file.filename
    base_name, extension = os.path.splitext(original_name)
    extension = extension.lower()
    
    # 1. Allowed file formats validation
    allowed_extensions = {".pdf", ".csv", ".xls", ".xlsx", ".png", ".jpg", ".jpeg"}
    if extension not in allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file format '{extension}'. Allowed formats: {', '.join(allowed_extensions)}"
        )

    # 2. Check for duplicate upload (original_filename name match)
    existing_doc = db.query(Document).filter(Document.original_filename == original_name).first()
    if existing_doc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Duplicate upload error: A file named '{original_name}' has already been uploaded."
        )

    # 3. Read size to validate content size limits
    try:
        file.file.seek(0, 2)
        file_size = file.file.tell()
        file.file.seek(0)
    except Exception as e:
        logger.error(f"Failed to read file dimensions: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error reading file metadata from upload stream."
        )

    # 4. Check for clean/empty stream
    if file_size == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Empty file rejected: The uploaded document has no contents."
        )

    # 5. Check size limit: 20 MB
    max_size = 20 * 1024 * 1024
    if file_size > max_size:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File size too large: Uploads must be kept below the 20 MB limit."
        )

    # 6. Sanitize and generate unique stored name to prevent traversals/collisions
    clean_base = re.sub(r'[^a-zA-Z0-9_\-]', '_', base_name)
    unique_id = uuid.uuid4().hex[:12]
    stored_name = f"{unique_id}_{clean_base}{extension}"

    upload_dir = settings.UPLOAD_DIRECTORY or "uploads"
    os.makedirs(upload_dir, exist_ok=True)
    target_path = os.path.join(upload_dir, stored_name)

    # Write file to storage
    try:
        with open(target_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        logger.error(f"Failed to write file physical copy: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not write file bytes to local storage folders."
        )

    # 7. Add Database Entry
    db_doc = Document(
        filename=stored_name,
        original_filename=original_name,
        extension=extension,
        mime_type=file.content_type or "application/octet-stream",
        size=file_size,
        status="uploaded",
        processing_status="pending"
    )

    try:
        db.add(db_doc)
        db.commit()
        db.refresh(db_doc)
    except Exception as e:
        logger.error(f"Database insertion failed: {e}")
        # Cleanup file if db write fails
        if os.path.exists(target_path):
            os.remove(target_path)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to record document upload details in database."
        )

    logger.info(f"Successfully processed upload: {stored_name}")
    return db_doc

@router.get("/documents", response_model=List[DocumentResponse])
def list_documents(db: Session = Depends(get_db)):
    """
    List all uploaded financial documents.
    """
    documents = db.query(Document).order_by(Document.uploaded_at.desc()).all()
    return documents

@router.get("/documents/{doc_id}", response_model=DocumentResponse)
def get_document(doc_id: int, db: Session = Depends(get_db)):
    """
    Get detailed logs for a single uploaded document by ID.
    """
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document search returned no matching entries."
        )
    return doc

@router.delete("/documents/{doc_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(doc_id: int, db: Session = Depends(get_db)):
    """
    Delete an uploaded document entry and its files.
    """
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document to delete was not found."
        )

    # Try deleting physical file
    upload_dir = settings.UPLOAD_DIRECTORY or "uploads"
    target_path = os.path.join(upload_dir, doc.filename)
    try:
        if os.path.exists(target_path):
            os.remove(target_path)
    except Exception as e:
        logger.error(f"Could not delete physical file at {target_path}: {e}")

    try:
        db.delete(doc)
        db.commit()
    except Exception as e:
        logger.error(f"Failed to clear database record: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not commit transaction to clear document database row."
        )
        
    return None
