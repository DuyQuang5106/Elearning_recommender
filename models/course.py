from dataclasses import dataclass, field


@dataclass
class Course:
    id: int | None
    name: str
    code: str
    subject: str
    teacher: str
    faculty: str
    lessons: str
    level: str
    level_english: str
    cpa: str
    programming_languages: list[str] = field(default_factory=list)
    topics: list[str] = field(default_factory=list)
    orientations: list[str] = field(default_factory=list)
    complexity: str = "basic"
    is_active: bool = True
    assessments: dict[int, float] = field(default_factory=dict)
