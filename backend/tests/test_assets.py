from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def get_token(username="admin", password="1234"):
    response = client.post(
        "/auth/login",
        json={"username": username, "password": password},
    )

    assert response.status_code == 200

    return response.json()["access_token"]


def test_assets_without_token_returns_401():
    response = client.get("/assets")

    assert response.status_code == 401


def test_assets_list_with_user_token_returns_200():
    token = get_token("user1")

    response = client.get(
        "/assets",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200

    data = response.json()

    assert "items" in data
    assert "total" in data
    assert "page" in data
    assert "page_size" in data


def test_assets_filter_search_works():
    token = get_token("admin")

    response = client.get(
        "/assets?search=wood&page=1&page_size=5",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] >= 1

    names = [item["name"].lower() for item in data["items"]]

    assert any("wood" in name for name in names)


def test_assets_filter_by_tag_works():
    token = get_token("admin")

    response = client.get(
        "/assets?tag=texture&page=1&page_size=5",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] >= 1


def test_assets_create_works():
    token = get_token("admin")

    response = client.post(
        "/assets",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Test Asset From Pytest",
            "tags": "test,pytest",
            "description": "created by backend test",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["ok"] is True
    assert data["item"]["name"] == "Test Asset From Pytest"


def test_assets_update_works_for_admin():
    token = get_token("admin")

    create_response = client.post(
        "/assets",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Asset Before Update",
            "tags": "test",
            "description": "before update",
        },
    )

    asset_id = create_response.json()["item"]["id"]

    response = client.put(
        f"/assets/{asset_id}",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Asset After Update",
            "tags": "test,updated",
            "description": "after update",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["ok"] is True
    assert data["item"]["name"] == "Asset After Update"


def test_assets_delete_works_for_admin():
    token = get_token("admin")

    create_response = client.post(
        "/assets",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Asset To Delete",
            "tags": "delete",
            "description": "will be deleted",
        },
    )

    asset_id = create_response.json()["item"]["id"]

    response = client.delete(
        f"/assets/{asset_id}",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["ok"] is True
