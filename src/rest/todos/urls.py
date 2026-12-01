from django.urls import re_path

from .views import TodoListView

urlpatterns = [
    # Optional trailing slash, a redirected POST would lose its body
    re_path(r"^todos/?$", TodoListView.as_view(), name="todos"),
]