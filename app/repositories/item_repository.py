from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.item import ItemRecord
from app.schemas.item import Item


class ItemRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, item_id: int) -> ItemRecord | None:
        return await self._session.get(ItemRecord, item_id)

    async def list_items(
        self,
        q: str | None,
        offset: int,
        limit: int,
    ) -> tuple[list[ItemRecord], int]:
        base = select(ItemRecord).order_by(ItemRecord.id)
        if q:
            base = base.where(ItemRecord.name.ilike(f"%{q}%"))

        count_stmt = select(func.count()).select_from(base.subquery())
        total = (await self._session.execute(count_stmt)).scalar_one()

        page_stmt = base.offset(offset).limit(limit)
        records = (await self._session.execute(page_stmt)).scalars().all()
        return list(records), total

    async def create(self, item: Item) -> ItemRecord:
        record = ItemRecord(
            name=item.name,
            description=item.description,
            price=item.price,
            tax=item.tax,
        )
        self._session.add(record)
        await self._session.commit()
        await self._session.refresh(record)
        return record

    async def update(self, item_id: int, item: Item) -> ItemRecord | None:
        record = await self.get_by_id(item_id)
        if record is None:
            return None

        record.name = item.name
        record.description = item.description
        record.price = item.price
        record.tax = item.tax
        await self._session.commit()
        await self._session.refresh(record)
        return record

    async def patch(self, item_id: int, patch: dict) -> ItemRecord | None:
        record = await self.get_by_id(item_id)
        if record is None:
            return None

        for field, value in patch.items():
            setattr(record, field, value)
        await self._session.commit()
        await self._session.refresh(record)
        return record

    async def delete(self, item_id: int) -> bool:
        record = await self.get_by_id(item_id)
        if record is None:
            return False

        await self._session.delete(record)
        await self._session.commit()
        return True

    async def count(self) -> int:
        stmt = select(func.count()).select_from(ItemRecord)
        return (await self._session.execute(stmt)).scalar_one()

    async def seed(self, items: list[Item]) -> None:
        if await self.count() > 0:
            return

        for item in items:
            self._session.add(
                ItemRecord(
                    name=item.name,
                    description=item.description,
                    price=item.price,
                    tax=item.tax,
                )
            )
        await self._session.commit()
