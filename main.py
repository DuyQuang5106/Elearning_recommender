import asyncio

from cli.menus import main_menu
from db.database import get_db, init_db, is_seeded
from db.seed import seed


async def bootstrap() -> None:
    async with get_db() as db:
        await init_db(db)
        if not await is_seeded(db):
            print("  First run — seeding initial data...")
            await seed(db)
            print("  Seed complete.\n")


def main() -> None:
    asyncio.run(bootstrap())
    asyncio.run(main_menu())


if __name__ == "__main__":
    main()
