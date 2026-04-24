from django.urls import path
from . import views

app_name = "hr"

urlpatterns = [
    path("stats/", views.hr_stats, name="hr_stats"),
]
