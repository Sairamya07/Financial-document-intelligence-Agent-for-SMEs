from fastapi import APIRouter, Depends, UploadFile, File, status
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.schemas.schemas import UploadResponse
from app.services.document_service import DocumentService
from app.routers.auth import get_current_user

router = APIRouter(dependencies=[Depends(get_current_user)])


@router.post("/upload", response_model=UploadResponse, status_code=status.HTTP_201_CREATED, tags=["Ingestion"], summary="Upload financial document")
async def upload_file(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """
    Ingests a financial document (PDF, CSV, Excel, Image), validates size/format,
    saves file on local storage, and logs details in database.
    """
    doc = await DocumentService.upload_document(file, db)
    return UploadResponse(
        id=doc.id,
        filename=doc.original_filename,
        type=doc.extension,
        original_filename=doc.original_filename,
        stored_filename=doc.stored_filename,
        extension=doc.extension,
        mime_type=doc.mime_type,
        size=doc.size,
        uploaded_at=doc.uploaded_at,
        status=doc.status,
        processing_status=doc.processing_status
    )
