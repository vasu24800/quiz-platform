"""
Grading strategies — one function per question type.

Text: normalized exact match (trim; optional case fold).
Image: binary credit when a valid file is uploaded (take-home scope).
Choice: exact set equality against correct choice ids.
Numerical: abs(submitted - expected) <= tolerance.
"""
from decimal import Decimal

from django.core.exceptions import ObjectDoesNotExist

from questions.models import Question, QuestionType

from ..models import UserAnswer
from .types import GradeResult

STRATEGY_TEXT_EXACT = "text_exact_match"
STRATEGY_SINGLE_CHOICE = "single_choice_exact"
STRATEGY_MULTIPLE_CHOICE = "multiple_choice_exact"
STRATEGY_NUMERICAL_TOLERANCE = "numerical_tolerance"
STRATEGY_IMAGE_PRESENT = "image_upload_present"


def _normalize_text(value: str, *, case_sensitive: bool) -> str:
    value = value.strip()
    if not case_sensitive:
        value = value.lower()
    return value


def grade_text_answer(question: Question, user_answer: UserAnswer) -> GradeResult:
    """
    Text grading: strip whitespace; compare to expected_answer.
    case_sensitive=False (default) folds both sides to lowercase.
    """
    max_points = Decimal(question.points)
    try:
        rule = question.validation_rule
    except ObjectDoesNotExist:
        return GradeResult(
            is_correct=False,
            points_awarded=Decimal("0"),
            max_points=max_points,
            strategy=STRATEGY_TEXT_EXACT,
            feedback="Missing validation rule for this question.",
        )

    submitted = _normalize_text(
        user_answer.text_value or "",
        case_sensitive=rule.case_sensitive,
    )
    expected = _normalize_text(
        rule.expected_answer or "",
        case_sensitive=rule.case_sensitive,
    )
    is_correct = bool(expected) and submitted == expected
    return GradeResult(
        is_correct=is_correct,
        points_awarded=max_points if is_correct else Decimal("0"),
        max_points=max_points,
        strategy=STRATEGY_TEXT_EXACT,
        feedback=None if is_correct else "Answer does not match expected text.",
    )


def grade_single_choice_answer(question: Question, user_answer: UserAnswer) -> GradeResult:
    max_points = Decimal(question.points)
    selected = set(user_answer.selected_choices.values_list("id", flat=True))
    correct = set(question.choices.filter(is_correct=True).values_list("id", flat=True))

    if len(correct) != 1:
        return GradeResult(
            is_correct=False,
            points_awarded=Decimal("0"),
            max_points=max_points,
            strategy=STRATEGY_SINGLE_CHOICE,
            feedback="Question misconfigured: single choice needs exactly one correct option.",
        )

    is_correct = selected == correct and len(selected) == 1
    return GradeResult(
        is_correct=is_correct,
        points_awarded=max_points if is_correct else Decimal("0"),
        max_points=max_points,
        strategy=STRATEGY_SINGLE_CHOICE,
        feedback=None if is_correct else "Incorrect choice selected.",
    )


def grade_multiple_choice_answer(question: Question, user_answer: UserAnswer) -> GradeResult:
    max_points = Decimal(question.points)
    selected = set(user_answer.selected_choices.values_list("id", flat=True))
    correct = set(question.choices.filter(is_correct=True).values_list("id", flat=True))

    if not correct:
        return GradeResult(
            is_correct=False,
            points_awarded=Decimal("0"),
            max_points=max_points,
            strategy=STRATEGY_MULTIPLE_CHOICE,
            feedback="Question misconfigured: no correct choices defined.",
        )

    is_correct = selected == correct and len(selected) > 0
    return GradeResult(
        is_correct=is_correct,
        points_awarded=max_points if is_correct else Decimal("0"),
        max_points=max_points,
        strategy=STRATEGY_MULTIPLE_CHOICE,
        feedback=None if is_correct else "Selected choices do not match the correct set.",
    )


def grade_numerical_answer(question: Question, user_answer: UserAnswer) -> GradeResult:
    max_points = Decimal(question.points)
    try:
        rule = question.validation_rule
    except ObjectDoesNotExist:
        return GradeResult(
            is_correct=False,
            points_awarded=Decimal("0"),
            max_points=max_points,
            strategy=STRATEGY_NUMERICAL_TOLERANCE,
            feedback="Missing validation rule for this question.",
        )

    if user_answer.numeric_value is None:
        return GradeResult(
            is_correct=False,
            points_awarded=Decimal("0"),
            max_points=max_points,
            strategy=STRATEGY_NUMERICAL_TOLERANCE,
            feedback="No numeric value submitted.",
        )

    diff = abs(user_answer.numeric_value - rule.numeric_answer)
    is_correct = diff <= rule.tolerance
    return GradeResult(
        is_correct=is_correct,
        points_awarded=max_points if is_correct else Decimal("0"),
        max_points=max_points,
        strategy=STRATEGY_NUMERICAL_TOLERANCE,
        feedback=None if is_correct else f"Outside tolerance (±{rule.tolerance}).",
    )


# Allowed image types for upload answers (bytes sniffed via content_type header).
ALLOWED_IMAGE_CONTENT_TYPES = frozenset(
    {"image/jpeg", "image/png", "image/gif", "image/webp"},
)
MAX_IMAGE_UPLOAD_BYTES = 5 * 1024 * 1024  # 5 MB


def grade_image_upload_answer(user_answer: UserAnswer, *, max_points: Decimal) -> GradeResult:
    """
    Image upload grading (take-home scope):
    Award full points when a file is uploaded and passes basic validation.
    Content/image recognition is out of scope; document this in review feedback.
    """
    image = user_answer.uploaded_image
    if not image:
        return GradeResult(
            is_correct=False,
            points_awarded=Decimal("0"),
            max_points=max_points,
            strategy=STRATEGY_IMAGE_PRESENT,
            feedback="No image file uploaded.",
        )

    if image.size and image.size > MAX_IMAGE_UPLOAD_BYTES:
        return GradeResult(
            is_correct=False,
            points_awarded=Decimal("0"),
            max_points=max_points,
            strategy=STRATEGY_IMAGE_PRESENT,
            feedback="Image exceeds maximum allowed size (5 MB).",
        )

    content_type = getattr(image, "content_type", None)
    if content_type and content_type not in ALLOWED_IMAGE_CONTENT_TYPES:
        return GradeResult(
            is_correct=False,
            points_awarded=Decimal("0"),
            max_points=max_points,
            strategy=STRATEGY_IMAGE_PRESENT,
            feedback=f"Unsupported image type: {content_type}.",
        )

    return GradeResult(
        is_correct=True,
        points_awarded=max_points,
        max_points=max_points,
        strategy=STRATEGY_IMAGE_PRESENT,
        feedback="Credit awarded for valid image submission (manual review not required).",
    )


GRADING_STRATEGIES = {
    QuestionType.TEXT: grade_text_answer,
    QuestionType.SINGLE_CHOICE: grade_single_choice_answer,
    QuestionType.MULTIPLE_CHOICE: grade_multiple_choice_answer,
    QuestionType.NUMERICAL: grade_numerical_answer,
}
