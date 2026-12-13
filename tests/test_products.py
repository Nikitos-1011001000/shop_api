import pytest


@pytest.mark.asyncio
async def test_unauthorized_products(client):
    r = await client.get("/products")
    assert r.status_code == 401
    assert r.json() == {"code": 401, "message": "Unauthorized"}


@pytest.mark.asyncio
async def test_admin_product_crud(client, admin_token, user_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    r = await client.post(
        "/products", json={"name": "Phone", "price": 1000}, headers=headers
    )
    assert r.status_code == 201
    pid = r.json()["id"]

    r = await client.get("/products", headers={"Authorization": f"Bearer {user_token}"})
    assert r.status_code == 200
    assert len(r.json()) == 1

    r = await client.put(f"/products/{pid}", json={"price": 2000}, headers=headers)
    assert r.status_code == 200
    assert r.json()["price"] == 2000

    r = await client.delete(f"/products/{pid}", headers=headers)
    assert r.status_code == 204


@pytest.mark.asyncio
async def test_non_admin_forbidden(client, user_token):
    headers = {"Authorization": f"Bearer {user_token}"}
    r = await client.post("/products", json={"name": "X", "price": 1}, headers=headers)
    assert r.status_code == 403
