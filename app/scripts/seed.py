import asyncio
import logging

from app.database import async_session_factory, engine
from app.repositories.item_repository import ItemRepository
from app.seed_data import SEED_ITEMS

logger = logging.getLogger(__name__)


async def run_seed() -> None:
    try:
        async with async_session_factory() as session:
            repository = ItemRepository(session)
            before = await repository.count()
            await repository.seed(SEED_ITEMS)
            after = await repository.count()
            inserted = after - before
            logger.info("Seed complete: inserted %s item(s), total=%s", inserted, after)
    finally:
        await engine.dispose()


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    asyncio.run(run_seed())  # 只呼叫一次


if __name__ == "__main__":
    main()