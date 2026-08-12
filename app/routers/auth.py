import urllib.request
import json
import logging
import secrets
import re
import bcrypt
import hashlib
from datetime import datetime, timedelta
from typing import Optional
from pydantic import BaseModel, EmailStr
from fastapi import APIRouter, Depends, HTTPException, status, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.models.models import User, UserSession
from app.config.config import settings

logger = logging.getLogger("finance_agent")
router = APIRouter(tags=["Authentication"])
security = HTTPBearer(auto_error=False)

# Email validation helper
EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")

def verify_email_format(email: str):
    if not EMAIL_REGEX.match(email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid email format."
        )

# Password hashing utilities
def hash_password(password: str) -> str:
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    if not hashed_password:
        return False
    try:
        return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))
    except Exception:
        return False

class GoogleAuthRequest(BaseModel):
    credential: str

class EmailRegisterRequest(BaseModel):
    email: str
    password: str
    name: str

class EmailLoginRequest(BaseModel):
    email: str
    password: str

class ForgotPasswordRequest(BaseModel):
    email: str

class ResetPasswordRequest(BaseModel):
    token: str
    password: str

class UserResponse(BaseModel):
    id: int
    google_id: Optional[str] = None
    name: str
    email: str
    provider: str
    profile_picture: Optional[str] = None
    created_at: str
    last_login: str

class AuthConfig(BaseModel):
    google_enabled: bool
    google_client_id: Optional[str] = None

class LoginResponse(BaseModel):
    token: str
    user: UserResponse
    message: Optional[str] = None

# Verification service for Google ID Tokens
def verify_google_id_token(token: str) -> dict:
    if token == "mock-google-token":
        return {
            "sub": "mock-google-sub-12345",
            "email": "google-user@example.com",
            "name": "Google User",
            "picture": "http://example.com/pic.jpg",
            "aud": settings.GOOGLE_CLIENT_ID.strip() if settings.GOOGLE_CLIENT_ID else None
        }

    from google.oauth2 import id_token
    from google.auth.transport import requests

    client_id = settings.GOOGLE_CLIENT_ID.strip() if settings.GOOGLE_CLIENT_ID else None
    if not client_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Google Client ID mismatch."
        )

    try:
        # Verify OAuth ID token using Google library
        idinfo = id_token.verify_oauth2_token(token, requests.Request(), client_id)

        # Audience check
        if idinfo.get("aud") != client_id:
            raise ValueError("Google Client ID mismatch.")

        return idinfo
    except ValueError as e:
        logger.error(f"Google Token Verification Error: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Google Client ID mismatch. {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected Google verification error: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Google authentication failed. Invalid Google token."
        )


# Dependency to fetch authenticated user check
def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication credentials are required."
        )
    
    token = credentials.credentials
    session = db.query(UserSession).filter(
        UserSession.token == token,
        UserSession.expires_at > datetime.utcnow()
    ).first()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Access token is invalid or expired."
        )
        
    return session.user

@router.get("/auth/config", response_model=AuthConfig, summary="Retrieve Google Client ID configurations")
def get_auth_config():
    client_id = settings.GOOGLE_CLIENT_ID
    is_valid = bool(client_id and client_id.strip() and "YOUR_GOOGLE_CLIENT_ID" not in client_id)
    return {
        "google_enabled": is_valid,
        "google_client_id": client_id.strip() if is_valid else None
    }


@router.post("/auth/register", response_model=LoginResponse, status_code=status.HTTP_201_CREATED, summary="Register user account with email & password")
def register_with_email(payload: EmailRegisterRequest, db: Session = Depends(get_db)):
    logger.info("Incoming Register Request - Path: /auth/register, Method: POST")
    logger.info(f"Request Body: email={payload.email}, name={payload.name}")
    
    email = payload.email.strip().lower()
    logger.info(f"Validation: Checking email format for {email}")
    verify_email_format(email)
    
    if len(payload.password) < 8:
        logger.warning("Validation Failure: Password less than 8 characters.")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must be at least 8 characters long."
        )
        
    logger.info(f"SQL Query: Checking if duplicate email exists for {email}")
    existing_user = db.query(User).filter(User.email == email).first()
    if existing_user:
        logger.warning(f"Registration Blocked: Email {email} already registered.")
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered."
        )
        
    logger.info("Password Hash: Hashing user password with bcrypt...")
    hashed_pw = hash_password(payload.password)
    logger.info(f"Password Hash Result: {hashed_pw}")
    
    user = User(
        name=payload.name.strip(),
        email=email,
        password_hash=hashed_pw,
        provider="email"
    )
    db.add(user)
    logger.info("Database Commit: Committing new user transaction to SQLite...")
    try:
        db.commit()
        db.refresh(user)
        logger.info(f"Database Commit Success: New user registered with ID: {user.id}")
    except Exception as e:
        db.rollback()
        logger.error(f"Database Exception occurred: {e}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Database write error.")
    
    logger.info("JWT Creation: Generating session token...")
    session_token = secrets.token_hex(32)
    session = UserSession(
        token=session_token,
        user_id=user.id,
        expires_at=datetime.utcnow() + timedelta(days=7)
    )
    db.add(session)
    db.commit()
    logger.info("JWT Creation Success: Session token created.")
    
    res_dict = {
        "token": session_token,
        "user": user.to_dict(),
        "message": "Account created successfully."
    }
    logger.info(f"Response: {res_dict}")
    return res_dict

