import aiosqlite

from config import AGREEMENT_SCALE
from models.criteria import Criterion
from repositories.criteria_repo import get_all_with_words


def _prompt_agreement() -> float:
    print("\n  Agreement level:")
    for key, (label, _) in AGREEMENT_SCALE.items():
        print(f"    {key}. {label}")
    while True:
        choice = input("  Your choice: ").strip()
        if choice in AGREEMENT_SCALE:
            return AGREEMENT_SCALE[choice][1]
        print("  Invalid choice. Enter 1-5.")


def _conduct_criterion_survey(criterion: Criterion) -> float:
    print(f"\n  Criterion: {criterion.description}")
    scores: list[float] = []

    for pair in criterion.pairs:
        print(f"\n    Pair: [{pair.negative_word}] ←→ [{pair.positive_word}]")
        print("    Choose: 1. Negative word   2. Positive word")
        while True:
            choice = input("    Your choice: ").strip()
            if choice in ("1", "2"):
                chose_positive = choice == "2"
                break
            print("    Enter 1 or 2.")
        x = 1.0 if chose_positive else -1.0
        level = _prompt_agreement()
        scores.append(level * x)

    m = len(scores)
    return sum(scores) / m if m > 0 else 0.0


async def conduct_survey(
    db: aiosqlite.Connection,
) -> list[tuple[int, float]]:
    """Interactive Kansei survey. Returns list of (criteria_id, score)."""
    criteria = await get_all_with_words(db)
    results: list[tuple[int, float]] = []

    print("\n" + "=" * 60)
    print(" KANSEI ASPIRATION SURVEY")
    print(" For each criterion, evaluate each word pair.")
    print(" Choose the word that matches your feeling, then")
    print(" select how strongly you agree with that word.")
    print("=" * 60)

    for i, criterion in enumerate(criteria, start=1):
        print(f"\n[{i}/{len(criteria)}] {criterion.code.upper()}")
        score = _conduct_criterion_survey(criterion)
        results.append((criterion.id, score))

    return results


async def conduct_course_assessment(
    db: aiosqlite.Connection,
) -> list[tuple[int, float]]:
    """Admin-driven course assessment using same survey structure."""
    criteria = await get_all_with_words(db)
    results: list[tuple[int, float]] = []

    print("\n" + "=" * 60)
    print(" COURSE ASSESSMENT SURVEY")
    print(" Rate this course on each criterion using Kansei pairs.")
    print("=" * 60)

    for i, criterion in enumerate(criteria, start=1):
        print(f"\n[{i}/{len(criteria)}] {criterion.code.upper()}")
        score = _conduct_criterion_survey(criterion)
        results.append((criterion.id, score))

    return results
