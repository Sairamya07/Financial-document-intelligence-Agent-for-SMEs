import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database.db import Base, engine
from app.routers import health, upload, documents, report, auth
from app.middleware.exception_handlers import register_exception_handlers
from app.middleware.request_logging import RequestLoggingMiddleware


# Setup Logging format
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger("finance_agent")

# Initialize database tables on server start
try:
    from sqlalchemy import inspect, text
    inspector = inspect(engine)
    if "users" in inspector.get_table_names():
        columns = [col["name"] for col in inspector.get_columns("users")]
        with engine.begin() as conn:
            if "password_hash" not in columns:
                logger.info("Adding password_hash column to users table...")
                conn.execute(text("ALTER TABLE users ADD COLUMN password_hash VARCHAR NULL"))
            if "provider" not in columns:
                logger.info("Adding provider column to users table...")
                conn.execute(text("ALTER TABLE users ADD COLUMN provider VARCHAR NOT NULL DEFAULT 'google'"))
            if "reset_token_hash" not in columns:
                logger.info("Adding reset_token_hash column to users table...")
                conn.execute(text("ALTER TABLE users ADD COLUMN reset_token_hash VARCHAR NULL"))
            if "reset_token_expires" not in columns:
                logger.info("Adding reset_token_expires column to users table...")
                conn.execute(text("ALTER TABLE users ADD COLUMN reset_token_expires DATETIME NULL"))
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables initialized successfully.")
except Exception as e:
    logger.error(f"Failed to initialize database tables: {e}")



# Initialize FastAPI app
app = FastAPI(
    title="Financial Document Intelligence Agent API",
    description="Robust backend API layer hosting ingestion, reports, and metadata cataloging.",
    version="1.0.0"
)

# CORS Configuration
origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:5174",
    "http://127.0.0.1:5174",
    "http://localhost:5175",
    "http://127.0.0.1:5175",
    "http://localhost:3000",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register request logger middleware
app.add_middleware(RequestLoggingMiddleware)

# Register global exception handlers
register_exception_handlers(app)

# Include endpoint routes
app.include_router(health.router, prefix="/api")
app.include_router(upload.router, prefix="/api")
app.include_router(documents.router, prefix="/api")
app.include_router(report.router, prefix="/api")
app.include_router(auth.router, prefix="/api")


@app.get("/")
def read_root():
    return {
        "message": "Welcome to the Finance Document Intelligence Agent API",
        "documentation": "/docs"
    }
