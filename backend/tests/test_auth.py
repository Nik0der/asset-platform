from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_login_success_returns_access_and_refresh_tokens():
    response = client.post(
        "/auth/login",
        json={"username": "admin", "password": "1234"},
    )

    assert response.status_code == 200

    data = response.json()

    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


def test_login_bad_password_returns_401():
    response = client.post(
        "/auth/login",
        json={"username": "admin", "password": "wrong"},
    )

    assert response.status_code == 401


def test_me_without_token_returns_401():
    response = client.get("/auth/me")

    assert response.status_code == 401


def test_me_with_access_token_returns_user():
    login_response = client.post(
        "/auth/login",
        json={"username": "admin", "password": "1234"},
    )

    token = login_response.json()["access_token"]

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["username"] == "admin"
    assert data["role"] == "admin"


def test_refresh_returns_new_token_pair():
    login_response = client.post(
        "/auth/login",
        json={"username": "admin", "password": "1234"},
    )

    refresh_token = login_response.json()["refresh_token"]

    response = client.post(
        "/auth/refresh",
        json={"refresh_token": refresh_token},
    )

    assert response.status_code == 200

    data = response.json()

    assert "access_token" in data
    assert "refresh_token" in data


def test_logout_revokes_refresh_token():
    login_response = client.post(
        "/auth/login",
        json={"username": "admin", "password": "1234"},
    )

    refresh_token = login_response.json()["refresh_token"]

    logout_response = client.post(
        "/auth/logout",
        json={"refresh_token": refresh_token},
    )

    assert logout_response.status_code == 200

    refresh_response = client.post(
        "/auth/refresh",
        json={"refresh_token": refresh_token},
    )

    assert refresh_response.status_code == 401
