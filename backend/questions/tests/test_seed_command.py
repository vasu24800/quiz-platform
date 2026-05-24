from django.core.management import call_command
from django.test import TestCase

from questions.models import Category, Question, QuestionType


class SeedCommandTests(TestCase):
    def test_seed_creates_questions_for_all_types(self):
        call_command("seed_questions", "--flush")
        self.assertGreaterEqual(Category.objects.count(), 5)
        self.assertGreaterEqual(Question.objects.filter(is_active=True).count(), 24)

        types = set(Question.objects.values_list("question_type", flat=True))
        for qtype in QuestionType.values:
            self.assertIn(qtype, types)
