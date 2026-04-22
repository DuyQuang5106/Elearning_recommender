import os

DB_PATH = os.path.join(os.path.dirname(__file__), "recommender.db")

AGREEMENT_SCALE: dict[str, tuple[str, float]] = {
    "1": ("Neutral", 0.0),
    "2": ("Considerations", 0.25),
    "3": ("Agree", 0.5),
    "4": ("Very Agree", 0.75),
    "5": ("Completely Agree", 1.0),
}

COMPETENCY_LEVELS = ["poor", "moderate", "decent", "advanced", "hard"]
COMPLEXITY_LEVELS = ["basic", "moderate", "decent", "advanced", "hard"]

NO_RESTRICTION_VALUES = {"no review", "not required", "not considered"}

DEFAULT_THRESHOLD = 0.5
DEFAULT_TOP_K = 5

DEFAULT_WEIGHTS: dict[str, float] = {
    "subject": 0.2,
    "level": 0.2,
    "cpa": 0.2,
    "level_english": 0.4,
    "programming_languages": 0.3,
    "topics": 0.7,
    "orientations": 0.5,
    "competency": 0.8,
    "aspiration": 0.5,
}


def score_to_competency_level(score: int) -> str:
    if score < 40:
        return "poor"
    if score < 60:
        return "moderate"
    if score < 80:
        return "decent"
    if score < 90:
        return "advanced"
    return "hard"
