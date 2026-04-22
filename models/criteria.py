from dataclasses import dataclass, field


@dataclass
class KanseiPair:
    id: int | None
    criteria_id: int
    negative_word: str
    positive_word: str
    pair_order: int


@dataclass
class Criterion:
    id: int | None
    code: str
    description: str
    display_order: int
    pairs: list[KanseiPair] = field(default_factory=list)


@dataclass
class SurveyAnswer:
    criteria_id: int
    pair_id: int
    chose_positive: bool
    agreement_level: float
