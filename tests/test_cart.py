import pytest


async def create_product(client, token, name="Item", price=100):
    r = await client.post(
        "/products",
        json={"name": name, "price": price},
        headers={"Authorization": f"Bearer {token}"},
    )
    return r.json()["id"]


@pytest.mark.asyncio
async def test_cart_flow(client, admin_token, user_token):
    headers = {"Authorization": f"Bearer {user_token}"}
    pid1 = await create_product(client, admin_token, "A", 100)
    pid2 = await create_product(client, admin_token, "B", 250)

    r = await client.post(
        "/cart/items",
        json=[{"product_id": pid1, "quantity": 2}, {"product_id": pid2, "quantity": 1}],
        headers=headers,
    )
    assert r.status_code == 200
    assert r.json()["total"] == 450

    r = await client.get("/cart/total", headers=headers)
    assert r.json()["total"] == 450

    r = await client.delete(f"/cart/items/{pid1}", headers=headers)
    assert r.json()["total"] == 250

    r = await client.delete("/cart", headers=headers)
    assert r.json()["total"] == 0


@pytest.mark.asyncio
async def test_add_missing_product(client, user_token):
    r = await client.post(
        "/cart/items",
        json=[{"product_id": 999, "quantity": 1}],
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert r.status_code == 404
