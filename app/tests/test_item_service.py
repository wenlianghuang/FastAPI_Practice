from unittest.mock import AsyncMock
import pytest
from app.exceptions import InvalidPaginationError, ItemNotFoundError, EmptyPatchError
from app.models.item import ItemRecord
from app.schemas.item import Item, ItemPatch
from app.services.item_service import ItemService, with_tax
def test_with_tax_calculates_total():
    item = Item(name="Apple", price=10.0, tax=1.0)
    result = with_tax(item)
    assert result.price_with_tax == 11.0
def test_with_tax_none_when_no_tax():
    item = Item(name="Apple", price=10.0)
    result = with_tax(item)
    assert result.price_with_tax is None

@pytest.mark.asyncio
async def test_get_item_not_found():
    repo = AsyncMock()
    repo.get_by_id.return_value = None
    service = ItemService(repo)
    with pytest.raises(ItemNotFoundError):
        await service.get_item(999, None)

@pytest.mark.asyncio
async def test_get_item_q_not_matched():
    repo = AsyncMock()
    repo.get_by_id.return_value = ItemRecord(id=1, name="Apple", description="A fruit", price=10.0, tax=1.0)
    service = ItemService(repo)
    result = await service.get_item(1, "banana")
    assert result.matched is False
    assert result.item.name == "Apple"
    assert result.item.description == "A fruit"
    assert result.item.price == 10.0
    assert result.item.tax == 1.0
    assert result.item.price_with_tax == 11.0

@pytest.mark.asyncio
async def test_create_item_success():
    repo = AsyncMock()
    repo.create.return_value = ItemRecord(id=1, name="Apple", description="A fruit", price=10.0, tax=1.0)
    service = ItemService(repo)
    result = await service.create_item(Item(name="Apple", description="A fruit", price=10.0, tax=1.0))
    assert result.item_id == 1
    assert result.item.name == "Apple"
    assert result.item.description == "A fruit"
    assert result.item.price == 10.0
    assert result.item.tax == 1.0
    assert result.item.price_with_tax == 11.0

@pytest.mark.asyncio
async def test_list_items_invalid_offset():
    repo = AsyncMock()
    service = ItemService(repo)
    with pytest.raises(InvalidPaginationError):
        await service.list_items(None, -1, 10)

@pytest.mark.asyncio
async def test_patch_item_empty_patch():
    repo = AsyncMock()
    service = ItemService(repo)
    with pytest.raises(EmptyPatchError):
        #await service.patch_item(1, ItemPatch(name="Apple"), False)
        await service.patch_item(1,ItemPatch(), False)