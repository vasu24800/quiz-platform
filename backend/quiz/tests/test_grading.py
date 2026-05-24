from decimal import Decimal

from django.test import TestCase

from questions.models import (
    Category,
    Choice,
    Difficulty,
    Question,
    QuestionType,
    ValidationRule,
)
from quiz.grading.engine import grading_engine
from quiz.models import QuizAttempt, QuizAttemptQuestion, UserAnswer


class GradingEngineTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Science", slug="science")

    def _attempt_question(self, question):
        attempt = QuizAttempt.objects.create(session_key="test", question_count=1)
        aq = QuizAttemptQuestion.objects.create(attempt=attempt, question=question, order=1)
        return UserAnswer.objects.create(attempt_question=aq)

    def test_text_case_insensitive(self):
        q = Question.objects.create(
            category=self.category,
            difficulty=Difficulty.EASY,
            question_type=QuestionType.TEXT,
            prompt="Capital?",
            points=1,
        )
        ValidationRule.objects.create(
            question=q,
            expected_answer="Paris",
            case_sensitive=False,
        )
        ua = self._attempt_question(q)
        ua.text_value = "  paris  "
        result = grading_engine.grade(ua)
        self.assertTrue(result.is_correct)

    def test_single_choice_exact(self):
        q = Question.objects.create(
            category=self.category,
            difficulty=Difficulty.EASY,
            question_type=QuestionType.SINGLE_CHOICE,
            prompt="Pick one",
            points=2,
        )
        c1 = Choice.objects.create(question=q, text="A", is_correct=True, order=1)
        Choice.objects.create(question=q, text="B", is_correct=False, order=2)
        ua = self._attempt_question(q)
        ua.save()
        ua.selected_choices.set([c1])
        result = grading_engine.grade(ua)
        self.assertTrue(result.is_correct)
        self.assertEqual(result.points_awarded, Decimal("2"))

    def test_multiple_choice_partial_is_wrong(self):
        q = Question.objects.create(
            category=self.category,
            difficulty=Difficulty.MEDIUM,
            question_type=QuestionType.MULTIPLE_CHOICE,
            prompt="Pick all primes",
            points=1,
        )
        c1 = Choice.objects.create(question=q, text="2", is_correct=True, order=1)
        c2 = Choice.objects.create(question=q, text="3", is_correct=True, order=2)
        c3 = Choice.objects.create(question=q, text="4", is_correct=False, order=3)
        ua = self._attempt_question(q)
        ua.save()
        ua.selected_choices.set([c1])  # missing c2
        result = grading_engine.grade(ua)
        self.assertFalse(result.is_correct)

    def test_numerical_within_tolerance(self):
        q = Question.objects.create(
            category=self.category,
            difficulty=Difficulty.HARD,
            question_type=QuestionType.NUMERICAL,
            prompt="Pi?",
            points=1,
        )
        ValidationRule.objects.create(
            question=q,
            numeric_answer=Decimal("3.14"),
            tolerance=Decimal("0.01"),
        )
        ua = self._attempt_question(q)
        ua.numeric_value = Decimal("3.141")
        result = grading_engine.grade(ua)
        self.assertTrue(result.is_correct)

    def test_image_requires_file(self):
        q = Question.objects.create(
            category=self.category,
            difficulty=Difficulty.EASY,
            question_type=QuestionType.IMAGE_UPLOAD,
            prompt="Upload diagram",
            points=1,
        )
        ua = self._attempt_question(q)
        result = grading_engine.grade(ua)
        self.assertFalse(result.is_correct)
