"""Root URL configuration, mounts each feature routes"""
from django.urls import include, path

urlpatterns = [
    path("", include("todos.urls")),
]