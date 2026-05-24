import json

from django_filters import rest_framework as django_filters
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response

from config.throttling import QuizAnonThrottle

from .exceptions import InvalidAnswerPayloadError
from .models import AttemptStatus, QuizAttempt
from .serializers import (
    QuizAttemptDetailSerializer,
    QuizAttemptListSerializer,
    QuizSubmitResultSerializer,
    StartQuizSerializer,
)
from .services import start_quiz_attempt, submit_quiz_attempt
from .utils import SESSION_HEADER, get_or_create_session_key


def _parse_submit_body(request) -> list[dict]:
    """
    Accept JSON body or multipart with `answers` as JSON string + per-order image files.
    """
    data = request.data
    answers = data.get("answers")

    if isinstance(answers, str):
        answers = json.loads(answers)

    if not isinstance(answers, list):
        raise InvalidAnswerPayloadError(0, "Field 'answers' must be a list.")

    merged = []
    for item in answers:
        row = dict(item)
        order = row.get("order")
        if order is not None:
            file_key = f"image_{order}"
            if file_key in data and not row.get("image"):
                row["image"] = data[file_key]
        merged.append(row)
    return merged


class QuizAttemptFilter(django_filters.FilterSet):
    status = django_filters.CharFilter()

    class Meta:
        model = QuizAttempt
        fields = ["status"]


class QuizAttemptViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Quiz engine API
    ---------------
    POST /api/v1/quiz-attempts/start/          Start attempt (5 unique random questions)
    GET  /api/v1/quiz-attempts/                List session attempts
    GET  /api/v1/quiz-attempts/{id}/           Attempt detail (questions or results)
    GET  /api/v1/quiz-attempts/{id}/results/   Submitted attempt summary + review
    POST /api/v1/quiz-attempts/{id}/submit/    Save answers, auto-grade, return score + review
    """

    parser_classes = [JSONParser, MultiPartParser, FormParser]
    throttle_classes = [QuizAnonThrottle]
    filterset_class = QuizAttemptFilter
    filter_backends = [django_filters.DjangoFilterBackend, filters.OrderingFilter]
    ordering_fields = ["started_at", "submitted_at"]
    ordering = ["-started_at"]

    def get_queryset(self):
        session_key = get_or_create_session_key(self.request)
        return (
            QuizAttempt.objects.filter(session_key=session_key)
            .prefetch_related(
                "attempt_questions__question__choices",
                "attempt_questions__question__validation_rule",
            )
        )

    def get_serializer_class(self):
        if self.action == "list":
            return QuizAttemptListSerializer
        return QuizAttemptDetailSerializer

    @action(detail=False, methods=["post"])
    def start(self, request):
        serializer = StartQuizSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        session_key = get_or_create_session_key(request)
        category_id = serializer.validated_data.get("category")
        difficulty = serializer.validated_data.get("difficulty")

        attempt = start_quiz_attempt(
            session_key=session_key,
            category_id=category_id,
            difficulty=difficulty,
        )

        detail = QuizAttemptDetailSerializer(
            self.get_queryset().get(pk=attempt.pk),
        )
        response = Response(detail.data, status=status.HTTP_201_CREATED)
        response[SESSION_HEADER] = session_key
        return response

    @action(detail=True, methods=["get"])
    def results(self, request, pk=None):
        attempt = self.get_object()
        if attempt.status != AttemptStatus.SUBMITTED:
            return Response(
                {"detail": "Results are available only after submission."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        serializer = QuizAttemptDetailSerializer(attempt)
        return Response(serializer.data)

    @action(detail=True, methods=["post"])
    def submit(self, request, pk=None):
        attempt = self.get_object()

        try:
            answers_data = _parse_submit_body(request)
        except (json.JSONDecodeError, TypeError, ValueError) as exc:
            return Response(
                {"detail": f"Invalid answers payload: {exc}"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        result = submit_quiz_attempt(attempt.pk, answers_data)
        serializer = QuizSubmitResultSerializer(result)
        return Response(serializer.data, status=status.HTTP_200_OK)
