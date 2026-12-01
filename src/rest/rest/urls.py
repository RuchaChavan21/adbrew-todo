"""Root URL configuration for the REST API."""
from django.urls import re_path

from .views import TodoListView

urlpatterns = [
    # Accepts both /todos and /todos/ so POST requests are never redirected
    re_path(r"^todos/?$", TodoListView.as_view(), name="todos"),
]