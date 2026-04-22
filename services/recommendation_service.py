import aiosqlite

from models.course import Course
from models.student import Student
from repositories.course_repo import get_all_active_with_assessments, get_value_popularity
from repositories.criteria_repo import get_config, get_weights
from repositories.student_repo import get_aspirations, get_student_by_id
from services.matching_service import compute_aspiration_e, compute_profile_e, compute_rv


async def recommend(
    db: aiosqlite.Connection, student_id: int
) -> list[dict]:
    student = await get_student_by_id(db, student_id)
    if student is None:
        return []

    student.aspirations = await get_aspirations(db, student_id)
    courses = await get_all_active_with_assessments(db)
    weights = await get_weights(db)

    popularity = {
        "programming_languages": await get_value_popularity(db, "programming_languages"),
        "topics": await get_value_popularity(db, "topics"),
        "orientations": await get_value_popularity(db, "orientations"),
    }

    threshold_str = await get_config(db, "threshold")
    top_k_str = await get_config(db, "top_k")
    threshold = float(threshold_str) if threshold_str else 0.5
    top_k = int(top_k_str) if top_k_str else 5

    results = []
    for course in courses:
        profile_e = compute_profile_e(student, course, popularity)
        aspiration_e = compute_aspiration_e(student.aspirations, course.assessments)
        sav, mv, rv = compute_rv(profile_e, aspiration_e, weights)

        if rv >= threshold:
            results.append({
                "course": course,
                "rv": rv,
                "sav": sav,
                "mv": mv,
                "profile_e": profile_e,
                "aspiration_e": aspiration_e,
                "is_match": True,
            })

    results.sort(key=lambda x: x["rv"], reverse=True)
    return results[:top_k]


async def score_all_courses(
    db: aiosqlite.Connection, student_id: int
) -> list[dict]:
    """Like recommend() but returns ALL courses with their rv scores (no threshold filter)."""
    student = await get_student_by_id(db, student_id)
    if student is None:
        return []

    student.aspirations = await get_aspirations(db, student_id)
    courses = await get_all_active_with_assessments(db)
    weights = await get_weights(db)

    popularity = {
        "programming_languages": await get_value_popularity(db, "programming_languages"),
        "topics": await get_value_popularity(db, "topics"),
        "orientations": await get_value_popularity(db, "orientations"),
    }

    threshold_str = await get_config(db, "threshold")
    threshold = float(threshold_str) if threshold_str else 0.5

    results = []
    for course in courses:
        profile_e = compute_profile_e(student, course, popularity)
        aspiration_e = compute_aspiration_e(student.aspirations, course.assessments)
        sav, mv, rv = compute_rv(profile_e, aspiration_e, weights)
        results.append({
            "course": course,
            "rv": rv,
            "sav": sav,
            "mv": mv,
            "is_match": rv >= threshold,
        })

    results.sort(key=lambda x: x["rv"], reverse=True)
    return results
