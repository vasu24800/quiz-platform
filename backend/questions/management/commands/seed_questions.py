"""
Seed the database with categories and 24+ questions (all question types).

Usage:
  python manage.py seed_questions
  python manage.py seed_questions --flush   # delete existing bank first
"""
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from questions.models import (
    Category,
    Choice,
    Difficulty,
    Question,
    QuestionType,
    ValidationRule,
)

CATEGORIES = [
    "General Knowledge",
    "Science",
    "Geography",
    "Mathematics",
    "History",
]

# 24 questions: 5 text, 6 single, 5 multiple, 5 numerical, 3 image_upload
SEED_QUESTIONS = [
    # --- Text (5) ---
    {
        "category": "Geography",
        "difficulty": Difficulty.EASY,
        "question_type": QuestionType.TEXT,
        "prompt": "What is the capital of France?",
        "points": 1,
        "validation_rule": {"expected_answer": "Paris", "case_sensitive": False},
    },
    {
        "category": "Science",
        "difficulty": Difficulty.EASY,
        "question_type": QuestionType.TEXT,
        "prompt": "What gas do plants absorb from the atmosphere during photosynthesis?",
        "points": 1,
        "validation_rule": {"expected_answer": "carbon dioxide", "case_sensitive": False},
    },
    {
        "category": "History",
        "difficulty": Difficulty.MEDIUM,
        "question_type": QuestionType.TEXT,
        "prompt": "Who was the first President of the United States?",
        "points": 2,
        "validation_rule": {"expected_answer": "George Washington", "case_sensitive": False},
    },
    {
        "category": "General Knowledge",
        "difficulty": Difficulty.MEDIUM,
        "question_type": QuestionType.TEXT,
        "prompt": "What is the chemical symbol for gold? (case sensitive)",
        "points": 1,
        "validation_rule": {"expected_answer": "Au", "case_sensitive": True},
    },
    {
        "category": "Science",
        "difficulty": Difficulty.HARD,
        "question_type": QuestionType.TEXT,
        "prompt": "What is the powerhouse of the cell?",
        "points": 2,
        "validation_rule": {"expected_answer": "mitochondria", "case_sensitive": False},
    },
    # --- Single choice (6) ---
    {
        "category": "General Knowledge",
        "difficulty": Difficulty.EASY,
        "question_type": QuestionType.SINGLE_CHOICE,
        "prompt": "How many continents are there on Earth?",
        "points": 1,
        "choices": [
            ("5", False, 1),
            ("6", False, 2),
            ("7", True, 3),
            ("8", False, 4),
        ],
    },
    {
        "category": "Science",
        "difficulty": Difficulty.EASY,
        "question_type": QuestionType.SINGLE_CHOICE,
        "prompt": "Which planet is known as the Red Planet?",
        "points": 1,
        "choices": [
            ("Venus", False, 1),
            ("Mars", True, 2),
            ("Jupiter", False, 3),
            ("Saturn", False, 4),
        ],
    },
    {
        "category": "Geography",
        "difficulty": Difficulty.MEDIUM,
        "question_type": QuestionType.SINGLE_CHOICE,
        "prompt": "Which is the longest river in the world?",
        "points": 2,
        "choices": [
            ("Amazon", False, 1),
            ("Nile", True, 2),
            ("Yangtze", False, 3),
            ("Mississippi", False, 4),
        ],
    },
    {
        "category": "History",
        "difficulty": Difficulty.MEDIUM,
        "question_type": QuestionType.SINGLE_CHOICE,
        "prompt": "In which year did World War II end?",
        "points": 2,
        "choices": [
            ("1943", False, 1),
            ("1944", False, 2),
            ("1945", True, 3),
            ("1946", False, 4),
        ],
    },
    {
        "category": "Mathematics",
        "difficulty": Difficulty.EASY,
        "question_type": QuestionType.SINGLE_CHOICE,
        "prompt": "What is 15 + 27?",
        "points": 1,
        "choices": [
            ("40", False, 1),
            ("41", False, 2),
            ("42", True, 3),
            ("43", False, 4),
        ],
    },
    {
        "category": "Science",
        "difficulty": Difficulty.HARD,
        "question_type": QuestionType.SINGLE_CHOICE,
        "prompt": "What is the speed of light in vacuum (approx.)?",
        "points": 2,
        "choices": [
            ("300,000 km/s", True, 1),
            ("150,000 km/s", False, 2),
            ("3,000 km/s", False, 3),
            ("30,000 km/s", False, 4),
        ],
    },
    # --- Multiple choice (5) ---
    {
        "category": "Science",
        "difficulty": Difficulty.MEDIUM,
        "question_type": QuestionType.MULTIPLE_CHOICE,
        "prompt": "Which of the following are mammals? (Select all that apply)",
        "points": 2,
        "choices": [
            ("Dolphin", True, 1),
            ("Shark", False, 2),
            ("Bat", True, 3),
            ("Salmon", False, 4),
        ],
    },
    {
        "category": "Geography",
        "difficulty": Difficulty.MEDIUM,
        "question_type": QuestionType.MULTIPLE_CHOICE,
        "prompt": "Which countries are in Scandinavia? (Select all that apply)",
        "points": 2,
        "choices": [
            ("Norway", True, 1),
            ("Finland", True, 2),
            ("Germany", False, 3),
            ("Sweden", True, 4),
        ],
    },
    {
        "category": "General Knowledge",
        "difficulty": Difficulty.EASY,
        "question_type": QuestionType.MULTIPLE_CHOICE,
        "prompt": "Which are primary colors in traditional painting? (Select all that apply)",
        "points": 1,
        "choices": [
            ("Red", True, 1),
            ("Green", False, 2),
            ("Blue", True, 3),
            ("Yellow", True, 4),
        ],
    },
    {
        "category": "Mathematics",
        "difficulty": Difficulty.MEDIUM,
        "question_type": QuestionType.MULTIPLE_CHOICE,
        "prompt": "Which numbers are prime? (Select all that apply)",
        "points": 2,
        "choices": [
            ("2", True, 1),
            ("4", False, 2),
            ("7", True, 3),
            ("9", False, 4),
        ],
    },
    {
        "category": "History",
        "difficulty": Difficulty.HARD,
        "question_type": QuestionType.MULTIPLE_CHOICE,
        "prompt": "Which events occurred in the 20th century? (Select all that apply)",
        "points": 2,
        "choices": [
            ("Moon landing (1969)", True, 1),
            ("Fall of Berlin Wall (1989)", True, 2),
            ("French Revolution (1789)", False, 3),
            ("World Wide Web popularized (1990s)", True, 4),
        ],
    },
    # --- Numerical (5) ---
    {
        "category": "Mathematics",
        "difficulty": Difficulty.EASY,
        "question_type": QuestionType.NUMERICAL,
        "prompt": "What is 12 × 8?",
        "points": 1,
        "validation_rule": {
            "numeric_answer": Decimal("96"),
            "tolerance": Decimal("0"),
        },
    },
    {
        "category": "Mathematics",
        "difficulty": Difficulty.MEDIUM,
        "question_type": QuestionType.NUMERICAL,
        "prompt": "What is π rounded to two decimal places?",
        "points": 2,
        "validation_rule": {
            "numeric_answer": Decimal("3.14"),
            "tolerance": Decimal("0.01"),
        },
    },
    {
        "category": "Science",
        "difficulty": Difficulty.MEDIUM,
        "question_type": QuestionType.NUMERICAL,
        "prompt": "At what temperature Celsius does water boil at sea level?",
        "points": 1,
        "validation_rule": {
            "numeric_answer": Decimal("100"),
            "tolerance": Decimal("0.5"),
        },
    },
    {
        "category": "Geography",
        "difficulty": Difficulty.HARD,
        "question_type": QuestionType.NUMERICAL,
        "prompt": "How many US states are there?",
        "points": 2,
        "validation_rule": {
            "numeric_answer": Decimal("50"),
            "tolerance": Decimal("0"),
        },
    },
    {
        "category": "General Knowledge",
        "difficulty": Difficulty.EASY,
        "question_type": QuestionType.NUMERICAL,
        "prompt": "How many days are in a leap year?",
        "points": 1,
        "validation_rule": {
            "numeric_answer": Decimal("366"),
            "tolerance": Decimal("0"),
        },
    },
    # --- Image upload (3) ---
    {
        "category": "General Knowledge",
        "difficulty": Difficulty.EASY,
        "question_type": QuestionType.IMAGE_UPLOAD,
        "prompt": "Upload a photo of something red (any object).",
        "points": 1,
    },
    {
        "category": "Science",
        "difficulty": Difficulty.MEDIUM,
        "question_type": QuestionType.IMAGE_UPLOAD,
        "prompt": "Upload a sketch or diagram labeling the parts of a plant (stem, leaf, root).",
        "points": 2,
    },
    {
        "category": "Geography",
        "difficulty": Difficulty.MEDIUM,
        "question_type": QuestionType.IMAGE_UPLOAD,
        "prompt": "Upload an image of a map or globe showing any continent.",
        "points": 2,
    },
]


