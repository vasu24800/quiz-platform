"""Centralized API error responses."""

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler

from quiz.exceptions import (
    AttemptAlreadySubmittedError,
    AttemptNotInProgressError,
    InsufficientQuestionsError,
    InvalidAnswerPayloadError,
    QuizEngineError,
)


def custom_exception_handler(exc, context):
    """Map domain exceptions to consistent JSON error bodies."""
    if isinstance(exc, InsufficientQuestionsError):
        return Response(
            {
                "detail": str(exc),
                "code": "insufficient_questions",
                "available": exc.available,
                "required": exc.required,
            },
            status=status.HTTP_400_BAD_REQUEST,
        )

    if isinstance(exc, AttemptAlreadySubmittedError):
        return Response(
            {"detail": str(exc), "code": "attempt_already_submitted"},
            status=status.HTTP_409_CONFLICT,
        )

    if isinstance(exc, AttemptNotInProgressError):
        return Response(
            {
                "detail": str(exc),
                "code": "attempt_not_in_progress",
                "status": exc.status,
            },
            status=status.HTTP_400_BAD_REQUEST,
        )

    if isinstance(exc, InvalidAnswerPayloadError):
        return Response(
            {
                "detail": exc.message,
                "code": "invalid_answer",
                "order": exc.order,
            },
            status=status.HTTP_400_BAD_REQUEST,
        )

    if isinstance(exc, QuizEngineError):
        return Response(
            {"detail": str(exc), "code": "quiz_engine_error"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    response = exception_handler(exc, context)
    if response is not None and isinstance(response.data, dict):
        if "detail" not in response.data and response.data:
            response.data = {
                "detail": "Validation failed.",
                "code": "validation_error",
                "errors": response.data,
            }
    return response