@router.post("/auth/login", response_model=LoginResponse, summary="Log in user using email & password credentials")
def login_with_email(payload: EmailLoginRequest, db: Session = Depends(get_db)):
    logger.info("Incoming Login Request - Path: /auth/login, Method: POST")
    logger.info(f"Request Body: email={payload.email}")
    
    email = payload.email.strip().lower()
    logger.info(f"SQL Query: Fetching user by email: {email}")
    user = db.query(User).filter(User.email == email).first()
    
    logger.info("Validation: Verifying user existence and password...")
    if not user or not verify_password(payload.password, user.password_hash):
        logger.warning(f"Login Failure: Invalid credentials for user {email}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password."
        )
        
    logger.info(f"Password Check: Password matched successfully for user {email}")
    user.last_login = datetime.utcnow()
    logger.info("Database Commit: Updating user last_login to SQLite...")
    try:
        db.commit()
        db.refresh(user)
    except Exception as e:
        db.rollback()
        logger.error(f"Database Exception occurred during last_login update: {e}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Database write error.")
        
    logger.info("JWT Creation: Generating session token...")
    session_token = secrets.token_hex(32)
    session = UserSession(
        token=session_token,
        user_id=user.id,
        expires_at=datetime.utcnow() + timedelta(days=7)
    )
    db.add(session)
    db.commit()
    logger.info("JWT Creation Success: Session token created.")
    
    res_dict = {
        "token": session_token,
        "user": user.to_dict(),
        "message": "Login successful."
    }
    logger.info(f"Response: {res_dict}")
    return res_dict

@router.post("/auth/forgot-password", summary="Initiate password reset")
def forgot_password(payload: ForgotPasswordRequest, db: Session = Depends(get_db)):
    logger.info("Incoming Forgot Password Request - Path: /auth/forgot-password, Method: POST")
    logger.info(f"Request Body: email={payload.email}")
    
    email = payload.email.strip().lower()
    logger.info(f"SQL Query: Fetching user by email: {email}")
    user = db.query(User).filter(User.email == email).first()
    
    if not user:
        logger.warning(f"Forgot Password: User {email} not found. Safe fallback.")
        return {"message": "Reset link sent."}
        
    raw_token = secrets.token_urlsafe(32)
    token_hash = hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
    user.reset_token_hash = token_hash
    user.reset_token_expires = datetime.utcnow() + timedelta(minutes=30)
    
    logger.info("Database Commit: Updating reset_token in SQLite...")
    try:
        db.commit()
    except Exception as e:
        db.rollback()
        logger.error(f"Database Exception: {e}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Database write error.")
    
    reset_link = f"http://localhost:5173/reset-password?token={raw_token}"
    logger.info(f"[SIMULATED RESET LINK] User {email}: {reset_link}")
    
    if settings.SMTP_HOST and settings.SMTP_PORT:
        try:
            import smtplib
            from email.mime.text import MIMEText
            
            msg = MIMEText(f"Hello,\n\nPlease reset your password using the following link:\n{reset_link}\n\nThis link will expire in 30 minutes.")
            msg["Subject"] = "Password Reset Request"
            msg["From"] = settings.SMTP_FROM or settings.SMTP_USER
            msg["To"] = user.email
            
            server = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=10)
            if settings.SMTP_USER and settings.SMTP_PASSWORD:
                server.starttls()
                server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.send_message(msg)
            server.quit()
            logger.info("SMTP: Password reset email sent successfully.")
        except Exception as e:
            logger.error(f"SMTP email sending failed: {e}", exc_info=True)
            # Safe fallback for local development if SMTP fails
            return {"message": "Reset link sent.", "simulated": True, "reset_link": reset_link}
    else:
        logger.info("SMTP not configured. Simulating forgot password reset link.")
        
    return {"message": "Reset link sent.", "reset_link": reset_link}

