from django_filters import rest_framework as django_filters
from rest_framework import filters, viewsets
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser

from config.throttling import BurstAnonThrottle

from .models import Category, Question
from .serializers import (
    CategorySerializer,
    QuestionDetailSerializer,
    QuestionListSerializer,
)


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["name", "slug"]
    ordering_fields = ["name", "created_at"]
    ordering = ["name"]
    throttle_classes = [BurstAnonThrottle]


class QuestionFilter(django_filters.FilterSet):
    category = django_filters.NumberFilter(field_name="category_id")
    difficulty = django_filters.CharFilter()
    question_type = django_filters.CharFilter(field_name="question_type")
    is_active = django_filters.BooleanFilter()

    class Meta:
        model = Question
        fields = ["category", "difficulty", "question_type", "is_active"]


class QuestionViewSet(viewsets.ModelViewSet):
    queryset = Question.objects.select_related("category").prefetch_related(
        "choices",
        "validation_rule",
    )
    parser_classes = [JSONParser, MultiPartParser, FormParser]
    filterset_class = QuestionFilter
    filter_backends = [
        django_filters.DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    search_fields = ["prompt", "category__name"]
    ordering_fields = ["created_at", "updated_at", "points", "difficulty"]
    ordering = ["-created_at"]
    throttle_classes = [BurstAnonThrottle]

    def get_serializer_class(self):
        if self.action == "list":
            return QuestionListSerializer
        return QuestionDetailSerializer
