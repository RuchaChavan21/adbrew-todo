"""Business logic for todos, validation and orchestration"""
from typing import Any, List

from .repository import TodoRepository

MAX_DESCRIPTION_LENGTH = 500


class TodoValidationError(Exception):
    """Raised when client input violates todo business rules"""


class TodoService:
    def __init__(self, repository: TodoRepository) -> None:
        self._repository = repository

    def list_todos(self) -> List[dict]:
        return self._repository.list_all()

    def create_todo(self, payload: Any) -> dict:
        description = self._validate_description(payload)
        return self._repository.create(description)

    @staticmethod
    def _validate_description(payload: Any) -> str:
        if not isinstance(payload, dict):
            raise TodoValidationError("Request body must be a JSON")

        description = payload.get("description")
        if not isinstance(description, str):
            raise TodoValidationError("'description' is required and must be a string")

        description = description.strip()
        if not description:
            raise TodoValidationError("'description' must not be empty.")
        if len(description) > MAX_DESCRIPTION_LENGTH:
            raise TodoValidationError(
                f"'description' must be at most {MAX_DESCRIPTION_LENGTH} characters."
            )
        return description