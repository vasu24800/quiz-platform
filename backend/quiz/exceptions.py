"""Domain exceptions for the quiz engine."""


class QuizEngineError(Exception):
    """Base class for quiz engine failures."""


class InsufficientQuestionsError(QuizEngineError):
    """Raised when the active question pool is smaller than the quiz size."""

    def __init__(self, available: int, required: int):
        self.available = available
        self.required = required
        super().__init__(
            f"Not enough active questions ({available}) to start a quiz of {required}.",
        )


class AttemptNotInProgressError(QuizEngineError):
    """Raised when an operation requires an in-progress attempt."""

    def __init__(self, attempt_id: int, status: str):
        self.attempt_id = attempt_id
        self.status = status
        super().__init__(f"Attempt {attempt_id} is not in progress (status={status}).")


class AttemptAlreadySubmittedError(QuizEngineError):
    """Raised on duplicate submit (idempotent guard)."""

    def __init__(self, attempt_id: int):
        self.attempt_id = attempt_id
        super().__init__(f"Attempt {attempt_id} has already been submitted.")


class InvalidAnswerPayloadError(QuizEngineError):
    """Raised when a single answer fails validation."""

    def __init__(self, order: int, message: str):
        self.order = order
        self.message = message
        super().__init__(f"order={order}: {message}")
