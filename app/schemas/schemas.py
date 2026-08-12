from datetime import datetime
from typing import List, Optional, Any
from pydantic import BaseModel, ConfigDict

class HealthResponse(BaseModel):
    status: str
    service: str
    version: str

class DocumentCreate(BaseModel):
    original_filename: str
    stored_filename: str
    extension: str
    mime_type: str
    size: int
    status: str = "uploaded"
    processing_status: str = "pending"

class DocumentResponse(BaseModel):
    id: int
    original_filename: str
    stored_filename: str
    extension: str
    mime_type: str
    size: int
    status: str
    processing_status: str
    uploaded_at: datetime
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class DocumentListResponse(BaseModel):
    id: int
    filename: str
    type: str
    original_filename: str
    stored_filename: str
    extension: str
    mime_type: str
    size: int
    status: str
    processing_status: str
    uploaded_at: datetime

    model_config = ConfigDict(from_attributes=True)

class UploadResponse(BaseModel):
    id: int
    filename: str
    type: str
    original_filename: str
    stored_filename: str
    extension: str
    mime_type: str
    size: int
    uploaded_at: datetime
    status: str
    processing_status: str

    model_config = ConfigDict(from_attributes=True)

class ReportResponse(BaseModel):
    document_id: int
    status: str
    current_state: List[Any] = []
    gap_detection: List[Any] = []
    forward_flags: List[Any] = []

class FinancialDataResponse(BaseModel):
    id: int
    document_id: int
    field_name: str
    field_value: Optional[float]
    unit: Optional[str]
    currency: str
    source_document: str
    page_number: Optional[int]
    sheet_name: Optional[str]
    confidence: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class ParsedPage(BaseModel):
    page_number: int
    sheet_name: Optional[str] = None
    text: str
    tables: List[Any]  # Can represent list of lists representing raw tables

    model_config = ConfigDict(from_attributes=True)

class ParsedDocumentResponse(BaseModel):
    document_id: int
    document_name: str
    document_type: str
    pages: List[ParsedPage]
    metadata: dict
    financial_values: List[FinancialDataResponse]

    model_config = ConfigDict(from_attributes=True)
