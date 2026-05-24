from django.db import models

from questions.models import Choice, Question


class AttemptStatus(models.TextChoices):
    IN_PROGRESS = "in_progress", "In Progress"
    SUBMITTED = "submitted", "Submitted"


class QuizAttempt(models.Model):
    """One quiz session: 5 random questions, scored on submit."""

    session_key = models.CharField(
        max_length=64,
        db_index=True,
        help_text="Anonymous player id (cookie/header) to list previous attempts.",
    )
    status = models.CharField(
        max_length=20,
        choices=AttemptStatus.choices,
        default=AttemptStatus.IN_PROGRESS,
    )
    score = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    max_score = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    question_count = models.PositiveSmallIntegerField(default=5)
    started_at = models.DateTimeField(auto_now_add=True)
    submitted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-started_at"]

    def __str__(self):
        return f"Attempt {self.pk} ({self.status})"


class QuizAttemptQuestion(models.Model):
    """Links a fixed set of questions to an attempt (prevents reshuffle on refresh)."""

    attempt = models.ForeignKey(
        QuizAttempt,
        on_delete=models.CASCADE,
        related_name="attempt_questions",
    )
    question = models.ForeignKey(
        Question,
        on_delete=models.PROTECT,
        related_name="attempt_usages",
    )
    order = models.PositiveSmallIntegerField()

    class Meta:
        ordering = ["order"]
        constraints = [
            models.UniqueConstraint(
                fields=["attempt", "question"],
                name="unique_question_per_attempt",
            ),
            models.UniqueConstraint(
                fields=["attempt", "order"],
                name="unique_order_per_attempt",
            ),
        ]

    def __str__(self):
        return f"Attempt {self.attempt_id} Q{self.order}"


class UserAnswer(models.Model):
    """Player response for one question in an attempt, with grading outcome."""

    attempt_question = models.OneToOneField(
        QuizAttemptQuestion,
        on_delete=models.CASCADE,
        related_name="user_answer",
    )
    text_value = models.TextField(blank=True)
    numeric_value = models.DecimalField(
        max_digits=20,
        decimal_places=6,
        null=True,
        blank=True,
    )
    uploaded_image = models.ImageField(
        upload_to="answers/",
        blank=True,
        null=True,
    )
    selected_choices = models.ManyToManyField(
        Choice,
        blank=True,
        related_name="user_answers",
    )
    is_correct = models.BooleanField(null=True, blank=True)
    points_awarded = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    graded_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Answer for attempt_question {self.attempt_question_id}"
