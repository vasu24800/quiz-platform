from rest_framework import serializers

from questions.models import Category, Difficulty
from questions.serializers import QuestionPlayerSerializer

from .grading.types import ReviewItem
from .models import AttemptStatus, QuizAttempt, QuizAttemptQuestion, UserAnswer
from .services.submit_attempt import SubmitResult


class QuizAttemptListSerializer(serializers.ModelSerializer):
    percentage = serializers.SerializerMethodField()

    class Meta:
        model = QuizAttempt
        fields = [
            "id",
            "status",
            "score",
            "max_score",
            "percentage",
            "question_count",
            "started_at",
            "submitted_at",
        ]

    def get_percentage(self, obj):
        if obj.max_score and obj.score is not None and obj.max_score > 0:
            return round(float(obj.score / obj.max_score * 100), 2)
        return None


class AttemptQuestionSerializer(serializers.ModelSerializer):
    question = QuestionPlayerSerializer(read_only=True)

    class Meta:
        model = QuizAttemptQuestion
        fields = ["id", "order", "question"]


class ReviewItemSerializer(serializers.Serializer):
    order = serializers.IntegerField()
    question_id = serializers.IntegerField()
    question_type = serializers.CharField()
    prompt = serializers.CharField()
    is_correct = serializers.BooleanField()
    points_awarded = serializers.DecimalField(max_digits=8, decimal_places=2)
    max_points = serializers.DecimalField(max_digits=8, decimal_places=2)
    your_answer = serializers.DictField()
    correct_answer = serializers.DictField()
    grading_strategy = serializers.CharField()
    feedback = serializers.CharField(allow_null=True)

    @staticmethod
    def from_review_item(item: ReviewItem) -> dict:
        return {
            "order": item.order,
            "question_id": item.question_id,
            "question_type": item.question_type,
            "prompt": item.prompt,
            "is_correct": item.is_correct,
            "points_awarded": item.points_awarded,
            "max_points": item.max_points,
            "your_answer": item.your_answer,
            "correct_answer": item.correct_answer,
            "grading_strategy": item.grading_strategy,
            "feedback": item.feedback,
        }


class QuizAttemptDetailSerializer(serializers.ModelSerializer):
    attempt_questions = AttemptQuestionSerializer(many=True, read_only=True)
    review = serializers.SerializerMethodField()
    percentage = serializers.SerializerMethodField()
    correct_count = serializers.SerializerMethodField()

    class Meta:
        model = QuizAttempt
        fields = [
            "id",
            "status",
            "score",
            "max_score",
            "percentage",
            "correct_count",
            "question_count",
            "started_at",
            "submitted_at",
            "attempt_questions",
            "review",
        ]

    def get_percentage(self, obj):
        if obj.max_score and obj.score is not None and obj.max_score > 0:
            return round(float(obj.score / obj.max_score * 100), 2)
        return None

    def get_correct_count(self, obj):
        if obj.status != AttemptStatus.SUBMITTED:
            return None
        return UserAnswer.objects.filter(
            attempt_question__attempt=obj,
            is_correct=True,
        ).count()

    def get_review(self, obj):
        if obj.status != AttemptStatus.SUBMITTED:
            return []
        from .services.review import build_review_for_attempt

        items = build_review_for_attempt(obj)
        return [ReviewItemSerializer.from_review_item(i) for i in items]


class QuizSubmitResultSerializer(serializers.Serializer):
    """Immediate response shape after POST submit."""

    id = serializers.IntegerField(source="attempt.id")
    status = serializers.CharField(source="attempt.status")
    score = serializers.DecimalField(
        source="attempt.score",
        max_digits=8,
        decimal_places=2,
    )
    max_score = serializers.DecimalField(
        source="attempt.max_score",
        max_digits=8,
        decimal_places=2,
    )
    percentage = serializers.FloatField()
    correct_count = serializers.IntegerField()
    question_count = serializers.IntegerField(source="attempt.question_count")
    submitted_at = serializers.DateTimeField(source="attempt.submitted_at")
    review = serializers.SerializerMethodField()

    def get_review(self, obj: SubmitResult):
        return [ReviewItemSerializer.from_review_item(item) for item in obj.review]


class AnswerSubmitSerializer(serializers.Serializer):
    order = serializers.IntegerField(min_value=1)
    text_value = serializers.CharField(required=False, allow_blank=True)
    numeric_value = serializers.CharField(required=False, allow_blank=True)
    choice_ids = serializers.ListField(
        child=serializers.IntegerField(),
        required=False,
        default=list,
    )


class QuizSubmitSerializer(serializers.Serializer):
    answers = AnswerSubmitSerializer(many=True)


class StartQuizSerializer(serializers.Serializer):
    category = serializers.IntegerField(required=False, allow_null=True)
    difficulty = serializers.CharField(required=False, allow_blank=True)

    def validate_category(self, value):
        if value is None:
            return value
        if not Category.objects.filter(pk=value).exists():
            raise serializers.ValidationError("Category does not exist.")
        return value

    def validate_difficulty(self, value):
        if not value:
            return None
        if value not in dict(Difficulty.choices):
            raise serializers.ValidationError(
                f"Difficulty must be one of: {', '.join(dict(Difficulty.choices).keys())}.",
            )
        return value
