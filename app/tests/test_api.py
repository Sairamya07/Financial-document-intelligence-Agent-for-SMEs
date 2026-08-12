import unittest
from datetime import datetime, timedelta
from fastapi.testclient import TestClient

from app.main import app
from app.database.db import SessionLocal
from app.models.models import User, UserSession

class TestAPI(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.db = SessionLocal()
        
        # Upsert test user
        self.test_user = self.db.query(User).filter(User.email == "test@example.com").first()
        if not self.test_user:
            self.test_user = User(
                google_id="test-google-id",
                name="Test User",
                email="test@example.com",
                profile_picture="http://example.com/pic.jpg"
            )
            self.db.add(self.test_user)
            self.db.commit()
            self.db.refresh(self.test_user)
            
        # Ensure test session exists and is never expired
        self.session_token = "test-session-token-12345"
        self.test_session = self.db.query(UserSession).filter(UserSession.token == self.session_token).first()
        if not self.test_session:
            self.test_session = UserSession(
                token=self.session_token,
                user_id=self.test_user.id,
                expires_at=datetime.utcnow() + timedelta(days=1)
            )
            self.db.add(self.test_session)
        else:
            self.test_session.expires_at = datetime.utcnow() + timedelta(days=1)
        self.db.commit()

    def tearDown(self):
        self.db.close()

    def test_api_health(self):
        # Health check is public
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "healthy")

    def test_api_documents_list(self):
        response = self.client.get(
            "/api/documents",
            headers={"Authorization": f"Bearer {self.session_token}"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(isinstance(response.json(), list))

    def test_email_registration_success(self):
        timestamp = datetime.utcnow().timestamp()
        reg_email = f"user_{timestamp}@example.com"
        response = self.client.post(
            "/api/auth/register",
            json={
                "email": reg_email,
                "name": "Jane Doe",
                "password": "supersecurepassword123"
            }
        )
        self.assertEqual(response.status_code, 201)
        json_data = response.json()
        self.assertIn("token", json_data)
        self.assertEqual(json_data["user"]["email"], reg_email)
        self.assertEqual(json_data["user"]["provider"], "email")

    def test_email_registration_weak_password(self):
        response = self.client.post(
            "/api/auth/register",
            json={
                "email": "weak@example.com",
                "name": "Weak User",
                "password": "123"
            }
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("Password must be at least 8 characters", response.json()["message"])

    def test_email_registration_duplicate(self):
        # Register once
        self.client.post(
            "/api/auth/register",
            json={
                "email": "duplicate@example.com",
                "name": "Original",
                "password": "validpassword123"
            }
        )
        # Register duplicate
        response = self.client.post(
            "/api/auth/register",
            json={
                "email": "duplicate@example.com",
                "name": "Duplicate",
                "password": "validpassword123"
            }
        )
        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.json()["message"], "Email already registered.")

    def test_email_login_success(self):
        login_email = "loginsuccess@example.com"
        # Register first
        self.client.post(
            "/api/auth/register",
            json={
                "email": login_email,
                "name": "Login User",
                "password": "correctpassword123"
            }
        )
        # Log in
        response = self.client.post(
            "/api/auth/login",
            json={
                "email": login_email,
                "password": "correctpassword123"
            }
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("token", response.json())
        self.assertEqual(response.json()["user"]["email"], login_email)

    def test_email_login_invalid_credentials(self):
        response = self.client.post(
            "/api/auth/login",
            json={
                "email": "nonexistent@example.com",
                "password": "somepassword"
            }
        )
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["message"], "Invalid email or password.")

    def test_forgot_password_simulated(self):
        response = self.client.post(
            "/api/auth/forgot-password",
            json={
                "email": "forgot@example.com"
            }
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["message"], "Reset link sent.")

    def test_auth_config_returns_google_enabled(self):
        response = self.client.get("/api/auth/config")
        self.assertEqual(response.status_code, 200)
        res_json = response.json()
        self.assertIn("google_enabled", res_json)
        if res_json["google_enabled"]:
            self.assertIn("google_client_id", res_json)
            self.assertIsNotNone(res_json["google_client_id"])

    def test_chat_endpoint_no_document(self):
        # Test chat when no document is uploaded (e.g. document_id = 0)
        response = self.client.post(
            "/api/report/0/chat",
            json={"message": "What is the total revenue?"},
            headers={"Authorization": f"Bearer {self.session_token}"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["answer"], "Please upload a financial document first.")


if __name__ == '__main__':
    unittest.main()


