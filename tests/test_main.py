from fastapi.testclient import TestClient
from app.main import app
from app.database import Base,get_db

client = TestClient(app)


def test_health_check():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "Healthy"}


def test_register_user():
    user_data = {
        "username": "testuser",
        "email": "testuser@gmail.com",
        "password": "testpassword123"
    }

    response = client.post("/register", json=user_data)

    assert response.status_code == 201

    data = response.json()

    assert data["username"] == "testuser"
    assert data["email"] == "testuser@gmail.com"
    assert "hashed_password" not in data
    
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db
from app import models


# Separate in-memory SQLite database
SQLALCHEMY_DATABASE_URL = "sqlite://"

test_engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine
)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def client():

    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)


def test_health_check(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "Healthy"}


def test_register_user(client):
    user_data = {
        "username": "testuser",
        "email": "testuser@gmail.com",
        "password": "testpassword123"
    }

    response = client.post("/register", json=user_data)
    
    print("STATUS:", response.status_code)
    print("RESPONSE:", response.json())

    assert response.status_code == 201

    data = response.json()
    

    assert data["username"] == "testuser"
    assert data["email"] == "testuser@gmail.com"
    assert "hashed_password" not in data
    
    
def test_duplicate_username(client):
    
    user_data = {
        "username": "testuser",
        "email": "testuser@gmail.com",
        "password": "testpassword123"
    }

    # First registration
    response1 = client.post("/register", json=user_data)

    # Second registration with the same username
    user_data2 = {
        "username": "testuser",
        "email": "another@gmail.com",
        "password": "password456"
    }

    response2 = client.post("/register", json=user_data2)

    assert response1.status_code == 201
    assert response2.status_code == 409
    assert response2.json()["detail"] == "Username already Exists"
    
    
def test_duplicate_email(client):
    
    user_data = {
        "username": "user1",
        "email": "user1@gmail.com",
        "password": "password123"
    }

    response1 = client.post("/register", json=user_data)

    user_data2 = {
        "username": "user2",
        "email": "user1@gmail.com",
        "password": "password456"
    }

    response2 = client.post("/register", json=user_data2)

    assert response1.status_code == 201
    assert response2.status_code == 409
    assert response2.json()["detail"] == "Email already exists"
    
def test_login_user(client):
    
    user_data = {
        "username": "loginuser",
        "email": "loginuser@gmail.com",
        "password": "password123"
    }

    # Register user first
    client.post("/register", json=user_data)

    # Login using registered credentials
    login_data = {
        "username": "loginuser",
        "password": "password123"
    }

    response = client.post("/login", json=login_data)

    assert response.status_code == 200

    data = response.json()

    assert "access_token" in data
    assert data["token_type"] == "bearer"
    
def test_login_wrong_password(client):
    
    user_data = {
        "username": "wrongpassuser",
        "email": "wrongpass@gmail.com",
        "password": "correctpassword"
    }

    # Register user
    client.post("/register", json=user_data)

    # Try login with incorrect password
    login_data = {
        "username": "wrongpassuser",
        "password": "wrongpassword"
    }

    response = client.post("/login", json=login_data)

    assert response.status_code == 401
    assert response.json()["detail"] == "Password is wrong"
    
def test_login_invalid_username(client):
    
    login_data = {
        "username": "unknownuser",
        "password": "password123"
    }

    response = client.post("/login", json=login_data)

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid username"
    