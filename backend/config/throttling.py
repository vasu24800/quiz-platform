from rest_framework.throttling import AnonRateThrottle, UserRateThrottle


class QuizAnonThrottle(AnonRateThrottle):
    scope = "quiz"


class BurstAnonThrottle(AnonRateThrottle):
    scope = "burst"


class AdminWriteThrottle(UserRateThrottle):
    """Applies when authenticated; falls back to anon limits otherwise."""
    scope = "admin_write"
