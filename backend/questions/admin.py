from django.contrib import admin

from .models import Category, Choice, Question, ValidationRule


class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 2


class ValidationRuleInline(admin.StackedInline):
    model = ValidationRule
    can_delete = True
    max_num = 1


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "slug", "created_at"]
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ["name"]


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "prompt_short",
        "question_type",
        "category",
        "difficulty",
        "is_active",
        "points",
    ]
    list_filter = ["question_type", "difficulty", "category", "is_active"]
    search_fields = ["prompt"]
    inlines = [ChoiceInline, ValidationRuleInline]

    @admin.display(description="Prompt")
    def prompt_short(self, obj):
        return obj.prompt[:60]


@admin.register(Choice)
class ChoiceAdmin(admin.ModelAdmin):
    list_display = ["text", "question", "is_correct", "order"]
    list_filter = ["is_correct"]


@admin.register(ValidationRule)
class ValidationRuleAdmin(admin.ModelAdmin):
    list_display = ["question", "expected_answer", "numeric_answer", "tolerance"]
