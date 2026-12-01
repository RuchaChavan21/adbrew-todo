"""Composition root builds the object graph for the todos feature"""
from functools import lru_cache

from .db import get_database
from .repository import TodoRepository
from .service import TodoService

TODOS_COLLECTION = "todos"


@lru_cache(maxsize=1)
def get_todo_service() -> TodoService:
    collection = get_database()[TODOS_COLLECTION]
    return TodoService(TodoRepository(collection))