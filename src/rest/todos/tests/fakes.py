"""Test doubles for the repository layer."""
from pymongo.errors import PyMongoError


class InMemoryTodoRepository:
    """Stores todos in a list, mirrors TodoRepos interface"""

    def __init__(self):
        self._todos = []

    def list_all(self):
        return list(self._todos)

    def create(self, description):
        todo = {
            "id": str(len(self._todos) + 1),
            "description": description,
            "created_at": "2026-01-01T00:00:00+00:00",
        }
        self._todos.append(todo)
        return todo

class FailingTodoRepository:
    """Simulates the database being unreachable."""

    def list_all(self):
        raise PyMongoError("connection refused")

    def create(self, description):
        raise PyMongoError("connection refused")