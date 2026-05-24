from django.contrib import admin

from .models import QuizAttempt, QuizAttemptQuestion, UserAnswer


class QuizAttemptQuestionInline(admin.TabularInline):
    model = QuizAttemptQuestion
    extra = 0
    readonly_fields = ["question", "order"]


class UserAnswerInline(admin.StackedInline):
    model = UserAnswer
    extra = 0
    readonly_fields = ["is_correct", "points_awarded", "graded_at"]
    filter_horizontal = ["selected_choices"]


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "session_key",
        "status",
        "score",
        "max_score",
        "started_at",
        "submitted_at",
    ]
    list_filter = ["status", "started_at"]
    search_fields = ["session_key"]
    inlines = [QuizAttemptQuestionInline]


@admin.register(QuizAttemptQuestion)
class QuizAttemptQuestionAdmin(admin.ModelAdmin):
    list_display = ["attempt", "question", "order"]
    list_filter = ["attempt"]


@admin.register(UserAnswer)
class UserAnswerAdmin(admin.ModelAdmin):
    list_display = [
        "attempt_question",
        "is_correct",
        "points_awarded",
        "graded_at",
    ]
    list_filter = ["is_correct"]
    filter_horizontal = ["selected_choices"]
