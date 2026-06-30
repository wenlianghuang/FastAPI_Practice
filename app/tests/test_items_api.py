import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
@pytest.mark.integration
async def test_list_items_empty(client: AsyncClient, clean_items_table: None) -> None:
    response = await client.get("/items/")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "success"
    assert body["data"]["total"] == 0
    assert body["data"]["items"] == []


@pytest.mark.asyncio
@pytest.mark.integration
async def test_create_and_get_item(client: AsyncClient, clean_items_table: None) -> None:
    create_response = await client.post(
        "/items/",
        json={
            "name": "Apple",
            "description": "Fresh apple",
            "price": 10.0,
            "tax": 1.0,
        },
    )
    assert create_response.status_code == 201
    item_id = create_response.json()["data"]["item_id"]

    get_response = await client.get(f"/items/{item_id}")
    assert get_response.status_code == 200
    body = get_response.json()
    assert body["data"]["item"]["name"] == "Apple"
    assert body["data"]["item"]["price_with_tax"] == 11.0


@pytest.mark.asyncio
@pytest.mark.integration
async def test_get_item_not_found(client: AsyncClient, clean_items_table: None) -> None:
    response = await client.get("/items/999")

    assert response.status_code == 404
    body = response.json()
    assert body["status"] == "error"
    assert body["error"]["code"] == "item_not_found"


@pytest.mark.asyncio
@pytest.mark.integration
async def test_create_item_validation_error(
    client: AsyncClient,
    clean_items_table: None,
) -> None:
    response = await client.post(
        "/items/",
        json={"name": "", "price": -1},
    )

    assert response.status_code == 422
    body = response.json()
    assert body["status"] == "error"
    assert body["error"]["code"] == "validation_error"


@pytest.mark.asyncio
@pytest.mark.integration
async def test_patch_item_empty_body(
    client: AsyncClient,
    clean_items_table: None,
) -> None:
    create_response = await client.post(
        "/items/",
        json={"name": "Apple", "price": 10.0},
    )
    item_id = create_response.json()["data"]["item_id"]

    response = await client.patch(f"/items/{item_id}", json={})

    assert response.status_code == 400
    body = response.json()
    assert body["status"] == "error"
    assert body["error"]["code"] == "empty_patch"
