from __future__ import annotations

import random

from django.conf import settings

from questions.models import Question


def select_random_questions(
    *,
    category_id: int | None = None,
    difficulty: str | None = None,
    count: int | None = None,
) -> list[Question]:
    """
    Pick `count` distinct active questions using random.sample (no repeats).
    Raises ValueError when the pool is too small (caller maps to InsufficientQuestionsError).
    """
    count = count or settings.QUIZ_QUESTIONS_PER_ATTEMPT

    queryset = (
        Question.objects.filter(is_active=True)
        .select_related("category")
        .prefetch_related("choices")
    )
    if category_id is not None:
        queryset = queryset.filter(category_id=category_id)
    if difficulty:
        queryset = queryset.filter(difficulty=difficulty)

    pool = list(queryset)
    if len(pool) < count:
        raise ValueError(len(pool))

    return random.sample(pool, count)