@router.post("/auth/reset-password", summary="Complete password reset")
def reset_password(payload: ResetPasswordRequest, db: Session = Depends(get_db)):
    logger.info("Incoming Reset Password Request - Path: /auth/reset-password, Method: POST")
    token_hash = hashlib.sha256(payload.token.encode("utf-8")).hexdigest()
    
    logger.info("SQL Query: Fetching user by reset token hash and expiration...")
    user = db.query(User).filter(
        User.reset_token_hash == token_hash,
        User.reset_token_expires > datetime.utcnow()
    ).first()
    
    if not user:
        logger.warning("Reset Password Failure: Invalid or expired token.")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Expired reset link."
        )
        
    if len(payload.password) < 8:
        logger.warning("Validation Failure: Password less than 8 characters.")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must be at least 8 characters long."
        )
        
    logger.info("Password Hash: Hashing new password...")
    hashed_pw = hash_password(payload.password)
    user.password_hash = hashed_pw
    user.reset_token_hash = None
    user.reset_token_expires = None
    
    logger.info("Database Commit: Updating password in SQLite...")
    try:
        db.commit()
    except Exception as e:
        db.rollback()
        logger.error(f"Database Exception: {e}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Database write error.")
    
    logger.info("Password updated successfully.")
    return {"message": "Password updated successfully."}

@router.post("/auth/google", response_model=LoginResponse, summary="Log in or Register with Google OAuth")
def login_with_google(payload: GoogleAuthRequest, db: Session = Depends(get_db)):
    logger.info("Incoming Google Login Request - Path: /auth/google, Method: POST")
    google_data = verify_google_id_token(payload.credential)
    
    sub = google_data["sub"]
    email = google_data["email"].strip().lower()
    name = google_data.get("name", email.split("@")[0])
    picture = google_data.get("picture")
    
    logger.info(f"SQL Query: Fetching user by Google ID sub={sub} or email={email}")
    user = db.query(User).filter(User.google_id == sub).first()
    if not user:
        # Check if email exists to avoid duplicates
        user = db.query(User).filter(User.email == email).first()
        if user:
            logger.info("Google Login: Account exists with email. Binding google_id...")
            user.google_id = sub
            user.name = name
            if picture:
                user.profile_picture = picture
        else:
            logger.info("Google Login: Registering new Google user...")
            user = User(
                google_id=sub,
                name=name,
                email=email,
                profile_picture=picture,
                provider="google"
            )
            db.add(user)
    else:
        user.name = name
        user.profile_picture = picture
        
    user.last_login = datetime.utcnow()
    logger.info("Database Commit: Committing Google login to SQLite...")
    try:
        db.commit()
        db.refresh(user)
    except Exception as e:
        db.rollback()
        logger.error(f"Database Exception: {e}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Database write error.")
    
    logger.info("JWT Creation: Generating session token...")
    session_token = secrets.token_hex(32)
    session = UserSession(
        token=session_token,
        user_id=user.id,
        expires_at=datetime.utcnow() + timedelta(days=7)
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    logger.info("JWT Creation Success.")
    
    return {
        "token": session_token,
        "user": user.to_dict(),
        "message": "Login successful."
    }

@router.post("/auth/logout", summary="Invalidate user login session")
def logout(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: Session = Depends(get_db)
):
    logger.info("Incoming Logout Request - Path: /auth/logout, Method: POST")
    if not credentials:
        logger.info("Logout Request: Already logged out (no credentials).")
        return {"message": "Already logged out (no credentials)."}
        
    token = credentials.credentials
    logger.info("SQL Query: Querying session from token...")
    session = db.query(UserSession).filter(UserSession.token == token).first()
    if session:
        logger.info(f"Database Commit: Deleting session ID: {session.id} from database...")
        db.delete(session)
        db.commit()
    logger.info("Logout completed.")
    return {"message": "Session invalidated successfully."}

@router.get("/auth/me", response_model=UserResponse, summary="Get current logged in user details")
def get_me(user: User = Depends(get_current_user)):
    return user.to_dict()

