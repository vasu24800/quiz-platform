from decimal import Decimal

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from questions.models import Category, Choice, Difficulty, Question, QuestionType, ValidationRule


class CategoryAPITests(APITestCase):
    def test_list_categories_paginated(self):
        Category.objects.create(name="Science")
        url = reverse("category-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("results", response.data)
        self.assertEqual(len(response.data["results"]), 1)

    def test_create_category(self):
        response = self.client.post(
            reverse("category-list"),
            {"name": "History"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["slug"], "history")


class QuestionAPITests(APITestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Science", slug="science")

    def _text_question_payload(self):
        return {
            "category": self.category.id,
            "difficulty": "easy",
            "question_type": "text",
            "prompt": "Capital of Italy?",
            "is_active": True,
            "points": 1,
            "choices": [],
            "validation_rule": {"expected_answer": "Rome", "case_sensitive": False},
        }

    def test_create_text_question(self):
        response = self.client.post(
            reverse("question-list"),
            self._text_question_payload(),
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["question_type"], "text")

    def test_create_single_choice_requires_one_correct(self):
        payload = {
            "category": self.category.id,
            "difficulty": "easy",
            "question_type": "single_choice",
            "prompt": "Pick",
            "points": 1,
            "choices": [
                {"text": "A", "is_correct": True, "order": 1},
                {"text": "B", "is_correct": True, "order": 2},
            ],
        }
        response = self.client.post(reverse("question-list"), payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_filter_by_difficulty(self):
        Question.objects.create(
            category=self.category,
            difficulty=Difficulty.EASY,
            question_type=QuestionType.TEXT,
            prompt="Easy Q",
        )
        Question.objects.create(
            category=self.category,
            difficulty=Difficulty.HARD,
            question_type=QuestionType.TEXT,
            prompt="Hard Q",
        )
        response = self.client.get(reverse("question-list"), {"difficulty": "easy"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_search_prompt(self):
        Question.objects.create(
            category=self.category,
            difficulty=Difficulty.EASY,
            question_type=QuestionType.TEXT,
            prompt="UniqueKeywordXYZ planets",
        )
        response = self.client.get(reverse("question-list"), {"search": "UniqueKeywordXYZ"})
        self.assertEqual(response.data["count"], 1)

    def test_ordering(self):
        q1 = Question.objects.create(
            category=self.category,
            difficulty=Difficulty.EASY,
            question_type=QuestionType.TEXT,
            prompt="A",
        )
        q2 = Question.objects.create(
            category=self.category,
            difficulty=Difficulty.EASY,
            question_type=QuestionType.TEXT,
            prompt="B",
        )
        response = self.client.get(
            reverse("question-list"),
            {"ordering": "id", "category": self.category.id},
        )
        ids = [r["id"] for r in response.data["results"]]
        self.assertEqual(set(ids), {q1.id, q2.id})
        self.assertEqual(len(ids), 2)
