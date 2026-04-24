from django.urls import path
from . import views

app_name = "admin_office"

urlpatterns = [
    path("stats/", views.announcement_stats, name="admin_stats"),
]
