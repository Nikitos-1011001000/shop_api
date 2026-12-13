import pytest


def payload(**kw):
    data = {
        "full_name": "Ivan Ivanov",
        "email": "ivan@example.com",
        "phone": "+79991234567",
        "password": "Password1!",
        "password_confirm": "Password1!",
    }
    data.update(kw)
    return data


@pytest.mark.asyncio
async def test_register_and_login(client):
    r = await client.post("/auth/register", json=payload())
    assert r.status_code == 201
    assert r.json()["email"] == "ivan@example.com"

    r = await client.post(
        "/auth/login", json={"login": "ivan@example.com", "password": "Password1!"}
    )
    assert r.status_code == 200
    assert "access_token" in r.json()

    r = await client.post(
        "/auth/login", json={"login": "+79991234567", "password": "Password1!"}
    )
    assert r.status_code == 200


@pytest.mark.asyncio
async def test_duplicate_email(client):
    await client.post("/auth/register", json=payload())
    r = await client.post("/auth/register", json=payload(phone="+79990000001"))
    assert r.status_code == 409


@pytest.mark.asyncio
async def test_invalid_passwords(client):
    r = await client.post(
        "/auth/register", json=payload(password="short", password_confirm="short")
    )
    assert r.status_code == 422
    r = await client.post("/auth/register", json=payload(password_confirm="Other1!"))
    assert r.status_code == 422
    r = await client.post(
        "/auth/register",
        json=payload(password="password1!", password_confirm="password1!"),
    )
    assert r.status_code == 422


@pytest.mark.asyncio
async def test_invalid_phone(client):
    r = await client.post("/auth/register", json=payload(phone="89991234567"))
    assert r.status_code == 422


@pytest.mark.asyncio
async def test_wrong_login(client):
    r = await client.post(
        "/auth/login", json={"login": "none@example.com", "password": "Password1!"}
    )
    assert r.status_code == 401
    assert r.json() == {"code": 401, "message": "Unauthorized"}


@pytest.mark.asyncio
async def test_me(client, user_token):
    r = await client.get("/auth/me", headers={"Authorization": f"Bearer {user_token}"})
    assert r.status_code == 200
