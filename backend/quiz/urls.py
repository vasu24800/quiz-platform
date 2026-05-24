from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import QuizAttemptViewSet

router = DefaultRouter()
router.register(r"quiz-attempts", QuizAttemptViewSet, basename="quiz-attempt")

urlpatterns = [
    path("", include(router.urls)),
]
