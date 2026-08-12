import os
import logging
from dotenv import load_dotenv
from pydantic_settings import BaseSettings

logger = logging.getLogger("finance_agent")

# Find and load the root .env file explicitly
root_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
env_path = os.path.join(root_dir, ".env")
if os.path.exists(env_path):
    load_dotenv(env_path)
else:
    load_dotenv()

google_client_id_env = os.getenv("GOOGLE_CLIENT_ID")
logger.info(f"[DEBUG] Google Client ID loaded: {google_client_id_env}")
print(f"[DEBUG] Google Client ID loaded: {google_client_id_env}")

class Settings(BaseSettings):
    SECRET_KEY: str = os.getenv("SECRET_KEY", "supersecretkeyjwt12345!@#")
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./finance_agent.db")
    UPLOAD_DIRECTORY: str = os.getenv("UPLOAD_DIRECTORY", "uploads")
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    GOOGLE_CLIENT_ID: str = os.getenv("GOOGLE_CLIENT_ID", "")
    GOOGLE_CLIENT_SECRET: str = os.getenv("GOOGLE_CLIENT_SECRET", "")
    SMTP_HOST: str = os.getenv("SMTP_HOST", "")
    SMTP_PORT: int = int(os.getenv("SMTP_PORT", "0")) if os.getenv("SMTP_PORT") else 0
    SMTP_USER: str = os.getenv("SMTP_USER", "")
    SMTP_PASSWORD: str = os.getenv("SMTP_PASSWORD", "")
    SMTP_FROM: str = os.getenv("SMTP_FROM", "")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True
        extra = "ignore"



settings = Settings()

# Ensure the upload directory exists
os.makedirs(settings.UPLOAD_DIRECTORY, exist_ok=True)
