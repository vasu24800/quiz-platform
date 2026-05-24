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
from quiz.exceptions import AttemptAlreadySubmittedError, InsufficientQuestionsError
from quiz.models import AttemptStatus, QuizAttempt
from quiz.services import start_quiz_attempt, submit_quiz_attempt


class QuizEngineServiceTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="General", slug="general")
        for i in range(6):
            q = Question.objects.create(
                category=self.category,
                difficulty=Difficulty.EASY,
                question_type=QuestionType.TEXT,
                prompt=f"Q{i}",
                points=1,
            )
            ValidationRule.objects.create(question=q, expected_answer=str(i))

    def test_start_selects_five_unique(self):
        attempt = start_quiz_attempt("player-1")
        self.assertEqual(attempt.attempt_questions.count(), 5)
        question_ids = list(attempt.attempt_questions.values_list("question_id", flat=True))
        self.assertEqual(len(question_ids), len(set(question_ids)))

    def test_insufficient_pool_raises(self):
        Question.objects.all().delete()
        Question.objects.create(
            category=self.category,
            difficulty=Difficulty.EASY,
            question_type=QuestionType.TEXT,
            prompt="Only",
            points=1,
        )
        with self.assertRaises(InsufficientQuestionsError):
            start_quiz_attempt("player-2")

    def test_double_submit_raises(self):
        q = Question.objects.create(
            category=self.category,
            difficulty=Difficulty.EASY,
            question_type=QuestionType.SINGLE_CHOICE,
            prompt="One",
            points=1,
        )
        correct = Choice.objects.create(question=q, text="Yes", is_correct=True, order=1)
        Choice.objects.create(question=q, text="No", is_correct=False, order=2)

        attempt = start_quiz_attempt("player-3")
        # Replace all questions with one we control for simpler submit
        attempt.attempt_questions.all().delete()
        from quiz.models import QuizAttemptQuestion

        QuizAttemptQuestion.objects.create(attempt=attempt, question=q, order=1)
        attempt.question_count = 1
        attempt.save()

        answers = [{"order": 1, "choice_ids": [correct.id]}]
        submit_quiz_attempt(attempt.pk, answers)
        with self.assertRaises(AttemptAlreadySubmittedError):
            submit_quiz_attempt(attempt.pk, answers)

    def test_submit_scores_attempt(self):
        attempt = start_quiz_attempt("player-4")
        orders = list(attempt.attempt_questions.order_by("order").values_list("order", flat=True))
        answers = []
        for order in orders:
            aq = attempt.attempt_questions.get(order=order)
            rule = aq.question.validation_rule
            answers.append({"order": order, "text_value": rule.expected_answer})

        result = submit_quiz_attempt(attempt.pk, answers)
        attempt.refresh_from_db()
        self.assertEqual(attempt.status, AttemptStatus.SUBMITTED)
        self.assertEqual(result.correct_count, 5)
        self.assertEqual(attempt.score, Decimal("5"))
