import json

import aiosqlite

from models.student import Student


async def create_student(db: aiosqlite.Connection, student: Student) -> Student:
    await db.execute(
        """INSERT INTO students
           (name, student_code, subject, email, level, level_english, cpa,
            programming_languages, topics, orientations)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            student.name, student.student_code, student.subject, student.email,
            student.level, student.level_english, student.cpa,
            json.dumps(student.programming_languages),
            json.dumps(student.topics),
            json.dumps(student.orientations),
        ),
    )
    await db.commit()
    async with db.execute(
        "SELECT id FROM students WHERE student_code = ?", (student.student_code,)
    ) as cur:
        row = await cur.fetchone()
        student.id = row[0]
    return student


async def get_student_by_code(db: aiosqlite.Connection, code: str) -> Student | None:
    async with db.execute(
        "SELECT * FROM students WHERE student_code = ?", (code,)
    ) as cur:
        row = await cur.fetchone()
    if row is None:
        return None
    return _row_to_student(row)


async def get_student_by_id(db: aiosqlite.Connection, student_id: int) -> Student | None:
    async with db.execute(
        "SELECT * FROM students WHERE id = ?", (student_id,)
    ) as cur:
        row = await cur.fetchone()
    if row is None:
        return None
    return _row_to_student(row)


async def update_competency(
    db: aiosqlite.Connection, student_id: int, score: int, level: str
) -> None:
    await db.execute(
        "UPDATE students SET competency_score = ?, competency_level = ? WHERE id = ?",
        (score, level, student_id),
    )
    await db.commit()


async def save_aspirations(
    db: aiosqlite.Connection, student_id: int, scores: list[tuple[int, float]]
) -> None:
    for criteria_id, score in scores:
        await db.execute(
            """INSERT INTO student_aspirations (student_id, criteria_id, score)
               VALUES (?, ?, ?)
               ON CONFLICT(student_id, criteria_id) DO UPDATE SET score = excluded.score""",
            (student_id, criteria_id, score),
        )
    await db.commit()


async def get_aspirations(
    db: aiosqlite.Connection, student_id: int
) -> dict[int, float]:
    result: dict[int, float] = {}
    async with db.execute(
        "SELECT criteria_id, score FROM student_aspirations WHERE student_id = ?",
        (student_id,),
    ) as cur:
        async for row in cur:
            result[row[0]] = row[1]
    return result


async def list_students(db: aiosqlite.Connection) -> list[Student]:
    students = []
    async with db.execute("SELECT * FROM students ORDER BY created_at DESC") as cur:
        async for row in cur:
            students.append(_row_to_student(row))
    return students


def _row_to_student(row: aiosqlite.Row) -> Student:
    return Student(
        id=row["id"],
        name=row["name"],
        student_code=row["student_code"],
        subject=row["subject"] or "",
        email=row["email"] or "",
        level=row["level"] or "",
        level_english=row["level_english"] or "",
        cpa=row["cpa"] or "",
        programming_languages=json.loads(row["programming_languages"] or "[]"),
        topics=json.loads(row["topics"] or "[]"),
        orientations=json.loads(row["orientations"] or "[]"),
        competency_score=row["competency_score"],
        competency_level=row["competency_level"],
    )
