from decimal import Decimal

from django.utils import timezone

from questions.models import QuestionType

from ..models import UserAnswer
from .strategies import GRADING_STRATEGIES, grade_image_upload_answer
from .types import GradeResult


class GradingEngine:
    """Routes a UserAnswer to the correct grading strategy and persists the outcome."""

    def grade(self, user_answer: UserAnswer) -> GradeResult:
        question = user_answer.attempt_question.question
        qtype = question.question_type

        if qtype == QuestionType.IMAGE_UPLOAD:
            result = grade_image_upload_answer(
                user_answer,
                max_points=Decimal(question.points),
            )
        else:
            strategy_fn = GRADING_STRATEGIES.get(qtype)
            if strategy_fn is None:
                result = GradeResult(
                    is_correct=False,
                    points_awarded=Decimal("0"),
                    max_points=Decimal(question.points),
                    strategy="unknown",
                    feedback=f"Unsupported question type: {qtype}",
                )
            else:
                result = strategy_fn(question, user_answer)

        user_answer.is_correct = result.is_correct
        user_answer.points_awarded = result.points_awarded
        user_answer.graded_at = timezone.now()
        user_answer.save(
            update_fields=["is_correct", "points_awarded", "graded_at"],
        )
        return result


# Module-level singleton for convenience
grading_engine = GradingEngine()
