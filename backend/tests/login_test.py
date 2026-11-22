import pytest
from fastapi.testclient import TestClient

from app import main


@pytest.fixture(autouse=True)
def clean_auth_state():
    main.USERS.clear()
    main.SESSIONS.clear()
    yield
    main.USERS.clear()
    main.SESSIONS.clear()


@pytest.fixture
def client():
    return TestClient(main.app)


def register_account(client, password="correct-horse-7"):
    return client.post("/api/auth/register", json={
        "name": "Taylor Reed",
        "email": "taylor@example.com",
        "password": password,
    })


def test_register_with_valid_credentials(client):
    response = register_account(client)

    assert response.status_code == 201
    assert response.json()["user"]["email"] == "taylor@example.com"
    assert client.cookies.get(main.SESSION_COOKIE)
    assert client.get("/api/auth/me").json()["email"] == "taylor@example.com"

    stored_user = next(iter(main.USERS.values()))
    assert stored_user["password_hash"] != "correct-horse-7"
    assert main.password_hasher.verify("correct-horse-7", stored_user["password_hash"])

    duplicate = client.post("/api/auth/register", json={
        "name": "Taylor Reed",
        "email": "TAYLOR@example.com",
        "password": "correct-horse-7",
    })
    assert duplicate.status_code == 409


def test_register_rejects_password_shorter_than_minimum(client):
    response = register_account(client, password="short7")

    assert response.status_code == 422
    assert not main.USERS


def test_login_with_valid_credentials(client):
    registration = register_account(client)
    assert registration.status_code == 201

    response = client.post("/api/auth/login", json={
        "email": "taylor@example.com",
        "password": "correct-horse-7",
    })

    assert response.status_code == 200
    assert response.json()["user"]["email"] == "taylor@example.com"
    assert client.cookies.get(main.SESSION_COOKIE)


@pytest.mark.parametrize(
    "email,password",
    [
        ("taylor@example.com", "wrong-password"),
        ("unknown@example.com", "correct-horse-7"),
    ],
)
def test_login_rejects_incorrect_credentials(client, email, password):
    registration = register_account(client)
    assert registration.status_code == 201

    response = client.post("/api/auth/login", json={
        "email": email,
        "password": password,
    })

    assert response.status_code == 401
    assert response.json()["detail"] == "Email or password is incorrect"
