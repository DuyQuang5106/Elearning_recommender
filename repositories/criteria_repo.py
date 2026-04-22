import aiosqlite

from models.criteria import Criterion, KanseiPair


async def get_all_with_words(db: aiosqlite.Connection) -> list[Criterion]:
    criteria: list[Criterion] = []
    async with db.execute(
        "SELECT * FROM criteria ORDER BY display_order"
    ) as cur:
        async for row in cur:
            criteria.append(
                Criterion(
                    id=row["id"],
                    code=row["code"],
                    description=row["description"],
                    display_order=row["display_order"],
                )
            )

    for criterion in criteria:
        async with db.execute(
            "SELECT * FROM kansei_words WHERE criteria_id = ? ORDER BY pair_order",
            (criterion.id,),
        ) as cur:
            async for row in cur:
                criterion.pairs.append(
                    KanseiPair(
                        id=row["id"],
                        criteria_id=row["criteria_id"],
                        negative_word=row["negative_word"],
                        positive_word=row["positive_word"],
                        pair_order=row["pair_order"],
                    )
                )

    return criteria


async def get_weights(db: aiosqlite.Connection) -> dict[str, float]:
    weights: dict[str, float] = {}
    async with db.execute("SELECT attribute_name, weight FROM attribute_weights") as cur:
        async for row in cur:
            weights[row[0]] = row[1]
    return weights


async def update_weight(
    db: aiosqlite.Connection, attribute_name: str, weight: float
) -> None:
    await db.execute(
        """INSERT INTO attribute_weights (attribute_name, weight) VALUES (?, ?)
           ON CONFLICT(attribute_name) DO UPDATE SET weight = excluded.weight""",
        (attribute_name, weight),
    )
    await db.commit()


async def get_config(db: aiosqlite.Connection, key: str) -> str | None:
    async with db.execute(
        "SELECT value FROM system_config WHERE key = ?", (key,)
    ) as cur:
        row = await cur.fetchone()
    return row[0] if row else None


async def set_config(db: aiosqlite.Connection, key: str, value: str) -> None:
    await db.execute(
        """INSERT INTO system_config (key, value) VALUES (?, ?)
           ON CONFLICT(key) DO UPDATE SET value = excluded.value""",
        (key, value),
    )
    await db.commit()
