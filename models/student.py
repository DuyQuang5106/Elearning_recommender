from dataclasses import dataclass, field


@dataclass
class Student:
    id: int | None
    name: str
    student_code: str
    subject: str
    email: str
    level: str
    level_english: str
    cpa: str
    programming_languages: list[str] = field(default_factory=list)
    topics: list[str] = field(default_factory=list)
    orientations: list[str] = field(default_factory=list)
    competency_score: int | None = None
    competency_level: str | None = None
    aspirations: dict[int, float] = field(default_factory=dict)
