from django.urls import path
from . import views

app_name = "finance"

urlpatterns = [
    path("stats/", views.finance_stats, name="finance_stats"),
]
