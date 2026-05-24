from django.core.exceptions import ValidationError

from .models import QuestionType


def validate_question_structure(question, choices_data=None, validation_data=None):
    """
    Cross-field validation for Question + related Choice / ValidationRule data.
    Called from serializers on create/update.
    """
    qtype = question.question_type if hasattr(question, "question_type") else question.get("question_type")
    choices_data = choices_data or []
    validation_data = validation_data or {}

    if qtype in (QuestionType.SINGLE_CHOICE, QuestionType.MULTIPLE_CHOICE):
        if len(choices_data) < 2:
            raise ValidationError("Choice questions require at least 2 choices.")
        correct_count = sum(1 for c in choices_data if c.get("is_correct"))
        if correct_count < 1:
            raise ValidationError("At least one choice must be marked correct.")
        if qtype == QuestionType.SINGLE_CHOICE and correct_count != 1:
            raise ValidationError("Single choice questions must have exactly one correct choice.")

    if qtype == QuestionType.TEXT:
        expected = validation_data.get("expected_answer", "")
        if hasattr(question, "validation_rule") and question.validation_rule:
            expected = expected or question.validation_rule.expected_answer
        if not str(expected).strip():
            raise ValidationError("Text questions require validation_rule.expected_answer.")

    if qtype == QuestionType.NUMERICAL:
        numeric = validation_data.get("numeric_answer")
        if hasattr(question, "validation_rule") and question.validation_rule:
            numeric = numeric if numeric is not None else question.validation_rule.numeric_answer
        if numeric is None:
            raise ValidationError("Numerical questions require validation_rule.numeric_answer.")

    if qtype == QuestionType.IMAGE_UPLOAD:
        if choices_data:
            raise ValidationError("Image upload questions cannot have choices.")

    if qtype in (QuestionType.TEXT, QuestionType.NUMERICAL, QuestionType.IMAGE_UPLOAD):
        if choices_data:
            raise ValidationError(f"{qtype} questions cannot have choices.")
