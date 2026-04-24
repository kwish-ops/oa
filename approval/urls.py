from django.urls import path
from . import views

app_name = "approval"

urlpatterns = [
    path("stats/", views.process_stats, name="process_stats"),
]
