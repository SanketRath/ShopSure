import json

import pytest

from app import main


def register_account(client, email="taylor@example.com", password="correct-horse-7"):
    return client.post("/api/auth/register", json={
        "name": "Taylor Reed",
        "email": email,
        "password": password,
    })


def test_register_persists_plaintext_and_rejects_duplicate_email(client):
    response = register_account(client)

    assert response.status_code == 201
    user = response.json()["user"]
    assert user["email"] == "taylor@example.com"
    assert "password" not in user
    assert client.cookies.get(main.SESSION_COOKIE)
    assert client.get("/api/auth/me").json() == user

    stored_user = next(iter(main.USERS.values()))
    assert stored_user["password"] == "correct-horse-7"
    records = json.loads(main.CREDENTIALS_PATH.read_text(encoding="utf-8"))
    assert records == [stored_user]

    duplicate = register_account(client, email="TAYLOR@example.com")
    assert duplicate.status_code == 409
    assert duplicate.json()["detail"] == "An account with this email already exists"


def test_register_rejects_password_shorter_than_minimum(client):
    response = register_account(client, email="short@example.com", password="short7")

    assert response.status_code == 422
    assert main.USERS == {}


def test_login_with_valid_credentials_and_profile_access(client):
    assert register_account(client).status_code == 201
    assert client.post("/api/auth/logout").status_code == 204

    response = client.post("/api/auth/login", json={
        "email": "TAYLOR@example.com",
        "password": "correct-horse-7",
    })

    assert response.status_code == 200
    assert response.json()["user"]["email"] == "taylor@example.com"
    assert client.cookies.get(main.SESSION_COOKIE)
    assert client.get("/api/auth/me").json()["email"] == "taylor@example.com"


@pytest.mark.parametrize(
    "email,password",
    [
        ("taylor@example.com", "wrong-password"),
        ("unknown@example.com", "correct-horse-7"),
    ],
)
def test_login_rejects_incorrect_credentials(client, email, password):
    assert register_account(client).status_code == 201
    assert client.post("/api/auth/logout").status_code == 204

    response = client.post("/api/auth/login", json={
        "email": email,
        "password": password,
    })

    assert response.status_code == 401
    assert response.json()["detail"] == "Email or password is incorrect"
    assert client.get("/api/auth/me").status_code == 401
