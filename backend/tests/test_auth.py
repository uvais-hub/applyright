"""Authentication endpoint tests."""

from fastapi import status


def test_register_success(client):
    """Test successful user registration."""
    response = client.post("/api/v1/auth/register", json={
        "email": "test@example.com",
        "password": "testpass123",
        "full_name": "Test User"
    })
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["email"] == "test@example.com"
    assert data["full_name"] == "Test User"
    assert data["is_active"] is True
    assert "id" in data
    assert "created_at" in data


def test_register_duplicate_email(client):
    """Test registration with duplicate email fails."""
    # Register first user
    client.post("/api/v1/auth/register", json={
        "email": "test@example.com",
        "password": "testpass123"
    })
    # Try to register again
    response = client.post("/api/v1/auth/register", json={
        "email": "test@example.com",
        "password": "different123"
    })
    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_register_invalid_email(client):
    """Test registration with invalid email fails."""
    response = client.post("/api/v1/auth/register", json={
        "email": "notanemail",
        "password": "testpass123"
    })
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_register_short_password(client):
    """Test registration with short password fails."""
    response = client.post("/api/v1/auth/register", json={
        "email": "test@example.com",
        "password": "short"
    })
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_login_success(client):
    """Test successful login."""
    # Register user first
    client.post("/api/v1/auth/register", json={
        "email": "test@example.com",
        "password": "testpass123"
    })
    # Login
    response = client.post("/api/v1/auth/login", data={
        "username": "test@example.com",
        "password": "testpass123"
    })
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password(client):
    """Test login with wrong password fails."""
    client.post("/api/v1/auth/register", json={
        "email": "test@example.com",
        "password": "testpass123"
    })
    response = client.post("/api/v1/auth/login", data={
        "username": "test@example.com",
        "password": "wrongpass"
    })
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_login_nonexistent_user(client):
    """Test login with nonexistent user fails."""
    response = client.post("/api/v1/auth/login", data={
        "username": "nonexistent@example.com",
        "password": "testpass123"
    })
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_protected_route_without_token(client):
    """Test protected route returns 401 without token."""
    response = client.get("/api/v1/auth/me")
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_protected_route_with_token(client):
    """Test protected route works with valid token."""
    # Register and login
    client.post("/api/v1/auth/register", json={
        "email": "test@example.com",
        "password": "testpass123",
        "full_name": "Test User"
    })
    login_response = client.post("/api/v1/auth/login", data={
        "username": "test@example.com",
        "password": "testpass123"
    })
    token = login_response.json()["access_token"]

    # Access protected route
    response = client.get("/api/v1/auth/me", headers={
        "Authorization": f"Bearer {token}"
    })
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["email"] == "test@example.com"
    assert data["full_name"] == "Test User"


def test_health_check(client):
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["status"] == "healthy"
