from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Any, Optional


@dataclass(frozen=True)
class GradeResult:
    """Outcome of grading one UserAnswer."""

    is_correct: bool
    points_awarded: Decimal
    max_points: Decimal
    strategy: str
    feedback: Optional[str] = None

    @property
    def percentage(self) -> float:
        if self.max_points == 0:
            return 0.0
        return float(self.points_awarded / self.max_points * 100)


@dataclass(frozen=True)
class ReviewItem:
    """Per-question review row returned after submit."""

    order: int
    question_id: int
    question_type: str
    prompt: str
    is_correct: bool
    points_awarded: Decimal
    max_points: Decimal
    your_answer: dict[str, Any]
    correct_answer: dict[str, Any]
    grading_strategy: str
    feedback: Optional[str] = None
