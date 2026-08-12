from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database.db import Base

class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    original_filename = Column(String, nullable=False)
    stored_filename = Column(String, nullable=False, unique=True)
    extension = Column(String, nullable=False)
    mime_type = Column(String, nullable=False)
    size = Column(Integer, nullable=False)
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    status = Column(String, default="uploaded")  # e.g., "uploaded", "failed", "processed"
    processing_status = Column(String, default="pending")  # e.g., "pending", "completed", "failed"
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relations
    financial_entries = relationship("FinancialData", back_populates="document", cascade="all, delete-orphan")
    reports = relationship("Report", back_populates="document", cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "original_filename": self.original_filename,
            "stored_filename": self.stored_filename,
            "extension": self.extension,
            "mime_type": self.mime_type,
            "size": self.size,
            "status": self.status,
            "processing_status": self.processing_status,
            "uploaded_at": self.uploaded_at.isoformat() if self.uploaded_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }

class FinancialData(Base):
    __tablename__ = "financial_data"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id", ondelete="CASCADE"), nullable=False, index=True)
    field_name = Column(String, nullable=False)
    field_value = Column(Float, nullable=True)
    unit = Column(String, nullable=True)
    currency = Column(String, default="USD")
    source_document = Column(String, nullable=False)
    page_number = Column(Integer, nullable=True)
    sheet_name = Column(String, nullable=True)
    confidence = Column(String, default="High")
    created_at = Column(DateTime, default=datetime.utcnow)

    document = relationship("Document", back_populates="financial_entries")

    def to_dict(self):
        return {
            "id": self.id,
            "document_id": self.document_id,
            "field_name": self.field_name,
            "field_value": self.field_value,
            "unit": self.unit,
            "currency": self.currency,
            "source_document": self.source_document,
            "page_number": self.page_number,
            "sheet_name": self.sheet_name,
            "confidence": self.confidence,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }

class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id", ondelete="CASCADE"), nullable=False, index=True)
    analysis_json = Column(String, nullable=True)  # JSON text payload
    status = Column(String, default="Pending")     # Pending, Running, Completed, Failed
    generated_at = Column(DateTime, default=datetime.utcnow)

    document = relationship("Document", back_populates="reports")

    def to_dict(self):
        import json
        try:
            analysis_dict = json.loads(self.analysis_json) if self.analysis_json else {}
        except Exception:
            analysis_dict = {}
        return {
            "id": self.id,
            "document_id": self.document_id,
            "analysis_json": analysis_dict,
            "status": self.status,
            "generated_at": self.generated_at.isoformat() if self.generated_at else None
        }

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    google_id = Column(String, unique=True, index=True, nullable=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=True)
    provider = Column(String, default="google", nullable=False) # 'google' or 'email'
    profile_picture = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    reset_token_hash = Column(String, nullable=True)
    reset_token_expires = Column(DateTime, nullable=True)

    # Relations
    sessions = relationship("UserSession", back_populates="user", cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "google_id": self.google_id,
            "name": self.name,
            "email": self.email,
            "provider": self.provider,
            "profile_picture": self.profile_picture,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "last_login": self.last_login.isoformat() if self.last_login else None
        }


class UserSession(Base):
    __tablename__ = "user_sessions"

    id = Column(Integer, primary_key=True, index=True)
    token = Column(String, unique=True, index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=False)

    # Relations
    user = relationship("User", back_populates="sessions")

    def to_dict(self):
        return {
            "id": self.id,
            "token": self.token,
            "user_id": self.user_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "expires_at": self.expires_at.isoformat() if self.expires_at else None
        }

