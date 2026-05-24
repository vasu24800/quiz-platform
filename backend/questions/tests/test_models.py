from decimal import Decimal

from django.db import IntegrityError
from django.db.models import ProtectedError
from django.test import TestCase

from questions.models import (
    Category,
    Choice,
    Difficulty,
    Question,
    QuestionType,
    ValidationRule,
)


class CategoryModelTests(TestCase):
    def test_slug_auto_generated(self):
        cat = Category.objects.create(name="World History")
        self.assertEqual(cat.slug, "world-history")

    def test_unique_name(self):
        Category.objects.create(name="Science")
        with self.assertRaises(IntegrityError):
            Category.objects.create(name="Science")


class QuestionModelTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Test", slug="test")

    def test_str_includes_type_and_prompt(self):
        q = Question.objects.create(
            category=self.category,
            difficulty=Difficulty.EASY,
            question_type=QuestionType.TEXT,
            prompt="Sample prompt for testing",
        )
        self.assertIn("Text", str(q))

    def test_protect_category_on_delete(self):
        q = Question.objects.create(
            category=self.category,
            difficulty=Difficulty.EASY,
            question_type=QuestionType.TEXT,
            prompt="Q",
        )
        with self.assertRaises(ProtectedError):
            self.category.delete()
        self.assertTrue(Question.objects.filter(pk=q.pk).exists())


class ChoiceModelTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="C", slug="c")
        self.question = Question.objects.create(
            category=self.category,
            difficulty=Difficulty.EASY,
            question_type=QuestionType.SINGLE_CHOICE,
            prompt="Pick one",
        )

    def test_unique_order_per_question(self):
        Choice.objects.create(
            question=self.question, text="A", is_correct=True, order=1,
        )
        with self.assertRaises(IntegrityError):
            Choice.objects.create(
                question=self.question, text="B", is_correct=False, order=1,
            )


class ValidationRuleModelTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="C", slug="c")
        self.question = Question.objects.create(
            category=self.category,
            difficulty=Difficulty.EASY,
            question_type=QuestionType.NUMERICAL,
            prompt="Value?",
        )

    def test_one_to_one_with_question(self):
        ValidationRule.objects.create(
            question=self.question,
            numeric_answer=Decimal("42"),
            tolerance=Decimal("0"),
        )
        with self.assertRaises(IntegrityError):
            ValidationRule.objects.create(
                question=self.question,
                numeric_answer=Decimal("1"),
            )
