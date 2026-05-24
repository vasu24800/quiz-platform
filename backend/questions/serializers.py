from django.db import transaction
from rest_framework import serializers

from config.validators import validate_uploaded_image

from .models import Category, Choice, Difficulty, Question, QuestionType, ValidationRule
from .validators import validate_question_structure


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "slug", "created_at"]
        read_only_fields = ["slug", "created_at"]

    def validate_name(self, value):
        value = value.strip()
        if len(value) < 2:
            raise serializers.ValidationError("Name must be at least 2 characters.")
        return value


class ChoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Choice
        fields = ["id", "text", "is_correct", "order"]


class ChoicePlayerSerializer(serializers.ModelSerializer):
    """Hides correct answers during an in-progress quiz."""

    class Meta:
        model = Choice
        fields = ["id", "text", "order"]


class ValidationRuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = ValidationRule
        fields = [
            "expected_answer",
            "case_sensitive",
            "numeric_answer",
            "tolerance",
        ]


class QuestionListSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)

    class Meta:
        model = Question
        fields = [
            "id",
            "category",
            "category_name",
            "difficulty",
            "question_type",
            "prompt",
            "image",
            "is_active",
            "points",
            "created_at",
            "updated_at",
        ]


class QuestionDetailSerializer(serializers.ModelSerializer):
    choices = ChoiceSerializer(many=True, required=False)
    validation_rule = ValidationRuleSerializer(required=False, allow_null=True)
    category_name = serializers.CharField(source="category.name", read_only=True)

    class Meta:
        model = Question
        fields = [
            "id",
            "category",
            "category_name",
            "difficulty",
            "question_type",
            "prompt",
            "image",
            "is_active",
            "points",
            "choices",
            "validation_rule",
            "created_at",
            "updated_at",
        ]

    def validate_prompt(self, value):
        value = value.strip()
        if len(value) < 5:
            raise serializers.ValidationError("Prompt must be at least 5 characters.")
        return value

    def validate_points(self, value):
        if value < 1 or value > 100:
            raise serializers.ValidationError("Points must be between 1 and 100.")
        return value

    def validate_difficulty(self, value):
        if value not in dict(Difficulty.choices):
            raise serializers.ValidationError("Invalid difficulty.")
        return value

    def validate_question_type(self, value):
        if value not in dict(QuestionType.choices):
            raise serializers.ValidationError("Invalid question type.")
        return value

    def validate_image(self, image):
        if image:
            try:
                validate_uploaded_image(image)
            except Exception as exc:
                raise serializers.ValidationError(str(exc)) from exc
        return image

    def validate(self, attrs):
        instance = self.instance
        qtype = attrs.get("question_type") or (instance.question_type if instance else None)
        choices_data = attrs.get("choices")
        validation_data = attrs.get("validation_rule")

        if choices_data is None and instance:
            choices_data = list(
                instance.choices.values("text", "is_correct", "order"),
            )
        if validation_data is None and instance and hasattr(instance, "validation_rule"):
            try:
                rule = instance.validation_rule
                validation_data = {
                    "expected_answer": rule.expected_answer,
                    "numeric_answer": rule.numeric_answer,
                }
            except ValidationRule.DoesNotExist:
                validation_data = {}

        merged = {"question_type": qtype}
        validate_question_structure(merged, choices_data or [], validation_data or {})
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        choices_data = validated_data.pop("choices", [])
        validation_data = validated_data.pop("validation_rule", None)
        question = Question.objects.create(**validated_data)

        if choices_data:
            Choice.objects.bulk_create(
                [Choice(question=question, **c) for c in choices_data],
            )

        if validation_data:
            ValidationRule.objects.create(question=question, **validation_data)

        return question

    @transaction.atomic
    def update(self, instance, validated_data):
        choices_data = validated_data.pop("choices", None)
        validation_data = validated_data.pop("validation_rule", None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        if choices_data is not None:
            instance.choices.all().delete()
            Choice.objects.bulk_create(
                [Choice(question=instance, **c) for c in choices_data],
            )

        if validation_data is not None:
            ValidationRule.objects.update_or_create(
                question=instance,
                defaults=validation_data,
            )

        return instance


class QuestionPlayerSerializer(serializers.ModelSerializer):
    choices = ChoicePlayerSerializer(many=True, read_only=True)

    class Meta:
        model = Question
        fields = [
            "id",
            "question_type",
            "prompt",
            "image",
            "points",
            "choices",
        ]
