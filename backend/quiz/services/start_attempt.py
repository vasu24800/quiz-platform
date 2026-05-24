from __future__ import annotations

from django.conf import settings
from django.db import transaction

from ..exceptions import InsufficientQuestionsError
from ..models import AttemptStatus, QuizAttempt, QuizAttemptQuestion
from .question_selection import select_random_questions


@transaction.atomic
def start_quiz_attempt(
    session_key: str,
    *,
    category_id: int | None = None,
    difficulty: str | None = None,
) -> QuizAttempt:
    """
    Create a new in-progress attempt with exactly N unique random questions.
    DB constraints on QuizAttemptQuestion guarantee no duplicate question per attempt.
    """
    count = settings.QUIZ_QUESTIONS_PER_ATTEMPT

    try:
        selected = select_random_questions(
            category_id=category_id,
            difficulty=difficulty or None,
            count=count,
        )
    except ValueError as exc:
        available = exc.args[0] if exc.args else 0
        raise InsufficientQuestionsError(available=available, required=count) from exc

    attempt = QuizAttempt.objects.create(
        session_key=session_key,
        status=AttemptStatus.IN_PROGRESS,
        question_count=count,
    )

    QuizAttemptQuestion.objects.bulk_create(
        [
            QuizAttemptQuestion(attempt=attempt, question=q, order=index)
            for index, q in enumerate(selected, start=1)
        ],
    )

    return attempt
