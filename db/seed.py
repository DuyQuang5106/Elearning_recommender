import json

import aiosqlite

from config import DEFAULT_THRESHOLD, DEFAULT_TOP_K, DEFAULT_WEIGHTS

CRITERIA_DATA = [
    {
        "code": "t1",
        "description": "Discover the truth and develop knowledge",
        "pairs": [
            ("Not Interesting", "Interesting"),
            ("Lack", "Full"),
            ("Not yet perfect", "Perfect"),
            ("Not good", "Good"),
        ],
    },
    {
        "code": "t2",
        "description": "Support positive learning and real reviews",
        "pairs": [
            ("Negative", "Positive"),
            ("Not support", "Support"),
            ("Unsatisfied", "Satisfied"),
        ],
    },
    {
        "code": "t3",
        "description": "Learner participation with encouragement and challenge",
        "pairs": [
            ("Negative", "Positive"),
            ("Discourage", "Encourage"),
            ("Challenging", "Not challenging"),
        ],
    },
    {
        "code": "t4",
        "description": "Provide tools to improve quality of learning",
        "pairs": [
            ("Not good", "Good"),
            ("Unsatisfied", "Satisfied"),
            ("Not reach", "Reach"),
            ("Unnecessary", "Necessary"),
        ],
    },
    {
        "code": "t5",
        "description": "Provide ladder for high-level thinking skills",
        "pairs": [
            ("Unnecessary", "Necessary"),
            ("Low", "High"),
            ("Complicated", "Uncomplicated"),
        ],
    },
    {
        "code": "t6",
        "description": "Enhances the independence of the student",
        "pairs": [
            ("Not independent", "Independent"),
            ("Not support", "Support"),
            ("Not good", "Good"),
        ],
    },
    {
        "code": "t7",
        "description": "Strengthening cooperation and coordination",
        "pairs": [
            ("Not cooperate", "Cooperate"),
            ("Unsuitable", "Suitable"),
            ("Unsatisfied", "Satisfied"),
            ("Not good", "Good"),
        ],
    },
    {
        "code": "t8",
        "description": "Combine learners with learning",
        "pairs": [
            ("Not support", "Support"),
            ("Not reach", "Reach"),
        ],
    },
    {
        "code": "t9",
        "description": "Overcome physical difficulties",
        "pairs": [
            ("Unsatisfied", "Satisfied"),
            ("Not support", "Support"),
        ],
    },
]

SAMPLE_COURSES = [
    {
        "name": "Object-Oriented Programming",
        "code": "IT1606",
        "subject": "Software Engineering",
        "teacher": "Pham Van Hai",
        "faculty": "Information Technology",
        "lessons": "introduction, design diagram, object-oriented nature",
        "level": "Year 3",
        "level_english": "450 TOEIC",
        "cpa": "Not Required",
        "programming_languages": ["Java"],
        "topics": ["web programming", "mobile programming"],
        "orientations": ["programmer"],
        "complexity": "decent",
        "assessments": {
            "t1": 0.5, "t2": 0.75, "t3": 0.25, "t4": 0.5,
            "t5": 0.5, "t6": 0.25, "t7": 0.25, "t8": 0.5, "t9": 0.25,
        },
    },
    {
        "name": "Artificial Intelligence",
        "code": "AI001",
        "subject": "HTTT",
        "teacher": "Nguyen Van B",
        "faculty": "Information Technology",
        "lessons": "search algorithms, machine learning basics, neural networks",
        "level": "Year 4",
        "level_english": "No review",
        "cpa": "No review",
        "programming_languages": ["Java", "Python"],
        "topics": ["deep learning", "machine learning"],
        "orientations": ["machine engineer/artificial intelligence"],
        "complexity": "basic",
        "assessments": {
            "t1": 0.5, "t2": 0.75, "t3": 0.25, "t4": 0.5,
            "t5": 0.5, "t6": 0.25, "t7": 0.25, "t8": 0.5, "t9": 0.25,
        },
    },
    {
        "name": "Web Programming",
        "code": "IT3180",
        "subject": "Software Engineering",
        "teacher": "Le Thi C",
        "faculty": "Information Technology",
        "lessons": "HTML, CSS, JavaScript, React, backend APIs",
        "level": "Year 2",
        "level_english": "350 TOEIC",
        "cpa": "Not Required",
        "programming_languages": ["JavaScript", "Python"],
        "topics": ["web programming"],
        "orientations": ["programmer"],
        "complexity": "moderate",
        "assessments": {
            "t1": 0.75, "t2": 0.5, "t3": 0.5, "t4": 0.75,
            "t5": 0.25, "t6": 0.5, "t7": 0.5, "t8": 0.75, "t9": 0.5,
        },
    },
    {
        "name": "Machine Learning",
        "code": "ML301",
        "subject": "HTTT",
        "teacher": "Tran Van D",
        "faculty": "Information Technology",
        "lessons": "regression, classification, clustering, deep learning",
        "level": "Year 4",
        "level_english": "500 TOEIC",
        "cpa": "3.0",
        "programming_languages": ["Python"],
        "topics": ["machine learning", "deep learning", "big data"],
        "orientations": ["machine engineer/artificial intelligence", "researcher"],
        "complexity": "advanced",
        "assessments": {
            "t1": 0.75, "t2": 0.75, "t3": 0.5, "t4": 0.5,
            "t5": 0.75, "t6": 0.5, "t7": 0.25, "t8": 0.5, "t9": 0.5,
        },
    },
    {
        "name": "Mobile Application Development",
        "code": "IT4788",
        "subject": "Software Engineering",
        "teacher": "Nguyen Thi E",
        "faculty": "Information Technology",
        "lessons": "Android, iOS, React Native, Flutter",
        "level": "Year 3",
        "level_english": "400 TOEIC",
        "cpa": "Not Required",
        "programming_languages": ["Java", "JavaScript"],
        "topics": ["mobile programming"],
        "orientations": ["programmer"],
        "complexity": "decent",
        "assessments": {
            "t1": 0.5, "t2": 0.5, "t3": 0.75, "t4": 0.5,
            "t5": 0.5, "t6": 0.75, "t7": 0.5, "t8": 0.5, "t9": 0.25,
        },
    },
]