class Command(BaseCommand):
    help = "Seed categories and 24 quiz questions covering all question types."

    def add_arguments(self, parser):
        parser.add_argument(
            "--flush",
            action="store_true",
            help="Delete all questions, choices, validation rules, and categories before seeding.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if options["flush"]:
            self.stdout.write("Flushing question bank…")
            Choice.objects.all().delete()
            ValidationRule.objects.all().delete()
            Question.objects.all().delete()
            Category.objects.all().delete()

        category_map = {}
        for name in CATEGORIES:
            cat, created = Category.objects.get_or_create(name=name)
            category_map[name] = cat
            if created:
                self.stdout.write(self.style.SUCCESS(f"  + Category: {name}"))

        created_count = 0
        for item in SEED_QUESTIONS:
            cat = category_map[item["category"]]
            q, created = Question.objects.get_or_create(
                category=cat,
                prompt=item["prompt"],
                defaults={
                    "difficulty": item["difficulty"],
                    "question_type": item["question_type"],
                    "points": item["points"],
                    "is_active": True,
                },
            )
            if not created:
                continue

            created_count += 1

            if "validation_rule" in item:
                ValidationRule.objects.create(
                    question=q,
                    expected_answer=item["validation_rule"].get("expected_answer", ""),
                    case_sensitive=item["validation_rule"].get("case_sensitive", False),
                    numeric_answer=item["validation_rule"].get("numeric_answer"),
                    tolerance=item["validation_rule"].get("tolerance", Decimal("0")),
                )

            if "choices" in item:
                Choice.objects.bulk_create(
                    [
                        Choice(
                            question=q,
                            text=text,
                            is_correct=is_correct,
                            order=order,
                        )
                        for text, is_correct, order in item["choices"]
                    ],
                )

        total_active = Question.objects.filter(is_active=True).count()
        self.stdout.write(
            self.style.SUCCESS(
                f"Done. Created {created_count} new questions "
                f"({total_active} active questions in bank).",
            ),
        )
        if total_active < 5:
            self.stdout.write(
                self.style.WARNING(
                    "Need at least 5 active questions to start a quiz.",
                ),
            )
