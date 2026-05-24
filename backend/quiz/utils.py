import re

from django.core.exceptions import ValidationError as DjangoValidationError
from django.http import HttpRequest
from rest_framework.exceptions import ValidationError

from config.validators import SESSION_KEY_PATTERN, validate_session_key

SESSION_HEADER = "X-Quiz-Session"


def get_or_create_session_key(request: HttpRequest) -> str:
    """Resolve anonymous player id from header or Django session."""
    header = request.headers.get(SESSION_HEADER)
    if header:
        key = header.strip()[:64]
        try:
            return validate_session_key(key)
        except DjangoValidationError as exc:
            raise ValidationError({"detail": exc.messages[0]}) from exc

    if not request.session.session_key:
        request.session.create()
    session_key = request.session.session_key
    if session_key and SESSION_KEY_PATTERN.match(session_key):
        return session_key
    return session_key[:64] if session_key else "anonymous"
