from models.course import Course
from models.student import Student


def header(title: str) -> None:
    width = 60
    print("\n" + "=" * width)
    print(f" {title}")
    print("=" * width)


def section(title: str) -> None:
    print(f"\n--- {title} ---")


def student_summary(student: Student) -> None:
    section("Student Profile")
    print(f"  Name          : {student.name}")
    print(f"  Code          : {student.student_code}")
    print(f"  Subject       : {student.subject}")
    print(f"  Level         : {student.level}")
    print(f"  English       : {student.level_english}")
    print(f"  CPA           : {student.cpa}")
    print(f"  Languages     : {', '.join(student.programming_languages) or '-'}")
    print(f"  Topics        : {', '.join(student.topics) or '-'}")
    print(f"  Orientations  : {', '.join(student.orientations) or '-'}")
    comp = student.competency_level or "Not tested"
    score = student.competency_score
    print(f"  Competency    : {comp}" + (f" (score: {score})" if score is not None else ""))
    if student.aspirations:
        print(f"  Aspirations   : {len(student.aspirations)} criteria completed")


def course_summary(course: Course, index: int | None = None) -> None:
    prefix = f"[{index}] " if index is not None else ""
    print(f"\n  {prefix}{course.name} ({course.code})")
    print(f"      Subject    : {course.subject}")
    print(f"      Teacher    : {course.teacher}")
    print(f"      Level      : {course.level}")
    print(f"      English    : {course.level_english}")
    print(f"      CPA        : {course.cpa}")
    print(f"      Languages  : {', '.join(course.programming_languages) or '-'}")
    print(f"      Topics     : {', '.join(course.topics) or '-'}")
    print(f"      Orientation: {', '.join(course.orientations) or '-'}")
    print(f"      Complexity : {course.complexity}")
    assessed = "Yes" if course.assessments else "No"
    print(f"      Assessed   : {assessed}")


def recommendation_list(results: list[dict], threshold: float) -> None:
    if not results:
        print("\n  No courses matched your profile (rv >= threshold).")
        return

    print(f"\n  Found {len(results)} recommended course(s):\n")
    print(f"  {'#':<4} {'Course':<40} {'RV':>6}  {'Match'}")
    print("  " + "-" * 58)
    for i, r in enumerate(results, start=1):
        course: Course = r["course"]
        rv: float = r["rv"]
        match = "✓" if r["is_match"] else "✗"
        name = course.name[:38] + ".." if len(course.name) > 40 else course.name
        print(f"  {i:<4} {name:<40} {rv:>6.3f}  {match}")


def recommendation_detail(result: dict) -> None:
    course: Course = result["course"]
    section(f"Detail: {course.name} ({course.code})")
    print(f"  RV = {result['rv']:.4f}  (SAV={result['sav']:.4f}, MV={result['mv']:.4f})")

    print("\n  Profile attribute e-values:")
    for attr, val in result["profile_e"].items():
        print(f"    {attr:<25} {val:.4f}")

    if result.get("aspiration_e"):
        print("\n  Aspiration criteria e-values:")
        for cid, val in sorted(result["aspiration_e"].items()):
            print(f"    criteria_id={cid:<5} {val:.4f}")


def course_table(courses: list[Course]) -> None:
    if not courses:
        print("  No courses found.")
        return
    print(f"\n  {'#':<4} {'Code':<10} {'Name':<35} {'Level':<10} {'Complexity'}")
    print("  " + "-" * 72)
    for i, c in enumerate(courses, start=1):
        name = c.name[:33] + ".." if len(c.name) > 35 else c.name
        print(f"  {i:<4} {c.code:<10} {name:<35} {c.level:<10} {c.complexity}")


def weights_table(weights: dict[str, float]) -> None:
    section("Current Attribute Weights")
    for attr, w in sorted(weights.items()):
        print(f"  {attr:<25} {w:.2f}")


def prompt(msg: str) -> str:
    return input(f"\n  {msg}: ").strip()


def pause() -> None:
    input("\n  [Press Enter to continue]")
