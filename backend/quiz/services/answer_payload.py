"""Parse and validate incoming answer payloads before persistence."""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

from questions.models import Question, QuestionType

from ..exceptions import InvalidAnswerPayloadError
from ..models import QuizAttemptQuestion, UserAnswer


@dataclass
class AnswerPayload:
    order: int
    text_value: str | None = None
    numeric_value: Decimal | None = None
    choice_ids: list[int] | None = None
    image: object | None = None  # UploadedFile when multipart submit


def apply_answer_payload(
    user_answer: UserAnswer,
    question: Question,
    payload: AnswerPayload,
) -> None:
    """Write validated answer fields onto UserAnswer (not yet graded)."""
    user_answer.text_value = ""
    user_answer.numeric_value = None
    if user_answer.pk:
        user_answer.selected_choices.clear()

    qtype = question.question_type

    if qtype == QuestionType.TEXT:
        text = (payload.text_value or "").strip()
        if not text:
            raise InvalidAnswerPayloadError(payload.order, "Text answer is required.")
        user_answer.text_value = text

    elif qtype == QuestionType.NUMERICAL:
        if payload.numeric_value is None:
            raise InvalidAnswerPayloadError(payload.order, "Numeric answer is required.")
        user_answer.numeric_value = payload.numeric_value

    elif qtype in (QuestionType.SINGLE_CHOICE, QuestionType.MULTIPLE_CHOICE):
        choice_ids = payload.choice_ids or []
        valid_ids = set(question.choices.values_list("id", flat=True))
        if not choice_ids:
            raise InvalidAnswerPayloadError(payload.order, "At least one choice is required.")
        if not set(choice_ids).issubset(valid_ids):
            raise InvalidAnswerPayloadError(payload.order, "Invalid choice id(s) for this question.")
        if qtype == QuestionType.SINGLE_CHOICE and len(choice_ids) != 1:
            raise InvalidAnswerPayloadError(
                payload.order,
                "Single choice requires exactly one selection.",
            )
        user_answer.save()
        user_answer.selected_choices.set(
            question.choices.filter(id__in=choice_ids),
        )

    elif qtype == QuestionType.IMAGE_UPLOAD:
        if not payload.image:
            raise InvalidAnswerPayloadError(payload.order, "Image file is required.")
        user_answer.uploaded_image = payload.image

    else:
        raise InvalidAnswerPayloadError(payload.order, f"Unsupported question type: {qtype}")

    user_answer.save()


def parse_numeric_value(order: int, raw) -> Decimal:
    if raw in (None, ""):
        raise InvalidAnswerPayloadError(order, "Numeric answer is required.")
    try:
        return Decimal(str(raw))
    except (InvalidOperation, ValueError) as exc:
        raise InvalidAnswerPayloadError(order, "Invalid numeric value.") from exc


def build_payload_from_dict(data: dict) -> AnswerPayload:
    order = int(data["order"])
    numeric_raw = data.get("numeric_value")
    numeric_value = None
    if numeric_raw not in (None, ""):
        numeric_value = parse_numeric_value(order, numeric_raw)
    choice_ids = data.get("choice_ids") or data.get("choice_ids[]") or []
    return AnswerPayload(
        order=order,
        text_value=data.get("text_value"),
        numeric_value=numeric_value,
        choice_ids=list(choice_ids),
        image=data.get("image"),
    )


def validate_submit_orders(
    attempt_question_count: int,
    payloads: list[AnswerPayload],
    valid_orders: set[int],
) -> None:
    if len(payloads) != attempt_question_count:
        raise InvalidAnswerPayloadError(
            0,
            f"Expected {attempt_question_count} answers, got {len(payloads)}.",
        )
    orders = [p.order for p in payloads]
    if len(set(orders)) != len(orders):
        raise InvalidAnswerPayloadError(0, "Duplicate order values in answers.")
    if set(orders) != valid_orders:
        raise InvalidAnswerPayloadError(
            0,
            f"Answer orders must be {sorted(valid_orders)}.",
        )
