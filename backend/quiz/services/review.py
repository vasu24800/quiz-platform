from decimal import Decimal

from django.core.exceptions import ObjectDoesNotExist

from questions.models import QuestionType

from ..grading.strategies import (
    STRATEGY_IMAGE_PRESENT,
    STRATEGY_MULTIPLE_CHOICE,
    STRATEGY_NUMERICAL_TOLERANCE,
    STRATEGY_SINGLE_CHOICE,
    STRATEGY_TEXT_EXACT,
)
from ..grading.types import GradeResult, ReviewItem
from ..models import QuizAttempt, UserAnswer


def _your_answer_dict(user_answer: UserAnswer) -> dict:
    qtype = user_answer.attempt_question.question.question_type
    if qtype == QuestionType.TEXT:
        return {"text": user_answer.text_value}
    if qtype == QuestionType.NUMERICAL:
        return {"numeric": str(user_answer.numeric_value) if user_answer.numeric_value is not None else None}
    if qtype in (QuestionType.SINGLE_CHOICE, QuestionType.MULTIPLE_CHOICE):
        return {"choice_ids": list(user_answer.selected_choices.values_list("id", flat=True))}
    if qtype == QuestionType.IMAGE_UPLOAD:
        url = user_answer.uploaded_image.url if user_answer.uploaded_image else None
        return {"image_url": url}
    return {}


def _correct_answer_dict(question) -> dict:
    qtype = question.question_type
    if qtype in (QuestionType.SINGLE_CHOICE, QuestionType.MULTIPLE_CHOICE):
        return {
            "choice_ids": list(
                question.choices.filter(is_correct=True).values_list("id", flat=True),
            ),
        }
    if qtype == QuestionType.TEXT:
        try:
            return {"text": question.validation_rule.expected_answer}
        except ObjectDoesNotExist:
            return {"text": None}
    if qtype == QuestionType.NUMERICAL:
        try:
            rule = question.validation_rule
            return {
                "numeric": str(rule.numeric_answer),
                "tolerance": str(rule.tolerance),
            }
        except ObjectDoesNotExist:
            return {"numeric": None, "tolerance": None}
    if qtype == QuestionType.IMAGE_UPLOAD:
        return {"note": "Any valid uploaded image receives credit."}
    return {}


def build_review_item(user_answer: UserAnswer, grade_result: GradeResult) -> ReviewItem:
    aq = user_answer.attempt_question
    question = aq.question
    return ReviewItem(
        order=aq.order,
        question_id=question.id,
        question_type=question.question_type,
        prompt=question.prompt,
        is_correct=grade_result.is_correct,
        points_awarded=grade_result.points_awarded,
        max_points=grade_result.max_points,
        your_answer=_your_answer_dict(user_answer),
        correct_answer=_correct_answer_dict(question),
        grading_strategy=grade_result.strategy,
        feedback=grade_result.feedback,
    )


def _strategy_for_question_type(qtype: str) -> str:
    return {
        QuestionType.TEXT: STRATEGY_TEXT_EXACT,
        QuestionType.SINGLE_CHOICE: STRATEGY_SINGLE_CHOICE,
        QuestionType.MULTIPLE_CHOICE: STRATEGY_MULTIPLE_CHOICE,
        QuestionType.NUMERICAL: STRATEGY_NUMERICAL_TOLERANCE,
        QuestionType.IMAGE_UPLOAD: STRATEGY_IMAGE_PRESENT,
    }.get(qtype, "unknown")


def build_review_for_attempt(attempt: QuizAttempt) -> list[ReviewItem]:
    user_answers = (
        UserAnswer.objects.filter(attempt_question__attempt=attempt)
        .select_related("attempt_question__question")
        .prefetch_related("selected_choices", "attempt_question__question__choices")
        .order_by("attempt_question__order")
    )
    items = []
    for ua in user_answers:
        question = ua.attempt_question.question
        grade_result = GradeResult(
            is_correct=bool(ua.is_correct),
            points_awarded=ua.points_awarded,
            max_points=Decimal(question.points),
            strategy=_strategy_for_question_type(question.question_type),
            feedback=None,
        )
        items.append(build_review_item(ua, grade_result))
    return items
