from django.urls import path
from . import views

app_name = "documents"

urlpatterns = [
    path("stats/", views.document_stats, name="document_stats"),
]
