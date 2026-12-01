from unittest.mock import patch

from django.test import SimpleTestCase
from django.urls import reverse
from rest_framework.test import APIClient

from todos.service import TodoService
from todos.tests.fakes import FailingTodoRepository, InMemoryTodoRepository


class TodoListViewTests(SimpleTestCase):
    def setUp(self):
        self.client = APIClient()
        self.url = reverse("todos")
        self.service = TodoService(InMemoryTodoRepository())
        patcher = patch("todos.views.get_todo_service", return_value=self.service)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_get_returns_todos_envelope(self):
        self.service.create_todo({"description": "Learn Docker"})

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()["todos"]), 1)

    def test_post_creates_todo(self):
        response = self.client.post(self.url, {"description": "Learn React"}, format="json")

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["description"], "Learn React")

    def test_post_with_invalid_description_returns_400(self):
        response = self.client.post(self.url, {"description": "  "}, format="json")

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["error"]["code"], "validation_error")

    def test_post_with_malformed_json_returns_400(self):
        response = self.client.post(self.url, data="{bad json",
                                    content_type="application/json")

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["error"]["code"], "invalid_json")


class TodoListViewDatabaseFailureTests(SimpleTestCase):
    def setUp(self):
        self.client = APIClient()
        self.url = reverse("todos")
        failing_service = TodoService(FailingTodoRepository())
        patcher = patch("todos.views.get_todo_service", return_value=failing_service)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_database_failure_returns_503_and_logs(self):
        with self.assertLogs("todos.views", level="ERROR"):
            response = self.client.get(self.url)

        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()["error"]["code"], "service_unavailable")