SAMPLE_STUDENT = {
    "name": "Nguyen Van A",
    "student_code": "202412024",
    "subject": "HTTT",
    "email": "nguyenvana@gmail.com",
    "level": "Year 3",
    "level_english": "450 TOEIC",
    "cpa": "3.2",
    "programming_languages": ["Java", "PHP"],
    "topics": ["deep learning", "machine learning", "big data"],
    "orientations": ["programmer", "machine engineer/artificial intelligence"],
    "competency_score": 70,
    "competency_level": "decent",
    "aspirations": {
        "t1": 0.56, "t2": 0.67, "t3": 0.5, "t4": 0.63,
        "t5": 0.25, "t6": 0.08, "t7": 0.5, "t8": 0.5, "t9": 0.5,
    },
}


async def seed(db: aiosqlite.Connection) -> None:
    await _seed_criteria(db)
    await _seed_weights(db)
    await _seed_config(db)
    await _seed_courses(db)
    await _seed_sample_student(db)
    await db.commit()


async def _seed_criteria(db: aiosqlite.Connection) -> None:
    for order, item in enumerate(CRITERIA_DATA, start=1):
        await db.execute(
            "INSERT INTO criteria (code, description, display_order) VALUES (?, ?, ?)",
            (item["code"], item["description"], order),
        )
        async with db.execute(
            "SELECT id FROM criteria WHERE code = ?", (item["code"],)
        ) as cur:
            row = await cur.fetchone()
            criteria_id = row[0]

        for pair_order, (neg, pos) in enumerate(item["pairs"], start=1):
            await db.execute(
                "INSERT INTO kansei_words (criteria_id, negative_word, positive_word, pair_order) VALUES (?, ?, ?, ?)",
                (criteria_id, neg, pos, pair_order),
            )


async def _seed_weights(db: aiosqlite.Connection) -> None:
    for attr, weight in DEFAULT_WEIGHTS.items():
        await db.execute(
            "INSERT INTO attribute_weights (attribute_name, weight) VALUES (?, ?)",
            (attr, weight),
        )


async def _seed_config(db: aiosqlite.Connection) -> None:
    await db.execute(
        "INSERT INTO system_config (key, value) VALUES (?, ?)",
        ("threshold", str(DEFAULT_THRESHOLD)),
    )
    await db.execute(
        "INSERT INTO system_config (key, value) VALUES (?, ?)",
        ("top_k", str(DEFAULT_TOP_K)),
    )


async def _seed_courses(db: aiosqlite.Connection) -> None:
    code_to_criteria_id: dict[str, int] = {}
    async with db.execute("SELECT id, code FROM criteria") as cur:
        async for row in cur:
            code_to_criteria_id[row[1]] = row[0]

    for course in SAMPLE_COURSES:
        await db.execute(
            """INSERT INTO courses
               (name, code, subject, teacher, faculty, lessons, level, level_english,
                cpa, programming_languages, topics, orientations, complexity)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                course["name"], course["code"], course["subject"], course["teacher"],
                course["faculty"], course["lessons"], course["level"],
                course["level_english"], course["cpa"],
                json.dumps(course["programming_languages"]),
                json.dumps(course["topics"]),
                json.dumps(course["orientations"]),
                course["complexity"],
            ),
        )
        async with db.execute(
            "SELECT id FROM courses WHERE code = ?", (course["code"],)
        ) as cur:
            row = await cur.fetchone()
            course_id = row[0]

        for criteria_code, score in course["assessments"].items():
            criteria_id = code_to_criteria_id[criteria_code]
            await db.execute(
                "INSERT INTO course_assessments (course_id, criteria_id, score) VALUES (?, ?, ?)",
                (course_id, criteria_id, score),
            )


async def _seed_sample_student(db: aiosqlite.Connection) -> None:
    s = SAMPLE_STUDENT
    await db.execute(
        """INSERT INTO students
           (name, student_code, subject, email, level, level_english, cpa,
            programming_languages, topics, orientations, competency_score, competency_level)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            s["name"], s["student_code"], s["subject"], s["email"],
            s["level"], s["level_english"], s["cpa"],
            json.dumps(s["programming_languages"]),
            json.dumps(s["topics"]),
            json.dumps(s["orientations"]),
            s["competency_score"], s["competency_level"],
        ),
    )
    async with db.execute(
        "SELECT id FROM students WHERE student_code = ?", (s["student_code"],)
    ) as cur:
        row = await cur.fetchone()
        student_id = row[0]

    code_to_criteria_id: dict[str, int] = {}
    async with db.execute("SELECT id, code FROM criteria") as cur:
        async for row in cur:
            code_to_criteria_id[row[1]] = row[0]

    for criteria_code, score in s["aspirations"].items():
        criteria_id = code_to_criteria_id[criteria_code]
        await db.execute(
            "INSERT INTO student_aspirations (student_id, criteria_id, score) VALUES (?, ?, ?)",
            (student_id, criteria_id, score),
        )
