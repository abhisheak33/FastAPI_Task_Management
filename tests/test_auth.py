"""Authentication and registration behaviour."""
from app.security import hash_password, verify_password


def test_password_hash_is_salted_and_verifiable():
    stored = hash_password("secret123")
    assert "$" in stored
    assert verify_password("secret123", stored)
    assert not verify_password("wrong-password", stored)
    assert hash_password("secret123") != stored  # unique salt each time


def test_register_returns_created_user(client):
    response = client.post(
        "/auth/register",
        json={"username": "alice", "email": "alice@example.com", "password": "secret123"},
    )
    assert response.status_code == 201
    body = response.json()
    assert body["username"] == "alice"
    assert "hashed_password" not in body  # never leak the hash


def test_duplicate_username_is_rejected(client):
    payload = {"username": "bob", "email": "bob@example.com", "password": "secret123"}
    assert client.post("/auth/register", json=payload).status_code == 201
    duplicate = {**payload, "email": "other@example.com"}
    assert client.post("/auth/register", json=duplicate).status_code == 400


def test_short_password_is_rejected(client):
    response = client.post(
        "/auth/register",
        json={"username": "carol", "email": "carol@example.com", "password": "123"},
    )
    assert response.status_code == 422


def test_login_with_bad_password_returns_401(client):
    client.post(
        "/auth/register",
        json={"username": "dave", "email": "dave@example.com", "password": "secret123"},
    )
    response = client.post("/auth/token", data={"username": "dave", "password": "nope"})
    assert response.status_code == 401


def test_token_grants_access_to_protected_route(client, auth_headers):
    assert client.get("/tasks", headers=auth_headers).status_code == 200
