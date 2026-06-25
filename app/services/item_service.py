from app.schemas.item import Item, ItemPatch, ItemWithTax
from app.schemas.response import (
    CreateItemData,
    GetItemData,
    ListItemsData,
    UpdateItemData,
)

from app.exceptions import EmptyPatchError, InvalidPaginationError, ItemNotFoundError
from app.models.item import ItemRecord
from app.repositories.item_repository import ItemRepository


def with_tax(item: Item) -> ItemWithTax:
    price_with_tax = None
    if item.tax is not None:
        price_with_tax = item.price + item.tax
    return ItemWithTax(
        name=item.name,
        description=item.description,
        price=item.price,
        tax=item.tax,
        price_with_tax=price_with_tax,
    )


def record_to_item(record: ItemRecord) -> ItemWithTax:
    return with_tax(
        Item(
            name=record.name,
            description=record.description,
            price=record.price,
            tax=record.tax,
        )
    )


class ItemService:
    def __init__(self, repository: ItemRepository) -> None:
        self._repository = repository

    async def get_item(self, item_id: int, q: str | None) -> GetItemData:
        record = await self._repository.get_by_id(item_id)
        if record is None:
            raise ItemNotFoundError(item_id)

        item = record_to_item(record)
        matched = True
        if q and q.lower() not in item.name.lower():
            matched = False

        return GetItemData(item_id=item_id, q=q, matched=matched, item=item)

    async def list_items(
        self,
        q: str | None,
        offset: int,
        limit: int,
    ) -> ListItemsData:
        if offset < 0:
            raise InvalidPaginationError("offset must be >= 0")
        if limit < 1 or limit > 200:
            raise InvalidPaginationError("limit must be between 1 and 200")

        records, total = await self._repository.list_items(q, offset, limit)
        items = [
            GetItemData(
                item_id=record.id,
                q=q,
                matched=True,
                item=record_to_item(record),
            )
            for record in records
        ]
        return ListItemsData(q=q, offset=offset, limit=limit, total=total, items=items)

    async def create_item(self, item: Item) -> CreateItemData:
        record = await self._repository.create(item)
        return CreateItemData(item_id=record.id, item=record_to_item(record))

    async def update_item(
        self,
        item_id: int,
        item: Item,
        confirmed: bool,
    ) -> UpdateItemData:
        record = await self._repository.update(item_id, item)
        if record is None:
            raise ItemNotFoundError(item_id)

        status = "confirmed" if confirmed else "pending"
        return UpdateItemData(
            item_id=item_id,
            updated_data=record_to_item(record),
            status=status,
        )

    async def patch_item(
        self,
        item_id: int,
        item: ItemPatch,
        confirmed: bool,
    ) -> UpdateItemData:
        patch = item.model_dump(exclude_unset=True)
        if not patch:
            raise EmptyPatchError()

        record = await self._repository.get_by_id(item_id)
        if record is None:
            raise ItemNotFoundError(item_id)

        merged = {
            "name": record.name,
            "description": record.description,
            "price": record.price,
            "tax": record.tax,
        }
        merged.update(patch)
        merged_item = Item(**merged)

        updated = await self._repository.update(item_id, merged_item)
        assert updated is not None

        status = "confirmed" if confirmed else "pending"
        return UpdateItemData(
            item_id=item_id,
            updated_data=record_to_item(updated),
            status=status,
        )

    async def delete_item(self, item_id: int) -> None:
        deleted = await self._repository.delete(item_id)
        if not deleted:
            raise ItemNotFoundError(item_id)
