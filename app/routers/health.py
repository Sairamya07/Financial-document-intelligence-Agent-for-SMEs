from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
import logging

from app.database.db import get_db, engine
from app.schemas.schemas import HealthResponse

logger = logging.getLogger("finance_agent")

router = APIRouter()

from sqlalchemy import text

@router.get("/health", response_model=HealthResponse, tags=["Health"], summary="Check API & DB health")
def get_health(db: Session = Depends(get_db)):
    """
    Checks backend service status and tests database channel activity.
    """
    db_status = "healthy"
    try:
        # Simple dialect query execution check
        db.execute(text("SELECT 1"))
    except Exception as e:
        logger.error(f"Health check failed to communicate with SQLite: {e}")
        db_status = "unhealthy"

    return {
        "status": db_status,
        "service": "Financial Document Intelligence Agent",
        "version": "1.0.0"
    }
