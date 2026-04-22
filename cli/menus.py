import aiosqlite

import cli.display as display
from cli.admin_flow import (
    add_course_flow,
    assess_course_flow,
    configure_system_flow,
    configure_weights_flow,
    deactivate_course_flow,
    view_courses_flow,
    view_students_flow,
)
from cli.student_flow import (
    aspiration_survey_flow,
    competency_test_flow,
    get_recommendations_flow,
    registration_flow,
)
from db.database import get_db


async def student_menu(db: aiosqlite.Connection) -> None:
    while True:
        display.header("STUDENT PORTAL")
        print("  1. Register")
        print("  2. Take Competency Test")
        print("  3. Complete Aspiration Survey")
        print("  4. Get Course Recommendations")
        print("  5. Back to Main Menu")

        choice = display.prompt("Choice")
        if choice == "1":
            await registration_flow(db)
        elif choice == "2":
            await competency_test_flow(db)
        elif choice == "3":
            await aspiration_survey_flow(db)
        elif choice == "4":
            await get_recommendations_flow(db)
        elif choice == "5":
            break
        else:
            print("  Invalid choice.")


async def admin_menu(db: aiosqlite.Connection) -> None:
    while True:
        display.header("ADMIN PORTAL")
        print("  1. Add Course")
        print("  2. Assess Course (Kansei Survey)")
        print("  3. View All Courses")
        print("  4. Deactivate Course")
        print("  5. View All Students")
        print("  6. Configure Attribute Weights")
        print("  7. System Settings (Threshold / Top-K)")
        print("  8. Back to Main Menu")

        choice = display.prompt("Choice")
        if choice == "1":
            await add_course_flow(db)
        elif choice == "2":
            await assess_course_flow(db)
        elif choice == "3":
            await view_courses_flow(db)
        elif choice == "4":
            await deactivate_course_flow(db)
        elif choice == "5":
            await view_students_flow(db)
        elif choice == "6":
            await configure_weights_flow(db)
        elif choice == "7":
            await configure_system_flow(db)
        elif choice == "8":
            break
        else:
            print("  Invalid choice.")


async def main_menu() -> None:
    while True:
        async with get_db() as db:
            display.header("E-LEARNING COURSE RECOMMENDER")
            print("  Intelligent recommendation using Kansei Engineering")
            print("  & Context Matching Algorithm\n")
            print("  1. Student Portal")
            print("  2. Admin Portal")
            print("  3. Exit")

            choice = display.prompt("Choice")
            if choice == "1":
                await student_menu(db)
            elif choice == "2":
                await admin_menu(db)
            elif choice == "3":
                print("\n  Goodbye!\n")
                break
            else:
                print("  Invalid choice.")
