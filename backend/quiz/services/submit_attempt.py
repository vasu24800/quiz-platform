from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from ..exceptions import (
    AttemptAlreadySubmittedError,
    AttemptNotInProgressError,
    InvalidAnswerPayloadError,
)
from ..grading import grading_engine
from ..grading.types import ReviewItem
from ..models import AttemptStatus, QuizAttempt, UserAnswer
from .answer_payload import (
    AnswerPayload,
    apply_answer_payload,
    build_payload_from_dict,
    validate_submit_orders,
)
from .review import build_review_item


@dataclass
class SubmitResult:
    attempt: QuizAttempt
    review: list[ReviewItem]
    correct_count: int
    percentage: float


@transaction.atomic
def submit_quiz_attempt(attempt_id: int, answers_data: list[dict]) -> SubmitResult:
    """
    Grade and finalize an attempt inside a transaction with row lock.
    Idempotent guard: second submit raises AttemptAlreadySubmittedError.
    """
    attempt = (
        QuizAttempt.objects.select_for_update()
        .prefetch_related(
            "attempt_questions__question__choices",
            "attempt_questions__question__validation_rule",
        )
        .get(pk=attempt_id)
    )

    if attempt.status == AttemptStatus.SUBMITTED:
        raise AttemptAlreadySubmittedError(attempt_id)

    if attempt.status != AttemptStatus.IN_PROGRESS:
        raise AttemptNotInProgressError(attempt_id, attempt.status)

    order_map = {aq.order: aq for aq in attempt.attempt_questions.all()}
    valid_orders = set(order_map.keys())

    payloads = [build_payload_from_dict(item) for item in answers_data]
    try:
        validate_submit_orders(attempt.question_count, payloads, valid_orders)
    except InvalidAnswerPayloadError as exc:
        raise exc

    review: list[ReviewItem] = []
    correct_count = 0

    for payload in payloads:
        aq = order_map[payload.order]
        question = aq.question

        if payload.order not in order_map:
            raise InvalidAnswerPayloadError(payload.order, "Unknown question order.")

        user_answer, _ = UserAnswer.objects.get_or_create(attempt_question=aq)

        try:
            apply_answer_payload(user_answer, question, payload)
        except InvalidAnswerPayloadError:
            raise

        grade_result = grading_engine.grade(user_answer)
        if grade_result.is_correct:
            correct_count += 1
        review.append(build_review_item(user_answer, grade_result))

    total_score = sum(item.points_awarded for item in review)
    max_score = sum(aq.question.points for aq in order_map.values())
    percentage = float(total_score / max_score * 100) if max_score else 0.0

    attempt.score = Decimal(str(total_score))
    attempt.max_score = Decimal(str(max_score))
    attempt.status = AttemptStatus.SUBMITTED
    attempt.submitted_at = timezone.now()
    attempt.save(update_fields=["score", "max_score", "status", "submitted_at"])

    return SubmitResult(
        attempt=attempt,
        review=review,
        correct_count=correct_count,
        percentage=percentage,
    )
