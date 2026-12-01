"""HTTP layer for todos, translates requests/responses"""
import logging

from pymongo.errors import PyMongoError
from rest_framework import status
from rest_framework.exceptions import ParseError
from rest_framework.response import Response
from rest_framework.views import APIView
from .dependencies import get_todo_service
from .service import TodoValidationError

logger = logging.getLogger(__name__)


def error_response(code: str, message: str, http_status: int) -> Response:
    return Response({"error": {"code": code, "message": message}}, status=http_status)


class TodoListView(APIView):
    """GET lists all todos, POST creates one."""

    def get(self, request):
        todos = get_todo_service().list_todos()
        return Response({"todos": todos}, status=status.HTTP_200_OK)

    def post(self, request):
        todo = get_todo_service().create_todo(request.data)
        return Response(todo, status=status.HTTP_201_CREATED)

    def handle_exception(self, exc):
        """Map domain and infrastructure errors to consistent API responses."""
        if isinstance(exc, TodoValidationError):
            return error_response("validation_error", str(exc), status.HTTP_400_BAD_REQUEST)
        if isinstance(exc, ParseError):
            return error_response("invalid_json", "Request body is not valid JSON",
                                  status.HTTP_400_BAD_REQUEST)
        if isinstance(exc, PyMongoError):
            logger.exception("Database error while handling %s %s", self.request.method,
                             self.request.path)
            return error_response("service_unavailable",
                                  "The service is temporarily unavailable, Please try again",
                                  status.HTTP_503_SERVICE_UNAVAILABLE)
        return super().handle_exception(exc)