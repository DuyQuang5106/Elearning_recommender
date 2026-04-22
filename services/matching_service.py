from config import (
    COMPETENCY_LEVELS,
    COMPLEXITY_LEVELS,
    NO_RESTRICTION_VALUES,
)
from models.course import Course
from models.student import Student


def compute_multi_value_e(
    student_values: list[str],
    course_values: list[str],
    popularity: dict[str, int],
) -> float:
    if not student_values:
        return 1.0

    p = {v.lower() for v in student_values}
    c = {v.lower() for v in course_values}
    intersection = p & c

    if not p:
        return 1.0

    size_ratio = len(intersection) / len(p)

    total_course_ts = sum(popularity.get(v, 0) for v in c)
    if total_course_ts == 0:
        popularity_ratio = 0.0
    else:
        intersection_ts = sum(popularity.get(v, 0) for v in intersection)
        popularity_ratio = intersection_ts / total_course_ts

    return 0.5 * (size_ratio + popularity_ratio)


def _single_e(student_val: str, course_val: str) -> float:
    if course_val.lower() in NO_RESTRICTION_VALUES:
        return 1.0
    return 1.0 if student_val.lower() == course_val.lower() else 0.0


def _english_e(student_val: str, course_val: str) -> float:
    if course_val.lower() in NO_RESTRICTION_VALUES:
        return 1.0
    try:
        s_score = int("".join(filter(str.isdigit, student_val)))
        c_score = int("".join(filter(str.isdigit, course_val)))
        return 1.0 if s_score >= c_score else 0.0
    except ValueError:
        return _single_e(student_val, course_val)


def _cpa_e(student_val: str, course_val: str) -> float:
    if course_val.lower() in NO_RESTRICTION_VALUES:
        return 1.0
    try:
        s_cpa = float(student_val)
        c_cpa = float(course_val)
        return 1.0 if s_cpa >= c_cpa else 0.0
    except ValueError:
        return _single_e(student_val, course_val)


def _competency_e(student_level: str | None, course_complexity: str) -> float:
    if student_level is None:
        return 0.0
    try:
        s_idx = COMPETENCY_LEVELS.index(student_level.lower())
        c_idx = COMPLEXITY_LEVELS.index(course_complexity.lower())
        return 1.0 if s_idx >= c_idx else 0.0
    except ValueError:
        return 0.0


def compute_profile_e(
    student: Student,
    course: Course,
    popularity: dict[str, dict[str, int]],
) -> dict[str, float]:
    return {
        "subject": _single_e(student.subject, course.subject),
        "level": _single_e(student.level, course.level),
        "cpa": _cpa_e(student.cpa, course.cpa),
        "level_english": _english_e(student.level_english, course.level_english),
        "programming_languages": compute_multi_value_e(
            student.programming_languages,
            course.programming_languages,
            popularity["programming_languages"],
        ),
        "topics": compute_multi_value_e(
            student.topics,
            course.topics,
            popularity["topics"],
        ),
        "orientations": compute_multi_value_e(
            student.orientations,
            course.orientations,
            popularity["orientations"],
        ),
        "competency": _competency_e(student.competency_level, course.complexity),
    }


def compute_aspiration_e(
    student_aspirations: dict[int, float],
    course_assessments: dict[int, float],
) -> dict[int, float]:
    result: dict[int, float] = {}
    for criteria_id, course_score in course_assessments.items():
        student_score = student_aspirations.get(criteria_id, 0.0)
        result[criteria_id] = 1.0 if course_score >= student_score else 0.0
    return result


def compute_rv(
    profile_e: dict[str, float],
    aspiration_e: dict[int, float],
    weights: dict[str, float],
) -> tuple[float, float, float]:
    sav = 0.0
    mv = 0.0

    profile_attrs = [
        "subject", "level", "cpa", "level_english",
        "programming_languages", "topics", "orientations",
    ]
    for attr in profile_attrs:
        w = weights.get(attr, 0.0)
        sav += profile_e.get(attr, 0.0) * w
        mv += w

    w_comp = weights.get("competency", 0.0)
    sav += profile_e.get("competency", 0.0) * w_comp
    mv += w_comp

    w_asp = weights.get("aspiration", 0.0)
    for e_val in aspiration_e.values():
        sav += e_val * w_asp
        mv += w_asp

    rv = sav / mv if mv > 0 else 0.0
    return sav, mv, rv
