import aiosqlite

import cli.display as display
from config import COMPETENCY_LEVELS, COMPLEXITY_LEVELS, score_to_competency_level
from repositories.criteria_repo import get_config
from repositories.student_repo import (
    create_student,
    get_aspirations,
    get_student_by_code,
    save_aspirations,
    update_competency,
)
from services.kansei_service import conduct_survey
from services.recommendation_service import recommend, score_all_courses
from models.student import Student


async def registration_flow(db: aiosqlite.Connection) -> Student | None:
    display.header("STUDENT REGISTRATION")

    name = display.prompt("Full name")
    if not name:
        print("  Name cannot be empty.")
        return None

    code = display.prompt("Student code")
    if not code:
        print("  Student code cannot be empty.")
        return None

    existing = await get_student_by_code(db, code)
    if existing:
        print(f"  Student code '{code}' already registered.")
        return None

    subject = display.prompt("Subject/Major (e.g. HTTT, Software Engineering)")
    email = display.prompt("Email")
    level = display.prompt("Academic level (e.g. Year 1, Year 2, Year 3)")
    level_english = display.prompt("English level (e.g. 450 TOEIC, or 'No review')")
    cpa = display.prompt("CPA (e.g. 3.2, or 'N/A')")

    print("\n  Programming languages (comma-separated, e.g. Java, Python):")
    langs_input = display.prompt("Languages")
    programming_languages = [l.strip() for l in langs_input.split(",") if l.strip()]

    print("\n  Topics of interest (comma-separated, e.g. deep learning, web programming):")
    topics_input = display.prompt("Topics")
    topics = [t.strip() for t in topics_input.split(",") if t.strip()]

    print("\n  Future orientation (comma-separated, e.g. programmer, machine engineer/artificial intelligence):")
    orient_input = display.prompt("Orientations")
    orientations = [o.strip() for o in orient_input.split(",") if o.strip()]

    student = Student(
        id=None,
        name=name,
        student_code=code,
        subject=subject,
        email=email,
        level=level,
        level_english=level_english,
        cpa=cpa,
        programming_languages=programming_languages,
        topics=topics,
        orientations=orientations,
    )
    student = await create_student(db, student)
    print(f"\n  Registered successfully! (ID: {student.id})")
    display.pause()
    return student


async def competency_test_flow(db: aiosqlite.Connection) -> None:
    display.header("COMPETENCY ASSESSMENT TEST")

    code = display.prompt("Enter your student code")
    student = await get_student_by_code(db, code)
    if student is None:
        print("  Student not found.")
        display.pause()
        return

    print(f"\n  Student: {student.name}")
    print(
        "\n  This is a simplified competency assessment."
        "\n  Enter your test score (0-100):"
    )
    print("\n  Score ranges:")
    print("    0-39  → poor")
    print("    40-59 → moderate")
    print("    60-79 → decent")
    print("    80-89 → advanced")
    print("    90-100 → hard")

    while True:
        score_str = display.prompt("Score")
        try:
            score = int(score_str)
            if 0 <= score <= 100:
                break
            print("  Score must be between 0 and 100.")
        except ValueError:
            print("  Enter a valid integer.")

    level = score_to_competency_level(score)
    await update_competency(db, student.id, score, level)
    print(f"\n  Competency level: {level} (score: {score})")
    display.pause()


async def aspiration_survey_flow(db: aiosqlite.Connection) -> None:
    display.header("ASPIRATION SURVEY")

    code = display.prompt("Enter your student code")
    student = await get_student_by_code(db, code)
    if student is None:
        print("  Student not found.")
        display.pause()
        return

    print(f"\n  Student: {student.name}")

    existing = await get_aspirations(db, student.id)
    if existing:
        confirm = display.prompt("You already have survey results. Overwrite? (y/n)")
        if confirm.lower() != "y":
            display.pause()
            return

    scores = await conduct_survey(db)
    await save_aspirations(db, student.id, scores)

    print("\n  Survey completed!")
    print(f"  Saved {len(scores)} criteria scores.")
    display.pause()


async def get_recommendations_flow(db: aiosqlite.Connection) -> None:
    display.header("COURSE RECOMMENDATIONS")

    code = display.prompt("Enter your student code")
    student = await get_student_by_code(db, code)
    if student is None:
        print("  Student not found.")
        display.pause()
        return

    display.student_summary(student)

    aspirations = await get_aspirations(db, student.id)
    if not aspirations:
        print("\n  Warning: No aspiration survey results found.")
        print("  Recommendations will be based on profile only.")

    if student.competency_level is None:
        print("  Warning: No competency test completed.")

    threshold_str = await get_config(db, "threshold")
    threshold = float(threshold_str) if threshold_str else 0.5

    print(f"\n  Computing recommendations (threshold: {threshold:.2f})...")
    results = await recommend(db, student.id)

    display.recommendation_list(results, threshold)

    if results:
        while True:
            choice = display.prompt("View details? Enter course number (or 0 to skip)")
            try:
                idx = int(choice)
                if idx == 0:
                    break
                if 1 <= idx <= len(results):
                    display.recommendation_detail(results[idx - 1])
                else:
                    print(f"  Enter a number between 1 and {len(results)}.")
            except ValueError:
                print("  Enter a valid number.")

    show_all = display.prompt("Show all courses with scores? (y/n)")
    if show_all.lower() == "y":
        all_results = await score_all_courses(db, student.id)
        display.header("ALL COURSES (SCORED)")
        display.recommendation_list(all_results, threshold)

    display.pause()
