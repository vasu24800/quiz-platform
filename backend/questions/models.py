from django.db import models
from django.utils.text import slugify


class QuestionType(models.TextChoices):
    TEXT = "text", "Text"
    SINGLE_CHOICE = "single_choice", "Single Choice"
    MULTIPLE_CHOICE = "multiple_choice", "Multiple Choice"
    NUMERICAL = "numerical", "Numerical"
    IMAGE_UPLOAD = "image_upload", "Image Upload"


class Difficulty(models.TextChoices):
    EASY = "easy", "Easy"
    MEDIUM = "medium", "Medium"
    HARD = "hard", "Hard"


class Category(models.Model):
    """Groups questions for filtering and admin organization."""

    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "categories"
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Question(models.Model):
    """A single quiz question; type determines how it is answered and graded."""

    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="questions",
    )
    difficulty = models.CharField(max_length=10, choices=Difficulty.choices)
    question_type = models.CharField(max_length=20, choices=QuestionType.choices)
    prompt = models.TextField()
    image = models.ImageField(upload_to="questions/", blank=True, null=True)
    is_active = models.BooleanField(
        default=True,
        help_text="Inactive questions are excluded from random quiz draws.",
    )
    points = models.PositiveSmallIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["is_active", "question_type"]),
            models.Index(fields=["category", "difficulty"]),
        ]

    def __str__(self):
        return f"{self.get_question_type_display()}: {self.prompt[:50]}"


class Choice(models.Model):
    """Answer options for single_choice and multiple_choice questions."""

    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name="choices",
    )
    text = models.CharField(max_length=500)
    is_correct = models.BooleanField(default=False)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["question", "order"],
                name="unique_choice_order_per_question",
            ),
        ]

    def __str__(self):
        marker = " *" if self.is_correct else ""
        return f"{self.text[:40]}{marker}"


class ValidationRule(models.Model):
    """Grading rules for text and numerical questions (1:1 with Question)."""

    question = models.OneToOneField(
        Question,
        on_delete=models.CASCADE,
        related_name="validation_rule",
    )
    expected_answer = models.CharField(max_length=500, blank=True)
    case_sensitive = models.BooleanField(default=False)
    numeric_answer = models.DecimalField(
        max_digits=20,
        decimal_places=6,
        null=True,
        blank=True,
    )
    tolerance = models.DecimalField(max_digits=20, decimal_places=6, default=0)

    def __str__(self):
        return f"Validation for Q{self.question_id}"
