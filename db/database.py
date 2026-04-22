from contextlib import asynccontextmanager

import aiosqlite

from config import DB_PATH

SCHEMA = """
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    student_code TEXT UNIQUE NOT NULL,
    subject TEXT,
    email TEXT,
    level TEXT,
    level_english TEXT,
    cpa TEXT,
    programming_languages TEXT DEFAULT '[]',
    topics TEXT DEFAULT '[]',
    orientations TEXT DEFAULT '[]',
    competency_score INTEGER,
    competency_level TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS courses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    code TEXT UNIQUE NOT NULL,
    subject TEXT,
    teacher TEXT,
    faculty TEXT,
    lessons TEXT,
    level TEXT,
    level_english TEXT,
    cpa TEXT,
    programming_languages TEXT DEFAULT '[]',
    topics TEXT DEFAULT '[]',
    orientations TEXT DEFAULT '[]',
    complexity TEXT DEFAULT 'basic',
    is_active INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS criteria (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT UNIQUE NOT NULL,
    description TEXT NOT NULL,
    display_order INTEGER
);

CREATE TABLE IF NOT EXISTS kansei_words (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    criteria_id INTEGER NOT NULL REFERENCES criteria(id),
    negative_word TEXT NOT NULL,
    positive_word TEXT NOT NULL,
    pair_order INTEGER
);

CREATE TABLE IF NOT EXISTS student_aspirations (
    student_id INTEGER NOT NULL REFERENCES students(id),
    criteria_id INTEGER NOT NULL REFERENCES criteria(id),
    score REAL NOT NULL,
    PRIMARY KEY (student_id, criteria_id)
);

CREATE TABLE IF NOT EXISTS course_assessments (
    course_id INTEGER NOT NULL REFERENCES courses(id),
    criteria_id INTEGER NOT NULL REFERENCES criteria(id),
    score REAL NOT NULL,
    PRIMARY KEY (course_id, criteria_id)
);

CREATE TABLE IF NOT EXISTS attribute_weights (
    attribute_name TEXT PRIMARY KEY,
    weight REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS system_config (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
"""


async def init_db(db: aiosqlite.Connection) -> None:
    await db.executescript(SCHEMA)
    await db.commit()


@asynccontextmanager
async def get_db():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        await db.execute("PRAGMA foreign_keys = ON")
        yield db


async def is_seeded(db: aiosqlite.Connection) -> bool:
    async with db.execute("SELECT COUNT(*) FROM criteria") as cur:
        row = await cur.fetchone()
        return row[0] > 0
