import json

import aiosqlite

from models.course import Course


async def create_course(db: aiosqlite.Connection, course: Course) -> Course:
    await db.execute(
        """INSERT INTO courses
           (name, code, subject, teacher, faculty, lessons, level, level_english,
            cpa, programming_languages, topics, orientations, complexity)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            course.name, course.code, course.subject, course.teacher,
            course.faculty, course.lessons, course.level, course.level_english,
            course.cpa,
            json.dumps(course.programming_languages),
            json.dumps(course.topics),
            json.dumps(course.orientations),
            course.complexity,
        ),
    )
    await db.commit()
    async with db.execute(
        "SELECT id FROM courses WHERE code = ?", (course.code,)
    ) as cur:
        row = await cur.fetchone()
        course.id = row[0]
    return course


async def get_course_by_id(db: aiosqlite.Connection, course_id: int) -> Course | None:
    async with db.execute(
        "SELECT * FROM courses WHERE id = ?", (course_id,)
    ) as cur:
        row = await cur.fetchone()
    if row is None:
        return None
    return _row_to_course(row)


async def get_all_active(db: aiosqlite.Connection) -> list[Course]:
    courses = []
    async with db.execute(
        "SELECT * FROM courses WHERE is_active = 1 ORDER BY name"
    ) as cur:
        async for row in cur:
            courses.append(_row_to_course(row))
    return courses


async def save_assessment(
    db: aiosqlite.Connection, course_id: int, scores: list[tuple[int, float]]
) -> None:
    for criteria_id, score in scores:
        await db.execute(
            """INSERT INTO course_assessments (course_id, criteria_id, score)
               VALUES (?, ?, ?)
               ON CONFLICT(course_id, criteria_id) DO UPDATE SET score = excluded.score""",
            (course_id, criteria_id, score),
        )
    await db.commit()


async def get_assessments(
    db: aiosqlite.Connection, course_id: int
) -> dict[int, float]:
    result: dict[int, float] = {}
    async with db.execute(
        "SELECT criteria_id, score FROM course_assessments WHERE course_id = ?",
        (course_id,),
    ) as cur:
        async for row in cur:
            result[row[0]] = row[1]
    return result


async def get_all_active_with_assessments(
    db: aiosqlite.Connection,
) -> list[Course]:
    courses = await get_all_active(db)
    for course in courses:
        course.assessments = await get_assessments(db, course.id)
    return courses


async def get_value_popularity(
    db: aiosqlite.Connection, column: str
) -> dict[str, int]:
    """Count how many active courses contain each value for a JSON-array column."""
    popularity: dict[str, int] = {}
    async with db.execute(
        f"SELECT {column} FROM courses WHERE is_active = 1"
    ) as cur:
        async for row in cur:
            values: list[str] = json.loads(row[0] or "[]")
            for v in values:
                key = v.lower()
                popularity[key] = popularity.get(key, 0) + 1
    return popularity


async def deactivate_course(db: aiosqlite.Connection, course_id: int) -> None:
    await db.execute(
        "UPDATE courses SET is_active = 0 WHERE id = ?", (course_id,)
    )
    await db.commit()


def _row_to_course(row: aiosqlite.Row) -> Course:
    return Course(
        id=row["id"],
        name=row["name"],
        code=row["code"],
        subject=row["subject"] or "",
        teacher=row["teacher"] or "",
        faculty=row["faculty"] or "",
        lessons=row["lessons"] or "",
        level=row["level"] or "",
        level_english=row["level_english"] or "",
        cpa=row["cpa"] or "",
        programming_languages=json.loads(row["programming_languages"] or "[]"),
        topics=json.loads(row["topics"] or "[]"),
        orientations=json.loads(row["orientations"] or "[]"),
        complexity=row["complexity"] or "basic",
        is_active=bool(row["is_active"]),
    )
