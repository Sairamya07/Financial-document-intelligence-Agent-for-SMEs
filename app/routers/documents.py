from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database.db import get_db
from app.schemas.schemas import DocumentResponse, DocumentListResponse, ParsedDocumentResponse
from app.services.document_service import DocumentService
from app.routers.auth import get_current_user

router = APIRouter(dependencies=[Depends(get_current_user)])


@router.get("/documents", response_model=List[DocumentListResponse], tags=["Documents"], summary="List all cataloged documents")
def list_documents(
    page: int = Query(1, ge=1, description="Page index"),
    limit: int = Query(20, ge=1, le=100, description="Page size limit"),
    sort_by: str = Query("uploaded_at", description="Field name for sorting (uploaded_at, size, original_filename)"),
    sort_order: str = Query("desc", description="Sort order (asc, desc)"),
    filename: Optional[str] = Query(None, description="Filter: match filename substring"),
    extension: Optional[str] = Query(None, description="Filter: match suffix extension"),
    status: Optional[str] = Query(None, description="Filter: match file status"),
    processing_status: Optional[str] = Query(None, description="Filter: match processing status (pending, completed, failed)"),
    db: Session = Depends(get_db)
):
    """
    Lists uploaded document catalog entries supported by parameters for pagination,
    filtering, and sort orders.
    """
    results, _ = DocumentService.fetch_documents(
        db=db,
        page=page,
        limit=limit,
        sort_by=sort_by,
        sort_order=sort_order,
        original_filename=filename,
        extension=extension,
        status_filter=status,
        processing_status=processing_status
    )
    return [
        DocumentListResponse(
            id=d.id,
            filename=d.original_filename,
            type=d.extension,
            original_filename=d.original_filename,
            stored_filename=d.stored_filename,
            extension=d.extension,
            mime_type=d.mime_type,
            size=d.size,
            status=d.status,
            processing_status=d.processing_status,
            uploaded_at=d.uploaded_at
        ) for d in results
    ]

@router.get("/documents/{document_id}", response_model=DocumentResponse, tags=["Documents"], summary="Get metadata for a single document")
def get_document(document_id: int, db: Session = Depends(get_db)):
    """
    Returns complete metadata properties log track for one cataloged document ID.
    """
    return DocumentService.get_document_details(document_id, db)

@router.delete("/documents/{document_id}", status_code=status.HTTP_200_OK, tags=["Documents"], summary="Remove database trace and clean stored files")
def delete_document(document_id: int, db: Session = Depends(get_db)):
    """
    Removes document rows from core database tables and clears matching files from physical disk spaces.
    """
    return DocumentService.delete_document(document_id, db)

@router.get("/documents/{document_id}/parsed", response_model=ParsedDocumentResponse, tags=["Documents"], summary="Get parsed data with financial values")
def get_parsed_document(document_id: int, db: Session = Depends(get_db)):
    """
    Returns full parsed document pages along with table items, text summaries, and extracted financial fields.
    """
    return DocumentService.get_parsed_document(document_id, db)
