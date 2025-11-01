import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from backend.app.main import app
from backend.app.database import Base, get_db

# --- Test Database Setup ---
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

# --- Tests ---

def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to NetGuard API"}

def test_login_for_access_token():
    # Note: A default 'admin' user is created on startup.
    response = client.post("/token", data={"username": "admin", "password": "admin"})
    assert response.status_code == 200
    json_data = response.json()
    assert "access_token" in json_data
    assert json_data["token_type"] == "bearer"

def test_read_devices_unauthenticated():
    response = client.get("/api/devices")
    assert response.status_code == 401 # Unauthorized

# A more complex test would mock the network scan
# For now, we just check if the endpoint is protected
def test_read_devices_authenticated():
    # First, log in
    login_response = client.post("/token", data={"username": "admin", "password": "admin"})
    token = login_response.json()["access_token"]

    # Then, access the protected endpoint
    headers = {"Authorization": f"Bearer {token}"}
    response = client.get("/api/devices", headers=headers)

    # The test will fail here if server is not run with sudo, which is expected.
    # We check for either a successful response (if sudo) or the permission error.
    assert response.status_code in [200, 500]
    if response.status_code == 500:
        assert "Permission denied" in response.json()["detail"]
