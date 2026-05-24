from django.db import connection
from django.http import JsonResponse


def api_root(request):
    """Landing page for the API — avoids 404 on GET /."""
    return JsonResponse(
        {
            "name": "Quiz Platform API",
            "version": "v1",
            "documentation": "/api/v1/",
            "health": request.build_absolute_uri("/health/"),
            "endpoints": {
                "admin": request.build_absolute_uri("/admin/"),
                "categories": request.build_absolute_uri("/api/v1/categories/"),
                "questions": request.build_absolute_uri("/api/v1/questions/"),
                "quiz_attempts": request.build_absolute_uri("/api/v1/quiz-attempts/"),
                "start_quiz": request.build_absolute_uri("/api/v1/quiz-attempts/start/"),
            },
        }
    )


def health_check(request):
    """Production readiness probe."""
    db_ok = True
    try:
        connection.ensure_connection()
    except Exception:
        db_ok = False

    status_code = 200 if db_ok else 503
    return JsonResponse(
        {"status": "ok" if db_ok else "degraded", "database": db_ok},
        status=status_code,
    )
