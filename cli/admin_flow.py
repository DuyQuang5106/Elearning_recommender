import json

import aiosqlite

import cli.display as display
from config import COMPLEXITY_LEVELS, DEFAULT_WEIGHTS
from models.course import Course
from repositories.course_repo import (
    create_course,
    deactivate_course,
    get_all_active,
    get_course_by_id,
    save_assessment,
)
from repositories.criteria_repo import get_config, get_weights, set_config, update_weight
from repositories.student_repo import list_students
from services.kansei_service import conduct_course_assessment


async def add_course_flow(db: aiosqlite.Connection) -> None:
    display.header("ADD NEW COURSE")

    name = display.prompt("Course name")
    code = display.prompt("Course code (unique, e.g. IT1606)")
    subject = display.prompt("Subject/Department")
    teacher = display.prompt("Teacher name")
    faculty = display.prompt("Faculty")
    lessons = display.prompt("Lesson topics (brief description)")
    level = display.prompt("Required student level (e.g. Year 2, Year 3)")
    level_english = display.prompt("English requirement (e.g. 450 TOEIC, No review)")
    cpa = display.prompt("CPA requirement (e.g. 3.0, Not Required)")

    langs_input = display.prompt("Programming languages (comma-separated)")
    programming_languages = [l.strip() for l in langs_input.split(",") if l.strip()]

    topics_input = display.prompt("Course topics (comma-separated)")
    topics = [t.strip() for t in topics_input.split(",") if t.strip()]

    orient_input = display.prompt("Target orientations (comma-separated)")
    orientations = [o.strip() for o in orient_input.split(",") if o.strip()]

    print(f"\n  Complexity levels: {', '.join(COMPLEXITY_LEVELS)}")
    complexity = display.prompt("Course complexity")
    if complexity.lower() not in COMPLEXITY_LEVELS:
        print(f"  Invalid complexity. Using 'basic'.")
        complexity = "basic"

    course = Course(
        id=None,
        name=name,
        code=code,
        subject=subject,
        teacher=teacher,
        faculty=faculty,
        lessons=lessons,
        level=level,
        level_english=level_english,
        cpa=cpa,
        programming_languages=programming_languages,
        topics=topics,
        orientations=orientations,
        complexity=complexity,
    )

    try:
        course = await create_course(db, course)
        print(f"\n  Course created (ID: {course.id})")
    except Exception as e:
        print(f"\n  Error creating course: {e}")
        display.pause()
        return

    assess = display.prompt("Assess this course now via Kansei survey? (y/n)")
    if assess.lower() == "y":
        scores = await conduct_course_assessment(db)
        await save_assessment(db, course.id, scores)
        print("\n  Assessment saved.")

    display.pause()


async def assess_course_flow(db: aiosqlite.Connection) -> None:
    display.header("ASSESS COURSE (KANSEI SURVEY)")

    courses = await get_all_active(db)
    if not courses:
        print("  No active courses found.")
        display.pause()
        return

    display.course_table(courses)
    choice = display.prompt("Select course number")

    try:
        idx = int(choice) - 1
        if not (0 <= idx < len(courses)):
            print("  Invalid selection.")
            display.pause()
            return
    except ValueError:
        print("  Invalid input.")
        display.pause()
        return

    course = courses[idx]
    print(f"\n  Assessing: {course.name} ({course.code})")

    scores = await conduct_course_assessment(db)
    await save_assessment(db, course.id, scores)
    print("\n  Assessment saved successfully.")
    display.pause()


async def view_courses_flow(db: aiosqlite.Connection) -> None:
    display.header("ALL ACTIVE COURSES")
    courses = await get_all_active(db)
    display.course_table(courses)

    if courses:
        detail = display.prompt("View course details? Enter number (or 0 to skip)")
        try:
            idx = int(detail) - 1
            if 0 <= idx < len(courses):
                display.course_summary(courses[idx])
        except ValueError:
            pass

    display.pause()


async def configure_weights_flow(db: aiosqlite.Connection) -> None:
    display.header("CONFIGURE ATTRIBUTE WEIGHTS")
    weights = await get_weights(db)
    display.weights_table(weights)

    print("\n  Attribute names:")
    all_attrs = list(DEFAULT_WEIGHTS.keys())
    for i, attr in enumerate(all_attrs, start=1):
        print(f"    {i}. {attr}")

    attr = display.prompt("Attribute name to update (or press Enter to cancel)")
    if not attr:
        return

    if attr not in weights and attr not in DEFAULT_WEIGHTS:
        print(f"  Unknown attribute '{attr}'.")
        display.pause()
        return

    weight_str = display.prompt(f"New weight for '{attr}' (0.1 – 1.0)")
    try:
        weight = float(weight_str)
        if not (0.0 <= weight <= 1.0):
            print("  Weight must be between 0.0 and 1.0.")
            display.pause()
            return
    except ValueError:
        print("  Invalid weight value.")
        display.pause()
        return

    await update_weight(db, attr, weight)
    print(f"\n  Updated '{attr}' weight to {weight:.2f}")
    display.pause()


async def configure_system_flow(db: aiosqlite.Connection) -> None:
    display.header("SYSTEM CONFIGURATION")

    threshold_str = await get_config(db, "threshold")
    top_k_str = await get_config(db, "top_k")
    print(f"\n  Current threshold : {threshold_str}")
    print(f"  Current top-k     : {top_k_str}")

    print("\n  1. Update threshold")
    print("  2. Update top-k")
    print("  3. Back")
    choice = display.prompt("Choice")

    if choice == "1":
        val = display.prompt("New threshold (0.0 – 1.0)")
        try:
            t = float(val)
            if 0.0 <= t <= 1.0:
                await set_config(db, "threshold", str(t))
                print(f"  Threshold updated to {t:.2f}")
            else:
                print("  Must be between 0.0 and 1.0.")
        except ValueError:
            print("  Invalid value.")

    elif choice == "2":
        val = display.prompt("New top-k (1 – 20)")
        try:
            k = int(val)
            if 1 <= k <= 20:
                await set_config(db, "top_k", str(k))
                print(f"  Top-k updated to {k}")
            else:
                print("  Must be between 1 and 20.")
        except ValueError:
            print("  Invalid value.")

    display.pause()


async def view_students_flow(db: aiosqlite.Connection) -> None:
    display.header("REGISTERED STUDENTS")
    students = await list_students(db)

    if not students:
        print("  No students registered.")
        display.pause()
        return

    print(f"\n  {'#':<4} {'Code':<15} {'Name':<25} {'Level':<10} {'Competency'}")
    print("  " + "-" * 65)
    for i, s in enumerate(students, start=1):
        comp = s.competency_level or "-"
        print(f"  {i:<4} {s.student_code:<15} {s.name:<25} {s.level:<10} {comp}")

    display.pause()


async def deactivate_course_flow(db: aiosqlite.Connection) -> None:
    display.header("DEACTIVATE COURSE")
    courses = await get_all_active(db)
    display.course_table(courses)

    choice = display.prompt("Select course number to deactivate (or 0 to cancel)")
    try:
        idx = int(choice) - 1
        if idx == -1:
            return
        if 0 <= idx < len(courses):
            course = courses[idx]
            confirm = display.prompt(f"Deactivate '{course.name}'? (y/n)")
            if confirm.lower() == "y":
                await deactivate_course(db, course.id)
                print(f"  Course '{course.name}' deactivated.")
        else:
            print("  Invalid selection.")
    except ValueError:
        print("  Invalid input.")

    display.pause()
