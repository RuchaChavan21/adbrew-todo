from django.test import SimpleTestCase

from todos.service import MAX_DESCRIPTION_LENGTH, TodoService, TodoValidationError
from todos.tests.fakes import InMemoryTodoRepository


class TodoServiceTests(SimpleTestCase):
    def setUp(self):
        self.repository = InMemoryTodoRepository()
        self.service = TodoService(self.repository)

    def test_create_trims_and_persists_description(self):
        todo = self.service.create_todo({"description": "  Buy milk  "})

        self.assertEqual(todo["description"], "Buy milk")
        self.assertEqual(self.service.list_todos(), [todo])

    def test_create_accepts_max_length_description(self):
        description = "a" * MAX_DESCRIPTION_LENGTH
        todo = self.service.create_todo({"description": description})
        self.assertEqual(todo["description"], description)

    def test_create_rejects_invalid_payloads(self):
        invalid_payloads = [
            None,
            ["not", "a", "dict"],
            {},
            {"description": None},
            {"description": 42},
            {"description": ""},
            {"description": "   "},
            {"description": "a" * (MAX_DESCRIPTION_LENGTH + 1)},
        ]
        for payload in invalid_payloads:
            with self.subTest(payload=payload):
                with self.assertRaises(TodoValidationError):
                    self.service.create_todo(payload)
        self.assertEqual(self.repository.list_all(), [])